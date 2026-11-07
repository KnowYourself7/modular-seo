# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 这是什么

一个 Claude Code 插件仓库：用 skill 把"写一篇 SEO 博客"拆成固定模块，每个模块读上一张卡、写下一张卡。没有应用代码，没有构建步骤。仓库内容是 Markdown 规则文件加三个确定性脚本。所有文档、卡片、注释用简体中文，代码和路径保持原样。

## 常用命令

脚本都带 `--help`，字段、退出码、打分权重只写在脚本里，改规则先改脚本再改文档。

```bash
# 开工前检查客户配置、客户卡和环境，退出码 0 过 / 1 有降级 / 3 停
skills/checking-seo-setup/scripts/check_setup.sh --client-dir <客户库> --out <客户库>/检查单.md

# 取 SERP 和扩词。--location-code、--language-code、--device 按 <客户库>/客户配置.md 传，默认是美国英语 desktop

# 返回原样落盘。需要 DATAFORSEO_LOGIN、DATAFORSEO_PASSWORD（在各项目 MCP 配置里）
skills/writing-seo-articles/scripts/fetch_serp.sh --keyword "<kw>" --out articles/<slug>/00-serp.json --client-domain <域名>
skills/writing-seo-articles/scripts/fetch_serp.sh --summarize articles/<slug>/00-serp.json --client-domain <域名>   # 离线重打摘要表和前 10 名表
skills/writing-seo-articles/scripts/fetch_keywords.sh --keyword "<kw>" --kind suggestions --out articles/<slug>/00-keywords-suggestions.json
skills/writing-seo-articles/scripts/fetch_keywords.sh --keyword "<kw>" --kind related --out articles/<slug>/00-keywords-related.json

# 取一个增益位置的二手材料，写 JSON 和材料 Markdown。需要 PERPLEXITY_API_KEY（Perplexity Agent API）
skills/writing-seo-articles/scripts/fetch_research.sh --question "<问题>" --out <行业库>/知识卡/材料/<主题>.json --exclude "<域名,域名>"
skills/writing-seo-articles/scripts/fetch_research.sh --summarize <行业库>/知识卡/材料/<主题>.json --out-md <行业库>/知识卡/材料/<主题>.md   # 离线重写材料

# 抓一篇竞对正文，存成带 frontmatter 的 Markdown。需要 jq、curl 和 FIRECRAWL_API_KEY
export FIRECRAWL_API_KEY=...   # 密钥在各项目的 MCP 配置里，不在本仓库
skills/writing-seo-articles/scripts/fetch_competitor.sh --url "<url>" --rank 3 --out-dir articles/<slug>/00-competitors

# 把三份 DataForSEO JSON 抽成话题原料表。先 --missing 列出没搜索量的词，补量后再带 --overview 出表
skills/writing-seo-articles/scripts/extract_demand_sources.sh --serp articles/<slug>/00-serp.json \
  --suggestions articles/<slug>/00-keywords-suggestions.json --related articles/<slug>/00-keywords-related.json \
  --missing > articles/<slug>/00-keywords-missing.txt
skills/writing-seo-articles/scripts/fetch_keywords.sh --kind overview --keywords-file articles/<slug>/00-keywords-missing.txt \
  --out articles/<slug>/00-keywords-overview.json
skills/writing-seo-articles/scripts/extract_demand_sources.sh --serp articles/<slug>/00-serp.json \
  --suggestions articles/<slug>/00-keywords-suggestions.json --related articles/<slug>/00-keywords-related.json \
  --overview articles/<slug>/00-keywords-overview.json

# 知识卡：找（两个库一起查）、校验一张卡、重新生成 index。不联网
python3 skills/writing-seo-articles/scripts/cards.py find --industry <行业库> --client <客户库> --entity "<实体>"
python3 skills/writing-seo-articles/scripts/cards.py check <行业库>/知识卡/K0*.md
python3 skills/writing-seo-articles/scripts/cards.py index <行业库>

# 合并阅读单，输出覆盖矩阵和缺口分
python3 skills/writing-seo-articles/scripts/score_gaps.py --facets articles/<slug>/02-话题卡.md \
  --readings articles/<slug>/03-readings/*.md

# 改完脚本后跑测试和静态检查。首次先 python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest tests/ -v
shellcheck skills/*/scripts/*.sh
```

文章产物写在 `articles/<slug>/`，slug 是 primary keyword 全小写、空格换连字符。该目录属于使用者的工作区，不在本仓库里。

## 结构：三层，一条卡片链

四个 skill：`onboarding-seo-client` 新客户初始化，建客户库（一手资料：客户配置、六张客户卡、客户知识卡目录）和行业库（二手资料：知识卡），一客户一次，客户配置写好锁定；`checking-seo-setup` 开工前检查客户配置、客户卡和环境，只查不生成；`planning-seo-topics` 把产品线变成选题矩阵；`writing-seo-articles` 把一个 primary keyword 变成可发布的文章。最后一个是主体，分八个模块：

定位 → 扩题 → 聚焦 → 增益规划 → 大纲 → 写作 → 检查与冻结 → 发布与核验

没有单独的取数模块：定位第一步取 SERP，扩题第一步取扩词，聚焦第一步抓竞对正文，增益规划第三步取二手材料。三份数据都由脚本直连 API 落盘，没有 MCP 代取和用户手贴的降级；密钥缺失由 checking-seo-setup 拦下（退出码 3）。定位的输入是 primary keyword、买家画像、落地页；市场和客户域名只从客户配置读，写文章时不问不改。

三层分工：

- `skills/<name>/SKILL.md`：只写规则和步骤，不写原因。每个模块固定四节：输入、步骤、输出、完成标准。
- `agents/*.md`：被 SKILL.md 派出的子代理。`competitor-reader` 一篇竞对一个实例，`draft-reviewer` 给草稿评客观项和主观项，两者只读；`draft-writer` 写草稿和图，只写 `06-草稿.md` 和 `images/`。它们看不到主线程上下文，任务文本只给文件路径。
- `scripts/`：能用规则判断的事不交给模型。模型读脚本输出，不手翻 JSON、不通读竞对正文。
- `skills/<name>/references/`：只在某一步用的查表材料，SKILL.md 在那一步写一句"读 `references/<文件>`"，不复述内容。目前有 `writing-seo-articles/references/格式标准表.md`（定位第四步）、`references/组件表.md`（聚焦第 6 步）、`references/增益方向表.md`（增益规划第 1 步）、`references/取材规则.md`（增益规划第 4、5 步）、`references/补法阶梯表.md`（增益规划第 6 步）。

卡片链的核心约束：事实卡只记事实，决策卡只记决定，事实只往后读。定位卡是基准，确认后只按"校准"规则改，一篇文章最多改一次。两个人工确认点在定位和增益规划之后，skill 必须停下等用户。

## 跨文件的隐含契约

改一处要同时改另一处：

- `agents/competitor-reader.md` 的阅读单格式被 `score_gaps.py` 解析。第 4 列"充分靠什么"被汇总成覆盖矩阵"对标标准"节。表格第一列必须逐字等于 `02-话题卡.md` 的话题名称，覆盖值只能是 充分 / 薄弱 / 未覆盖 / 偏离，评级表必须在第一个二级标题之前，"## 定位冲突" 这个标题被脚本按名查找。
- 话题卡 `02-话题卡.md` 是全链唯一的话题表：扩题填前四列，聚焦填后三列并追加行。`score_gaps.py` 按位置读前三列（话题、来源、搜索量），来源含"竞对共有"的行跳过；所以新列只能加在后面，"竞对共有"四个字不能改。类型名共识、焦点、覆盖在脚本、话题卡模板、评审定义里三处一致。
- 客观项、主观六条、两条通过线只在 `agents/draft-reviewer.md` 里定义，SKILL.md 检查与冻结节和 `templates/评分单.md` 不重复写。评审读结论行"通过 / 不通过"驱动修改轮次。
- `agents/draft-writer.md` 的增益标记 `<!-- 增益：位置表第 N 行 -->` 被检查与冻结用 grep 计数，格式改了两处同改。
- `agents/competitor-reader.md` 的"结构元素"节五个固定项和 `references/组件表.md` 表 B 前五行一一对应，加项两处同加。
- 六张客户卡（客户信息卡、产品卡、买家卡、已有内容卡、作者卡、语气卡）和知识卡 index 的模板在 `onboarding-seo-client/templates/`，文件名被 `check_setup.sh` 逐个检查，加卡或改名两处同改；由 onboarding 复制进客户库和行业库，两个库都有 `知识卡/index.md`；writing-seo-articles 只读、只往两个库追加知识卡，不建库。`作者卡.md` 的"作者页 URL"字段对应评分单"署名指向作者页"一项。
- 知识卡两个库都有，格式一样：行业库 `K<NNN>`（路径在客户配置"行业库"，同行业共用），客户库 `F<NNN>`（客户一手，只给这个客户用）。头部是 YAML，键名和取值被 `scripts/cards.py` 读、校验、编目：改键名、`claim_type`、`status` 的取值要同时改 `cards.py`、`templates/知识卡.md`、`docs/知识卡说明.md`。`index.md` 由 `cards.py index` 生成，手改会被覆盖。编号取该库 index 最大值加一，增益卡位置表依据列按编号引用。
- `onboarding-seo-client/templates/客户配置.md` 的 `- 字段：值` 行被 `check_setup.sh` 按字段名解析，`location_code`、`language_code`、`device` 三个名字和 `fetch_serp.sh`、`fetch_keywords.sh` 的参数一一对应，`行业库` 是知识卡路径。改字段名三处同改。
- `templates/*.md` 每张卡对应 SKILL.md 卡片链表里的一行。新增一张卡要同时加模板、加表行、在对应模块的输出节写路径。
- 卡上没有"待补"节。缺的信息、疑问、风险、偏离规则的做法都记 `articles/<slug>/待补.md`（模板 `templates/待补.md`），每行标"谁要看"；SKILL.md 里"记进待补表"的地方都指它。`templates/competitors-index.md`、`templates/待补.md` 是目录和记录文件，不进卡片链表。
- `fetch_competitor.sh` 的 frontmatter 字段和退出码只在脚本 `--help` 里定义，SKILL.md 只写"见 `--help`"。
- 外部数据来源固定：DataForSEO API 取 SERP 和扩词，Firecrawl API 取正文，Perplexity Agent API 取二手材料，全部走 `scripts/` 里的脚本落盘，拿不到就停下让用户修环境。新增数据源先写脚本，不让模型经 MCP 代取、不让用户手贴。

## 文档分工

- `docs/规则依据.md`：skill 里每条 SEO 规则的出处。skill 文件只写规则，原因放这里。
- `docs/JTBD理论说明.md`、`docs/AI注意力机制笔记.md`：定位模块用任务句不用人群画像、skill 文件为什么要短，这两个决定的依据。
- `docs/知识库说明.md`：客户库和行业库各放什么、为什么分两个、哪个 skill 的哪一步用到。`docs/知识卡说明.md`：知识卡的字段、每个字段为什么在、怎么嵌进增益规划。两篇各讲一件事。
- `docs/research/`：联网调研的记录，带出处。现有一篇 SEO 和内容圈怎么组织写作知识库。
- `docs/roadmap.md`：八阶段路线图和缺口清单。当前策略是先用最小版本写完 3 篇真实文章，再按卡住的地方挑阶段做。
- `docs/博客写作工作流.md`、`docs/选题工作流.md`：早期思路稿，内容已迁入两个 SKILL.md，有冲突以 SKILL.md 为准。

## 写 skill 的约定

- 单个 skill 文件只写规则，不写原因，不写"因为 Google 说"。原因进 `docs/`。
- 用词表在 SKILL.md "用词" 节。新概念先加进用词表再在正文用，同一个东西不换叫法。
- 格式缓存表（定位的"必须做到 / 不能写成"在 `references/格式标准表.md`、增益规划的"有效 / 越界增益"在 `references/增益方向表.md`）是查表用的答案缓存，不是穷举。加一行要能从各自的"问"推导出来；两张表的格式名是同一套八种，加格式两处同加。
- 决策卡之间只抄名字做键，不抄另一张卡已有的值；要看值回那张卡。brief 把几张卡全文拼在一起，抄一次写手就多看一遍。
- 不写会过期的时间条件句。规则变了直接改，旧做法进"旧做法"小节。

## 仓库规范

- 提交信息用 Conventional Commits，例如 `feat(writing): add 组件卡 card`。分支名 `type/short-name`。
- 版本号用 SemVer，变更记在 CHANGELOG.md（Keep a Changelog 格式）。
- `.gitignore` 排除 `.env` 和 `.DS_Store`。密钥一律走环境变量或 MCP 配置，不进仓库。
