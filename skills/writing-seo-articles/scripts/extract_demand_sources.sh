#!/usr/bin/env bash
# 把定位和覆盖取到的三份 JSON 里和"读者在问什么"有关的原料抽成一张 Markdown 表，
# 供"覆盖"一步合并同义、分必答。只抽字段，不做判断。
#
# 来源与字段（DataForSEO）：
#   PAA        00-serp.json        items[type=people_also_ask].items[].title
#   相关搜索   00-serp.json        items[type=related_searches].items[]（纯字符串）
#   扩词       00-keywords-suggestions.json
#              items[].keyword / keyword_info.search_volume / search_intent_info.main_intent
#              seed_keyword_data：核心词自己的搜索量和意图（include_seed_keyword=true 时才有）
#   相关词     00-keywords-related.json
#              items[].keyword_data.keyword / .keyword_info.search_volume / .search_intent_info.main_intent
#   相关词子项 00-keywords-related.json
#              items[].related_keywords[]，没有搜索量和意图，去重，核心词和顶层相关词不重复列
#
# PAA 和相关搜索没有搜索量和意图，留空。两个扩词文件任一缺失时跳过该来源并在表头注明。
#
# 两种 JSON 结构都认：API 原始返回 tasks[0].result[0].items，以及 DataForSEO MCP 默认的精简返回，
# items 直接在顶层。精简返回没有 seed_keyword_data，核心词自己是 items 里的一条，没有 depth 字段。
set -euo pipefail

usage() {
  cat <<'USAGE'
用法：
  extract_demand_sources.sh [--serp <00-serp.json>] [--suggestions <00-keywords-suggestions.json>]
                            [--related <00-keywords-related.json>] [-h|--help]

  三个文件至少给一个。没给 --serp 就跳过 PAA 和相关搜索，并在表头注明。

输出（stdout，Markdown）：
  1. 核心词一行：搜索量、意图（来自 seed_keyword_data，没有则写"未取到"）
  2. 原料表：| 来源 | 词 / 问题 | 搜索量 | 意图 |
     来源取值：PAA、相关搜索、扩词、相关词、相关词子项；同一来源内按搜索量降序，PAA 和相关搜索保持 SERP 原顺序，
     相关词子项没有搜索量，按字母序

退出码：
  0 成功    2 参数错误    3 --serp 文件不存在或不是 DataForSEO 返回
USAGE
}

serp_file=""; suggestions_file=""; related_file=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --serp) serp_file="$2"; shift 2 ;;
    --suggestions) suggestions_file="$2"; shift 2 ;;
    --related) related_file="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数：$1" >&2; usage >&2; exit 2 ;;
  esac
done
[[ -n "$serp_file$suggestions_file$related_file" ]] || { echo "至少给一个输入文件" >&2; usage >&2; exit 2; }

missing_sources=()
if [[ -n "$serp_file" ]]; then
  [[ -f "$serp_file" ]] || { echo "文件不存在：$serp_file" >&2; exit 3; }
  jq -e '(.tasks[0].result[0] // .) | .items' "$serp_file" >/dev/null 2>&1 || { echo "不是 DataForSEO SERP 返回：$serp_file" >&2; exit 3; }
else
  missing_sources+=("PAA、相关搜索")
fi
[[ -n "$suggestions_file" && -f "$suggestions_file" ]] || { missing_sources+=("扩词"); suggestions_file=""; }
[[ -n "$related_file" && -f "$related_file" ]] || { missing_sources+=("相关词"); related_file=""; }

# 核心词
if [[ -n "$suggestions_file" ]]; then
  jq -r '
    def results: if has("tasks") then .tasks[0].result else [.] end;
    [results[] | .seed_keyword_data? // empty][0] as $seed
    | if $seed == null then "核心词：seed_keyword_data 未取到"
      else "核心词：\($seed.keyword)｜搜索量 \($seed.keyword_info.search_volume // "-")｜意图 \($seed.search_intent_info.main_intent // "-")"
      end' "$suggestions_file"
else
  echo "核心词：扩词未取到"
fi
if ((${#missing_sources[@]})); then
  echo "缺失来源：${missing_sources[*]}（缺的来源手抄进表或留空）"
fi
echo
echo "| 来源 | 词 / 问题 | 搜索量 | 意图 |"
echo "|---|---|---|---|"

# PAA 与相关搜索，保持原顺序
if [[ -n "$serp_file" ]]; then
  jq -r '
    (.tasks[0].result[0] // .) | .items
    | ([.[] | select(.type=="people_also_ask") | .items[]? | "| PAA | \(.title) |  |  |"]
     + [.[] | select(.type=="related_searches") | .items[]? | "| 相关搜索 | \(.) |  |  |"])
    | .[]' "$serp_file"
fi

# 扩词，按搜索量降序
if [[ -n "$suggestions_file" ]]; then
  jq -r '
    def results: if has("tasks") then .tasks[0].result else [.] end;
    [results[] | .items[]? ]
    | sort_by(-(.keyword_info.search_volume // 0))
    | .[] | "| 扩词 | \(.keyword) | \(.keyword_info.search_volume // "") | \(.search_intent_info.main_intent // "") |"' "$suggestions_file"
fi

# 相关词，按搜索量降序
if [[ -n "$related_file" ]]; then
  jq -r '
    def results: if has("tasks") then .tasks[0].result else [.] end;
    [results[] | .items[]? | select((.depth // 0) != 0) | .keyword_data]   # depth 0 或没有 depth 的是核心词本身，去掉
    | sort_by(-(.keyword_info.search_volume // 0))
    | .[] | "| 相关词 | \(.keyword) | \(.keyword_info.search_volume // "") | \(.search_intent_info.main_intent // "") |"' "$related_file"
fi

# 相关词子项：每条相关词下的 related_keywords，没有搜索量，去重后列出；核心词和已列过的顶层相关词不重复
if [[ -n "$related_file" ]]; then
  jq -r '
    def results: if has("tasks") then .tasks[0].result else [.] end;
    ([results[] | .items[]? | .keyword_data.keyword]) as $top
    | [results[] | .items[]? | .related_keywords[]?] | unique
    | map(select(. as $k | $top | index($k) | not))
    | .[] | "| 相关词子项 | \(.) |  |  |"' "$related_file"
fi
