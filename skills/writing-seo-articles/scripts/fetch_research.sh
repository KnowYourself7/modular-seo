#!/usr/bin/env bash
# 直连 Perplexity Agent API 取二手材料：研究、标准、行业报告、官方数据、行业权威出版物。
# 返回 JSON 原样写盘，另写一份材料 Markdown（正文 + 来源表）给模型读。运行 --help 看用法。
#
# 接口：POST https://api.perplexity.ai/v1/agent，Bearer 认证，字段 effort / input / instructions。
# 返回 output[] 里两类条目：search_results（results[].id/url/title/snippet/date）和 message（content[].text，
# 正文里的 [web:N] 对应 results[].id）。费用在 usage.cost.total_cost。

set -euo pipefail

usage() {
  cat <<'USAGE'
用法：
  fetch_research.sh --question "<一个主题的研究问题，不带文章信息>" --out <行业库>/知识卡/材料/<日期>-<实体>.json
      [--out-md <同名.md>] [--effort high] [--language en] [--exclude "a.com,b.com"]
  fetch_research.sh --summarize <已有返回.json> --out-md <材料.md>

依赖：curl、jq，以及环境变量 PERPLEXITY_API_KEY。--summarize 不碰网络、不要密钥。

做的事：
  一次一问。instructions 固定要求：只找一级材料（研究、标准、行业报告、官方统计、行业权威出版物），
  每条结论带数字或原句和来源 URL，优先近三年，不用 --exclude 里的域名（填竞对和客户域名），用 --language 的语言回答。
  返回原样写到 --out；材料 Markdown 写到 --out-md（默认和 --out 同名 .md）：
    # 材料：<问题>            取数日期、effort、费用
    ## 正文                  message 全文，[web:N] 原样保留
    ## 来源                  | 序号 | 日期 | 标题 | URL |，序号等于正文里的 N
  成功时打印一行：取数日期、费用、来源条数、写入的文件。
  模型只读 .md；来源表里的 URL 在增益规划第 3 步逐条再抓，拿到原句才写成知识卡。

退出码：
  0  成功
  2  参数错误，或缺 PERPLEXITY_API_KEY
  3  请求失败（HTTP 非 200，或 status 不是 completed），或 --summarize 的文件不是 Agent API 返回
  4  返回里没有正文
USAGE
}

question=""; out_file=""; out_md=""; summarize_file=""
effort="high"; language="en"; exclude=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --question) question="$2"; shift 2 ;;
    --out) out_file="$2"; shift 2 ;;
    --out-md) out_md="$2"; shift 2 ;;
    --summarize) summarize_file="$2"; shift 2 ;;
    --effort) effort="$2"; shift 2 ;;
    --language) language="$2"; shift 2 ;;
    --exclude) exclude="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数：$1" >&2; exit 2 ;;
  esac
done

# 从返回 JSON 写材料 Markdown，打印摘要行。参数：JSON 文件、Markdown 路径、问题（可空）
# 变量后面紧跟中文标点时用 ${var}：没有 LANG 时 bash 会把中文标点的首字节当成变量名的一部分
write_material() {
  local file="$1" md="$2" q="$3"
  local text sources_count cost date eff
  text=$(jq -r '[.output[]? | select(.type=="message") | .content[]? | select(.type=="output_text") | .text] | join("\n\n")' "$file")
  if [[ -z "$text" ]]; then
    echo "返回里没有正文" >&2
    return 4
  fi
  sources_count=$(jq '[.output[]? | select(.type=="search_results") | .results[]?] | length' "$file")
  cost=$(jq -r '.usage.cost.total_cost // "未知"' "$file")
  eff=$(jq -r '.effort // "-"' "$file")
  date=$(jq -r '(.created_at // 0) | if . > 0 then (. | todate | .[0:10]) else "" end' "$file")
  [[ -n "$date" ]] || date=$(date +%Y-%m-%d)
  [[ -n "$q" ]] || q=$(jq -r 'if (.input|type)=="string" then .input else "" end' "$file" 2>/dev/null || true)
  mkdir -p "$(dirname "$md")"
  {
    echo "# 材料：${q:-<问题>}"
    echo
    echo "取数日期 ${date}｜effort ${eff}｜费用 ${cost} USD｜来源 ${sources_count} 条。模型只读本文件；URL 要再抓一次拿原句才算材料。"
    echo
    echo "## 正文"
    echo
    printf '%s\n' "$text"
    echo
    echo "## 来源"
    echo
    echo "| 序号 | 日期 | 标题 | URL |"
    echo "|---|---|---|---|"
    jq -r '
      def esc: (. // "") | gsub("\\|"; "\\|") | gsub("\n"; " ");
      .output[]? | select(.type=="search_results") | .results[]?
      | "| \(.id) | \(.date // "") | \(.title | esc) | \(.url // "") |"' "$file"
  } > "$md"
  echo "取数日期 ${date}｜费用 ${cost} USD｜来源 ${sources_count} 条｜写入 ${file}、${md}"
}

# ---------- 离线模式 ----------
if [[ -n "$summarize_file" ]]; then
  [[ -f "$summarize_file" ]] || { echo "文件不存在：$summarize_file" >&2; exit 3; }
  jq -e '.output' "$summarize_file" >/dev/null 2>&1 || { echo "不是 Agent API 返回：$summarize_file" >&2; exit 3; }
  [[ -n "$out_md" ]] || out_md="${summarize_file%.json}.md"
  write_material "$summarize_file" "$out_md" ""
  exit $?
fi

# ---------- 取数 ----------
if [[ -z "$question" || -z "$out_file" ]]; then
  usage >&2
  exit 2
fi
if [[ -z "${PERPLEXITY_API_KEY:-}" ]]; then
  echo "缺少环境变量 PERPLEXITY_API_KEY" >&2
  exit 2
fi
[[ -n "$out_md" ]] || out_md="${out_file%.json}.md"

instructions="You are a research assistant for a blog writer. Use only primary and authoritative sources: peer-reviewed studies, industry standards, industry reports, official statistics, and leading publications of this industry. For every claim give a concrete number or a verbatim quote, and the source URL. Prefer sources from the last three years and say the date of each. Do not cite general blogs or content farms."
if [[ -n "$exclude" ]]; then
  instructions+=" Never use these domains: $exclude."
fi
instructions+=" Answer in language code '$language'."

request_body=$(jq -n --arg effort "$effort" --arg input "$question" --arg instructions "$instructions" \
  '{effort: $effort, input: $input, instructions: $instructions}')

mkdir -p "$(dirname "$out_file")"
http_code=$(curl -sS --max-time 900 -o "$out_file" -w '%{http_code}' \
  -H "Authorization: Bearer $PERPLEXITY_API_KEY" \
  -H "Content-Type: application/json" \
  -X POST "https://api.perplexity.ai/v1/agent" \
  -d "$request_body")

status=$(jq -r '.status // ""' "$out_file" 2>/dev/null || echo "")
if [[ "$http_code" != "200" || "$status" != "completed" ]]; then
  message=$(jq -r '.error.message // .error // ""' "$out_file" 2>/dev/null || true)
  echo "请求失败：HTTP ${http_code}，status ${status:-无}，$message" >&2
  exit 3
fi

write_material "$out_file" "$out_md" "$question"
