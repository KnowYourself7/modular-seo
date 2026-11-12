---
id: attention-budget
title: 注意力预算（模型读上下文的有限注意力）
summary: 文件越长、规则越多、位置越靠中间、干扰越相近，模型越容易漏读或读错；skill 写法的每条规矩都在替模型省预算
kind: principle
status: adopted
serves: null
source: 见文末"出处"，论文和厂商官方文档两档
applied_in:
  - 所有 SKILL.md 和 agents/*.md 的写法：短、只写规则、查表材料拆 references/
  - CLAUDE.md 写 skill 的约定
date: 2026-10-30
---
# AI 注意力机制笔记：skill 写法的依据

## 一句话

模型读上下文时有一个有限的"注意力预算"。文件越长、规则越多、位置越靠中间、干扰越相近，模型越容易漏读或读错。skill 写法的每条规矩，都是在替模型省预算、给它指位置。

## 八个现象

### 现象一：上下文越长，表现越差，哪怕任务很简单

证据：

- Chroma 2025 年 7 月的技术报告 Context Rot 测了 18 个模型，含 GPT-4.1、Claude 4、Gemini 2.5。
- 方法是固定任务难度，只增加输入长度。结果是输入越长越不可靠。
- 有一组实验只要求模型复述上下文后段出现过的一个词，长度上去以后模型开始答无关词、编词或不答。
- Anthropic 2025 年 9 月的文章 Effective context engineering for AI agents 把这叫注意力预算。
- 它提出的目标："找到让结果最可能正确的最小高信号 token 集合"。

推论。skill 文件每一行都在花预算。只写模型不知道的，解释放脚本注释，机械信息放 `--help`，单文件 500 词以内。这三条规矩的来源就是这里。

### 现象二：开头和结尾记得牢，中间丢

证据：

- Liu 等人 2023 年的论文 Lost in the Middle，发表于 TACL。
- 多文档问答实验里，相关信息放在开头或结尾时准确率最高，放在中间时明显下降，曲线呈 U 形。
- GPT-3.5、GPT-4、Claude 和多个开源模型都有这个现象。加大上下文窗口不解决问题。
- 2024 年的后续论文 Found in the Middle 把原因归到位置注意力偏差，并提出校准方法。

推论。最重要的规则放文件开头或紧挨着用它的地方，不放中段。brief 的"方向"字段放"要求"节第一行，并要求写作时每节开头先看它，是在利用这个效应。长文件里中段的规则要么删，要么在用到它的步骤里再指一次。

### 现象三：规则越多，遵守率越低，且偏向靠前的规则

证据。Distyl AI 2025 年 7 月的论文 How Many Instructions Can LLMs Follow at Once? 提出 IFScale 基准。

- 任务：让模型写一份报告，同时满足一张关键词指令表，表长从 10 条加到 500 条。
- 结果：20 个模型里最好的，在 500 条时准确率约 68%。
- 位置：模型更可靠地遵守靠前的指令，偏差随条数增大，到 150 至 200 条左右到顶。

推论。一个模块的规则和完成标准条数要少，排序要按重要性，最重要的放第一条。10 个模块各 5 条就是 50 条，所以 skill 用渐进加载，模型一次只读当前模块的那一节。合并进 SKILL.md 的单文件版本在拆分前要意识到这个代价。

### 现象四：否定指令比肯定指令弱，但不是无效

证据：

- arXiv 2026 年 1 月的预印本 Semantic Gravity Wells 发现否定指令确实能压低目标词的概率。
- 但在最终失败的样例里，这种压制比成功样例弱 4.4 倍。
- 作者指出绝大多数研究只看肯定指令，否定约束缺少系统研究。
- 网上流传的"否定指令遵守率 60% 到 80%，肯定指令 85% 到 95%"查不到来源，不能引用。

推论。规则默认写成肯定句，说"做什么"。否定句只用来画硬边界，用在肯定句说不清的地方。brief 里"必须做到"是主体，"不能写成"和"不写什么"是边界，两者并存，比例上肯定为主。这个结构不用改。

### 现象五：例子比规则更有力，例子会盖过规则

证据：

- Anthropic 的 Claude 4 最佳实践文档说模型会密切关注例子。
- 行为可能跟着例子走，即使书面规则说的是另一回事，所以例子要审。

推论。skill 里每个例子都是一条隐形规则。定位模块用 best standing desk 举例，模型会把"榜单带年份"当默认；差异模块用铸铁锅举例，模型会偏向"排查类"增益。例子要少而准，并且每个例子只示范它所在的那条规则。写新例子前先问：这个例子会不会被当成所有情况的模板。

### 现象六：说清目的比堆 MUST 有效

证据：

- 同一份 Claude 4 最佳实践文档建议给指令加上下文和动机。
- 它对比了光说"绝不用省略号"和解释为什么不能用的差别。
- skill-creator 也说"解释为什么重要，而不是堆 MUST"。

推论。这条和我们的"文档只写决定和规则、不写为什么"有张力。处理办法：规则本身一句话，目的只在模型会误判的地方加半句。例如"必须做到是入场券，不算增益"里，"不算增益"就是那半句目的，它防止模型把入场券写成卖点。不在每条规则后面都加原因。

### 现象七：长材料放前，指令放后，用标签分区，先引用再判断

证据，来自 Anthropic 的长上下文提示文档：

- 两万 token 以上的长输入放提示顶部，问题和指令放末尾，测试里最多提升 30%。
- 多份文档各自用标签包起来并标来源。
- 长文档任务先让模型引用相关原文，再执行任务，能穿过无关内容的噪音。

推论。突破口模块读竞对正文时，先把骨架和要读的那一节放前面，再给判断指令。校准规则里"先读定位依据，再写新证据和哪条依据冲突"就是"先引用再判断"。事实卡用固定标题分区，和标签分区同理。

### 现象八：语义相近但错误的信息伤害最大

证据：

- Chroma 的报告还发现，干扰项和目标信息越相似，退化越快。
- 最先进的模型遇到语义相近但错误的信息时也会退化。

推论。这是"原料不进 brief"的依据。覆盖矩阵、剔除表、竞对正文都和决定长得像，混在一张卡里会被当成决定。决策卡只放决定，事实卡单独存，运行时只读需要的那张。

## 已经落地的规矩和它的依据

| 规矩 | 依据 |
|---|---|
| 单文件 500 词以内，解释放脚本注释，机械信息放 `--help` | 现象一 |
| 渐进加载，一次只读当前模块 | 现象一、三 |
| brief"方向"字段放要求节第一行，写作时每节开头先看 | 现象二 |
| 完成标准条数少，按重要性排 | 现象三 |
| 必须做到为主，不能写成和不写什么只画边界 | 现象四 |
| 每个例子只示范它所在的规则 | 现象五 |
| 规则一句话，目的只在易误判处加半句 | 现象六 |
| 骨架和材料放前，判断指令放后；校准先引依据 | 现象七 |
| 事实卡和决策卡分离，原料不进 brief | 现象八 |

## 还没落地、值得做的

- 拆分 SKILL.md 时，按模块拆成一个文件一节，每个文件开头第一句是这个模块唯一的目的。依据：现象二、三。
- 给每个模块的规则计数，超过 7 条就合并或移到脚本。7 不是研究结论，是暂定上限，等评测数据再调。依据：现象三。
- 审一遍所有例子，删掉会被当模板的。依据：现象五。
- 评测时对比"规则放开头"和"规则放结尾"两个版本，看哪个更稳。依据：现象二、七。

## 不能引用的说法

- "否定指令遵守率 60% 到 80%"：只出现在课程页面，无研究来源。
- "从 1 万到 10 万 token 下降 20% 到 50%"：博客转述，Chroma 报告原文未核实。
- "大模型在否定句上表现更差"：出自二手转述的 KAIST 研究，原文未核实。

## 出处

论文和报告：

- Liu 等，Lost in the Middle: How Language Models Use Long Contexts，TACL 2023。https://arxiv.org/abs/2307.03172
- Found in the Middle（位置注意力偏差的校准方法），2024。https://arxiv.org/abs/2406.16008
- Chroma Research，Context Rot: How Increasing Input Tokens Impacts LLM Performance，2025 年 7 月。https://research.trychroma.com/context-rot 、代码 https://github.com/chroma-core/context-rot
- Distyl AI，How Many Instructions Can LLMs Follow at Once?（IFScale），2025 年 7 月。https://arxiv.org/abs/2507.11538
- Semantic Gravity Wells: Why Negative Constraints Backfire，预印本，2026 年 1 月。https://arxiv.org/html/2601.08070v1

厂商文档：

- Anthropic，Effective context engineering for AI agents，2025 年 9 月。https://www.anthropic.com/research/effective-context-engineering-for-ai-agents
- Anthropic，Long context prompting tips。https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/long-context-tips
- Anthropic，Claude 4 prompting best practices。https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-4-best-practices

二手文章，只作线索：

- 16x Eval，The Pink Elephant: 否定指令效果分析。https://eval.16x.engineer/blog/the-pink-elephant-negative-instructions-llms-effectiveness-analysis
- Simon Willison 对长上下文提示文档的摘录，2024 年 8 月。https://simonwillison.net/2024/Aug/26/long-context-prompting-tips/
