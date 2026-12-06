#!/usr/bin/env bash
# 直连 DataForSEO Labs 取扩词（keyword_suggestions）、相关词（related_keywords）或给一批词补搜索量（keyword_overview），返回原样写盘。
# 返回不经过模型上下文，字段一个不少。运行 --help 看用法。

set -euo pipefail

usage() {
  cat <<'USAGE'
用法：
  fetch_keywords.sh --keyword "<primary keyword>" --kind suggestions|related --out <文件.json>
      [--location-code 2840] [--language-code en] [--limit 50] [--min-volume 10]
  fetch_keywords.sh --kind overview --keywords-file <一行一个词.txt> --out <00-keywords-overview.json>
      [--location-code 2840] [--language-code en]

依赖：curl、jq，以及环境变量 DATAFORSEO_LOGIN、DATAFORSEO_PASSWORD（HTTP Basic 认证）。

做的事：
  suggestions  POST /v3/dataforseo_labs/google/keyword_suggestions/live，include_seed_keyword true，
               过滤 keyword_info.search_volume > min-volume。存为 00-keywords-suggestions.json。
  related      POST /v3/dataforseo_labs/google/related_keywords/live，depth 2，
               过滤 keyword_data.keyword_info.search_volume > min-volume。存为 00-keywords-related.json。
  返回 JSON 原样写到 --out；结构是 tasks[0].result[0].items，extract_demand_sources.sh 认这个结构。
  overview     POST /v3/dataforseo_labs/google/keyword_overview/live，给 --keywords-file 里的词补搜索量和意图。
               一次最多 700 个词，超过只送前 700 并提示；超过 80 字符或 10 个单词的词接口拒收，脚本跳过并在 stderr 报数。
               库里没有的词返回里直接没有，不收费。成功时打印：送了几个、返回几个、未收录几个。
  不取 keyword_ideas，那是选题用的。成功时打印一行：取数日期、条数、费用（取返回的 cost，USD）、文件。

退出码：
  0  成功
  2  参数错误（--kind 缺失或不是 suggestions / related / overview；overview 缺 --keywords-file），或缺 DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD
  3  请求失败（HTTP 非 200，或 tasks[0].status_code 非 20000）
  4  返回里 items 为空，或 overview 的名单过滤后一个词都不剩（文件保留，供人工查看）
USAGE
}

keyword=""
kind=""
out_file=""
keywords_file=""
location_code=2840
language_code="en"
limit=50
min_volume=10

while [[ $# -gt 0 ]]; do
  case "$1" in
    --keyword) keyword="$2"; shift 2 ;;
    --kind) kind="$2"; shift 2 ;;
    --keywords-file) keywords_file="$2"; shift 2 ;;
    --out) out_file="$2"; shift 2 ;;
    --location-code) location_code="$2"; shift 2 ;;
    --language-code) language_code="$2"; shift 2 ;;
    --limit) limit="$2"; shift 2 ;;
    --min-volume) min_volume="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数：$1" >&2; exit 2 ;;
  esac
done

if [[ -z "$out_file" || ( "$kind" != overview && -z "$keyword" ) ]]; then
  usage >&2
  exit 2
fi
sent_count=0
case "$kind" in
  suggestions)
    api_path="/v3/dataforseo_labs/google/keyword_suggestions/live"
    request_body=$(jq -n \
      --arg keyword "$keyword" --argjson location_code "$location_code" --arg language_code "$language_code" \
      --argjson limit "$limit" --argjson min_volume "$min_volume" \
      '[{keyword: $keyword, location_code: $location_code, language_code: $language_code, limit: $limit,
         filters: ["keyword_info.search_volume", ">", $min_volume], include_seed_keyword: true}]')
    ;;
  related)
    api_path="/v3/dataforseo_labs/google/related_keywords/live"
    request_body=$(jq -n \
      --arg keyword "$keyword" --argjson location_code "$location_code" --arg language_code "$language_code" \
      --argjson limit "$limit" --argjson min_volume "$min_volume" \
      '[{keyword: $keyword, location_code: $location_code, language_code: $language_code, depth: 2, limit: $limit,
         filters: ["keyword_data.keyword_info.search_volume", ">", $min_volume]}]')
    ;;
  overview)
    if [[ -z "$keywords_file" ]]; then
      echo "--kind overview 需要 --keywords-file <一行一个词.txt>" >&2
      exit 2
    fi
    [[ -f "$keywords_file" ]] || { echo "文件不存在：$keywords_file" >&2; exit 2; }
    api_path="/v3/dataforseo_labs/google/keyword_overview/live"
    # 过滤：空行、超过 80 字符、超过 10 个单词；去重；最多 700 个
    keywords_json=$(jq -R -s -c '
      split("\n") | map(gsub("^\\s+|\\s+$"; "")) | map(select(length > 0)) | unique
      | {valid: map(select(length <= 80 and (split(" ") | length) <= 10)),
         total: length}' "$keywords_file")
    total_count=$(jq '.total' <<<"$keywords_json")
    valid_count=$(jq '.valid | length' <<<"$keywords_json")
    skipped_count=$((total_count - valid_count))
    [[ "$skipped_count" -gt 0 ]] && echo "跳过 $skipped_count 个词：超过 80 字符或 10 个单词，接口拒收" >&2
    if [[ "$valid_count" -eq 0 ]]; then
      echo "过滤后名单为空，不发请求" >&2
      exit 4
    fi
    if [[ "$valid_count" -gt 700 ]]; then
      echo "名单 $valid_count 个词，只送前 700 个" >&2
    fi
    sent_count=$(( valid_count > 700 ? 700 : valid_count ))
    request_body=$(jq -c \
      --argjson location_code "$location_code" --arg language_code "$language_code" \
      '[{keywords: (.valid[:700]), location_code: $location_code, language_code: $language_code}]' <<<"$keywords_json")
    ;;
  *)
    echo "--kind 必须是 suggestions、related 或 overview，现在是：${kind:-空}" >&2
    exit 2
    ;;
esac
if [[ -z "${DATAFORSEO_LOGIN:-}" || -z "${DATAFORSEO_PASSWORD:-}" ]]; then
  echo "缺少环境变量 DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD" >&2
  exit 2
fi

mkdir -p "$(dirname "$out_file")"

http_code=$(curl -sS -o "$out_file" -w '%{http_code}' \
  -u "$DATAFORSEO_LOGIN:$DATAFORSEO_PASSWORD" \
  -H "Content-Type: application/json" \
  -X POST "https://api.dataforseo.com$api_path" \
  -d "$request_body")

task_status=$(jq -r '.tasks[0].status_code // 0' "$out_file" 2>/dev/null || echo 0)
if [[ "$http_code" != "200" || "$task_status" != "20000" ]]; then
  status_message=$(jq -r '.tasks[0].status_message // .status_message // ""' "$out_file" 2>/dev/null || true)
  echo "请求失败：HTTP ${http_code}，task status ${task_status}，$status_message" >&2
  exit 3
fi

item_count=$(jq '[.tasks[0].result[0].items[]?] | length' "$out_file")
cost=$(jq -r '.cost // .tasks[0].cost // "未知"' "$out_file")
if [[ "$kind" == overview ]]; then
  echo "取数日期 $(date +%Y-%m-%d)｜overview 送 $sent_count 个、返回 $item_count 个、未收录 $((sent_count - item_count)) 个｜费用 $cost USD｜写入 $out_file"
else
  echo "取数日期 $(date +%Y-%m-%d)｜$kind $item_count 条｜费用 $cost USD｜写入 $out_file"
fi

if [[ "$item_count" -eq 0 ]]; then
  echo "items 为空" >&2
  exit 4
fi
