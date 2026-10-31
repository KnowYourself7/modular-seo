#!/usr/bin/env bash
# 直连 DataForSEO 取一个关键词的 Google 自然结果 SERP，返回原样写盘。
# 返回不经过模型上下文，所以 30KB 的 JSON 不会被抄错或删字段。运行 --help 看用法。

set -euo pipefail

usage() {
  cat <<'USAGE'
用法：
  fetch_serp.sh --keyword "<primary keyword>" --out <00-serp.json>
      [--location-code 2840] [--language-code en] [--device desktop] [--depth 10]

依赖：curl、jq，以及环境变量 DATAFORSEO_LOGIN、DATAFORSEO_PASSWORD（HTTP Basic 认证）。

做的事：
  POST https://api.dataforseo.com/v3/serp/google/organic/live/advanced，一条任务。
  返回 JSON 原样写到 --out；结构是 tasks[0].result[0].items，extract_demand_sources.sh 认这个结构。
  成功时打印一行：取数日期、自然结果条数、出现的功能类型，定位依据直接抄。

退出码：
  0  成功
  2  参数错误，或缺 DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD
  3  请求失败（HTTP 非 200，或 tasks[0].status_code 非 20000）
  4  返回里没有 organic 结果（文件保留，供人工查看）
USAGE
}

keyword=""
out_file=""
location_code=2840
language_code="en"
device="desktop"
depth=10

while [[ $# -gt 0 ]]; do
  case "$1" in
    --keyword) keyword="$2"; shift 2 ;;
    --out) out_file="$2"; shift 2 ;;
    --location-code) location_code="$2"; shift 2 ;;
    --language-code) language_code="$2"; shift 2 ;;
    --device) device="$2"; shift 2 ;;
    --depth) depth="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数：$1" >&2; exit 2 ;;
  esac
done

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
  '[{keyword: $keyword, location_code: $location_code, language_code: $language_code, device: $device, depth: $depth}]')

mkdir -p "$(dirname "$out_file")"

http_code=$(curl -sS -o "$out_file" -w '%{http_code}' \
  -u "$DATAFORSEO_LOGIN:$DATAFORSEO_PASSWORD" \
  -H "Content-Type: application/json" \
  -X POST "https://api.dataforseo.com/v3/serp/google/organic/live/advanced" \
  -d "$request_body")

task_status=$(jq -r '.tasks[0].status_code // 0' "$out_file" 2>/dev/null || echo 0)
if [[ "$http_code" != "200" || "$task_status" != "20000" ]]; then
  status_message=$(jq -r '.tasks[0].status_message // .status_message // ""' "$out_file" 2>/dev/null || true)
  echo "请求失败：HTTP $http_code，task status $task_status，$status_message" >&2
  exit 3
fi

organic_count=$(jq '[.tasks[0].result[0].items[]? | select(.type=="organic")] | length' "$out_file")
features=$(jq -r '[.tasks[0].result[0].items[]?.type] | unique | join("、")' "$out_file")
echo "取数日期 $(date +%Y-%m-%d)｜自然结果 $organic_count 条｜出现的功能 $features｜写入 $out_file"

if [[ "$organic_count" -eq 0 ]]; then
  echo "没有 organic 结果" >&2
  exit 4
fi
