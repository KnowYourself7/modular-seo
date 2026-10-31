# 路线图：从工作流文档到工业级 SEO 写作 Skill

日期：2026-10-29
起点：`自建博客工作流.md`（7 个模块的思路文档，还没有任何 Skill 文件）
终点：一个可安装、可测试、有版本号、能持续维护的 Claude Skill（以插件形式发布）

当前状态：先走最小可用版本。`skills/writing-seo-articles/SKILL.md` 已能跑通全流程。用它写完 3 篇真实文章后，按实际卡住的地方，从下面挑阶段去做，不必全做。

## 总览：8 个阶段，32 步

| 阶段 | 目标 | 步数 | 完成标志 |
|---|---|---|---|
| 0 地基 | 仓库像一个正经项目 | 3 | README、CHANGELOG、目录结构就位 |
| 1 评测先行 | 先知道"不用 Skill 时 AI 错在哪" | 4 | `evals/` 里有 ≥3 个测试题和基线结果 |
| 2 定合同 | 每个模块的输入输出变成固定模板 | 4 | 每张卡片都有字段模板和完成条件 |
| 3 补流程缺口 | 工作流本身没有漏洞 | 5 | 证据、写作、披露、内链、回看都有归属 |
| 4 搭 Skill | 把文档变成 Claude 能执行的 Skill | 5 | `SKILL.md` < 500 行，能跑完一篇 |
| 5 脚本化检查 | 能机器判断的，不交给 AI 判断 | 4 | 3 个检查脚本 + 单元测试通过 |
| 6 评测迭代 | 用数据证明 Skill 比不用好 | 4 | 评测分数高于基线，多模型通过 |
| 7 发布维护 | 别人能装、规则能更新 | 3 | 打 tag 发布 v1.0.0 |

顺序依据：Anthropic 官方要求"先建评测，再写大量文档"，所以阶段 1 在阶段 4 之前。

---

## 现有文档的 5 个缺口（阶段 3 要补的就是这些）

1. 证据卡没人生产。模块六的主观评分要"拿着证据卡"，但模块一到五没有任何一步产出证据卡。
2. 写作模块太薄。模块五只有两句话，没规定引用怎么标、数字从哪来、段落怎么验收。
3. 发布后没有闭环。模块七只写了"4 周后回看"，没有衡量指标、没有"内容衰退后怎么更新"。
4. 数据来源没定。搜索量、PAA、相关搜索、SERP 前 5 名从哪拿，拿不到怎么办，都没写。
5. 引用的文件不在仓库里。文档提到 `自建工作流-SEO最佳实践评估.md` 和 `自建博客工作流.v1-2026-10-29.md`，仓库里没有。

---

## 阶段 0：地基（3 步）

### 0.1 定目录结构

做法：按下面的结构建目录。Skill 放在 `skills/` 下，是 Claude Code 插件的标准位置。

```
modular-seo/
├── README.md                 # 这是什么、怎么装、怎么用
├── CHANGELOG.md              # 每个版本改了什么
├── LICENSE
├── .claude-plugin/
│   └── plugin.json           # 阶段 7 再建
├── docs/
│   ├── roadmap.md            # 本文件
│   └── workflow-design.md    # 由 自建博客工作流.md 迁移来，记录设计思路
├── skills/
│   └── writing-seo-articles/
│       ├── SKILL.md          # 总控：流程 + 清单，< 500 行
│       ├── references/       # 每个模块一个文件，按需加载
│       ├── templates/        # 卡片模板
│       └── scripts/          # 确定性检查脚本
├── evals/
│   ├── evals.json
│   └── fixtures/
└── tests/                    # 脚本的单元测试
```

完成标准：目录建好，空文件夹放 `.gitkeep`（git 不跟踪空文件夹，这个空文件让它被跟踪）。

### 0.2 写 README、CHANGELOG、LICENSE

做法：
- README 写三件事：解决什么问题、怎么安装、一个最短使用例子。
- CHANGELOG 按 Keep a Changelog 格式，先写 `## [Unreleased]`。
- 版本号用语义化版本 SemVer（`主版本.次版本.修订号`，改坏兼容才升主版本）。

### 0.3 迁移思路文档，补齐缺失文件

做法：
- 用 `git mv` 把 `自建博客工作流.md` 移到 `docs/workflow-design.md`，保留历史。
- 找回或删除对"评估文档"和"v1 文档"的引用。旧版本交给 git 历史保存，不再手动存 `.v1` 副本。

提交规范：分支名 `chore/repo-scaffold`，提交信息用 Conventional Commits，例如 `chore: scaffold repository structure`。

---

## 阶段 1：评测先行（4 步）

### 1.1 选 3–5 个真实测试题

做法：每题 = 一个产品线 + 一个关键词 + 一种文章类型。题目要覆盖不同情况：

| 题号 | 旅程阶段 | 文章类型 | 为什么选它 |
|---|---|---|---|
| E1 | 认知 | 问题解释类 | 测定位是否偏浅 |
| E2 | 考虑 | 方案对比类 | 测能不能给出明确立场 |
| E3 | 转化 | 教程类 | 测步骤是否可执行 |
| E4 | 任意 | 搜索量拿不到 | 测"待验证"降级规则 |
| E5 | 任意 | 站内已有同题 | 测会不会拒绝重复写 |

### 1.2 跑基线

做法：不加载 Skill，只给 Claude 关键词，让它写完一篇。逐题记录具体失败，例如"编造了'我们测过'""没有 Meta Description""H2 偏离搜索意图"。

完成标准：`evals/baseline/` 下每题一份失败记录。

### 1.3 写评分标准（rubric）

做法：直接复用模块六的两张评分单，每一项写成"可判断对错的一句话"。例如：

- 差：开头吸引人
- 好：第一段 3 句内直接回答 primary keyword 对应的问题

### 1.4 存成 evals.json

格式按 Anthropic 官方示例：

```json
{
  "skills": ["writing-seo-articles"],
  "query": "为产品线 X 写一篇关于 'how to choose Y' 的博客",
  "files": ["evals/fixtures/e2-client-facts.md"],
  "expected_behavior": [
    "产出差异方案卡，且给出一个明确立场",
    "正文没有追溯不到作者卡或客户事实卡的第一人称经历",
    "元信息合同六项齐全"
  ]
}
```

---

## 阶段 2：定合同（4 步）

"合同"指模块之间交接的固定格式：上一步必须交什么，下一步才能开工。

### 2.1 每张卡片一个模板

做法：在 `templates/` 下为每张卡建模板，用 YAML frontmatter 放必填字段（frontmatter 是 Markdown 文件开头 `---` 包住的那段结构化数据，脚本能读）。

需要的模板：选题矩阵、定位卡、客户需求面卡、竞对 gap 卡、差异方案卡、证据卡（新增）、真实作者卡、语气卡、客户事实卡、大纲、元信息合同、评分单、发布核验单、回看报告（新增）。

### 2.2 每个模块写一张"输入 / 输出 / 完成条件"表

例子（模块二·定位）：

| 输入 | 输出 | 完成条件 |
|---|---|---|
| primary keyword | 定位卡 | 受众、旅程阶段、要解决的问题、内容深度四个字段都非空 |

### 2.3 定文章工作目录和状态文件

做法：每篇文章一个文件夹，文件按顺序编号，再加一个状态文件。中断后能从断点继续。

```
articles/<slug>/
├── state.json          # 当前模块、四状态（已冻结/已发布/公开页核验/已收录）
├── 01-topic.md
├── 02-positioning.md
├── 02-demand-facets.md
├── 02-competitor-gaps.md
├── 02-differentiation.md
├── 02-evidence.md
├── 03-context.md
├── 04-outline.md
├── 04-meta-contract.md
├── 05-draft.md
├── 06-scorecard.md
├── 06-frozen.md
├── 07-publish-check.md
└── 08-review-YYYY-MM-DD.md
```

### 2.4 设 3 个人工确认关卡

做法：这 3 处 Skill 必须停下来等你确认，不能自动往下跑。

1. 选题矩阵出来后：选哪个题由业务决定。
2. 差异方案卡出来后：立场错了，后面全白写。
3. 冻结稿出来后：发布前最后一道人审。

依据：Google 的有用内容指南要求内容"由懂行的人写或审"。

---

## 阶段 3：补流程缺口（5 步）

### 3.1 新增"证据"步骤（放在模块二末尾）

做法：差异方案卡里的每个核心论点，配一条证据：来源 URL、客户一手资料、或标"观点，无外部证据"。产出证据卡。模块五写作时，数字和事实只能来自证据卡。

依据：Google 自查问题之一是"有没有容易查证的事实错误"。

### 3.2 细化模块五写作

做法：给每段写作加 4 条验收规则：
- 这一段对应大纲哪个 H2、支撑哪个论点。
- 段内每个数字、事实，标注它来自证据卡第几条。
- 第一人称经历必须能追溯到作者卡或客户事实卡（现有规则，移到这里执行）。
- 写完一段，对照定位卡检查是否跑题，再写下一段。

### 3.3 加 AI 使用说明与作者署名检查

做法：在元信息合同里加一行"内容生产说明"：如果读者可能好奇这篇怎么写出来的，就在页面写明 AI 起了什么作用、谁审过。

依据：Google 2026-10-05 更新的有用内容指南，"How"部分要求在读者可能好奇时披露自动化或 AI 的使用，并说明原因和作用。

### 3.4 把内链规划提前到大纲

做法：模块四大纲阶段就列出：本文要链出到哪些站内页（支柱页、商业页），哪些已有页面要链回本文。模块七只负责执行和核验。

### 3.5 新增模块八：衡量与更新

做法：

| 时间 | 动作 | 看什么 |
|---|---|---|
| 发布前 | 记录基线 | 该 URL 无数据；同 cluster 其他页的展示、点击 |
| 第 4 周 | 第一次回看 | Search Console：是否收录、展示、点击、平均排名 |
| 第 12 周 | 第二次回看 | 同上，加 CTR（点击率）；有 AI 功能报告就一起看 |
| 每季度 | 衰退检查 | 近 3 个月对比去年同期，点击或展示明显下降的进更新队列 |

更新分两档：小改（更新数据、补 PAA、改标题）和重写（回到模块二重新调研）。更新后请求重新编入索引，并在更新日志里记下改了什么。

依据：各家做法的共同点是"更新前留基线、固定间隔看 Search Console、记录每次更新结果"。回看间隔各家说法不一（2–12 周都有），这里取 4 周和 12 周作为起点，跑一段时间后按你的数据调整。

---

## 阶段 4：搭 Skill（5 步）

### 4.1 写 SKILL.md 总控

做法：
- `name`：小写字母、数字、连字符，≤ 64 字符。官方推荐动名词形式，例如 `writing-seo-articles`。
- `description`：第三人称，写清"做什么 + 什么时候用"，带上触发词（SEO、博客、关键词、选题、大纲）。≤ 1024 字符。
- 正文只放：8 个模块的流程、一份可勾选的进度清单、每个模块该读哪个 reference 文件。
- 正文 < 500 行。

清单示例（Claude 会复制到回复里逐项打勾）：

```
SEO 文章进度：
- [ ] 模块一 选题 → 等用户确认选题
- [ ] 模块二 调研 → 等用户确认差异方案
- [ ] 模块三 配置
- [ ] 模块四 大纲 + 元信息合同
- [ ] 模块五 分段写作
- [ ] 模块六 评分 → 修 → 冻结 → 等用户确认
- [ ] 模块七 发布与核验
- [ ] 模块八 安排回看
```

### 4.2 每个模块拆成一个 reference 文件

做法：`references/01-topic-selection.md` 到 `references/08-measure-and-refresh.md`。规则：
- 只从 `SKILL.md` 链过去，不在 reference 里再链别的 reference（官方说嵌套引用会导致 Claude 只读一部分）。
- 超过 100 行的文件，开头加目录。
- 12 类文章模板放 `references/article-types.md`，一类一节。

### 4.3 写 templates

做法：把阶段 2.1 的模板放进 `templates/`，`SKILL.md` 里写清"复制哪个模板、填完放到哪"。

### 4.4 用子代理隔离评审

做法：模块六的主观评分用独立子代理跑，它只拿到定位卡、证据卡、作者卡和冻结稿，看不到写作过程，避免"自己给自己打高分"。竞对分析的 5 篇文章也可以并行交给子代理读，主流程只收结论。

Claude Code 的做法：在单独的 skill 里设 `context: fork`，或者定义一个自定义 subagent。

### 4.5 定数据来源和降级规则

做法：每种数据写"首选来源 → 备选 → 拿不到时怎么标"：

| 数据 | 首选 | 备选 | 拿不到 |
|---|---|---|---|
| 搜索量 | 关键词 API（如 DataForSEO） | 用户粘贴工具导出 | 标"待验证"，不填 0 |
| PAA / 相关搜索 | SERP API | WebSearch 实时抓取 | 标"未取到"，只用竞对标题推断 |
| 前 5 名竞对 | SERP API | WebSearch | 不能跳过，停下问用户 |
| 收录与表现 | Search Console API | 用户截图 | 写"未查" |

---

## 阶段 5：脚本化检查（4 步）

原则：能用规则判断对错的，写成脚本。需要判断力的，才交给 AI。

依据：官方建议"确定性操作优先用脚本"。脚本比 AI 现写的代码更可靠，也更省 token。

### 5.1 `scripts/validate_cards.py`

检查每张卡的必填字段都在、不为空。报错要具体，例如：`02-positioning.md 缺少字段 journey_stage，可选值：认知/考虑/转化/留存`。

### 5.2 `scripts/check_onpage.py`

输入冻结稿和元信息合同，检查：title 含 primary keyword、H1 只有一个、Meta Description 非空、每张图有 alt、日期存在、站内链接和外链数量、第一段是否直接回答问题（只查长度和关键词出现，不判断好坏）。

### 5.3 `scripts/check_live_url.py`

输入公开 URL，检查：HTTP 200、无 `noindex`、robots.txt 没挡、canonical 指向自己、title 和 Meta Description 等于合同。这就是模块七第 2 步的自动化版本。

### 5.4 给脚本写单元测试

做法：用 pytest（Python 最常用的测试框架），每个脚本至少测一个"通过"例子和一个"失败"例子。放在 `tests/`。

---

## 阶段 6：评测迭代（4 步）

### 6.1 跑评测，对比基线

做法：加载 Skill 后重跑阶段 1 的全部题目，按 rubric 打分，和基线逐项比较。哪项没变好，就改对应的 reference 文件，再跑。

### 6.2 多模型测试

做法：Haiku、Sonnet、Opus 各跑一遍。官方说法：对 Opus 够用的说明，Haiku 可能需要更多细节。

### 6.3 真实使用 + 观察（Claude A / Claude B 方法）

做法：一个 Claude 会话负责改 Skill（A），另一个全新会话加载 Skill 写真实文章（B）。观察 B 卡在哪、跳过了什么、读了哪些文件，把问题带回 A 修改。

### 6.4 触发测试

做法：准备 10 句"应该触发"和 10 句"不该触发"的请求，检查 description 写得准不准。例如"帮我写篇博客"应触发，"帮我改 README"不该触发。

---

## 阶段 7：发布维护（3 步）

### 7.1 打包成插件

做法：建 `.claude-plugin/plugin.json`，写名称、版本、描述。别人用 `/plugin` 安装后，用 `/<插件名>:writing-seo-articles` 调用。

### 7.2 发版

做法：更新 CHANGELOG，把 `[Unreleased]` 改成 `[1.0.0] - 日期`，打 git tag `v1.0.0`。

### 7.3 规则维护

做法：每季度看一次 Google Search Central 的"文档更新"页，有变化就更新对应 reference 文件，并在 CHANGELOG 记录。Skill 里不写"2026 年之前用 A，之后用 B"这类会过期的话，旧规则放进"旧做法"小节。

---

## 依据

Skill 工程：
- [Skill authoring best practices（Anthropic 官方）](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)：500 行上限、name/description 规则、引用一层深、评测先行、≥3 个评测、多模型测试、脚本优先、清单与反馈循环。
- [Extend Claude with skills（Claude Code 官方）](https://code.claude.com/docs/en/skills)：目录位置、frontmatter 字段、`context: fork`、插件分发。
- [Equipping agents for the real world with Agent Skills（Anthropic 工程博客）](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills)：渐进式加载的设计思路。

SEO 规则：
- [Creating helpful, reliable, people-first content（Google，2026-10-05 更新）](https://developers.google.com/search/docs/fundamentals/creating-helpful-content)：自查问题、Who/How/Why、署名与 AI 披露。
- [Using generative AI content（Google）](https://developers.google.com/search/docs/fundamentals/using-gen-ai-content)：AI 内容同样要符合 Search Essentials 和反垃圾政策。
- [Optimizing for generative AI features on Google Search（Google，2026-05）](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)：AI 搜索仍基于常规 SEO；不需要 llms.txt、专用标记或内容切块。
- [AI features and your website（Google）](https://developers.google.com/search/docs/appearance/ai-features)：进入 AI 概览的条件是已收录且可显示摘要。
- [Search Generative AI performance reports（Google，2026-06）](https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports)：Search Console 新增 AI 功能表现报告，先对部分站点开放。

内容更新（多为厂商博客，只取共同做法，具体天数不作定论）：
- [Content Decay: 8-Step Refresh（Superblog）](https://superblog.ai/blog/content-decay-refresh-old-posts/)
- [Content Refresh Strategy（SEOJuice）](https://seojuice.com/blog/content-refresh-strategy-for-seo/)
- [How to build editorial workflows for SEO teams（Hashmeta）](https://hashmeta.com/blog/how-to-build-editorial-workflows-for-seo-teams-a-complete-framework)
