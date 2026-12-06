#!/usr/bin/env bash
# 开工前检查：环境（密钥、DataForSEO 余额、工具、脚本、子代理定义）、客户配置（在不在、五个字段）和客户卡（五张在不在、知识卡目录在不在、必填字段、待补计数）。
# 只检查不生成。运行 --help 看用法、检查项和退出码。

set -uo pipefail

usage() {
  cat <<'USAGE'
用法：
  check_setup.sh --client-dir <客户库> [--out <检查单.md>] [-h|--help]

检查项：
  环境（每次新会话重跑）
    DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD   无 → 缺失，没有降级，停，先 export
    FIRECRAWL_API_KEY                         无 → 缺失，没有降级，停，先 export
    PERPLEXITY_API_KEY                        无 → 缺失，没有降级，停，先 export
    jq、curl                                  无 → 缺失，没有降级，停
    DataForSEO 余额                           密钥、jq、curl 都在才查：GET /v3/appendix/user_data（不收费），读 money.balance
                                              大于 0 → 通过，说明列写余额；等于或小于 0 → 缺失，停，先充值
                                              HTTP 401 或任务状态 401xx → 缺失，停，密钥不对
                                              连不上或别的错 → WARN，说明列写 HTTP 状态码
    HTML 渲染：uv 在，或 python3 能 import markdown_it   都没有 → WARN，冻结时出不了 HTML，先装 uv 或 pip install markdown-it-py
    fetch_serp.sh / fetch_keywords.sh / fetch_competitor.sh / fetch_research.sh 跑 -h 退出 0 → 通过，否则缺失，停
    子代理定义 agents/competitor-reader.md、draft-reviewer.md、draft-writer.md  仓库里没有 → 缺失，停；
                                              仓库 .claude/agents/ 有同名链接 → 通过（只认项目级，不看 ~/.claude）；没有 → WARN，派 general-purpose 时把定义当任务文本
  客户卡（一客户一次）
    客户配置.md 文件存在                            无 → 缺失，没有降级，停，先跑 onboarding-seo-client
    客户配置：客户域名、location_code、language_code、device、行业库 非空且不是"待补"   否则缺失，停
    行业库/知识卡/index.md 存在                      不在 → 缺失，停，重跑 onboarding-seo-client 建行业库
                                                    行业库写相对路径时相对客户库解析
    客户信息卡.md、产品卡.md、买家卡.md、已有内容卡.md、作者卡.md 文件存在
    客户库/知识卡/index.md 存在（客户知识卡 F<NNN> 的目录）
                                                    缺一张 → 缺失，没有降级，停，重跑 onboarding-seo-client
    作者卡：署名、职务 非空且不是"待补"             否则缺失，停
    作者卡：作者页 URL                              "待补" → WARN（评分单"署名指向作者页"会吃 WARN）
    产品卡：至少一个集合页 URL                       无 → 缺失，降级：定位卡"下一步动作"记待补
    客户信息卡：有"用词红线"节                      无 → 缺失，降级：评审的人称、标题式样、禁用表达三项记不适用
    每张卡"待补"计数                                 信息行

输出：stdout 一份 Markdown 检查单（首行带日期），--out 时同时写文件。
  结果列取值：通过 / 缺失 / WARN / 信息。"没有时怎么办"列写降级路径或"停"。

退出码：
  0  全部通过（WARN 和信息不算）
  1  有缺失，但都有降级路径
  2  参数错误
  3  有没有降级路径的缺失（密钥、余额、jq、curl、脚本、客户配置、客户卡文件、署名或职务）
USAGE
}

client_dir=""
out_file=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --client-dir) client_dir="$2"; shift 2 ;;
    --out) out_file="$2"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数：$1" >&2; exit 2 ;;
  esac
done
if [[ -z "$client_dir" ]]; then
  usage >&2
  exit 2
fi

# pwd -P 取链接背后的真实路径：经 .claude/skills/ 的软链接运行时，仓库根才不会算成 .claude
script_dir=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
repo_root=$(cd "$script_dir/../../.." && pwd -P)
writing_scripts="$repo_root/skills/writing-seo-articles/scripts"
agents_dir="$repo_root/agents"
project_agents_dir="$repo_root/.claude/agents"

env_rows=()
card_rows=()
has_missing=0
has_blocking=0

# add_row <表> <项> <结果> <没有时怎么办> [block]
add_row() {
  local table="$1" item="$2" result="$3" note="$4" block="${5:-}"
  local line="| $item | $result | $note |"
  if [[ "$table" == env ]]; then env_rows+=("$line"); else card_rows+=("$line"); fi
  if [[ "$result" == "缺失" ]]; then
    has_missing=1
    [[ "$block" == block ]] && has_blocking=1
  fi
}

# ---------- 环境 ----------
if [[ -n "${DATAFORSEO_LOGIN:-}" && -n "${DATAFORSEO_PASSWORD:-}" ]]; then
  add_row env "DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD" 通过 "跑 fetch_serp.sh、fetch_keywords.sh"
else
  add_row env "DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD" 缺失 "停，先 export DATAFORSEO_LOGIN、DATAFORSEO_PASSWORD（密钥在各项目 MCP 配置里）" block
fi
if [[ -n "${FIRECRAWL_API_KEY:-}" ]]; then
  add_row env "FIRECRAWL_API_KEY" 通过 "跑 fetch_competitor.sh"
else
  add_row env "FIRECRAWL_API_KEY" 缺失 "停，先 export FIRECRAWL_API_KEY（密钥在各项目 MCP 配置里）" block
fi
if [[ -n "${PERPLEXITY_API_KEY:-}" ]]; then
  add_row env "PERPLEXITY_API_KEY" 通过 "跑 fetch_research.sh"
else
  add_row env "PERPLEXITY_API_KEY" 缺失 "停，先 export PERPLEXITY_API_KEY（在 perplexity.ai 的 API 设置页生成）" block
fi
for tool in jq curl; do
  if command -v "$tool" >/dev/null 2>&1; then
    add_row env "$tool" 通过 "脚本依赖"
  else
    add_row env "$tool" 缺失 "停，先安装" block
  fi
done
# DataForSEO 余额：appendix/user_data 不收费，顺带验证密钥真能用
check_dataforseo_balance() {
  local response_file http_code task_status balance status_message
  response_file=$(mktemp)
  http_code=$(curl -sS --max-time 15 -o "$response_file" -w '%{http_code}' \
    -u "$DATAFORSEO_LOGIN:$DATAFORSEO_PASSWORD" \
    "https://api.dataforseo.com/v3/appendix/user_data" 2>/dev/null)
  [[ -n "$http_code" ]] || http_code="000"
  task_status=$(jq -r '.tasks[0].status_code // .status_code // ""' "$response_file" 2>/dev/null)
  balance=$(jq -r '.tasks[0].result[0].money.balance // ""' "$response_file" 2>/dev/null)
  status_message=$(jq -r '.tasks[0].status_message // .status_message // ""' "$response_file" 2>/dev/null)
  rm -f "$response_file"
  if [[ "$http_code" == "401" || "$task_status" == 401* ]]; then
    add_row env "DataForSEO 余额" 缺失 "停，密钥不对：核对 DATAFORSEO_LOGIN、DATAFORSEO_PASSWORD（${status_message}）" block
  elif [[ "$http_code" == "200" && "$task_status" == "20000" && -n "$balance" ]]; then
    if awk -v value="$balance" 'BEGIN { exit !(value > 0) }'; then
      add_row env "DataForSEO 余额" 通过 "${balance} USD"
    else
      add_row env "DataForSEO 余额" 缺失 "停，余额 ${balance} USD，先充值" block
    fi
  else
    add_row env "DataForSEO 余额" WARN "没查到（HTTP ${http_code}${status_message:+，${status_message}}）：取数报错时再查"
  fi
}
if [[ -n "${DATAFORSEO_LOGIN:-}" && -n "${DATAFORSEO_PASSWORD:-}" ]] \
   && command -v jq >/dev/null 2>&1 && command -v curl >/dev/null 2>&1; then
  check_dataforseo_balance
fi
if command -v uv >/dev/null 2>&1 || python3 -c "import markdown_it" >/dev/null 2>&1; then
  add_row env "HTML 渲染（uv 或 markdown-it-py）" 通过 "冻结时跑 render_html.py"
else
  add_row env "HTML 渲染（uv 或 markdown-it-py）" WARN "冻结时出不了 HTML：先装 uv，或 pip install markdown-it-py"
fi
for script_name in fetch_serp.sh fetch_keywords.sh fetch_competitor.sh fetch_research.sh; do
  if bash "$writing_scripts/$script_name" -h >/dev/null 2>&1; then
    add_row env "$script_name -h" 通过 "脚本可用"
  else
    add_row env "$script_name -h" 缺失 "停，仓库里的脚本缺失或坏了" block
  fi
done
for agent_name in competitor-reader draft-reviewer draft-writer; do
  if [[ -f "$agents_dir/$agent_name.md" ]]; then
    if [[ -f "$project_agents_dir/$agent_name.md" ]]; then
      add_row env "子代理 $agent_name" 通过 "已在仓库 .claude/agents/ 装成子代理类型"
    else
      add_row env "子代理 $agent_name" WARN "仓库 .claude/agents/ 没有：派 general-purpose 时把 agents/$agent_name.md 正文当任务文本"
    fi
  else
    add_row env "子代理 $agent_name" 缺失 "停，仓库里的 agents/$agent_name.md 缺失" block
  fi
done

# ---------- 客户卡 ----------
# 取 "- 字段：值" 的值；空、"待补"、以 < 开头的占位都算没填
field_value() {
  local file="$1" field="$2"
  # 用 ${field} 加花括号：没有 LANG 时 bash 会把中文冒号的首字节当成变量名的一部分
  grep -m1 -E "^- ${field}：" "$file" 2>/dev/null | sed -E "s/^- ${field}：//; s/^ +//; s/ +$//"
}
field_is_filled() {
  local value="$1"
  [[ -n "$value" && "$value" != 待补* && "$value" != \<* ]]
}

config_card="$client_dir/客户配置.md"
if [[ -f "$config_card" ]]; then
  add_row card "客户配置.md" 通过 "市场和客户域名以它为准，不改"
  for field in 客户域名 location_code language_code device 行业库; do
    value=$(field_value "$config_card" "$field")
    if field_is_filled "$value"; then
      add_row card "客户配置：$field" 通过 "$value"
    else
      add_row card "客户配置：$field" 缺失 "停，重跑 onboarding-seo-client 填上" block
    fi
  done
  industry_dir=$(field_value "$config_card" 行业库)
  if field_is_filled "$industry_dir"; then
    # 相对路径相对客户库解析
    [[ "$industry_dir" == /* ]] || industry_dir="$client_dir/$industry_dir"
    if [[ -f "$industry_dir/知识卡/index.md" ]]; then
      add_row card "行业库 知识卡/index.md" 通过 "$industry_dir/知识卡/index.md"
    else
      add_row card "行业库 知识卡/index.md" 缺失 "停，重跑 onboarding-seo-client 建行业库" block
    fi
  fi
else
  add_row card "客户配置.md" 缺失 "停，先跑 onboarding-seo-client 初始化这个客户" block
fi

for card in 客户信息卡.md 产品卡.md 买家卡.md 已有内容卡.md 作者卡.md; do
  if [[ -f "$client_dir/$card" ]]; then
    todo_count=$(grep -o "待补" "$client_dir/$card" | wc -l | tr -d ' ')
    add_row card "$card" 通过 "待补 $todo_count 处"
  else
    add_row card "$card" 缺失 "停，重跑 onboarding-seo-client 补这张卡的模板，再填内容" block
  fi
done

author_card="$client_dir/作者卡.md"
if [[ -f "$author_card" ]]; then
  for field in 署名 职务; do
    value=$(field_value "$author_card" "$field")
    if field_is_filled "$value"; then
      add_row card "作者卡：$field" 通过 "$value"
    else
      add_row card "作者卡：$field" 缺失 "停，署名和职务必须是真实的，不能编" block
    fi
  done
  value=$(field_value "$author_card" "作者页 URL")
  if field_is_filled "$value"; then
    add_row card "作者卡：作者页 URL" 通过 "$value"
  else
    add_row card "作者卡：作者页 URL" WARN "评分单\"署名指向作者页\"会记 WARN；客户有作者页时补上"
  fi
fi

if [[ -f "$client_dir/知识卡/index.md" ]]; then
  add_row card "客户库 知识卡/index.md" 通过 "客户知识卡 F<NNN> 的目录"
else
  add_row card "客户库 知识卡/index.md" 缺失 "停，重跑 onboarding-seo-client 建客户知识卡目录" block
fi

product_card="$client_dir/产品卡.md"
if [[ -f "$product_card" ]]; then
  if grep -qE "https?://" "$product_card"; then
    add_row card "产品卡：集合页 URL" 通过 "定位的落地页从这里选"
  else
    add_row card "产品卡：集合页 URL" 缺失 "定位卡\"下一步动作\"记待补"
  fi
fi

client_info_card="$client_dir/客户信息卡.md"
if [[ -f "$client_info_card" ]]; then
  if grep -q "用词红线" "$client_info_card"; then
    add_row card "客户信息卡：用词红线" 通过 "写作和评审时逐词核对"
  else
    add_row card "客户信息卡：用词红线" 缺失 "评审的人称、标题式样、禁用表达三项记不适用，评分单记一句"
  fi
fi

# ---------- 输出 ----------
report=$(
  echo "# 检查单：$(date +%Y-%m-%d)｜客户库 $client_dir"
  echo
  echo "## 环境（每次新会话重跑）"
  echo "| 项 | 结果 | 没有时怎么办 |"
  echo "|---|---|---|"
  printf '%s\n' "${env_rows[@]}"
  echo
  echo "## 客户卡（一客户一次）"
  echo "| 项 | 结果 | 没有时怎么办 |"
  echo "|---|---|---|"
  printf '%s\n' "${card_rows[@]}"
)
printf '%s\n' "$report"
if [[ -n "$out_file" ]]; then
  mkdir -p "$(dirname "$out_file")"
  printf '%s\n' "$report" > "$out_file"
fi

if [[ "$has_blocking" -eq 1 ]]; then exit 3; fi
if [[ "$has_missing" -eq 1 ]]; then exit 1; fi
exit 0
