# 调研：SEO 和内容圈怎么组织写作用的知识库

- 日期：2026-11-06
- 目的：给"行业库上 WeKnora"之前定知识卡的格式，先看业界和 Reddit 实际怎么做
- 方法：WebSearch 和 Exa 各查若干轮，读工具文档、实操文章、Reddit 原帖。厂商文章带推销成分，数字不采信；没查到的在文末列出

## 结论先行

1. 业界的写作知识库分两类，一类放**客户和品牌是谁**，一类放**可引用的事实和证据**。前者几乎人人都有，后者只有做得深的团队有。
2. 事实库的条目是"一条声明一条记录"，字段围绕三件事：这句话是什么、凭什么、到什么时候为止。没有人用"实体：属性"当键。
3. 真源几乎都是纯文本文件或 Notion 页面，检索层是派生的。小规模的团队根本不上 RAG。
4. 最常被强调的不是检索技术，而是四条纪律：不要堆文档、条目分类型、AI 写的先进暂存区、定期清陈旧条目。

## 一、库里放什么

### 第一类：客户和品牌知识

| 来源 | 放了什么 |
|---|---|
| AirOps Brand Kit | 七个维度：Foundations、Audiences、Content Types、Product Lines、Writing Rules、Regions、Competitors。另有 Knowledge Base 放产品规格、历史内容和研究、客户数据 |
| Jasper Knowledge | 产品单页、销售材料、竞品定位、FAQ、案例、价格表；Brand Voice 和 Style Guide 分开 |
| r/agency 一家 SEO 代理（2026-06） | Google Drive 里一个客户一个知识库：公司信息、产品和服务、ICP、站上每个重要页面和什么时候链它、品牌语气、一堆要模仿的旧文。"不求一开始完美，持续往里加" |
| Skill.re 课程 | 六根柱子：品牌语气、产品和服务、人群画像、表现数据、行业和竞品、编辑标准和合规 |

对应我们的客户库：客户信息卡、产品卡、买家卡、已有内容卡、作者卡、语气卡。

### 第二类：事实和证据库

| 来源 | 一条记录有什么 |
|---|---|
| Suiko（2026-10） | 一句话的事实、来源、核对日期、复查日期、负责人。一个事实一个文本文件，放文件夹里用 Git 跟踪。15 到 40 条起步 |
| Paper Eagle（2026-10） | 九个纯文本文件：index、facts、positions、evidence、examples、language、offer、do-not-say、voice。每条六个字段：id、类型、负责人、来源、复查截止日、发布许可 |
| usevisuals 证据库 | 批准的措辞、来源 URL 或内部记录、来源负责人、核对日期、适用范围、在来源里的确切位置、允许的用途、必须的署名、触发复查的条件 |
| LSEO source library | 五问：声明是什么、谁说的、什么时候、原始 URL 或文件在哪、内容团队能怎么用。另加复核人、最后复核日、复核触发条件 |
| Trakkr | 分 Sources 和 Facts。Sources 是整份文档，切段按语义搜；Facts 是手工录入并核对过的单条数据、引语、方法，按主题匹配后整条交给写手 |
| Chief Content Marketer（2026-10） | 五个部件加一个定期任务：来源登记表、入库流程、答案大小的单元、元数据、检索契约、保鲜任务 |

对应我们的知识卡和一手资料卡。

## 二、怎么组织

### 1. 真源是文件，检索层是派生的

- Preston Chin："库是派生的，不是权威。frontmatter 就是 API"。源内容留在原处，库随时可以重灌。
- r/Rag（2026-09）：源档案不可变，librarian 维护派生层；"模型提议，管道校验后写入"；替代，不删除。
- agentic-seo-skills：`brain/` 是作者知识，`sources/` 是不可变的原始证据，`log.md` 只追加。
- r/ClaudeCode（2026-03）：Obsidian 加 git，"试过 Notion 又回来了"，理由是 agent 读本地文件零延迟。

### 2. 条目要分类型，事实和观点分开

- Paper Eagle：facts、positions、evidence 分文件，"一个文档夹告诉模型说过什么，一个分了类型的库告诉它什么是真的、什么只是相信的、什么过期了、什么不能外传"。
- ai-content-kb：`raw/` 是自己的判断，`sources/` 是外部声明，`products/` 是已发布的，`wiki/` 必须引用原件，AI 没审过的进 `.kb/staging/`。
- LSEO：证据分级，一手数据和原始文档压过出版商和 AI 的摘要；没核实的专家引语标"评论"不标"事实"。

### 3. 小而自足，不堆文档

- Skill.re：500 到 3000 词一个模块，"一份过期文档会污染整个检索"；顶部元数据块：标题、负责人、最后更新、状态、标签、相关文档；交叉引用用稳定 ID。
- Chief Content Marketer：一段要能独立回答一个问题，200 到 500 token。
- Paper Eagle 引 2023 年的研究：塞进无关上下文，模型表现明显下降。
- r/ChatGPTPro 两个案例：18 份文档的库照样编价格；另一位把内容拆成 350 篇带分类的短文、每篇自带上下文之后才准。

### 4. 存"不能说的"

- Chief Content Marketer："把退役的声明、不做的竞品比较、不能发的数字连同原因都存进去。模型能检索到'我们不再说 X，因为 Y'，就不会重新造出 X。"
- Paper Eagle 的 do-not-say 文件。

### 5. 检索：先过滤再搜；规模小就不搜

- 元数据过滤在前、语义相似在后（r/Rag 2026-02；Chief Content Marketer："过滤是防止 2023 年的企业数据落进 2026 年的小客户文章的办法"）。
- 纯语义检索查不准确切字符串和数字，要混合检索（r/Rag 多帖）。
- 很多实操者不上 RAG：r/ProductManagement 一位说"大多数场景 RAG 是过度设计，结构好的项目提示加参考文档就够"；代理商那位直接把 Google Drive 接给 Claude。

### 6. 用在写作流程的哪两处

- 写之前：brief 阶段列出文章要做的声明，从库里取对应事实（Suiko、usevisuals）。
- 写之后：草稿里每条可核实的声明和库对一遍，只答三种：一致、矛盾、库里没有。库里没有的不许模型自己判断，提给人决定入不入库（Suiko）。
- 事实变了，列出引用过它的页面，就是要更新的清单（Suiko）。

### 7. 保鲜

- 每条带核对日期和复查日期，有负责人；没人管的来源默认会过期（LSEO、Suiko）。
- 每周清一次：孤儿条目、重复条目、过期条目（Chief Content Marketer、manual-focus）。
- 引用时把日期亮出来，用户看不到年龄就不信（r/LangChain 2026-04）。

## 三、Reddit 上的实际做法

| 谁 | 做法 |
|---|---|
| r/copywriting、r/freelanceWriters | Airtable 两张表：资源表和数据点表，按主题和子主题打标签。Notion：一个主题一页，一个素材一页带原文链接。Zotero 管文献 |
| r/agency SEO 代理 | 客户知识库放 Google Drive 直连 Claude；流程是研究意图、深度研究、带规则起草、对照历史反馈修订、逐条事实核查 |
| r/ClaudeCode | Obsidian 加 git；把"不变的原则"和"常改的规则"分开 |
| r/AIAgentsInAction | 三个文件夹：`raw/` 原始材料不动，`wiki/` 全由 agent 写，`outputs/` 放产出；一个 schema 文件约束结构，没有它 wiki 会漂 |
| r/Blogging 万篇文章的团队 | 靠给足上下文防幻觉；用 Perplexity 按主题抽研究要点；每篇一条专家引语 |
| r/Rag 多帖 | 陈旧索引最隐蔽；块太小丢上下文；元数据过滤比换模型管用 |

## 四、"实体-属性-值"在 SEO 圈指什么

是语义 SEO 的写作规划法：实体是核心话题，属性是子话题角度，值是要写到的事实，用来排主题地图和写 brief。它回答"该写什么"，不是存事实的格式。相关说法多出自工具厂商，"Google 用 EAV 理解实体"没有证据。上面查到的所有事实库，没有一个用"实体：属性"当查找键；检索靠主题标签、实体关联和语义搜索。

## 四之二、事实卡的字段，各家怎么设

没有统一的标准模板，各家字段不同，但核心重合。做得最成熟的是医药、医疗器械的合规圈（Veeva、Vodori 的 claims library），内容营销圈是近两年借过来的。

| 来源 | 字段 |
|---|---|
| usevisuals 证据卡 | 批准的声明、来源 URL 或内部记录、来源负责人、核对日期、适用范围（Scope）、相关方法或样本、在来源里的确切位置、允许的用途（Allowed uses）、必须的署名、过期或复查触发条件、置信度和未解决的局限。示例里另有一行"Do not use as" |
| Analyze AI 声明库 | 四个必填：声明的确切措辞、证据、谁批准的、哪天过期。一个可选："这条声明不能用在哪"。另有"声明和消息规则"块：附在声明上的条件，例如"这个数字只适用于 200 席以上的客户"，要挨着数字放 |
| Paper Eagle | 六个：id、类型、负责人、来源、复查截止日、发布许可 |
| Suiko | 一句话的事实、来源、核对日期、复查日期、负责人 |
| LSEO | 声明是什么、谁说的、什么时候、原始 URL 或文件、能怎么用、复核人、最后复核日、复核触发条件 |
| João Queirós | 声明、来源、日期、方法、样本、局限、批准的措辞、禁止的解读、复核负责人 |

"适用条件"对应业界的 Scope、局限、附在声明上的条件。"禁止推导"对应 Do not use as、禁止的解读、不能用在哪。usevisuals 的说法："适用范围和 do not use as 这两个字段，防止一个真实的事实变成一个误导的承诺。"

和业界的差别：多数把"不能用在哪"设为可选；我们要求两项都不能空。我们没有的字段：负责人和批准人、在来源里的确切位置、必须的署名、置信度。

## 五、对照我们的设计

| 业界做法 | 我们现在 | 差距 |
|---|---|---|
| 客户知识和事实证据分两类 | 客户库、行业库 | 一致 |
| 一条声明一条记录，文件为真源 | 知识卡一结论一卡，Markdown 文件 | 一致 |
| 声明、来源、核对日期 | 结论、来源、出处日期、核实日期 | 一致 |
| 复查日期 | 靠"一年、半年"的通用规则推 | 缺：每张卡自己写复查日期 |
| 适用范围、允许用途 | 适用条件、禁止推导 | 一致 |
| 条目分类型：事实、来源声称、观点、引语 | 没有类型字段 | 缺 |
| 负责人、人工批准 | 模型重抓核实；增益卡确认点问"依据是否可信" | 部分有 |
| AI 产出先进暂存区 | 材料是暂存，卡是核实后的 | 一致 |
| 存"不能说的" | 客户信息卡"不是"、合规口径；语气卡禁用表达 | 客户侧有，行业侧没有 |
| 写前取事实、写后逐条核对 | 增益规划取材；评审"出链"项 | 一致 |
| 事实变了能列出引用它的页面 | index"用过的文章" | 一致 |
| 按主题标签和语义检索 | 按"实体"在 index 里对字 | 要改：实体降为标题和标签 |
| 小规模不上 RAG | 11 张卡，读 index 就够 | WeKnora 是为将来的规模准备的 |

## 六、没查到的

- 没有对照实验证明事实库能提升排名或 AI 引用率。各家的说法是"减少编造、省重复研究"。
- 没查到 Writer.com Knowledge Graph、Surfer、Frase 的知识库内部结构。
- 没查到按行业共享、跨客户复用的事实库的公开案例。多数是一个品牌一个库。
- WeKnora 能否给条目挂自定义字段、检索时能否按标签过滤，README 没写，待装起来验证。

## 出处

工具文档
- AirOps Brand Kits：https://docs.airops.com/context/brand-kit ；Knowledge Bases：https://airops.com/platform/knowledge-bases
- Jasper Brand Voice：https://help.jasper.ai/hc/en-us/articles/18618693085339-Brand-Voice
- Trakkr Knowledge base：https://trakkr.ai/learn/docs/features/content/knowledge
- Tencent WeKnora：https://github.com/Tencent/WeKnora

实操文章
- Suiko，A content knowledge base with Claude Code（2026-10-20）：https://getsuiko.com/blog/knowledge-base-for-content/
- Paper Eagle，How to Build a Knowledge Base for AI Content（2026-10-28）：https://papereagleai.com/blog/posts/how-to-build-a-knowledge-base-for-ai-content.html
- Chief Content Marketer，Build a Content Knowledge Layer Your AI Can Trust（2026-10-26）：https://chiefcontentmarketer.com/content-knowledge-layer-ai/
- LSEO，Source Library for AEO：https://lseo.com/answer-engine-optimization-services/how-to-build-a-source-library-for-faster-aeo-production/
- usevisuals，Content evidence library：https://usevisuals.com/blog/content-evidence-library
- AI Content Marketing，AI Content Source Libraries（2026-05-23）：https://www.aicontent.marketing/ai-content-source-libraries-how-to-turn-customer-knowledge-into-scalable-editorial-evidence
- Wenlan，Source-Backed AI Knowledge Base（2026-06）：https://wenlan.app/learn/source-backed-wiki-pages-ai-work
- Preston Chin，Build Your Own Content Second Brain：https://www.prestonchin.co/blog/build-your-content-second-brain/
- Skill.re，Building and Managing Your AI Content Knowledge Base：https://skill.re/course/skill-re/marketing-l3/building-and-managing-your-ai-content-knowledge-base/
- manual-focus，Personal knowledge base：https://manual-focus.co.uk/lens/productivity/personal-knowledge-base/
- Holistic SEO，Entity Attribute Value：https://www.holisticseo.digital/seo-research-study/entity-attribute-value

开源项目
- agencia-conversion/agentic-seo-skills，docs/brain.md：https://github.com/agencia-conversion/agentic-seo-skills/blob/main/docs/brain.md
- mrbear1024/ai-content-kb：https://github.com/mrbear1024/ai-content-kb

Reddit
- r/agency，How we got AI to write client content that actually holds up（2026-06）：https://www.reddit.com/r/agency/comments/1tx6tv7/how_we_got_ai_to_write_client_content_that/
- r/Rag，Best practices for a long-lived, agent-managed RAG / Knowledge Base（2026-09）：https://www.reddit.com/r/Rag/comments/1whsnih/best_practices_for_a_longlived_agentmanaged_rag/
- r/Rag，failure modes（2026-06）：https://www.reddit.com/r/Rag/comments/1u5biop/wrote_up_the_failure_modes_that_kept_breaking_my/
- r/Rag，Semantic chunking + metadata filtering（2026-02）：https://www.reddit.com/r/Rag/comments/1r3mmxy/semantic_chunking_metadata_filtering_actually/
- r/LangChain，source citations and stale docs（2026-04）：https://www.reddit.com/r/LangChain/comments/1seoxk3/how_are_you_handling_source_citations_and_stale/
- r/ClaudeCode，stack to maintain Knowledge base（2026-03）：https://www.reddit.com/r/ClaudeCode/comments/1rkeye1/what_is_your_stack_to_maintain_knowledge_base_for/
- r/AIAgentsInAction，Karpathy's knowledge base（2026-05）：https://www.reddit.com/r/AIAgentsInAction/comments/1t2o3hc/karpathys_knowledge_base_that_maintains_itself/
- r/ProductManagement，project brain（2026-02）：https://www.reddit.com/r/ProductManagement/comments/1r9vcsk/how_are_you_creating_a_project_brain_with_ai_prds/
- r/ChatGPTPro，Stop hallucinations on knowledge base（2025-07）：https://www.reddit.com/r/ChatGPTPro/comments/1lxritb/stop_hallucinations_on_knowledge_base/
- r/Blogging，What we learned after writing 10,000 articles with LLMs（2025-04）：https://www.reddit.com/r/Blogging/comments/1jznlm7/what_we_learned_after_writing_10000_articles_with/
- r/copywriting，organized way to do research（2021）：https://www.reddit.com/r/copywriting/comments/pql53i/in_desperate_need_of_a_better_and_more_organized/
- r/freelanceWriters，track and collate sources（2020）：https://www.reddit.com/r/freelanceWriters/comments/kn0rua/do_you_use_anything_to_track_and_collate_sources/
- Analyze AI，How do I build a reusable library of approved claims and proof points（2026-07）：https://www.tryanalyze.ai/answers/how-do-i-build-a-reusable-library-of-approved-claims-and-proof-points
- João Queirós，AI content claim approval workflow：https://www.ai.joaoqueiros.com/blog/ai-content-claim-approval-workflow
- Veeva，The Value of a Claims Library in the AI Era：https://www.veeva.com/
