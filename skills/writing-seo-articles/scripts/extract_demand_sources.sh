#!/usr/bin/env bash
# 把三份 DataForSEO JSON 抽成话题原料表（Markdown），模型读表，不读 JSON。
# 运行 --help 看用法。
#
# 来源与字段（DataForSEO）：
#   PAA        00-serp.json        items[type=people_also_ask].items[].title
#   相关搜索   00-serp.json        items[type=related_searches].items[]（纯字符串）
#   扩词       00-keywords-suggestions.json   items[].keyword / keyword_info.search_volume / search_intent_info.main_intent
#   相关词     00-keywords-related.json       items[].keyword_data.{keyword, keyword_info.search_volume, search_intent_info.main_intent}
#   相关词子项 00-keywords-related.json       items[].related_keywords[]（纯字符串）
#   补量       00-keywords-overview.json      items[].keyword / keyword_info.search_volume / search_intent_info.main_intent
#
# 两种 JSON 结构都认：脚本直连 API 的完整返回（tasks[0].result[0].items），
# 以及 MCP 精简返回（items 在顶层）。
#
# PAA、相关搜索、相关词子项本身没有搜索量和意图。给了 --overview 就用它补；补不到的留空。

set -euo pipefail

usage() {
  cat <<'USAGE'
用法：
  extract_demand_sources.sh [--serp <00-serp.json>] [--suggestions <00-keywords-suggestions.json>]
                            [--related <00-keywords-related.json>] [--overview <00-keywords-overview.json>]
                            [--missing] [-h|--help]

  三个原料文件至少给一个。没给 --serp 就跳过 PAA 和相关搜索，并在表头注明。

两种模式：
  默认      输出原料表（stdout，Markdown）：
            1. 核心词一行：搜索量、意图（来自 seed_keyword_data，没有则写"未取到"）
               核心词逐月一行：seed_keyword_data.keyword_info.monthly_searches 按旧到新列（接口给的是新的在前），
               没有就写"核心词逐月：未取到"，下一行不出
               季节词一行：最高月搜索量不低于最低月的 2 倍（或最低月为 0）记"是"，否则"否"；
               写旺季、淡季的月份和量，以及最高是最低的几倍（保留一位小数）
            2. 原料表：| 来源 | 词 / 问题 | 搜索量 | 意图 |
               来源取值：PAA、相关搜索、扩词、相关词、相关词子项；同一来源内按搜索量降序，
               PAA 和相关搜索保持 SERP 原顺序，相关词子项按字母序
            给了 --overview：PAA、相关搜索、相关词子项按词匹配补上搜索量和意图（匹配时小写、去尾部问号），
            补不到的留空，表头多一行"补查后仍无搜索量：N 条（数据库未收录）"
  --missing 只打印没有搜索量的词，一行一个，小写、去尾部问号、去重，给 fetch_keywords.sh --kind overview 用。
            给了 --overview 时已补到的词不再列。

退出码：
  0 成功    2 参数错误    3 --serp / --overview 文件不存在或不是 DataForSEO 返回
USAGE
}

serp_file=""; suggestions_file=""; related_file=""; overview_file=""; missing_mode=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --serp) serp_file="$2"; shift 2 ;;
    --suggestions) suggestions_file="$2"; shift 2 ;;
    --related) related_file="$2"; shift 2 ;;
    --overview) overview_file="$2"; shift 2 ;;
    --missing) missing_mode=1; shift ;;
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

# 补量表：{规范化的词: {volume, intent}}。没给 --overview 就是空对象
overview_map='{}'
if [[ -n "$overview_file" ]]; then
  [[ -f "$overview_file" ]] || { echo "文件不存在：$overview_file" >&2; exit 3; }
  overview_map=$(jq -c '
    def norm: ascii_downcase | gsub("\\?+$"; "") | gsub("\\s+"; " ") | gsub("^ | $"; "");
    def results: if has("tasks") then .tasks[0].result else [.] end;
    [results[] | .items[]? | {key: (.keyword | norm), value: {volume: (.keyword_info.search_volume // null), intent: (.search_intent_info.main_intent // null)}}]
    | from_entries' "$overview_file" 2>/dev/null) || { echo "不是 DataForSEO keyword_overview 返回：$overview_file" >&2; exit 3; }
fi

# 没有自带搜索量的三类词，收成 JSON 数组 [{source, text}]，保持原顺序
no_volume_rows='[]'
if [[ -n "$serp_file" ]]; then
  no_volume_rows=$(jq -c '
    (.tasks[0].result[0] // .) | .items
    | [.[] | select(.type=="people_also_ask") | .items[]? | {source: "PAA", text: .title}]
    + [.[] | select(.type=="related_searches") | .items[]? | {source: "相关搜索", text: .}]' "$serp_file")
fi
if [[ -n "$related_file" ]]; then
  sub_rows=$(jq -c '
    def results: if has("tasks") then .tasks[0].result else [.] end;
    ([results[] | .items[]? | .keyword_data.keyword]) as $top
    | [results[] | .items[]? | .related_keywords[]?] | unique
    | map(select(. as $k | $top | index($k) | not))
    | map({source: "相关词子项", text: .})' "$related_file")
  no_volume_rows=$(jq -c --argjson a "$no_volume_rows" --argjson b "$sub_rows" -n '$a + $b')
fi

# 每行查补量表，得到 [{source, text, volume, intent}]
filled_rows=$(jq -c --argjson rows "$no_volume_rows" --argjson overview "$overview_map" -n '
  def norm: ascii_downcase | gsub("\\?+$"; "") | gsub("\\s+"; " ") | gsub("^ | $"; "");
  $rows | map(. + ($overview[(.text | norm)] // {volume: null, intent: null}))')

if [[ "$missing_mode" -eq 1 ]]; then
  jq -r '
    def norm: ascii_downcase | gsub("\\?+$"; "") | gsub("\\s+"; " ") | gsub("^ | $"; "");
    map(select(.volume == null) | .text | norm) | unique | .[]' <<<"$filled_rows"
  exit 0
fi

# ---------- 原料表 ----------
if [[ -n "$suggestions_file" ]]; then
  jq -r '
    def results: if has("tasks") then .tasks[0].result else [.] end;
    def two_digits: tostring | if length < 2 then "0" + . else . end;
    [results[] | .seed_keyword_data? // empty][0] as $seed
    | if $seed == null then "核心词：seed_keyword_data 未取到"
      else
        "核心词：\($seed.keyword)｜搜索量 \($seed.keyword_info.search_volume // "-")｜意图 \($seed.search_intent_info.main_intent // "-")",
        ([$seed.keyword_info.monthly_searches[]? | select(.search_volume != null)] | sort_by(.year, .month)) as $months
        | if ($months | length) == 0 then "核心词逐月：未取到"
          else
            "核心词逐月（旧→新）：" + ($months | map("\(.year)-\(.month | two_digits) \(.search_volume)") | join("、")),
            (($months | map(.search_volume) | max) as $peak
             | ($months | map(.search_volume) | min) as $trough
             | ($months | map(select(.search_volume == $peak) | .month | tostring) | join("、")) as $peak_months
             | ($months | map(select(.search_volume == $trough) | .month | tostring) | join("、")) as $trough_months
             | (if $trough == 0 then $peak > 0 else $peak >= 2 * $trough end) as $is_seasonal
             | "季节词：\(if $is_seasonal then "是" else "否" end)｜旺季 \($peak_months) 月（\($peak)）｜淡季 \($trough_months) 月（\($trough)）｜"
               + (if $trough == 0 then "最低月为 0" else "最高是最低的 \(($peak / $trough * 10 | round) / 10) 倍" end))
          end
      end' "$suggestions_file"
else
  echo "核心词：扩词未取到"
fi
if ((${#missing_sources[@]})); then
  echo "缺失来源：${missing_sources[*]}（缺的来源手抄进表或留空）"
fi
if [[ -n "$overview_file" ]]; then
  still_missing=$(jq 'map(select(.volume == null)) | length' <<<"$filled_rows")
  echo "补查后仍无搜索量：${still_missing} 条（数据库未收录），可合并，不能单独成必答"
fi
echo
echo "| 来源 | 词 / 问题 | 搜索量 | 意图 |"
echo "|---|---|---|---|"

# PAA 与相关搜索，保持原顺序
jq -r 'map(select(.source != "相关词子项")) | .[] | "| \(.source) | \(.text) | \(.volume // "") | \(.intent // "") |"' <<<"$filled_rows"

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

# 相关词子项：补到量的按搜索量降序，没补到的按字母序排在后面
jq -r 'map(select(.source == "相关词子项")) | sort_by(-(.volume // 0), .text) | .[] | "| 相关词子项 | \(.text) | \(.volume // "") | \(.intent // "") |"' <<<"$filled_rows"
