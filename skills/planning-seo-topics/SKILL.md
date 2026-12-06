---
name: planning-seo-topics
description: Plans SEO blog topics for a product line. It maps topics across the customer journey and filters them by search demand, business value, cluster fit, SERP page type and existing site coverage. The output is a topic matrix with primary keywords. If the user wants a content plan, a topic list, a keyword plan or a topic cluster for a product line, use this skill. Triggers include 选题, 内容规划, 选题矩阵, 关键词规划, and topic cluster. This skill does not write articles. To write an article for one chosen keyword, use writing-seo-articles.
---

# SEO 选题规划

input：产品线。市场和客户域名读 `<客户库>/客户配置.md`。客户配置或客户卡不在，停下，告诉用户这个客户还没 onboarding，让用户先跑 onboarding-seo-client，不自己建。

## Step 1：Topic generation

按照"用户旅程 × 产品线"进行选题。用户旅程六步，每步读者在想什么、搜索词的样子见 `writing-seo-articles/references/用户旅程表.md`：

- 认知：这个产品解决什么问题
- 兴趣：这类产品能怎么用，有什么做法和例子
- 考虑：买家选择前比较什么（参数、替代品等）
- 意向：使用场景 × 产品型号，尺码、价格、适不适合
- 转化：下单类的词，交给产品页和分类页，一般不出博客选题
- 留存：购后指南，用好、保养、搭配

## Step 2：Topic filter

- 搜索需求：是否符合客户真实搜索需求。没取到搜索量标"待验证"，不填 0。业务相关的可保留。
- 决策影响力：对于现有业务的价值。
- 矩阵补位：在现有 topic cluster 结构中处于什么位置。
- 页面类型：SERP 首页以文章为主才写博客。以产品页、本地商家、工具为主，则换词或放弃。
- 站内覆盖：站内已有同题文章，则不重复写。

output：选题矩阵 + 附带搜索量的 primary keywords（没取到的标"待验证"）

## 交接

选题矩阵交给用户挑选。用户选定一个 primary keyword 后，用 writing-seo-articles 写这篇文章。
