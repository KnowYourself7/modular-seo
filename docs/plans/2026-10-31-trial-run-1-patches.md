# 试跑 1 补丁 实施计划（writing-seo-articles）

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.
> 批准后第一步：把本文件复制到 `docs/plans/2026-10-31-trial-run-1-patches.md`，之后以仓库内副本为准。

**Goal:** 把 `log/运行日志.md` 里 2026-10-31 这一轮的 23 条问题全部修掉，让第二篇文章不再卡在同样的地方。

**Architecture:** 三类改动。脚本：新增两个 DataForSEO 直连落盘脚本，改三个现有脚本，全部先写 pytest 失败用例再改。规则：SKILL.md、两个 agent、模板按"旧句 → 新句"逐条替换，改完 grep 复核。仓库：`.gitignore`、CLAUDE.md、CHANGELOG 同步。用户决定直接在 `main` 上改，每个任务一个 Conventional Commits 提交。

**Tech Stack:** Markdown、bash + curl + jq、Python 3 标准库、pytest（`.venv/`）、shellcheck。

**不在本次范围：** 拆 `references/` 让 SKILL.md 回到 500 行内（roadmap 4.2，本次会再加约 40 行，留到第二篇写完）；问题 22 是执行习惯（批量替换的字符串一律用三引号），不改仓库。

---

## Context

2026-10-31 用 writing-seo-articles 第一次完整写了一篇真实文章（what to wear on memorial day，客户 COOFANDY）。十个模块跑通，但记下 23 条问题，台账在 `log/运行日志.md`，叙事在 `docs/试跑记录/2026-10-31-what-to-wear-on-memorial-day.md`。问题集中在四处：数据落盘靠模型手抄 JSON 且脚本不认 MCP 精简结构；客户已有同词文章时 skill 没有动作；聚焦步骤的"遗留逐字计数""只看 H2"在搭配类页面上失效；检查与冻结没有停止规则，7 轮评审花了约 46 万 token。

用户在计划阶段定了四件事：23 条全做；有 DataForSEO 的 login / password，写直连脚本；停止规则选"过线即冻结，剩余问题分硬伤和细节"；直接在 `main` 上逐任务提交。

本次会话已改但未提交的文件：`scripts/extract_demand_sources.sh`（兼容精简结构）、`scripts/score_gaps.py`（`-h`）、两个测试文件、三个 fixture。Task 0 先把它们提交。

问题编号 → 任务对照：

| 任务 | 解决的问题 |
|---|---|
| 0 | 7、11（已改，补提交）、`articles/` 入 .gitignore |
| 1 | 21、5、4、10（直连落盘脚本，取数日期，URL 掩码） |
| 2 | 8（fetch_competitor 标题换行） |
| 3 | 9（相关词子项进原料表） |
| 4 | 12（遗留按标签聚合） |
| 5 | 13（阅读单记 H2 和 H3） |
| 6 | 1、6、20（环境核查；客户同词旧文） |
| 7 | 2、3（客户卡模板和占位做法） |
| 8 | 14、15（brief 复制块标题降级；配置并入大纲） |
| 9 | 16、19（出处核实顺序；图交付成文件） |
| 10 | 17、18、23（评审核对清单、停止规则、引用加反引号） |
| 11 | CLAUDE.md、CHANGELOG、运行日志回填 |

---

## Task 0：提交本次会话已有改动，`articles/` 入 .gitignore

**Files:**
- Modify: `.gitignore`
- 已改未提交：`skills/writing-seo-articles/scripts/extract_demand_sources.sh`、`scripts/score_gaps.py`、`tests/test_extract_demand_sources.py`、`tests/test_score_gaps.py`、`tests/fixtures/00-serp-mcp.json`、`tests/fixtures/00-keywords-suggestions-mcp.json`、`tests/fixtures/00-keywords-related-mcp.json`

**Step 1:** `.gitignore` 追加：

```
# 文章产物是使用者的工作区，不进仓库（CLAUDE.md）
articles/
```

**Step 2:** 跑全量测试确认绿：`.venv/bin/pytest tests/ -q` → `6 passed`；`shellcheck skills/writing-seo-articles/scripts/*.sh` 无输出。

**Step 3:** 三个提交：

```bash
git add skills/writing-seo-articles/scripts/extract_demand_sources.sh skills/writing-seo-articles/scripts/score_gaps.py tests/
git commit -m "fix(scripts): accept DataForSEO MCP compact JSON and make score_gaps -h work" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
git add .gitignore
git commit -m "chore: ignore articles/ workspace" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
git add docs/试跑记录 log docs/plans/2026-10-31-trial-run-1-patches.md
git commit -m "docs: add trial run 1 record, run log and patch plan" -m "Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>"
```

`README.md` 是空文件，不提交，提醒用户一句。

---

## Task 1：DataForSEO 直连落盘脚本 `fetch_serp.sh`、`fetch_keywords.sh`（问题 21、5、4、10）

**Files:**
- Create: `skills/writing-seo-articles/scripts/fetch_serp.sh`
- Create: `skills/writing-seo-articles/scripts/fetch_keywords.sh`
- Create: `tests/test_fetch_scripts.py`
- Modify: `skills/writing-seo-articles/SKILL.md` 准备数据节（:112-177）、定位依据模板

设计：两个脚本都照 `fetch_competitor.sh` 的结构写（usage、参数循环、环境变量检查、curl 落盘、退出码）。认证用 HTTP Basic：`-u "$DATAFORSEO_LOGIN:$DATAFORSEO_PASSWORD"`。返回原样写盘，不经模型；成功时打印一行摘要。网络和密钥不进单元测试，测试只覆盖参数校验和 `-h`。

**Step 1: 写失败测试** `tests/test_fetch_scripts.py`

```python
"""fetch_serp.sh / fetch_keywords.sh：不碰网络，只测参数校验和 -h。"""
import os
import pathlib
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "skills/writing-seo-articles/scripts"
NO_KEY_ENV = {k: v for k, v in os.environ.items() if not k.startswith("DATAFORSEO_")}


def run(script, *args, env=None):
    return subprocess.run(["bash", str(SCRIPTS / script), *args], capture_output=True, text=True, env=env)


def test_fetch_serp_help_exits_zero():
    result = run("fetch_serp.sh", "-h")
    assert result.returncode == 0
    assert "用法" in result.stdout and "DATAFORSEO_LOGIN" in result.stdout


def test_fetch_serp_without_credentials_is_exit_2(tmp_path):
    result = run("fetch_serp.sh", "--keyword", "x", "--out", str(tmp_path / "00-serp.json"), env=NO_KEY_ENV)
    assert result.returncode == 2
    assert "DATAFORSEO_LOGIN" in result.stderr


def test_fetch_keywords_requires_kind(tmp_path):
    result = run("fetch_keywords.sh", "--keyword", "x", "--out", str(tmp_path / "k.json"))
    assert result.returncode == 2
    assert "--kind" in result.stderr


def test_fetch_keywords_rejects_unknown_kind(tmp_path):
    result = run("fetch_keywords.sh", "--keyword", "x", "--kind", "ideas", "--out", str(tmp_path / "k.json"))
    assert result.returncode == 2
```

**Step 2:** `.venv/bin/pytest tests/test_fetch_scripts.py -v` → 4 个 FAIL（脚本不存在）。

**Step 3: 写 `fetch_serp.sh`**

```bash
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
  4  返回里没有 organic 结果（写盘保留，供人工查看）
USAGE
}

keyword=""; out_file=""; location_code=2840; language_code="en"; device="desktop"; depth=10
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
[[ -n "$keyword" && -n "$out_file" ]] || { usage >&2; exit 2; }
if [[ -z "${DATAFORSEO_LOGIN:-}" || -z "${DATAFORSEO_PASSWORD:-}" ]]; then
  echo "缺少环境变量 DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD" >&2; exit 2
fi

request_body=$(jq -n --arg k "$keyword" --argjson lc "$location_code" --arg lang "$language_code" \
  --arg dev "$device" --argjson depth "$depth" \
  '[{keyword: $k, location_code: $lc, language_code: $lang, device: $dev, depth: $depth}]')

mkdir -p "$(dirname "$out_file")"
http_code=$(curl -sS -o "$out_file" -w '%{http_code}' \
  -u "$DATAFORSEO_LOGIN:$DATAFORSEO_PASSWORD" -H "Content-Type: application/json" \
  -X POST "https://api.dataforseo.com/v3/serp/google/organic/live/advanced" -d "$request_body")

task_status=$(jq -r '.tasks[0].status_code // 0' "$out_file" 2>/dev/null || echo 0)
if [[ "$http_code" != "200" || "$task_status" != "20000" ]]; then
  echo "请求失败：HTTP $http_code，task status $task_status，$(jq -r '.tasks[0].status_message // .status_message // ""' "$out_file" 2>/dev/null)" >&2
  exit 3
fi

organic_count=$(jq '[.tasks[0].result[0].items[]? | select(.type=="organic")] | length' "$out_file")
features=$(jq -r '[.tasks[0].result[0].items[]?.type] | unique | join("、")' "$out_file")
echo "取数日期 $(date +%Y-%m-%d)｜自然结果 $organic_count 条｜出现的功能 $features｜写入 $out_file"
[[ "$organic_count" -gt 0 ]] || { echo "没有 organic 结果" >&2; exit 4; }
```

**Step 4: 写 `fetch_keywords.sh`**（同一骨架，差异如下）

- 参数：`--keyword`、`--kind suggestions|related`、`--out`，可选 `--location-code`、`--language-code`、`--limit 50`、`--min-volume 10`。
- `--kind` 缺或不是这两个值 → stderr 含 `--kind`，退出 2。
- `suggestions`：路径 `/v3/dataforseo_labs/google/keyword_suggestions/live`，body `[{keyword, location_code, language_code, limit, filters: ["keyword_info.search_volume", ">", min_volume], include_seed_keyword: true}]`。
- `related`：路径 `/v3/dataforseo_labs/google/related_keywords/live`，body `[{keyword, location_code, language_code, depth: 2, limit, filters: ["keyword_data.keyword_info.search_volume", ">", min_volume]}]`。
- 成功打印：`取数日期 ...｜<kind> N 条｜写入 <out>`。退出码同 `fetch_serp.sh`，4 改为"items 为空"。

**Step 5:** 测试 4 个 PASS；`shellcheck` 两个新脚本无输出；`chmod +x`。

**Step 6: 真跑一次核对返回结构**（需要环境变量，写到 scratchpad 不进仓库）

```bash
export DATAFORSEO_LOGIN=... DATAFORSEO_PASSWORD=...
skills/writing-seo-articles/scripts/fetch_serp.sh --keyword "what to wear on memorial day" --out /tmp/x/00-serp.json
skills/writing-seo-articles/scripts/extract_demand_sources.sh --serp /tmp/x/00-serp.json | head -5
```

Expected：摘要行；`extract_demand_sources.sh` 输出 PAA 行。

**Step 7: SKILL.md 准备数据节改写**

| 位置 | 旧 | 新 |
|---|---|---|
| :116 输入节末尾追加 | （无） | `- 季节性词在旺季前 4 到 8 周取数；淡季取的数在定位卡"待补"记"非当季 SERP"风险` |
| :126-131 第一批 | `用 DataForSEO MCP 的 ... 返回原样存为 00-serp.json：` + JSON 块 | `跑脚本，返回原样落盘，打印的摘要行抄进定位依据：` + ```bash\n<skill 目录>/scripts/fetch_serp.sh --keyword "<primary keyword>" --out articles/<slug>/00-serp.json\n``` + `shell 里要有 DATAFORSEO_LOGIN、DATAFORSEO_PASSWORD，参数和退出码见 --help。` |
| :133 降级句开头 | `不开 noAiMode。拿不到：` | `没有密钥用 mcp__dataforseo__api_request 发同样的请求（method POST、path 同脚本），返回由模型原样存盘，精简返回可省略 check_url 和 avg_backlinks_info 两个字段，脚本两种结构都认。两条路都拿不到：` |
| :135-149 第二批扩词 | 两个 JSON 块 | ```bash\n<skill 目录>/scripts/fetch_keywords.sh --keyword "<primary keyword>" --kind suggestions --out articles/<slug>/00-keywords-suggestions.json\n<skill 目录>/scripts/fetch_keywords.sh --keyword "<primary keyword>" --kind related --out articles/<slug>/00-keywords-related.json\n``` 保留"不调 keyword_ideas"和"拿不到就标扩词未取到"两句；MCP 降级同第一批 |
| :153 候选句后追加 | （无） | `url 是 google.com/goto 跳转链接的，fetch_competitor.sh 会自动跟到真实地址并写进 final_url；它跟不到的记进跳过表。` |

定位依据模板 `templates/定位依据.md` 第 3 行改为：`- 市场：<国家 / 语言 / 设备>｜取数日期：<fetch_serp.sh 摘要行里的日期>`。

**Step 8: 提交** `feat(scripts): add fetch_serp.sh and fetch_keywords.sh for DataForSEO direct fetch`

---

## Task 2：`fetch_competitor.sh` 标题换行与 goto 链接（问题 8、4、10）

**Files:**
- Modify: `skills/writing-seo-articles/scripts/fetch_competitor.sh:79-99`（请求前）、`:165-166`（表格行）

这两处改动碰网络，不进 pytest；用 shellcheck 和一次真跑验证（Step 4）。

**Step 1: 跳转还原**。在 `mkdir -p "$output_dir"` 之后、组 `request_body` 之前加：

```bash
# SERP 里的 google.com/goto 是跳转链接，先跟到真实地址，再去掉 Google 加的 srsltid 参数。
if [[ "$page_url" =~ ^https?://(www\.)?google\.com/goto ]]; then
  resolved_url=$(curl -sL -o /dev/null --max-redirs 6 -A "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124 Safari/537.36" -w '%{url_effective}' "$page_url" || true)
  resolved_url=$(printf '%s' "$resolved_url" | sed -E 's/([?&])srsltid=[^&]*&?/\1/; s/[?&]$//')
  if [[ -z "$resolved_url" || "$resolved_url" =~ google\.com ]]; then
    echo "跳转链接跟不到真实地址：$page_url" >&2
    exit 4
  fi
  serp_goto_url="$page_url"; page_url="$resolved_url"
fi
```

frontmatter 里 `url` 写还原后的地址；新增一行 `serp_url`，写 SERP 原始链接（没还原时等于 url）。`--help` 的字段表加 `serp_url` 一行，退出码 4 的说明加"或跳转链接跟不到"。

**Step 2: 表格行标题压成一行**。`:165` 改为：

```bash
title_for_table=$(jq -r '.data.metadata.title // ""' "$response_file" | tr '\n\r\t' '   ' | sed -E 's/ +/ /g; s/^ //; s/ $//; s/|/\\|/g')
```

frontmatter 的 `page_title` 保持原样（YAML 已转义）。

**Step 3:** `shellcheck skills/writing-seo-articles/scripts/fetch_competitor.sh` 无输出。

**Step 4: 真跑核对**（需要 `FIRECRAWL_API_KEY`，输出到 scratchpad）：用试跑里 rank 8 的 goto 链接跑一次，Expected：frontmatter `url` 是 `https://www.thelvll.com/blogs/memorial-day/memorial-day-outfit-ideas`，`serp_url` 是 goto 链接，打印的表格行只有一行。

**Step 5: 提交** `fix(scripts): resolve google goto links and flatten titles in fetch_competitor`

---

## Task 3：相关词子项进原料表（问题 9）

**Files:**
- Modify: `skills/writing-seo-articles/scripts/extract_demand_sources.sh`（相关词段之后新增一段，头注释和 usage 加一行）
- Modify: `tests/test_extract_demand_sources.py`
- Modify: `skills/writing-seo-articles/SKILL.md:272`（覆盖步骤 1 后）

**Step 1: 写失败测试**，追加到 `tests/test_extract_demand_sources.py`：

```python
def test_related_sub_keywords_are_listed_without_volume():
    """related_keywords 子列表里的词也要进表，来源"相关词子项"，去重，搜索量留空。"""
    result = subprocess.run(
        ["bash", str(SCRIPT), "--related", str(FIXTURES / "00-keywords-related-mcp.json")],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "| 相关词子项 | linen pants men |  |  |" in result.stdout
    assert result.stdout.count("| 相关词子项 | linen pants men |") == 1
```

fixture `00-keywords-related-mcp.json` 已有 `"related_keywords":["linen pants men"]`，不用改。

**Step 2:** 跑 → FAIL。

**Step 3:** 脚本末尾（相关词段之后）加：

```bash
# 相关词子项：每条相关词下的 related_keywords，没有搜索量，去重后列出；核心词和已列过的顶层词不重复
if [[ -n "$related_file" ]]; then
  jq -r '
    def results: if has("tasks") then .tasks[0].result else [.] end;
    ([results[] | .items[]? | .keyword_data.keyword]) as $top
    | [results[] | .items[]? | .related_keywords[]?] | unique | map(select(. as $k | $top | index($k) | not))
    | .[] | "| 相关词子项 | \(.) |  |  |"' "$related_file"
fi
```

usage 的来源取值加"相关词子项"；头注释加一行说明字段来源 `items[].related_keywords[]`。

**Step 4:** 测试 PASS，shellcheck 无输出。

**Step 5: SKILL.md 覆盖步骤 1** 末尾追加一句：`原料表里"相关词子项"没有搜索量，只能和别的来源合并，不能单独撑起一个必答需求面。`

**Step 6: 提交** `feat(scripts): list related sub-keywords in extract_demand_sources`

---

## Task 4：遗留按标签聚合（问题 12）

**Files:**
- Modify: `agents/competitor-reader.md`（遗留格式）
- Modify: `skills/writing-seo-articles/scripts/score_gaps.py:88-93`（`load_reading` 的 leftovers）、`:143-150`（遗留汇总）
- Modify: `tests/fixtures/readings/01-a.md`、`02-b.md`、`tests/test_score_gaps.py`
- Modify: `skills/writing-seo-articles/SKILL.md:316`（聚焦步骤 3）

约定：遗留每条写成 `- [标签] 读者原话`，标签是 2 到 4 个英文小写词用连字符连，例如 `[shorts-at-ceremony]`。脚本按标签计数，同标签的原话取第一条展示；没标签的条目退回逐字计数。

**Step 1: 改 fixture**。`01-a.md` 遗留改为 `- [shrink] Will it shrink after a wash?`；`02-b.md` 遗留改为 `- [shrink] Does linen shrink?`。

**Step 2: 写失败测试**，追加到 `tests/test_score_gaps.py`：

```python
def test_leftovers_are_counted_by_tag():
    result = run_score_gaps()
    assert result.returncode == 0, result.stderr
    assert "- [shrink] Will it shrink after a wash? ×2（01-a, 02-b）" in result.stdout
```

**Step 3:** 跑 → FAIL（当前按逐字计数，两条各 ×1）。

**Step 4:** `load_reading` 里 leftovers 改为解析 `(tag, text)`：

```python
    leftovers = []
    for line in section(text, "遗留").splitlines():
        line = line.strip()
        if not line.startswith("- ") or line[2:].strip() in ("无", "<", ""):
            continue
        m = re.match(r"-\s*\[([a-z0-9-]+)\]\s*(.+)$", line)
        leftovers.append((m.group(1), m.group(2).strip()) if m else (None, line[2:].strip()))
```

遗留汇总段：键用 `tag or text`，展示用该键第一次出现的原话，格式保持 `- [tag] 原话 ×N（竞对, …）`，无标签的保持原格式。docstring 加一句"遗留按标签聚合，标签格式见 agents/competitor-reader.md"。

**Step 5:** 测试 PASS（含旧的 3 个）。

**Step 6: `competitor-reader.md`** 遗留一节改为：

```markdown
## 遗留
- [<标签>] <读者原话。标签 2 到 4 个英文小写词用连字符连，同一个问题换了说法也用同一个标签；最多两条，没有写"无">
```

**Step 7: SKILL.md 聚焦步骤 3** 中 `脚本"遗留汇总"里出现两次以上的` 改为 `脚本"遗留汇总"按标签计数，出现两次以上的`，并在句末加 `标签不同但意思相同的，主线程合并后按合并计数。`

**Step 8: 提交** `feat(focus): aggregate reading-sheet leftovers by tag`

---

## Task 5：阅读单记 H2 和 H3（问题 13）

**Files:**
- Modify: `agents/competitor-reader.md`（"## H2 列表"）
- Modify: `skills/writing-seo-articles/SKILL.md:320`（聚焦步骤 5 第二条）、`:422`（大纲输入）、`:436`（轮 2 骨架对比）

`score_gaps.py` 不解析这一节（只读表格、遗留、定位冲突），不用动脚本。

**Step 1:** `competitor-reader.md` 的

```markdown
## H2 列表
- <按原文顺序抄全部 H2，一行一个，不翻译不改写>
```

改为

```markdown
## 标题列表
- <按原文顺序抄全部 H2 和 H3，一行一个，H3 前加两个空格缩进，不翻译不改写>
- 分节依据：<按场合 / 按款式 / 按单品 / 按步骤 / 其他，一个词>
```

**Step 2: SKILL.md** 三处：聚焦步骤 5 `半数以上阅读单的 H2 列表都有专节的话题` → `半数以上阅读单的标题列表（H2 或 H3）都有专节的话题`；大纲输入 `只读"H2 列表"一节` → `只读"标题列表"一节`；轮 2 `阅读单里记的竞对 H2 列表并排` → `阅读单里记的竞对标题列表并排`。

**Step 3:** `grep -n "H2 列表" skills/writing-seo-articles/SKILL.md agents/competitor-reader.md` → 无输出。

**Step 4: 提交** `fix(focus): reading sheets record H2 and H3 headings`

---

## Task 6：环境核查与客户同词旧文（问题 1、6、20）

**Files:**
- Modify: `skills/writing-seo-articles/SKILL.md`：设定节（:14 之后新增"开始前"小节）、准备数据步骤（第一批之后）、输出与完成标准、聚焦输入
- Modify: `skills/writing-seo-articles/templates/定位卡.md`（待补示例）

**Step 1: 设定节新增小节**，放在"### 卡片链"之前：

```markdown
### 开始前

进第一个模块前先核查一次，结果一行写进回复：

| 需要 | 有 | 没有时 |
|---|---|---|
| `DATAFORSEO_LOGIN`、`DATAFORSEO_PASSWORD` | 跑 fetch_serp.sh、fetch_keywords.sh | 用 `mcp__dataforseo__api_request`，结果由模型存盘；MCP 也没有就按准备数据的手贴路径 |
| `FIRECRAWL_API_KEY` | 跑 fetch_competitor.sh | 用 `mcp__firecrawl__firecrawl_scrape`；都没有请用户贴正文 |
| 子代理类型 `competitor-reader`、`draft-reviewer` | 直接派 | 把 `agents/*.md` 正文当任务文本派 general-purpose |
| 客户目录和三张客户卡 | 配置模块直接读 | 按配置模块的"没有客户卡时"做 |
```

**Step 2: 准备数据第一批之后新增一段**：

```markdown
### 客户已有同词页面

`00-serp.json` 的自然结果或 AI 概览引用里出现客户域名时，停下告诉用户，问是新写替换还是修订旧文。两种都要先抓旧文：

```bash
<skill 目录>/scripts/fetch_competitor.sh --url "<客户页 URL>" --rank 0 --out-dir articles/<slug>/00-competitors --serp-title "<title>"
```

文件名是 `00-<客户域名>.md`，不进 `index.md` 已抓取表，单列"客户旧文"一行。新写替换：沿用旧 URL，聚焦模块多派一个阅读员读它，阅读单存 `articles/<slug>/03-client-reading.md`，不进 `score_gaps.py`，大纲轮 2 骨架对比时和竞对标题列表一起看。修订旧文：按"从哪个模块开始"的修订路径走。
```

输出节加 `- 有客户旧文时：articles/<slug>/00-competitors/00-<客户域名>.md`；完成标准加 `- 客户域名出现在 SERP 或 AI 概览里的，已停下问过用户，旧文已抓`。聚焦输入加 `- articles/<slug>/00-competitors/00-<客户域名>.md，有就多派一个阅读员`；聚焦输出加 `03-client-reading.md`。

**Step 3:** 定位卡模板"待补"示例加一条：`- 风险：非当季 SERP（取数日期 X，旺季 Y）`。

**Step 4:** `grep -n "开始前\|客户已有同词页面\|03-client-reading" skills/writing-seo-articles/SKILL.md` 各至少 1 处。

**Step 5: 提交** `feat(skill): add pre-run environment check and client existing-page handling`

---

## Task 7：客户卡模板和没有客户卡时的做法（问题 2、3）

**Files:**
- Create: `skills/writing-seo-articles/templates/作者卡.md`、`templates/语气卡.md`、`templates/客户事实卡.md`
- Modify: `skills/writing-seo-articles/SKILL.md` 配置模块输入节（:389-395）
- Modify: `CLAUDE.md` 隐含契约节（Task 11 一起做）

**Step 1: 三张模板**，字段和检查与冻结的客观项对齐。`作者卡.md`：

```markdown
# 作者卡：<客户>

整理日期：<YYYY-MM-DD>。来源：<客户资料文件>。只整理不编造，没有的字段标"待补"。

- 署名：<真人或团队名，不虚构>
- 职务：<可公开的真实职务>
- 可公开资历：<待补 / 一句话>
- 作者页 URL：<待补 / URL。评分单"署名指向作者页"按这一行判>
- 专家审稿人：<待补 / 姓名和资历>
- 文中自介：<允许的一句话，全站统一>
- 禁止：<不得声称的事，例如"亲测"；第三方实测只能引用并注明媒体和日期>
```

`语气卡.md`：人称、句式与参数（句长、段长、被动比例、可读性目标）、标题规则、禁用表达与替换词、参考样句，每节一句说明。`客户事实卡.md`：业务范围、核心场景、买家画像、买单点与投诉点、可引流页面（URL 加归属是否确认）、可公开一手资料、认证与合规口径。三张模板第一行都注明"客户级，跨文章复用，由客户提供或从客户资料库摘录"。

**Step 2: SKILL.md 配置输入节**，三张卡的说明之后追加：

```markdown
- 客户有品牌资料库时只摘录不复制，每条标来源文件；找不到的字段写"待补"，不补不编。
- 没有客户时：复制三张模板，署名写"测试"，brief 状态写"测试稿，禁止发布"，发布核验单第 5 步"已发布"固定写"否"。
```

**Step 3:** 卡片链表（:21-33）之后加一句：`三张客户卡在客户目录，模板同样在 templates/，不进卡片链。`

**Step 4: 提交** `feat(templates): add client card templates and no-client placeholder rule`

---

## Task 8：brief 复制块标题降级，配置并入大纲（问题 14、15）

**Files:**
- Modify: `skills/writing-seo-articles/templates/brief.md:3`（状态行下加一句）
- Modify: `skills/writing-seo-articles/SKILL.md`：模块表（:65-78）、进度清单（:91-110）、配置步骤 1（:399）、大纲节开头

**Step 1:** `brief.md` 状态行下加：`<复制进来的卡，标题统一降一级（## 变 ###），brief 自己的十节保持 ##，否则按标题取节的脚本会取错>`。

**Step 2: SKILL.md 配置步骤 1** 的 `原文复制不改写：` 后插入 `复制块里的二级标题降为三级；`。

**Step 3: 配置并入大纲**：模块表里"配置"行删除，"大纲"行"读"列改为 `brief 所需的全部卡 + 三张客户卡`，"写"列前加 `先组装 brief，再`；进度清单两行合并为 `- [ ] 配置 + 大纲（组装 brief，出大纲）`；配置模块标题 `# 配置` 改为 `# 配置（大纲的第一步）`，目的句加 `和大纲一次做完，不单独停`。卡片链表里"配置"行保留。

**Step 4:** `grep -n "配置（组装 brief）" skills/writing-seo-articles/SKILL.md` → 无输出。

**Step 5: 提交** `refactor(skill): fold 配置 into 大纲 and demote copied card headings in brief`

---

## Task 9：出处核实顺序与图的交付（问题 16、19）

**Files:**
- Modify: `skills/writing-seo-articles/SKILL.md` 写作步骤（:486-492 的五条）、大纲轮 2 增益元素句（:438）
- Modify: `skills/writing-seo-articles/templates/brief.md` 页面元信息合同"图片 alt"行

**Step 1: 写作步骤** 的五条改为七条，新增：

```markdown
- 出处页按 WebFetch → Exa → Firecrawl 的顺序核实，拿到原句才引用；三个都拿不到的事实不写。
- 增益元素是图的，交付图片文件：手写 SVG（或 PNG）存到 `articles/<slug>/images/NN-<名>.svg`，正文只放图和 alt，无图兜底时在图下配一份文字版清单。不放 Mermaid 或任何代码块。
```

"另外五条"改为"另外七条"。

**Step 2: 大纲轮 2** `给每节填"增益元素"列：要补的论据、图表（步骤图、场景图、对比表、速查表）` 后加 `；图标明"交付文件"，表直接写进正文`。

**Step 3:** `brief.md` 图片 alt 行改为 `- 图片 alt：<每张一句；图的文件路径一并写>`。

**Step 4:** `grep -n "另外五条" skills/writing-seo-articles/SKILL.md` → 无输出。

**Step 5: 提交** `feat(writing): source verification order and image file delivery rule`

---

## Task 10：评审核对清单、停止规则、引用加反引号（问题 17、18、23）

**Files:**
- Modify: `agents/draft-reviewer.md`（怎么评、输出）
- Modify: `skills/writing-seo-articles/SKILL.md` 检查与冻结步骤（:516-531）
- Modify: `skills/writing-seo-articles/templates/评分单.md`（修改轮次表、新增"已知未修"节）

**Step 1: `draft-reviewer.md`** "怎么评"末尾加：

```markdown
论点一致必须逐句核对下面五处之间的口径，任何一处不一致都记进问题清单：正文、表格、清单（含自检）、Key Takeaways、FAQ。核对项：场合规则（能不能穿什么）、颜色或数值规则、单品名称一致、"要不要换"这类动作词。
```

"输出"节加：`依据和问题清单里引用的草稿原句用反引号包起来（`` `like this` ``），引用不改写。` 评分表"依据"列头改为 `依据（反引号包住草稿原句）`。

**Step 2: SKILL.md 检查与冻结步骤** 第 3 条改为：

```markdown
3. 只重测改动影响的项。没过通过线回到 2，最多 3 轮；3 轮仍不过，停下告诉用户哪条过不去。过线后评审仍列出的问题分两类：硬伤（前后矛盾、数字无出处、碰"不能写成"或"不写什么"）由主线程按评审给的改法修，改完对照改法自查，不再派评审；细节（措辞、重复、比喻）记进评分单"已知未修"，留给下次修订。冻结后再改要重评，重评也按这条分类。
```

步骤 1 的派评审句后加：`任务文本固定附上 agents/draft-reviewer.md 全文，每轮措辞一样，不加"格外仔细"之类的额外要求。`

**Step 3: `评分单.md`** 修改轮次表加两列 `评审 token` `耗时`；末尾新增：

```markdown
## 已知未修
<过线后评审列出的细节问题，一行一条，下次修订处理>
```

**Step 4:** `grep -n "已知未修" skills/writing-seo-articles/templates/评分单.md skills/writing-seo-articles/SKILL.md` 各 ≥1。

**Step 5: 提交** `feat(review): fixed consistency checklist and stop rule for draft review`

---

## Task 11：CLAUDE.md、CHANGELOG、运行日志回填

**Files:**
- Modify: `CLAUDE.md` 常用命令、隐含契约
- Create: `CHANGELOG.md`
- Modify: `log/运行日志.md`

**Step 1: CLAUDE.md 常用命令** 在 fetch_competitor 之前加：

```bash
# 取 SERP 和扩词，返回原样落盘。需要 DATAFORSEO_LOGIN、DATAFORSEO_PASSWORD（在各项目 MCP 配置里）
skills/writing-seo-articles/scripts/fetch_serp.sh --keyword "<kw>" --out articles/<slug>/00-serp.json
skills/writing-seo-articles/scripts/fetch_keywords.sh --keyword "<kw>" --kind suggestions --out articles/<slug>/00-keywords-suggestions.json
```

隐含契约加两条：`agents/competitor-reader.md 的遗留标签格式 [tag] 被 score_gaps.py 按标签聚合`；`templates/作者卡.md 的"作者页 URL"字段对应评分单"署名指向作者页"`。"CHANGELOG.md（Keep a Changelog 格式，尚未创建）"改为"CHANGELOG.md（Keep a Changelog 格式）"。

**Step 2: CHANGELOG.md**

```markdown
# Changelog

格式按 Keep a Changelog，版本号按 SemVer。

## [Unreleased]

### Added
- fetch_serp.sh、fetch_keywords.sh：DataForSEO 直连落盘
- 三张客户卡模板；没有客户时的测试稿规则
- 开始前环境核查；客户已有同词页面的处理
- 评审固定核对清单与过线后的停止规则
### Changed
- 遗留按标签聚合；阅读单记 H2 和 H3；相关词子项进原料表
- 配置并入大纲；brief 复制块标题降级
- 写作：出处核实顺序；图交付成文件
### Fixed
- extract_demand_sources.sh 认 MCP 精简结构；score_gaps.py -h
- fetch_competitor.sh 跟 google goto 链接，表格行标题压成一行
```

**Step 3: 运行日志** 23 条每条末尾加一行 `- 状态：已修（<提交短哈希>）` 或 `- 状态：不改仓库（执行习惯）`（问题 22）。

**Step 4: 提交** `docs: changelog, CLAUDE.md commands and contracts, mark run-log items fixed`

---

## 验证

1. 全量：`.venv/bin/pytest tests/ -v`（预期 6 + 新增 7 = 13 passed）；`shellcheck skills/writing-seo-articles/scripts/*.sh` 无输出；`python3 -m py_compile skills/writing-seo-articles/scripts/score_gaps.py`。
2. 一致性 grep（全部无输出）：
   ```bash
   grep -n "H2 列表\|另外五条\|配置（组装 brief）\|mcp__dataforseo__api_request，返回原样" skills/writing-seo-articles/SKILL.md
   grep -n "H2 列表" agents/competitor-reader.md
   ```
3. 真跑一遍准备数据和覆盖（需要两个密钥，输出到 scratchpad）：`fetch_serp.sh` → `fetch_keywords.sh` 两次 → `extract_demand_sources.sh` 三文件；核对原料表有 PAA、扩词、相关词、相关词子项四种来源。
4. 用试跑的五份阅读单回归 `score_gaps.py`：把 `articles/what-to-wear-on-memorial-day/03-readings/*.md` 的遗留按新格式加标签后跑一次，"短裤凉鞋进仪式"应合并成一条 ×5。
5. 通读 SKILL.md 准备数据、聚焦、检查与冻结三节，确认步骤编号连续、完成标准和步骤对得上；`wc -l` 记下新行数，写进 CHANGELOG 的 Unreleased 备注，提醒 references/ 拆分仍是下一步。
6. `git log --oneline` 应有 Task 0 的 3 个加 Task 1 到 11 的 11 个提交，信息都是 Conventional Commits。
