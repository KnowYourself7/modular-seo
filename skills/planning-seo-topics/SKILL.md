---
name: planning-seo-topics
description: Plans SEO blog topics for a product line. Audits existing coverage and GSC striking-distance pages first, then maps evidence-backed topics across the customer journey and filters by demand evidence, business fit, cluster fit, SERP page type, and existing coverage. Outputs a reviewed topic matrix with primary keywords and target landing pages. Triggers: 选题, 内容规划, 选题矩阵, 关键词规划, topic cluster. Not for writing a single article (use writing-seo-articles).
---

# SEO 选题规划

input：产品线（可选：用户点名的 2–3 家真同行域名）。
前置：读 `<客户库>/客户配置.md`、`客户信息卡.md`、`产品卡.md`、`已有内容卡.md`。缺失则停下，让用户先跑 `onboarding-seo-client`，不自己建。

执行约束：
- 原始 GSC/扩词/SERP/同行数据落盘，不整段贴进主对话。
- Step 0 拉数、Step 1–2 批量扩词与筛选优先派子代理执行，主对话只读摘要并负责确认点。

## Step 0：盘库存 → ⏸ 等用户确认

1. 核对 `已有内容卡.md` 该品类已有文章。
2. 已接 GSC 时，拉近 28–90 天 `page` 与 `query × page` 数据，筛本品类第 5–20 名老页及集合页/产品页已有搜索词；未接则记「未接 GSC」。
3. 输出结论并停下：有旧文则列「优先改老页清单」；无旧文则明写「本品类无旧文，全部需新写」并附集合页词（若有）。**用户确认后进 Step 1。**

## Step 1：取词与归类

从真实来源取词，再按用户旅程六步归类（六步定义见 `references/用户旅程表.md`；转化类交产品/集合页，不出博客题）：
1. 产品线核心词（含集合页词）扩词、查搜索量、取 SERP 的 PAA 与相关搜索。
2. 查用户点名真同行的品类博客流量词（排除平台/百科/媒体；未给则问一次，没有跳过）。
3. AI 补充想法标「AI 推断·待验证」。

## Step 2：筛选与并题

1. 证据分流：精确月搜索量 / GSC 展示，或 ≥2 项外部信号互证（PAA / 相关搜索 / 真同行博客词）→ 进**正式批**；无外部证据标「待验证」（不填 0）→ 进**候选池**。
2. 业务边界：对照 `客户信息卡.md` 与 `产品卡.md` 剔除无关/同名异物词，每条写一句理由。
3. 页面类型：SERP 首页以文章为主才写博客，否则转产品页或放弃。
4. 并题查重：同意图合并为 1 篇；对照 `已有内容卡.md` 与改老页清单去重。
5. 角色与承接页：标集群角色，并从 `产品卡.md` 绑定承接集合页 URL。

## Step 3：审核短表 → ⏸ 等用户确认

主对话输出一屏短表：
- 总览：改老页 N 篇｜正式新写 M 篇｜候选池 K 篇
- 正式待写表：序号｜Primary Keyword｜证据与搜索量｜旅程阶段｜角色｜承接集合页 URL
- 候选池摘要 + 典型淘汰 3–5 条及理由
- 快捷回复：`通过` / `第 N 篇不要` / `顺序改成……` / `加一篇 某某词`（原样保留）

**用户确认后**输出最终选题矩阵。

## 交接

用户选定 primary keyword 后交 `writing-seo-articles` 写作；发布后将公开 URL 回填到 `<客户库>/已有内容卡.md`。
