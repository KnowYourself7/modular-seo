---
name: onboarding-seo-client
description: Use when a new client starts SEO work and has no 客户配置.md yet, or when checking-seo-setup exits 3 because 客户配置.md is missing. It builds the two data stores the writing skill reads: the client store (客户库, first-hand material) and the industry store (行业库, second-hand knowledge cards). Triggers include 初始化客户, 新客户, 客户 onboarding, 客户配置, 建客户目录, 建客户库, 建行业库, set up a client. It runs once per client. Not for changing market or domain later. A different market or domain is a new client directory.
---

# 初始化客户

一个客户跑一次。建好两个库，写文章的 skill 只读它们、往里追加，不负责建：

- 客户库：一个客户一个目录，放客户自己的一手资料。一张卡只讲一件事：

  | 卡 | 只讲一件事 |
  |---|---|
  | `客户配置.md` | 市场、域名、行业库路径。写好锁定 |
  | `客户信息卡.md` | 客户是谁：品牌、渠道、价格带、不是什么、合规口径、用词红线（人称、标题式样、禁用表达） |
  | `产品卡.md` | 卖什么、每个品类链到哪 |
  | `买家卡.md` | 谁在买：画像、买单点、投诉点、误解 |
  | `知识卡/` | 客户知识卡，对手拿不到的材料，一条一张，编号 `F<NNN>`，和行业库的知识卡同一个格式；`知识卡/index.md` 由脚本生成 |
  | `已有内容卡.md` | 站上已经发了哪些文章 |
  | `作者卡.md` | 谁署名 |
- 行业库：一个行业一个目录，放从外部取回并核实过的二手资料。`知识卡/`、`知识卡/材料/`、`知识卡/index.md`。同行业客户共用。知识卡的格式见 `writing-seo-articles/templates/知识卡.md`。

## 输入

- 客户名
- 客户库：没有就按 `<客户项目根>/<客户名>/客户卡/` 建
- 行业和行业库：这个客户属于哪个行业，行业库放哪。没有就按 `<客户项目根>/行业库/<行业>/` 建，行业名用英文小写加连字符，例如 `mens-fashion`
- 市场：国家、语言、设备。设备不说就是 desktop
- 客户域名：裸域名，不带 `https://`、`www.` 和路径，例如 `coofandy.com`

缺哪项问用户，一次问全，不猜。

## 步骤

1. 建行业库。目录已存在就直接用。不存在就建 `<行业库>/知识卡/`、`<行业库>/知识卡/材料/`，把 `<skill 目录>/templates/知识卡index.md` 复制成 `<行业库>/知识卡/index.md`，标题里的行业名填上，示例行删掉。
2. 建客户库。把 `<skill 目录>/templates/` 里的五张客户卡模板复制进去，已有的不覆盖，不填内容；建 `<客户库>/知识卡/`，把 `templates/知识卡index.md` 复制成 `<客户库>/知识卡/index.md`。填内容是客户资料整理，由用户做；客户的一手材料由 writing-seo-articles 取材时做成 `F` 卡。
3. 写 `<客户库>/客户配置.md`（模板 `<skill 目录>/templates/客户配置.md`），六个字段：客户域名、市场、`location_code`、`language_code`、`device`、行业库。文章一律英文，不设语言字段。`location_code` 和 `language_code` 用 DataForSEO 的代码，常用国家见模板里的表；表里没有的，跑模板里的查询命令取，取不到停下问用户。
4. 把填好的配置给用户确认。确认后锁定：这张卡不再改，`fetch_serp.sh`、`fetch_keywords.sh` 的 `--location-code`、`--language-code`、`--device` 都按它传。用户要换市场或换域名，建另一个客户库重跑本 skill。
5. 告诉用户下一步：填五张客户卡，然后跑 checking-seo-setup。产品卡以官网集合页为准，在售的品类都列；买家卡列全部画像，不按某一篇文章摘。

## 输出

- `<行业库>/知识卡/index.md`、`<行业库>/知识卡/材料/`
- `<客户库>/客户配置.md`，七个字段都有值
- `<客户库>/` 下五张客户卡的空模板，已有的没被覆盖；`<客户库>/知识卡/index.md`

## 完成标准

- 行业库的 index 存在，表头和模板一致
- 配置七个字段没有占位符、没有"待补"
- 用户确认过配置
- 没有替客户填写客户卡的内容
