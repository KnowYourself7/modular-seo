---
id: jobs-to-be-done
title: JTBD（Jobs to be Done，待完成的任务）与 Job Map
summary: 读者不是因为"自己是谁"去搜索，而是因为手头有一件事要办成；任务能拆成一串依次完成的步骤（job map），文章按它排
kind: principle
status: adopted
serves: null
source: Clayton Christensen；Bob Moesta；Anthony Ulwick 与 Lance Bettencourt, The Customer-Centered Innovation Map, HBR 2008
applied_in:
  - skills/writing-seo-articles/SKILL.md 通用规则"JTBD 旅程"、定位第二步、大纲第 1 步
  - skills/writing-seo-articles/templates/定位卡.md 任务句、现在的做法、顾虑、原话问题、JTBD 旅程
  - agents/draft-writer.md 开头四句的承诺、节间 transition
date: 2026-10-30
---
# JTBD 理论说明：为什么定位模块用"任务"而不是"人群画像"

## 一句话

JTBD（Jobs to be Done，待完成的任务）认为，人不是因为"自己是谁"去搜索和购买，而是因为"手头有一件事要办成"。读者搜一个关键词，是在雇一篇文章来帮自己完成这件事。文章写得好不好，看它有没有让这件事往前走。

## 为什么用它定读者

人群画像（persona）回答"读者是谁"：35 岁、厂务经理、年收入多少。这些信息不能推出读者此刻要什么。同一个厂务经理，车间返潮时搜选型，设备报警时搜排查，两次搜索的内容需求完全不同。

任务回答"读者此刻要办成什么"。它直接决定文章该答什么、不该答什么、读完该去哪。所以定位模块用任务定读者，买家画像只当找情境和顾虑的来源。

## 三个流派，我们各取一部分

JTBD 有三个主要流派，侧重不同。

| 流派 | 代表 | 核心工具 | 我们采用的部分 |
|---|---|---|---|
| 哈佛商学院 | Clayton Christensen，《Competing Against Luck》 | 任务的功能、情感、社会三个维度；"雇用"和"解雇"产品的比喻 | 读者在"雇"文章这个视角 |
| Re-Wired Group | Bob Moesta、Chris Spiek | 进步四力；换用访谈（switch interview） | 四力里的习惯和焦虑两项，落为 brief 的"现在的做法"和"顾虑" |
| Intercom / Klement | Alan Klement，《Designing features using Job Stories》 | 任务故事（job story）三段句式 | 任务一句话的格式 |
| Strategyn | Tony Ulwick，ODI（Outcome-Driven Innovation） | 期望结果语句，固定四段，按重要性和满意度打分 | 没有采用，见下文 |

## 任务一句话：当、想、好让

Klement 提出的任务故事句式是：

> When <situation>, I want to <motivation>, so I can <expected outcome>.

我们翻成：当 <情境> 时，我想 <动作>，好让我 <结果>。

三段各有用处。情境决定文章开头要承接什么场景。动作决定文章的主体内容。结果决定读完后的下一步动作，也就是 brief 里"下一步动作"字段要引到的页面。

Klement 用这个句式替代用户故事（"作为一个 X，我想要 Y"），理由是用户故事把角色放在前面，角色推不出因果；任务故事把情境放在前面，情境能推出因果。这个理由同样适用于 SEO 文章：搜索词里带的修饰词就是情境。

## 进步四力：我们只用了两力

Moesta 和 Spiek 的进步四力描述一个人为什么换用新方案。推力（现状的不满）和拉力（新方案的吸引）推动换用，焦虑（对新方案的担心）和习惯（对现状的依赖）阻止换用。推力加拉力大于焦虑加习惯，人才会行动。

对一篇文章来说，推力已经由搜索行为本身证明了，具体是什么写在任务句的情境里；拉力是我们要给读者的东西，由增益卡的核心立场提供。推力、习惯、焦虑是读者现在的状态，记在定位卡；拉力是决定，记在增益卡。文章最容易漏掉的是另外两力：

- 习惯：读者今天怎么凑合解决。文章不比这个做法强，读者看完照旧。brief 字段"现在的做法"。
- 焦虑：读者怕什么。不逐条消除，读者不会行动。brief 字段"顾虑"。

检查与冻结模块的"任务完成"评分项，就是对照这两个字段打分。

## 为什么不用 Ulwick 的期望结果语句

Ulwick 的 ODI 把一个任务拆成 50 到 150 条期望结果语句。每条固定写成"方向、指标、对象、情境"四段。例如 `minimize the time it takes to verify the seasoning is cured`。然后让客户按重要性和满意度打分，找出"重要但不满意"的结果。

这是产品创新的方法，一个任务要做一轮定量调研。一篇文章没有这个预算，也没有打分的样本。我们用的替代品是扩题模块：PAA、相关搜索和扩词的搜索量，就是读者用搜索行为给"期望结果"投的票；聚焦模块的覆盖矩阵，就是"满意度"的粗略版。两者相乘得到聚焦点，和 ODI 的"重要但不满意"是同一个逻辑，精度低一个量级，成本低两个量级。

## 情境和结果从哪里找

SERP 数据里本来就有任务的碎片：

- 相关搜索的修饰词多是情境或人群限定：in summer、for work、plus size、for small office。
- PAA 的问句多是任务卡住的那一刻：how to wear linen pants and not look frumpy 里，not look frumpy 是结果，frumpy 是焦虑。
- 买家画像和客服常听到的问题，补 SERP 里看不到的焦虑和习惯。
- 前 10 名标题里反复出现的卖点词（角度词）是读者在乎什么的旁证，对不上任何一条结果或顾虑时补成顾虑。

定位第二步按这个顺序找。任务句、顾虑、原话问题找不到出处的，不写。

## 一个完整例子

关键词：sweater vest outfits for men（试跑文章）。

- 任务：当天气转凉、想在通勤和周末穿得比 T 恤更成熟时，我想知道毛衣背心该配什么上衣、裤子和鞋，好让我用现成衣服配出好几套，不用每天现想。（情境出处：相关搜索 "Casual sweater vest outfits for men"；结果出处：画像 6 痛点"想要一周搭配不重样"）
- 现在的做法：翻 Pinterest 图板，挑一张照着凑。这是习惯。
- 顾虑：搭得太随意显得不专业（出处：画像 6 痛点）。这是焦虑。
- 顾虑：怕穿出老气，像上一辈的衣服（出处：前 10 名标题）。由角度词 "Are Back""modern" 补出来，画像和 PAA 里都没有。
- 原话问题："How are we styling sweater vests?"（出处：第 5 名 Reddit 帖标题）

推力在情境里：天凉了，T 恤撑不起通勤。下一步动作引到客户的背心集合页：搭配想清楚了，接着就是挑一件。

## 常见误用

- 把任务写成关键词的改写。"我想了解除湿机选型"不是任务，没有情境也没有结果。
- 把角色写进任务句。"作为厂务经理，我想……"是用户故事，不是任务故事。
- 一篇文章写两个任务。两个任务说明关键词意图混合，回定位模块的混合意图规则选一个。
- 顾虑写成功能缺点。顾虑是读者的话，"怕买大了费电"，不是"产品能耗高"。

## Job map：任务可以拆成一串步骤

Lance Bettencourt 和 Tony Ulwick 2008 年在《哈佛商业评论》发表 "The Customer-Centered Innovation Map"，提出任何一个任务都能画成一张 job map：顾客为了办成这件事依次要做的步骤。通用模板八步：

| 步骤 | 顾客在做什么 |
|---|---|
| Define 定目标 | 弄清要办成什么、打算怎么办 |
| Locate 找输入 | 找到需要的东西和信息 |
| Prepare 做准备 | 把东西和环境备好 |
| Confirm 确认 | 动手前核对一遍是否就绪 |
| Execute 执行 | 做任务的核心动作 |
| Monitor 监控 | 看进展对不对 |
| Modify 调整 | 不对就改 |
| Conclude 收尾 | 把这件事了结 |

不是每个任务都用满八步，有的步骤会重复。job map 描述的是顾客要办的事，不是产品的使用流程，也不是购买漏斗。

本仓库把它叫"JTBD 旅程"，用法收窄到一件事：给单篇文章排大纲。从任务句的动作往下问"前一件没定，后一件谈得了吗"，得到 3 到 6 步，每一步是一个 H2，话题挂在步骤上。八步模板只当提示用：推不出步骤时，对着八步问一遍"读者在这一步要定什么"。例如"挑一条合适的牛仔裤"：尺码、版型、颜色、搭配。

它和用户旅程不是一回事：用户旅程是认知到留存六步，选题时定一个词落在哪一步；JTBD 旅程是一篇文章内部的顺序。

为什么用它排大纲：按话题清单或 PAA 问句排，文章读起来是问答清单；按任务步骤排，每一节都接着上一节往下走，可读性好。第一节仍然先直答原话问题，因为读者到达的是他卡住的那一点，不是流程的起点。

Job map 在文章里是三根轴之一（主线），和广度、深度怎么配合见 [[spine-breadth-depth]]。

## 出处

- Alan Klement，Designing features using Job Stories，Intercom 博客，2013。转载：https://www.plushcap.com/content/intercom/blog/intercom-using-job-stories-design-features-ui-ux
- Alan Klement，Replacing The User Story With The Job Story，2013。摘要：https://populiweb.com/blog/2013/09/alan-klement-replacing-the-user-story-with-the-job-story/
- Bob Moesta、Chris Spiek，进步四力。https://jobstobedone.org/radio/pull-and-anxiety/ 、 https://jobstobedone.org/radio/forces-friday-habit-of-the-present/
- Bob Moesta，Demand-Side Sales 101，2020。
- Clayton Christensen 等，Competing Against Luck，2016。
- Tony Ulwick，Jobs to be Done: Theory to Practice，2016。期望结果语句格式说明：https://productlessonsravi.substack.com/p/why-i-havent-found-a-more-accurate
- Lance Bettencourt、Anthony Ulwick，The Customer-Centered Innovation Map，Harvard Business Review，2008-05。八步说明：https://www.koji.so/docs/universal-job-map 、 https://scottburleson.substack.com/p/job-mapping-101
