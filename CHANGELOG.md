# Changelog

格式按 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。版本号按 [SemVer](https://semver.org/lang/zh-CN/)。

## [Unreleased]

试跑 1（2026-10-31，what to wear on memorial day）记下 23 条问题。补丁见 `docs/plans/2026-10-31-trial-run-1-patches.md`。SKILL.md 本次又加了约 40 行。拆 `references/` 让它回到 500 行内是下一步。

### Added
- `onboarding-seo-client`：新客户初始化 skill，写 `客户配置.md`（客户域名、市场、`location_code`、`language_code`、`device`），一客户一次，写好锁定
- `checking-seo-setup`：开工前检查客户卡和环境的子 skill，`check_setup.sh` 出检查单；检查 `客户配置.md` 和它的四个字段，缺了退出码 3
- `fetch_serp.sh`、`fetch_keywords.sh`：DataForSEO 直连落盘，返回不经模型
- 三张客户卡模板（作者卡、语气卡、客户事实卡）；没有客户时的测试稿规则
- SKILL.md"开始前"环境核查；客户已有同词页面的处理（停下问、抓旧文、单独阅读）
- 评审固定核对清单；过线后的停止规则（硬伤主线程修，细节记"已知未修"）
- 相关词子项进原料表

### Changed
- 定位的输入收成 primary keyword、买家画像、落地页；市场和客户域名改从客户配置读，写文章时不问不改。客户事实卡模板去掉市场和域名
- 去掉准备数据模块：SERP、扩词、竞对正文分别改为定位、覆盖、聚焦的第一步；去掉 MCP 代取和用户手贴的降级，数据只由脚本直连 API 落盘，密钥缺失时 `check_setup.sh` 退出 3 停下
- 遗留按 `[标签]` 聚合；阅读单记 H2 和 H3 并写分节依据
- 配置并入大纲，一次做完；brief 复制块标题降一级
- 写作：出处核实顺序 WebFetch → Exa → Firecrawl；图交付成 SVG / PNG 文件，不放 Mermaid
- 定位依据记取数日期；季节性词取数时机

### Fixed
- `extract_demand_sources.sh` 认 DataForSEO MCP 精简结构
- `score_gaps.py -h` 不再先报缺参数
- `fetch_competitor.sh` 跟 google.com/goto 跳转链接并记 `serp_url`；表格行标题压成一行
