---
name: onboarding-seo-client
description: Use when a new client starts SEO work and has no 客户配置.md yet, or when checking-seo-setup exits 3 because 客户配置.md is missing. Triggers include 初始化客户, 新客户, 客户 onboarding, 客户配置, 建客户目录, set up a client. It runs once per client. Not for changing market or domain later. A different market or domain is a new client directory.
---

# 初始化客户

一个客户跑一次。写一张 `客户配置.md`，写好就锁定。

## 输入

- 客户名
- 客户目录：没有就按 `<客户项目根>/<客户名>/客户卡/` 建
- 市场：国家、语言、设备。设备不说就是 desktop
- 客户域名：裸域名，不带 `https://`、`www.` 和路径，例如 `coofandy.com`

缺哪项问用户，一次问全，不猜。

## 步骤

1. 建客户目录。
2. 复制 `<skill 目录>/templates/客户配置.md` 到 `<客户目录>/客户配置.md`，填五个字段：客户域名、市场、`location_code`、`language_code`、`device`。`location_code` 和 `language_code` 用 DataForSEO 的代码，常用国家见模板里的表；表里没有的，跑模板里的查询命令取，取不到停下问用户。
3. 把填好的配置给用户确认。确认后锁定：这张卡不再改，`fetch_serp.sh`、`fetch_keywords.sh` 的 `--location-code`、`--language-code`、`--device` 都按它传。用户要换市场或换域名，建另一个客户目录重跑本 skill。
4. 三张客户卡缺哪张，从 `writing-seo-articles/templates/` 复制对应的空模板进客户目录，不填内容。填内容是客户资料整理，由用户做。
5. 告诉用户下一步：填三张卡，然后跑 checking-seo-setup。

## 输出

- `<客户目录>/客户配置.md`，五个字段都有值
- 缺的客户卡模板已复制进客户目录

## 完成标准

- 配置五个字段没有占位符、没有"待补"
- 用户确认过配置
- 没有填写三张客户卡的内容
