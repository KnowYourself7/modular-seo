#!/usr/bin/env bash
# 直连 DataForSEO 取 Google 自然搜索 SERP，返回原样写盘，打印费用、AI 概览一行和 SERP 摘要要抄的两张表；
# 给了 --ai-overview-out 就把 AI 概览正文另存成 Markdown。
# 返回不经过模型上下文，字段一个不少。运行 --help 看用法。

set -euo pipefail

usage() {
  cat <<'USAGE'
用法：
  fetch_serp.sh --keyword "<primary keyword>" --out <00-serp.json>
      [--location-code 2840] [--language-code en] [--device desktop] [--depth 10] [--client-domain <coofandy.com>]
      [--load-async-ai-overview] [--ai-overview-out <00-ai-overview.md>]
  fetch_serp.sh --summarize <00-serp.json> [--client-domain <coofandy.com>] [--ai-overview-out <00-ai-overview.md>]

依赖：curl、jq，以及环境变量 DATAFORSEO_LOGIN、DATAFORSEO_PASSWORD（HTTP Basic 认证）。--summarize 不碰网络、不要密钥。

做的事：
  POST https://api.dataforseo.com/v3/serp/google/organic/live/advanced，一条任务。
  返回 JSON 原样写到 --out；结构是 tasks[0].result[0].items，extract_demand_sources.sh 认这个结构。
  --load-async-ai-overview  请求带 load_async_ai_overview: true。不带时只拿得到 Google 缓存里的 AI 概览，
            异步加载的拿不到或只有空壳。带了每次多收 0.002 USD；这个词没有异步 AI 概览时退回。
  成功后打印一行"写入 <文件>｜费用 <cost> USD"（取返回的 cost），再打印 AI 概览一行：
    AI 概览：无
    AI 概览：有，正文没取到（异步加载），要正文加 --load-async-ai-overview 重跑
    AI 概览：正文 N 字符，引用 M 条｜写入 <--ai-overview-out>（没给这个参数写"没给 --ai-overview-out，未写盘"）
  --ai-overview-out 写的 Markdown：标题、取数日期、"正文"节（ai_overview.markdown 原样）、
            "引用"节（ai_overview 和它子项的 references，按 URL 去重，保持原顺序）。没有正文时不写文件。
  然后打印两张 Markdown 表，SERP 摘要直接抄：
    摘要表  | 项 | 值 |：取数日期、自然结果条数、功能（items 的 type 去重）、客户页面
            客户页面：--client-domain 出现在自然结果或 AI 概览引用里的 URL；都没有写"无"；没给参数写"没给 --client-domain"
    前 10 名表  | 排名 | URL | 域名 | 标题 | 描述 | 页面类型 | 文章类型 |：只列 type 为 organic 且 rank_absolute ≤ 10 的，
            后两列留空给模型填。标题和描述里的竖线转义成 \|
            域名：去掉 www. 的主机名。URL 是 google.com/goto 跳转链接时 JSON 的 domain 是 google.com，
            真实主机名在 breadcrumb 第一段（"https://www.gq.com › Style"），从那里取；客户页面的判断也看 breadcrumb
  --summarize 对已有文件打印 AI 概览一行和这两张表，给了 --ai-overview-out 也写正文；不碰网络。

退出码：
  0  成功
  2  参数错误，或缺 DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD
  3  请求失败（HTTP 非 200，或 tasks[0].status_code 非 20000），或 --summarize 的文件不是 DataForSEO 返回
  4  返回里没有 organic 结果（文件保留，供人工查看）
USAGE
}

keyword=""
out_file=""
summarize_file=""
client_domain=""
ai_overview_out=""
load_async_ai_overview=false
location_code=2840
language_code="en"
device="desktop"
depth=10

while [[ $# -gt 0 ]]; do
  case "$1" in
    --keyword) keyword="$2"; shift 2 ;;
    --out) out_file="$2"; shift 2 ;;
    --summarize) summarize_file="$2"; shift 2 ;;
    --client-domain) client_domain="$2"; shift 2 ;;
    --ai-overview-out) ai_overview_out="$2"; shift 2 ;;
    --load-async-ai-overview) load_async_ai_overview=true; shift ;;
    --location-code) location_code="$2"; shift 2 ;;
    --language-code) language_code="$2"; shift 2 ;;
    --device) device="$2"; shift 2 ;;
    --depth) depth="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数：$1" >&2; exit 2 ;;
  esac
done

# 打印摘要表和前 10 名表。参数：JSON 文件、客户域名（可空）。返回 organic 条数。
print_summary() {
  local file="$1" domain="$2"
  local organic_count date features client_row
  organic_count=$(jq '[(.tasks[0].result[0] // .) | .items[]? | select(.type=="organic")] | length' "$file")
  date=$(jq -r '((.tasks[0].result[0] // .) | .datetime // "") | .[0:10]' "$file")
  [[ -n "$date" ]] || date=$(date +%Y-%m-%d)
  features=$(jq -r '[(.tasks[0].result[0] // .) | .items[]?.type] | unique | join("、")' "$file")
  if [[ -z "$domain" ]]; then
    client_row="没给 --client-domain"
  else
    client_row=$(jq -r --arg d "$domain" '
      (.tasks[0].result[0] // .) | .items
      | ([.[] | select(.type=="organic" and ((.url // "" | contains($d)) or (.breadcrumb // "" | contains($d)))) | "排名 \(.rank_absolute) \(.url)"]
         + [.[] | select(.type=="ai_overview") | (.references[]?, .items[]?.references[]?) | .url // "" | select(contains($d)) | "AI 概览引用 \(.)"])
      | if length == 0 then "无" else join("；") end' "$file")
  fi
  echo "| 项 | 值 |"
  echo "|---|---|"
  echo "| 取数日期 | $date |"
  echo "| 自然结果 | $organic_count 条 |"
  echo "| 功能 | $features |"
  echo "| 客户页面 | $client_row |"
  echo
  echo "| 排名 | URL | 域名 | 标题 | 描述 | 页面类型 | 文章类型 |"
  echo "|---|---|---|---|---|---|---|"
  jq -r '
    def esc: (. // "") | gsub("\\|"; "\\|") | gsub("\n"; " ");
    def host: sub("^https?://"; "") | split("/")[0] | sub("^www\\."; "");
    def real_domain:
      if (.url // "" | contains("google.com/goto")) then ((.breadcrumb // "") | split(" › ")[0] | host)
      elif ((.domain // "") != "") then (.domain | sub("^www\\."; ""))
      else (.url // "" | host) end;
    (.tasks[0].result[0] // .) | .items[]?
    | select(.type=="organic" and (.rank_absolute // 99) <= 10)
    | "| \(.rank_absolute) | \(.url // "") | \(real_domain) | \(.title | esc) | \(.description | esc) |  |  |"' "$file"
  echo "$organic_count" >/dev/null
  return 0
}

# 打印 AI 概览一行；有正文且给了输出路径，就把正文和引用写成 Markdown。参数：JSON 文件、输出路径（可空）。
report_ai_overview() {
  local file="$1" target="$2"
  local overview_json overview_state char_count reference_count
  overview_json=$(jq -c --arg today "$(date +%Y-%m-%d)" '
    (.tasks[0].result[0] // .) as $result
    | [$result.items[]? | select(.type=="ai_overview")][0] as $overview
    | {
        keyword: ($result.keyword // ""),
        date: (($result.datetime // "") | .[0:10] | if . == "" then $today else . end),
        state: (if $overview == null then "absent"
                elif (($overview.markdown // "") | length) == 0 then "not_loaded"
                else "loaded" end),
        markdown: ($overview.markdown // ""),
        references: ([$overview | (.references[]?, .items[]?.references[]?) | select((.url // "") != "") | {title: (.title // ""), url}]
                     | reduce .[] as $reference ([]; if any(.[]; .url == $reference.url) then . else . + [$reference] end))
      }' "$file")
  overview_state=$(jq -r '.state' <<<"$overview_json")
  case "$overview_state" in
    absent) echo "AI 概览：无"; return 0 ;;
    not_loaded) echo "AI 概览：有，正文没取到（异步加载），要正文加 --load-async-ai-overview 重跑"; return 0 ;;
  esac
  char_count=$(jq '.markdown | length' <<<"$overview_json")
  reference_count=$(jq '.references | length' <<<"$overview_json")
  if [[ -z "$target" ]]; then
    echo "AI 概览：正文 ${char_count} 字符，引用 ${reference_count} 条｜没给 --ai-overview-out，未写盘"
    return 0
  fi
  mkdir -p "$(dirname "$target")"
  jq -r '
    def esc: gsub("\\|"; "\\|") | gsub("\n"; " ");
    "# AI 概览：\(.keyword)\n\n取数日期 \(.date)｜Google AI 概览原文，脚本照抄\n\n## 正文\n\n\(.markdown)\n\n## 引用\n\n| # | 标题 | URL |\n|---|---|---|",
    (.references | to_entries[] | "| \(.key + 1) | \(.value.title | esc) | \(.value.url) |")' <<<"$overview_json" > "$target"
  echo "AI 概览：正文 ${char_count} 字符，引用 ${reference_count} 条｜写入 ${target}"
}

# ---------- 离线模式 ----------
if [[ -n "$summarize_file" ]]; then
  [[ -f "$summarize_file" ]] || { echo "文件不存在：$summarize_file" >&2; exit 3; }
  jq -e '(.tasks[0].result[0] // .) | .items' "$summarize_file" >/dev/null 2>&1 || { echo "不是 DataForSEO SERP 返回：$summarize_file" >&2; exit 3; }
  report_ai_overview "$summarize_file" "$ai_overview_out"
  echo
  print_summary "$summarize_file" "$client_domain"
  exit 0
fi

# ---------- 取数 ----------
if [[ -z "$keyword" || -z "$out_file" ]]; then
  usage >&2
  exit 2
fi
if [[ -z "${DATAFORSEO_LOGIN:-}" || -z "${DATAFORSEO_PASSWORD:-}" ]]; then
  echo "缺少环境变量 DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD" >&2
  exit 2
fi

request_body=$(jq -n \
  --arg keyword "$keyword" \
  --argjson location_code "$location_code" \
  --arg language_code "$language_code" \
  --arg device "$device" \
  --argjson depth "$depth" \
  --argjson load_async "$load_async_ai_overview" \
  '[{keyword: $keyword, location_code: $location_code, language_code: $language_code, device: $device, depth: $depth}]
   | if $load_async then .[0].load_async_ai_overview = true else . end')

mkdir -p "$(dirname "$out_file")"

http_code=$(curl -sS -o "$out_file" -w '%{http_code}' \
  -u "$DATAFORSEO_LOGIN:$DATAFORSEO_PASSWORD" \
  -H "Content-Type: application/json" \
  -X POST "https://api.dataforseo.com/v3/serp/google/organic/live/advanced" \
  -d "$request_body")

task_status=$(jq -r '.tasks[0].status_code // 0' "$out_file" 2>/dev/null || echo 0)
if [[ "$http_code" != "200" || "$task_status" != "20000" ]]; then
  status_message=$(jq -r '.tasks[0].status_message // .status_message // ""' "$out_file" 2>/dev/null || true)
  echo "请求失败：HTTP ${http_code}，task status ${task_status}，$status_message" >&2
  exit 3
fi

cost=$(jq -r '.cost // .tasks[0].cost // "未知"' "$out_file")
echo "写入 ${out_file}｜费用 ${cost} USD"
report_ai_overview "$out_file" "$ai_overview_out"
echo
print_summary "$out_file" "$client_domain"

organic_count=$(jq '[.tasks[0].result[0].items[]? | select(.type=="organic")] | length' "$out_file")
if [[ "$organic_count" -eq 0 ]]; then
  echo "没有 organic 结果" >&2
  exit 4
fi
