# writing-seo-articles 审查修复 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.
> 批准后第一步：把本文件复制到 `docs/plans/2026-10-30-skill-review-fixes.md`，之后以仓库内副本为准。

**Goal:** 修掉 `skills/writing-seo-articles/SKILL.md` 审查里第一、二档共 11 条一致性问题，外加 description 改为只写触发条件。

**Architecture:** 两个脚本改动（`score_gaps.py` 的 `--add` 语义、`extract_demand_sources.sh` 的 `--serp` 可选）先写 pytest 失败用例再改；文档改动按"旧句 → 新句"逐条替换，改完用 grep 复核。用户决定直接在 `main` 上改，最后一次性首次提交。拆 `references/` 不在本次范围，留到写完真实文章后。

**Tech Stack:** Markdown、bash + jq、Python 3（标准库）、pytest（新增，装在 `.venv/`）。

---

## Context

SKILL.md 是一条十模块卡片链，模块之间靠文件名、表格列名、脚本输出格式衔接。审查（2026-10-30）交叉核对脚本、agent、模板后发现：聚焦模块第 3、5 步顺序互相矛盾；`score_gaps.py` 的 `--add` 把阅读单评级强制覆盖成"未覆盖"，使"清单外改判薄弱 / 偏离"这条规则无法执行；SERP 降级后 `extract_demand_sources.sh` 直接退出；多处完成标准和步骤对不上。这些问题会让第一次真实使用在聚焦或覆盖模块卡住。本计划只修硬冲突和一致性，不动结构。

仓库尚无提交，所有文件未跟踪。用户选择直接在 `main` 修改，改完连同现有文件一起首次提交。

---

## Task 0：测试环境

**Files:**
- Create: `requirements-dev.txt`
- Create: `tests/__init__.py`（空文件）
- Modify: `.gitignore`

**Step 1:** 写 `requirements-dev.txt`，一行：

```
pytest>=8
```

**Step 2:** `.gitignore` 追加一行 `.venv/`，并把注释改成"密钥、本机文件和虚拟环境，不进仓库"。

**Step 3:** 建虚拟环境并安装（venv 是 Python 自带的隔离目录，不污染系统 Python）：

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
```

Expected: 最后一行含 `Successfully installed`。

**Step 4:** `touch tests/__init__.py`。

---

## Task 1：`score_gaps.py` 的 `--add` 不再覆盖阅读单评级（审查第 2 条）

**Files:**
- Create: `tests/fixtures/必答清单.md`
- Create: `tests/fixtures/readings/01-a.md`
- Create: `tests/fixtures/readings/02-b.md`
- Create: `tests/test_score_gaps.py`
- Modify: `skills/writing-seo-articles/scripts/score_gaps.py:5-9`（docstring）、`:126`

**Step 1: 写 fixture**

`tests/fixtures/必答清单.md`：

```markdown
# 必答清单：test

| 需求面（读者的话） | 来源 | 搜索量合计 | 合并了哪些词 |
|---|---|---|---|
| 怎么选尺码 | 定位卡 | | |
| 怎么洗 | PAA | 100 | |
```

`tests/fixtures/readings/01-a.md`（多评了一个清单外需求面"会不会缩水"）：

```markdown
# 阅读单：01-a

| 需求面 | 覆盖 | 证据 |
|---|---|---|
| 怎么选尺码 | 充分 | x |
| 怎么洗 | 薄弱 | x |
| 会不会缩水 | 薄弱 | x |

## 遗留
- 无

## 定位冲突
无
```

`tests/fixtures/readings/02-b.md`（只有清单内两行）：

```markdown
# 阅读单：02-b

| 需求面 | 覆盖 | 证据 |
|---|---|---|
| 怎么选尺码 | 充分 | x |
| 怎么洗 | 未覆盖 | x |

## 遗留
- 无

## 定位冲突
无
```

**Step 2: 写失败测试** `tests/test_score_gaps.py`

```python
"""score_gaps.py 的 --add 语义：阅读单有评级用评级，没评的竞对才记未覆盖。"""
import pathlib
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills/writing-seo-articles/scripts/score_gaps.py"
FIXTURES = pathlib.Path(__file__).parent / "fixtures"


def run_score_gaps(*extra_args):
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT),
         "--facets", str(FIXTURES / "必答清单.md"),
         "--readings", str(FIXTURES / "readings/01-a.md"), str(FIXTURES / "readings/02-b.md"),
         *extra_args],
        capture_output=True, text=True,
    )


def test_add_keeps_reading_grade_and_defaults_missing_to_uncovered():
    result = run_score_gaps("--add", "会不会缩水")
    assert result.returncode == 0, result.stderr
    assert "| 会不会缩水 | 薄弱 | 未覆盖 | 2.0 |" in result.stdout
    assert "未匹配" not in result.stdout


def test_extra_facet_without_add_is_reported_unmatched():
    result = run_score_gaps()
    assert result.returncode == 0, result.stderr
    assert "需求面名称对不上必答清单 “会不会缩水”" in result.stdout
```

**Step 3: 跑测试，确认第一个失败**

```bash
.venv/bin/pytest tests/test_score_gaps.py -v
```

Expected: `test_add_keeps_reading_grade...` FAIL（当前输出是 `| 会不会缩水 | 未覆盖 | 未覆盖 | 3.0 |`），第二个 PASS。

**Step 4: 改脚本**

`score_gaps.py:126` 旧：

```python
            grades.append("未覆盖" if name in args.add else g.get(name, "？"))
```

新：

```python
            grades.append(g.get(name, "未覆盖" if name in args.add else "？"))
```

docstring 第 6 行旧：

```
                [--add "<需求面>"]...   # 焦点捕获验证通过的新需求面，视为所有竞对未覆盖
```

新：

```
                [--add "<需求面>"]...   # 清单外的新需求面：阅读单里评过的用评级，没评的竞对记未覆盖
```

**Step 5: 跑测试，两个都 PASS**

```bash
.venv/bin/pytest tests/test_score_gaps.py -v
```

---

## Task 2：`extract_demand_sources.sh` 允许没有 SERP 文件（审查第 3 条，脚本侧）

**Files:**
- Create: `tests/fixtures/00-keywords-suggestions.json`
- Create: `tests/test_extract_demand_sources.py`
- Modify: `skills/writing-seo-articles/scripts/extract_demand_sources.sh`

**Step 1: 写 fixture** `tests/fixtures/00-keywords-suggestions.json`

```json
{"tasks":[{"result":[{
  "seed_keyword_data":{"keyword":"linen pants","keyword_info":{"search_volume":1000},"search_intent_info":{"main_intent":"commercial"}},
  "items":[{"keyword":"linen pants men","keyword_info":{"search_volume":500},"search_intent_info":{"main_intent":"commercial"}}]
}]}]}
```

**Step 2: 写失败测试** `tests/test_extract_demand_sources.py`

```python
"""extract_demand_sources.sh：SERP 手贴时没有 00-serp.json，脚本仍要能抽扩词。"""
import pathlib
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = REPO / "skills/writing-seo-articles/scripts/extract_demand_sources.sh"
FIXTURES = pathlib.Path(__file__).parent / "fixtures"


def test_runs_without_serp_and_marks_missing_sources():
    result = subprocess.run(
        ["bash", str(SCRIPT), "--suggestions", str(FIXTURES / "00-keywords-suggestions.json")],
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "缺失来源：PAA、相关搜索 相关词" in result.stdout
    assert "| 扩词 | linen pants men | 500 | commercial |" in result.stdout


def test_no_input_at_all_is_a_usage_error():
    result = subprocess.run(["bash", str(SCRIPT)], capture_output=True, text=True)
    assert result.returncode == 2
```

**Step 3: 跑测试，确认第一个失败**

```bash
.venv/bin/pytest tests/test_extract_demand_sources.py -v
```

Expected: 第一个 FAIL（退出码 2，stderr `缺少 --serp`）。

**Step 4: 改脚本**

用法块里 `--serp <00-serp.json>` 改为可选 `[--serp <00-serp.json>]`，并在用法下加一句："三个文件至少给一个。没给 `--serp` 时跳过 PAA 和相关搜索，并在表头注明。"

参数校验段旧：

```bash
[[ -n "$serp_file" ]] || { echo "缺少 --serp" >&2; exit 2; }
[[ -f "$serp_file" ]] || { echo "文件不存在：$serp_file" >&2; exit 3; }
jq -e '.tasks[0].result[0].items' "$serp_file" >/dev/null 2>&1 || { echo "不是 DataForSEO SERP 返回：$serp_file" >&2; exit 3; }

missing_sources=()
```

新：

```bash
[[ -n "$serp_file$suggestions_file$related_file" ]] || { echo "至少给一个输入文件" >&2; usage >&2; exit 2; }

missing_sources=()
if [[ -n "$serp_file" ]]; then
  [[ -f "$serp_file" ]] || { echo "文件不存在：$serp_file" >&2; exit 3; }
  jq -e '.tasks[0].result[0].items' "$serp_file" >/dev/null 2>&1 || { echo "不是 DataForSEO SERP 返回：$serp_file" >&2; exit 3; }
else
  missing_sources+=("PAA、相关搜索")
fi
```

缺失来源提示旧：

```bash
  echo "缺失来源：${missing_sources[*]}（扩词未取到，只用 PAA 和相关搜索）"
```

新：

```bash
  echo "缺失来源：${missing_sources[*]}（缺的来源手抄进表或留空）"
```

PAA 与相关搜索的 `jq` 块整体包进 `if [[ -n "$serp_file" ]]; then ... fi`。

**Step 5: 跑测试和 shellcheck**

```bash
.venv/bin/pytest tests/test_extract_demand_sources.py -v && shellcheck skills/writing-seo-articles/scripts/*.sh
```

Expected: 两个 PASS，shellcheck 无输出。

---

## Task 3：SKILL.md 聚焦模块重排（审查第 1、5 条，第 2 条文档侧）

**Files:**
- Modify: `skills/writing-seo-articles/SKILL.md:307-323`（聚焦"步骤"节）

**Step 1:** 把步骤重排为下面七步，第 1、2 步原文不动：

```markdown
1. 派阅读员。（原文）
2. 合并打分。（原文）
3. 找清单外的问题。分数表只能给必答清单里的条目打分，这步找清单外读者还在问的：脚本"遗留汇总"里出现两次以上的，每条写成读者原话。原话问题已是必答第一条，矩阵里有它的分，不算清单外。
4. 验证并合成候选位置。清单外的每条取两三个关键词在竞对正文里 grep。零命中的直接用 `--add "<候选>"` 重跑，脚本记为全部未覆盖；有命中的读那一段，在对应阅读单加一行评薄弱或偏离，再用 `--add` 重跑，脚本用阅读单的评级，没评的竞对记未覆盖。验证通过的，和分数表里标"焦点 gap"的一起写进 gap 卡"候选位置"一节，每条标来源：分数表 / 清单外。`--add` 重跑后清单外的也会出现在分数表里，候选位置只列一次，来源仍标"清单外"。这一节就是增益规划挑位置的唯一名单。
5. 记入场券，三路分开，不动定位卡。这一步在所有重跑之后做，追加后不再跑脚本：
   - （原三个子条目不动）
6. 篇幅参考。（原文）
7. 脚本"定位冲突"一节有内容，按校准规则停下。（原文）
```

**Step 2:** grep 复核：

```bash
grep -n '原话问题本身算一条\|零命中才算未覆盖' skills/writing-seo-articles/SKILL.md
```

Expected: 无输出。

---

## Task 4：SKILL.md SERP 降级路径（审查第 3 条，文档侧）

**Files:**
- Modify: `skills/writing-seo-articles/SKILL.md` 四处

| 位置 | 旧 | 新 |
|---|---|---|
| :22 卡片链表 准备数据 原料卡 | `00-serp.json`、 | `00-serp.json`（手贴时 `00-serp.md`）、 |
| :132 第一批 fallback | 拿不到：请用户无痕窗口搜索，贴回前 10 条标题和链接、PAA、相关搜索。 | 拿不到：请用户无痕窗口搜索，贴回前 10 条标题和链接、PAA、相关搜索，存为 `00-serp.md`，不造 JSON。后面读 `00-serp.json` 的地方改读它，脚本跳过 SERP 部分。 |
| :171 准备数据 完成标准 | `00-serp.json` 有自然排名结果 | `00-serp.json` 有自然排名结果，或 `00-serp.md` 有前 10 条 |
| :250 定位 完成标准 | 定位依据的计数能在 `00-serp.json` 里对上 | 定位依据的计数能在 `00-serp.json` 或 `00-serp.md` 里对上 |
| :270 覆盖 步骤 1 末尾追加 | （无） | 只有 `00-serp.md` 时，脚本不传 `--serp`，PAA 和相关搜索从 `00-serp.md` 手抄进原料表。 |

---

## Task 5：SKILL.md 其余一致性修正（审查第 4、6 到 11 条）

**Files:**
- Modify: `skills/writing-seo-articles/SKILL.md`
- Modify: `skills/writing-seo-articles/templates/必放元素.md:7`
- Modify: `agents/draft-reviewer.md:9`

逐条替换：

| # | 文件:行 | 旧 | 新 |
|---|---|---|---|
| 4 | SKILL:289 | 必答 5 到 8 个，每个能追溯到原料表至少一行 | 必答 5 到 8 个，来源为定位卡或竞对共有的除外，每个能追溯到原料表至少一行 |
| 4 | SKILL:291 | 必答清单每行能在原料卡"合并记录"里找到 | 必答清单每行能在原料卡"合并记录"里找到，来源为定位卡或竞对共有的除外 |
| 6 | SKILL:37 | 符合定位（落在定位卡"必须做到"里，不落在"不能写成"里） | 符合定位（不落在定位卡"不能写成"里，补的是有效增益类型） |
| 7 | SKILL:62 之后新增一行 | （无） | - 读者仍没解决的：gap 卡候选位置里来源为"清单外"的第一条，读者原话。出现在增益卡，选聚焦点时必须选它。 |
| 8 | SKILL:74 模块表 大纲 写 | 必放元素的"放在哪"列 | brief 必放元素表的"放在哪"列 |
| 8 | SKILL:329 | "放在哪"列留给大纲 | "放在哪"列留空，大纲只填 brief 里的那份 |
| 8 | 必放元素.md:7 | 放在哪（大纲填） | 放在哪（留空，大纲填 brief 里的副本） |
| 9 | SKILL:396 开头 | 按固定顺序组装，一节一个二级标题，原文复制不改写：状态； | 按固定顺序组装，状态一行，其余十节各一个二级标题，原文复制不改写：状态； |
| 9 | SKILL:407 | brief 包含上面十节 | brief 有状态行和上面十节 |
| 9 | SKILL:173 | 3 到 5 个正文文件，状态码、非空、图表三项检查都过 | 3 到 5 个正文文件，状态码、非空、图表三项检查都过；不足 3 个的已告知用户并记进 `index.md` 跳过表 |
| 9 | SKILL:483 | 另外四条： | 另外五条： |
| 9 | draft-reviewer.md:9 | 任务文本会给你三个路径：草稿、brief、作者卡。只读这三样 | 任务文本会给你四个路径：草稿、brief、作者卡、评分输出路径。只读前三样 |
| 10 | SKILL:510 之后新增一行 | （无） | - brief 配置节里的 `<客户目录>/作者卡.md`，客观评分作者三项和主观评分都要读 |
| 11 | SKILL:210 | 内容角色，选题矩阵里是中心词就是支柱页，是子词就是子话题页，旅程阶段是转化就是转化页； | 内容角色，先看旅程阶段，转化就是转化页；其余按选题矩阵，中心词是支柱页，子词是子话题页，没有选题矩阵就是子话题页； |

第 11 条的优先级（旅程阶段优先于选题矩阵）是本计划的一个决定，不是原文已有规则。执行时在回复里点一句，用户不同意就反过来。

grep 复核：

```bash
grep -n '另外四条\|包含上面十节\|落在定位卡"必须做到"\|放在哪"列留给大纲' skills/writing-seo-articles/SKILL.md
grep -n '三个路径' agents/draft-reviewer.md
```

Expected: 都无输出。

---

## Task 6：description 只写触发条件（审查第 13 条）

**Files:**
- Modify: `skills/writing-seo-articles/SKILL.md:3`

新 description（去掉流程摘要 "from SERP research ... through publish verification"，保留触发词和边界）：

```yaml
description: Use when the user wants one SEO blog article written for a chosen primary keyword, or any step of that work for one article: search intent analysis for one keyword, SERP or competitor research, an article outline, a draft review, or a pre-publish check. Triggers include 写博客, 写一篇文章, SEO 文章, 搜索意图, 大纲, 竞对分析 and 发布检查, even without the word SEO. Not for planning topics across a product line; use planning-seo-topics for that.
```

检查长度：

```bash
sed -n 3p skills/writing-seo-articles/SKILL.md | wc -c
```

Expected: 小于 1024。

---

## Task 7：CLAUDE.md 同步

**Files:**
- Modify: `CLAUDE.md` "常用命令" 节

静态检查那段改为：

```bash
# 改完脚本后跑测试和静态检查。首次先 python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest tests/ -v
shellcheck skills/writing-seo-articles/scripts/*.sh
```

并删掉括号里"仓库暂无单元测试"的说明。

---

## Task 8：整体验证与首次提交

**Step 1: 全量验证**

```bash
.venv/bin/pytest tests/ -v && shellcheck skills/writing-seo-articles/scripts/*.sh && python3 -m py_compile skills/writing-seo-articles/scripts/score_gaps.py
```

Expected: 4 passed，其余无输出。

**Step 2: 一致性复核**（三条 grep 合在一起，期望全部无输出）

```bash
grep -n '原话问题本身算一条\|零命中才算未覆盖\|另外四条\|包含上面十节\|落在定位卡"必须做到"\|放在哪"列留给大纲\|from SERP research' skills/writing-seo-articles/SKILL.md; grep -n '三个路径' agents/draft-reviewer.md; grep -n '大纲填）' skills/writing-seo-articles/templates/必放元素.md
```

**Step 3: 通读聚焦、覆盖两节**，确认步骤编号连续、完成标准和步骤对得上。

**Step 4: 首次提交**（用户决定直接在 main 提交，不开分支）

```bash
git add -A
git status   # 确认没有 .venv/、.DS_Store、.obsidian/ 以外的意外文件；.obsidian/ 是否入库问用户
git commit -F- <<'EOF'
chore: initial commit of modular-seo skills

Includes two skills (planning-seo-topics, writing-seo-articles), two
subagents, three helper scripts, and the first pytest suite.

Also applies the 2026-10-30 review fixes to writing-seo-articles:
- reorder 聚焦 steps so 入场券 is appended after the last score_gaps rerun
- score_gaps.py --add keeps reading-sheet grades, defaults missing to 未覆盖
- extract_demand_sources.sh accepts a missing --serp (manual SERP path)
- align 完成标准 with steps in 准备数据, 覆盖, 配置, 写作
- fix 聚焦点 definition, 必放元素 "放在哪" owner, 内容角色 priority
- description lists triggers only, no workflow summary

Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
EOF
```

`.obsidian/` 目前未被 `.gitignore` 排除，是 Obsidian 的本机工作区配置，通常不入库。提交前问用户一句，同意就加进 `.gitignore`。

---

## 不在本次范围（记录，留到写完真实文章后）

- 拆 `references/`：格式缓存表、用词表、校准规则移出 SKILL.md，使其回到 500 行内（审查第 12 条，roadmap 4.2）。
- `competitor-reader.md` 的"原话问题是否在前两节直接回答"字段，Task 3 后 SKILL 不再读它，可删或改为供 `draft-reviewer` 参考。
- 触发测试：新 description 按 roadmap 6.4 用 10 正 10 反句验证。
