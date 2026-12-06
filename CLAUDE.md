# CLAUDE.md

This file gives guidance to Claude Code (claude.ai/code) for work in this repository.

这个文件每次会话都整份加载。只写读仓库读不出来、或每次都要重新翻的东西。细节写在脚本 `--help`、SKILL.md 和规则卡里，这里不抄，也不登记每次改动。

## 这是什么

一个 Claude Code 插件仓库：用 skill 把"写一篇 SEO 博客"拆成固定模块，每个模块读上一张卡、写下一张卡。没有应用代码，没有构建步骤，只有 Markdown 规则文件和几个确定性脚本。文档、卡片、注释用简体中文，代码和路径保持原样。

## 命令

```bash
# 改完脚本后跑。首次先 python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest tests/ -v
.venv/bin/pytest tests/test_draft_stats.py -v   # 只跑一个文件
shellcheck skills/*/scripts/*.sh
```

- 每个脚本的用法、字段、退出码、通过线只写在它的 `--help` 里；哪一步跑哪个脚本写在 SKILL.md。改规则先改脚本和测试，再改文档。
- 密钥不在仓库里，在各项目的 MCP 配置里。跑取数脚本前先 export 成环境变量，变量名见脚本 `--help`。
- `render_html.py` 用 `uv run` 跑，依赖按 PEP 723 声明在脚本头部。
- 文章产物在 `articles/<slug>/`，是使用者的工作区，不进仓库。

## 结构

四个 skill：

- `onboarding-seo-client`：建客户库和行业库，一客户一次。
- `checking-seo-setup`：开工前检查，只查不生成。
- `planning-seo-topics`：出选题矩阵。
- `writing-seo-articles`：主体，八个模块，顺序见下一行。

定位 → 扩题 → 聚焦 → 增益规划 → 大纲 → 写作 → 检查与冻结 → 发布与核验

三层分工：

- `skills/<name>/SKILL.md`：只写规则和步骤。每个模块固定四节：输入、步骤、输出、完成标准。
- `agents/*.md`：SKILL.md 派出的子代理。它们看不到主线程上下文，任务文本只给文件路径。
- `scripts/`：能用规则判断的事不交给模型。模型读脚本输出，不手翻 JSON，不通读竞对正文。
- `skills/<name>/references/`：只在某一步用的查表材料。SKILL.md 在那一步写一句"读 `references/<文件>`"，不复述内容。
- `references/范文卡.md`：写法的例子，用户随时增删。写法的规则只在 `agents/draft-writer.md`，两者不一致时改范文。

不能破的约束：

- 事实卡只记事实，决策卡只记决定，事实只往后读。定位卡是基准，确认后只按"校准"规则改。
- 两个人工确认点在定位和增益规划之后，skill 必须停下等用户。
- 外部数据只走 `scripts/` 里的脚本落盘。拿不到就停下让用户修环境，不让模型经 MCP 代取，不让用户手贴。新增数据源先写脚本。
- 市场和客户域名只从客户配置读，写文章时不问不改。
- 卡上没有"待补"节。缺的信息、疑问、风险都记 `articles/<slug>/待补.md`。
- 没有语气卡。句子、段落、口吻怎么写只在 `agents/draft-writer.md` 里定，客户的用词红线在客户信息卡。

## 改一处要同改另一处

每条只写哪几处绑在一起，具体的名字和取值看脚本 `--help`。

- skill 和子代理是项目级的，不往 `~/.claude/` 装。`skills/`、`agents/` 下加、删、改名一个，同改 `.claude/skills/`、`.claude/agents/` 里的相对路径软链接；子代理名单还在 `check_setup.sh` 和它的测试里。

- 阅读单格式（`agents/competitor-reader.md`）和 `score_gaps.py`：脚本按表头名和 "## 定位冲突" 这个标题名找内容。
- 话题卡（`templates/话题卡.md`）和 `score_gaps.py`：脚本按位置读前三列，新列只能加在后面；"竞对共有"四个字不能改；类型名共识、焦点、覆盖在脚本、模板、`agents/draft-reviewer.md` 三处一致。
- 评审的项目、级别、层、通过线只在 `agents/draft-reviewer.md` 定义。层的四个名字在评审定义、SKILL.md 检查与冻结第 3 步、`templates/评分单.md` 三处一致。
- 增益标记 `<!-- 增益：位置表第 N 行 -->`：写手写，评审 grep，冻结时删。
- 阅读单"结构元素"节的固定项和 `references/组件表.md` 表 B 前五行一一对应。
- `onboarding-seo-client/templates/` 和 `check_setup.sh`：客户卡的文件名、客户配置的字段名、客户信息卡"用词红线"节名都被脚本按名检查。客户配置的三个市场字段还对应 `fetch_serp.sh`、`fetch_keywords.sh` 的参数；"用词红线"节名 `agents/draft-reviewer.md` 也在用。
- 知识卡头部的键名和取值在 `cards.py`、`templates/知识卡.md`、`docs/规则卡/知识卡说明.md` 三处一致。`知识卡/index.md` 由 `cards.py index` 生成，不手改。
- `templates/*.md` 的每张卡对应 SKILL.md 卡片链表的一行和那个模块的输出节。`待补.md`、`competitors-index.md` 两个模板不进卡片链表。
- `draft_stats.py` 的比例和各条线只在脚本里，改了同改测试、对应的规则卡和 ADR 行。脚本输出里的"提示"两个字，SKILL.md 写作第 2 步和写手定义"修订"节按字面用。

## 文档放哪

格式和索引见各目录的 `README.md`。

- 规则的出处和完整论证：`docs/规则卡/`，一条一张。新规则先写卡，用户确认后再进 skill。
- 理论和方法：`docs/理论卡/`。新理论先写卡，再进用词表，再进 skill 或子代理。
- 几个做法里为什么选了这一个：`log/架构决策记录-ADR.md`，一行一个决定。被推翻时加新行，旧行改"被替代"。
- 改了什么：`CHANGELOG.md`。
- 联网调研，带出处：`docs/research/`。实施计划：`docs/plans/`。试跑记录：`docs/试跑记录/`。原子笔记（一个问题、一条证据链，还没进规则卡或理论卡的）：`docs/notes/`。
- `docs/roadmap.md`：路线图。当前策略是先用最小版本写完 3 篇真实文章，再按卡住的地方挑阶段做。
- `docs/选题工作流.md` 是早期思路稿，和 SKILL.md 冲突时以 SKILL.md 为准。

## 写 skill 的约定

- skill 文件写规则和步骤。一条规则可以带一句动机：它帮读者或流程解决什么，模型靠这句推断没写到的情况。出处和论证（哪篇专利、哪家说的、怎么核实的）不进 skill，进 `docs/规则卡/`。
- skill 里不解释模型已经知道的事，不替脚本解释它的算法，同一条规则不写第二遍（步骤里写一次，完成标准留一条验收项）。禁止句改写成正面指令加动机。
- 用词表在 SKILL.md "用词" 节。新概念先加进用词表再在正文用，同一个东西不换叫法。
- `references/格式标准表.md` 和 `references/增益方向表.md` 是查表用的答案缓存，不是穷举。加一行要能从各自的"问"推导出来；两张表的格式名是同一套，加格式两处同加。
- 决策卡之间只抄名字做键，不抄另一张卡已有的值。brief 把几张卡全文拼在一起，抄一次写手就多看一遍。
- 不写会过期的时间条件句。规则变了直接改，旧做法进"旧做法"小节。

## 仓库规范

- 提交信息用 Conventional Commits，例如 `feat(writing): add 组件卡 card`。分支名 `type/short-name`。
- 版本号用 SemVer，变更记在 CHANGELOG.md（Keep a Changelog 格式）。
- 密钥一律走环境变量或 MCP 配置，不进仓库。
