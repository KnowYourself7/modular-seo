# 理论卡：格式和索引

skill 用到的理论和方法，一个一张卡。文件名用英文术语的 kebab-case，例如 `slippery-slide.md`。

## YAML 头部

每张卡顶部一段 YAML，键固定，脚本和人都按它管理：

```yaml
---
id: slippery-slide          # 等于文件名
title: Slippery Slide（滑梯）
summary: 一句话说它是什么
kind: principle             # principle 总原则 / tool 工具 / method 方法 / note 研究笔记
status: adopted             # candidate 待引入 / adopted 已引入 / retired 停用
serves: slippery-slide      # 工具服务于哪个总原则；不是工具写 null
source: 原著、作者、年份
applied_in:                 # 已引入的写落点；待引入写 []
  - agents/draft-writer.md 衔接节
date: 2026-11-08
---
```

## 正文

写作理论卡五节，顺序不变：理论权威来源（原著、原文引句；二手整理另列，带读取日期）、理论介绍、解释（边界、误解、保留意见）、在本 skill 的例子（真实文章的句子，正例加反例）、应用在本 skill 的哪里（表）。方法卡和研究笔记按自己的结构写，头部 YAML 一样。

## 规矩

- 卡之间用 `[[id]]` 互链。
- 新理论的落地顺序：先写卡（status 写 candidate），再进 SKILL.md 用词表，再进 skill 或子代理，最后 status 改 adopted、填 applied_in。
- 出处只写核对过的；凭记忆写的在卡上注明。
- 改下面索引时按 status 分组。

## 索引

### 已引入（adopted）

| id | kind | 一句话 |
|---|---|---|
| jobs-to-be-done | principle | 读者是为办成一件事来搜的；任务拆成步骤排文章 |
| attention-budget | principle | 模型注意力有限，skill 文件要短、只写规则 |
| slippery-slide | principle | 每句话的任务是让读者读下一句 |
| bucket-brigade | tool | 段首承接短句，服务于 slippery-slide |
| open-loop | tool | 段尾、节尾埋问题，服务于 slippery-slide |
| coherent-paragraph | tool | 一段围着一个意思转：中心句、支撑句、连贯、衔接、收尾句；句子靠 known-new 接力，服务于 slippery-slide |
| adr | method | 架构决策一行一条，只追加不改 |
| spine-breadth-depth | method | 主线定顺序、话题卡定广度、对标标准和增益定两层深度 |

### 待引入（candidate）

| id | kind | 一句话 |
|---|---|---|
| 无 | | |
