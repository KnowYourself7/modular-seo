# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 这是什么

一个 Claude Code 插件仓库：用 skill 把"写一篇 SEO 博客"拆成固定模块，每个模块读上一张卡、写下一张卡。没有应用代码，没有构建步骤。仓库内容是 Markdown 规则文件加三个确定性脚本。所有文档、卡片、注释用简体中文，代码和路径保持原样。

## 常用命令

脚本都带 `--help`，字段、退出码、打分权重只写在脚本里，改规则先改脚本再改文档。

```bash
# 开工前检查客户配置、客户卡和环境，退出码 0 过 / 1 有降级 / 3 停
skills/checking-seo-setup/scripts/check_setup.sh --client-dir <客户目录> --out <客户目录>/检查单.md

# 取 SERP 和扩词。--location-code、--language-code、--device 按 <客户目录>/客户配置.md 传，默认是美国英语 desktop

# 返回原样落盘。需要 DATAFORSEO_LOGIN、DATAFORSEO_PASSWORD（在各项目 MCP 配置里）
skills/writing-seo-articles/scripts/fetch_serp.sh --keyword "<kw>" --out articles/<slug>/00-serp.json
skills/writing-seo-articles/scripts/fetch_keywords.sh --keyword "<kw>" --kind suggestions --out articles/<slug>/00-keywords-suggestions.json
skills/writing-seo-articles/scripts/fetch_keywords.sh --keyword "<kw>" --kind related --out articles/<slug>/00-keywords-related.json

# 抓一篇竞对正文，存成带 frontmatter 的 Markdown。需要 jq、curl 和 FIRECRAWL_API_KEY
export FIRECRAWL_API_KEY=...   # 密钥在各项目的 MCP 配置里，不在本仓库
skills/writing-seo-articles/scripts/fetch_competitor.sh --url "<url>" --rank 3 --out-dir articles/<slug>/00-competitors

# 把三份 DataForSEO JSON 抽成需求面原料表
skills/writing-seo-articles/scripts/extract_demand_sources.sh --serp articles/<slug>/00-serp.json \
  --suggestions articles/<slug>/00-keywords-suggestions.json --related articles/<slug>/00-keywords-related.json

# 合并阅读单，输出覆盖矩阵和 gap 分数
python3 skills/writing-seo-articles/scripts/score_gaps.py --facets articles/<slug>/02-必答清单.md \
  --readings articles/<slug>/03-readings/*.md

# 改完脚本后跑测试和静态检查。首次先 python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest tests/ -v
shellcheck skills/*/scripts/*.sh
```

文章产物写在 `articles/<slug>/`，slug 是 primary keyword 全小写、空格换连字符。该目录属于使用者的工作区，不在本仓库里。

## 结构：三层，一条卡片链

四个 skill：`onboarding-seo-client` 新客户初始化，写一张 `客户配置.md`（市场、客户域名），一客户一次，写好锁定；`checking-seo-setup` 开工前检查客户配置、客户卡和环境，只查不生成；`planning-seo-topics` 把产品线变成选题矩阵；`writing-seo-articles` 把一个 primary keyword 变成可发布的文章。最后一个是主体，分九个模块：

定位 → 覆盖 → 聚焦 → 增益规划 → 配置 → 大纲 → 写作 → 检查与冻结 → 发布与核验

没有单独的取数模块：定位第一步取 SERP，覆盖第一步取扩词，聚焦第一步抓竞对正文。三份数据都由脚本直连 API 落盘，没有 MCP 代取和用户手贴的降级；密钥缺失由 checking-seo-setup 拦下（退出码 3）。定位的输入是 primary keyword、买家画像、落地页；市场和客户域名只从客户配置读，写文章时不问不改。

三层分工：

- `skills/<name>/SKILL.md`：只写规则和步骤，不写原因。每个模块固定四节：输入、步骤、输出、完成标准。
- `agents/*.md`：被 SKILL.md 派出的只读子代理。`competitor-reader` 一篇竞对一个实例，`draft-reviewer` 给草稿打主观分。它们看不到主线程上下文，任务文本只给文件路径。
- `scripts/`：能用规则判断的事不交给模型。模型读脚本输出，不手翻 JSON、不通读竞对正文。

卡片链的核心约束：事实卡只记事实，决策卡只记决定，事实只往后读。定位卡是基准，确认后只按"校准"规则改，一篇文章最多改一次。两个人工确认点在定位和增益规划之后，skill 必须停下等用户。

## 跨文件的隐含契约

改一处要同时改另一处：

- `agents/competitor-reader.md` 的阅读单格式被 `score_gaps.py` 解析。表格第一列必须逐字等于 `02-必答清单.md` 的需求面名称，覆盖值只能是 充分 / 薄弱 / 未覆盖 / 偏离，"## 遗留" 和 "## 定位冲突" 两个标题被脚本按名查找。
- `agents/draft-reviewer.md` 的六条评分和 `templates/评分单.md` 的主观评分表、SKILL.md 检查与冻结节的通过线三处一致。
- `agents/competitor-reader.md` 的遗留格式 `- [标签] 原话` 被 `score_gaps.py` 按标签聚合，标签是英文小写加连字符。
- `templates/作者卡.md` 的"作者页 URL"字段对应评分单"署名指向作者页"一项。
- `onboarding-seo-client/templates/客户配置.md` 的五个 `- 字段：值` 行被 `check_setup.sh` 按字段名解析，`location_code`、`language_code`、`device` 三个名字和 `fetch_serp.sh`、`fetch_keywords.sh` 的参数一一对应。改字段名三处同改。
- `templates/*.md` 每张卡对应 SKILL.md 卡片链表里的一行。新增一张卡要同时加模板、加表行、在对应模块的输出节写路径。
- `fetch_competitor.sh` 的 frontmatter 字段和退出码只在脚本 `--help` 里定义，SKILL.md 只写"见 `--help`"。
- 外部数据来源固定：DataForSEO API 取 SERP 和扩词，Firecrawl API 取正文，全部走 `scripts/` 里的脚本落盘，拿不到就停下让用户修环境。新增数据源先写脚本，不让模型经 MCP 代取、不让用户手贴。

## 文档分工

- `docs/规则依据.md`：skill 里每条 SEO 规则的出处。skill 文件只写规则，原因放这里。
- `docs/JTBD理论说明.md`、`docs/AI注意力机制笔记.md`：定位模块用任务句不用人群画像、skill 文件为什么要短，这两个决定的依据。
- `docs/roadmap.md`：八阶段路线图和缺口清单。当前策略是先用最小版本写完 3 篇真实文章，再按卡住的地方挑阶段做。
- `docs/博客写作工作流.md`、`docs/选题工作流.md`：早期思路稿，内容已迁入两个 SKILL.md，有冲突以 SKILL.md 为准。

## 写 skill 的约定

- 单个 skill 文件只写规则，不写原因，不写"因为 Google 说"。原因进 `docs/`。
- 用词表在 SKILL.md "用词" 节。新概念先加进用词表再在正文用，同一个东西不换叫法。
- 格式缓存表（定位的"必须做到 / 不能写成"、增益规划的"有效 / 越界增益"）是查表用的答案缓存，不是穷举。加一行要能从"两问"推导出来。
- 不写会过期的时间条件句。规则变了直接改，旧做法进"旧做法"小节。

## 仓库规范

- 提交信息用 Conventional Commits，例如 `feat(writing): add 必放元素 card`。分支名 `type/short-name`。
- 版本号用 SemVer，变更记在 CHANGELOG.md（Keep a Changelog 格式）。
- `.gitignore` 排除 `.env` 和 `.DS_Store`。密钥一律走环境变量或 MCP 配置，不进仓库。
