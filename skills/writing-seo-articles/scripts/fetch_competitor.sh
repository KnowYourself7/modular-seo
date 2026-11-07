#!/usr/bin/env bash
# 抓一篇竞对文章，存成带 frontmatter 的 Markdown 文件。
# 正文由 curl 和 jq 直接写到磁盘，不经过模型上下文，所以几千词的正文不会被改动或截断。
# 运行 --help 看用法、字段和退出码。

set -euo pipefail

usage() {
  cat <<'USAGE'
用法：
  fetch_competitor.sh --url <URL> --rank <SERP 排名> --out-dir <目录>
      [--serp-title "<SERP 标题>"] [--serp-description "<SERP 摘要>"]
      [--wait-for <毫秒>] [--with-html]

依赖：curl、jq，以及环境变量 FIRECRAWL_API_KEY。

做的事：
  POST https://api.firecrawl.dev/v2/scrape，formats ["markdown"]，onlyMainContent true。
  存成 <out-dir>/<两位排名>-<域名>.md。域名取 URL 主机名，去掉开头的 www.。
  --with-html 时多存一个同名 .html（用于 Markdown 丢了图表的页面）。
  成功时打印一行 Markdown 表格行，直接贴进 index.md。

frontmatter 字段（字符串都带双引号，标题里有 | 或 : 也不会破坏 YAML）：
  rank              SERP 的 rank_absolute
  url               抓取用的地址；SERP 给的是 google.com/goto 跳转链接时，是跟到的真实地址
  serp_url          SERP 里的原始 url（没有跳转时等于 url）
  domain            去掉 www. 的主机名
  serp_title        SERP 展示的标题（--serp-title）
  serp_description  SERP 展示的摘要（--serp-description）
  page_title        页面自己的 <title>（metadata.title）
  page_description  页面自己的 meta description
  final_url         跳转后的最终地址（metadata.url）
  language          metadata.language
  status_code       页面 HTTP 状态码
  word_count        去掉 frontmatter 后 wc -w 的词数，含 Markdown 语法
  image_count       正文里 ![ 的个数
  table_count       表格分隔行（形如 |---|---|）的个数
  fetched_at        抓取日期 YYYY-MM-DD

退出码：
  0  成功
  2  参数错误，或缺 FIRECRAWL_API_KEY
  3  Firecrawl 请求失败
  4  页面状态码不是 2xx，或错误信息里带 403/429（服务器拒绝或限流，重试无用），或 goto 跳转链接跟不到真实地址
  5  正文为空或不足 50 词，多半是登录墙、Cookie 提示或验证码
USAGE
}

page_url=""
serp_rank=""
output_dir=""
serp_title=""
serp_description=""
wait_for_ms=0
save_html=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --url) page_url="$2"; shift 2 ;;
    --rank) serp_rank="$2"; shift 2 ;;
    --out-dir) output_dir="$2"; shift 2 ;;
    --serp-title) serp_title="$2"; shift 2 ;;
    --serp-description) serp_description="$2"; shift 2 ;;
    --wait-for) wait_for_ms="$2"; shift 2 ;;
    --with-html) save_html=true; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数：$1" >&2; exit 2 ;;
  esac
done

if [[ -z "$page_url" || -z "$serp_rank" || -z "$output_dir" ]]; then
  usage >&2
  exit 2
fi
if [[ -z "${FIRECRAWL_API_KEY:-}" ]]; then
  echo "缺少环境变量 FIRECRAWL_API_KEY" >&2
  exit 2
fi

mkdir -p "$output_dir"

# SERP 里的 google.com/goto 是跳转链接，先跟到真实地址，再去掉 Google 加的 srsltid 参数。
serp_url="$page_url"
if [[ "$page_url" =~ ^https?://(www\.)?google\.com/goto ]]; then
  resolved_url=$(curl -sL -o /dev/null --max-redirs 6 \
    -A "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124 Safari/537.36" \
    -w '%{url_effective}' "$page_url" || true)
  resolved_url=$(printf '%s' "$resolved_url" | sed -E 's/([?&])srsltid=[^&]*&?/\1/; s/[?&]$//')
  if [[ -z "$resolved_url" || "$resolved_url" =~ google\.com ]]; then
    echo "跳转链接跟不到真实地址：$page_url" >&2
    exit 4
  fi
  page_url="$resolved_url"
fi

formats='["markdown"]'
if [[ "$save_html" == true ]]; then
  formats='["markdown","html"]'
fi

request_body=$(jq -n \
  --arg url "$page_url" \
  --argjson formats "$formats" \
  --argjson wait_for "$wait_for_ms" \
  '{url: $url, formats: $formats, onlyMainContent: true, waitFor: $wait_for}')

response_file=$(mktemp)
trap 'rm -f "$response_file"' EXIT

http_code=$(curl -sS -o "$response_file" -w '%{http_code}' \
  -X POST "https://api.firecrawl.dev/v2/scrape" \
  -H "Authorization: Bearer $FIRECRAWL_API_KEY" \
  -H "Content-Type: application/json" \
  -d "$request_body")

if [[ "$http_code" != "200" ]] || [[ "$(jq -r '.success // false' "$response_file")" != "true" ]]; then
  error_message=$(jq -r '.error // .data.metadata.error // "无错误信息"' "$response_file" 2>/dev/null || cat "$response_file")
  # 目标站拒绝（403）或限流（429）有时包在 Firecrawl 的整体报错里，归到退出码 4，调用方据此决定不重试。
  if [[ "$error_message" =~ (403|429) ]]; then
    echo "页面状态码不是 2xx：$error_message" >&2
    exit 4
  fi
  echo "Firecrawl 请求失败：HTTP ${http_code}，$error_message" >&2
  exit 3
fi

page_status=$(jq -r '.data.metadata.statusCode // 0' "$response_file")
if [[ ! "$page_status" =~ ^2[0-9][0-9]$ ]]; then
  echo "页面状态码不是 2xx：$page_status" >&2
  exit 4
fi

markdown_file=$(mktemp)
trap 'rm -f "$response_file" "$markdown_file"' EXIT
jq -r '.data.markdown // ""' "$response_file" > "$markdown_file"

word_count=$(wc -w < "$markdown_file" | tr -d ' ')
if [[ "$word_count" -lt 50 ]]; then
  echo "正文为空或过短（$word_count 词），可能是登录墙、Cookie 提示或验证码" >&2
  exit 5
fi

# grep 没匹配到会返回 1，在 pipefail 下会让脚本退出，所以统一用 || true 兜底。
image_count=$( { grep -o '!\[' "$markdown_file" || true; } | wc -l | tr -d ' ')
table_count=$(grep -cE '^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$' "$markdown_file" || true)

# 域名：去掉协议、路径和开头的 www.
domain=$(printf '%s' "$page_url" | sed -E 's#^[a-zA-Z]+://##; s#/.*$##; s#^www\.##')
padded_rank=$(printf '%02d' "$serp_rank")
output_file="$output_dir/$padded_rank-$domain.md"
fetched_at=$(date +%Y-%m-%d)

# 所有字符串字段用 jq 的 @json 加引号，标题里有 | 或 : 也不会破坏 YAML。
{
  echo "---"
  echo "rank: $serp_rank"
  echo "url: $(jq -rn --arg v "$page_url" '$v | @json')"
  echo "serp_url: $(jq -rn --arg v "$serp_url" '$v | @json')"
  echo "domain: $domain"
  echo "serp_title: $(jq -rn --arg v "$serp_title" '$v | @json')"
  echo "serp_description: $(jq -rn --arg v "$serp_description" '$v | @json')"
  echo "page_title: $(jq -r '.data.metadata.title // "" | @json' "$response_file")"
  echo "page_description: $(jq -r '.data.metadata.description // "" | @json' "$response_file")"
  echo "final_url: $(jq -r '.data.metadata.url // .data.metadata.sourceURL // "" | @json' "$response_file")"
  echo "language: $(jq -r '.data.metadata.language // "" | @json' "$response_file")"
  echo "status_code: $page_status"
  echo "word_count: $word_count"
  echo "image_count: $image_count"
  echo "table_count: $table_count"
  echo "fetched_at: $fetched_at"
  echo "---"
  echo
  cat "$markdown_file"
} > "$output_file"

if [[ "$save_html" == true ]]; then
  jq -r '.data.html // ""' "$response_file" > "$output_dir/$padded_rank-$domain.html"
fi

# 打印 index.md 的一行。标题里的 | 转义成 \|，避免破坏表格。
title_for_table=$(jq -r '.data.metadata.title // ""' "$response_file" | tr '\n\r\t' '   ' | sed -E 's/ +/ /g; s/^ //; s/ $//; s/\|/\\|/g')
echo "| $serp_rank | $domain | $title_for_table | $word_count | $image_count | $table_count | $padded_rank-$domain.md |"
