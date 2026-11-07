---
name: checking-seo-setup
description: Checks that a client's 客户配置.md, three cards and the local environment are ready before any SEO writing or planning work. It runs one script and writes a check sheet. Use when the user says 检查环境, 前置检查, 开工检查, 客户卡检查, 环境核查 or setup check, or before starting writing-seo-articles for a client. It does not create the config or the cards. A missing 客户配置.md, missing client cards or a missing 行业库 index are all made by onboarding-seo-client.
---

# 开工前检查

只检查不生成。一个客户的卡查一次；环境每次新会话重查，脚本几秒钟。

## 输入

- 客户库：里面要有 `客户配置.md` 、六张客户卡（客户信息卡、产品卡、买家卡、已有内容卡、作者卡、语气卡）和 `知识卡/index.md`。没有目录就问用户；连 `客户配置.md` 都没有，先跑 onboarding-seo-client。

## 步骤

1. 跑脚本，检查项、结果取值和退出码见 `--help`：

   ```bash
   <skill 目录>/scripts/check_setup.sh --client-dir <客户库> --out <客户库>/检查单.md
   ```

2. 看退出码：
   - 3：停下。把检查单里"停"的行列给用户。缺 `客户配置.md` 跑 onboarding-seo-client；缺卡、缺行业库的 index 都重跑 onboarding-seo-client，它会补建，已有的不覆盖。
   - 1：把每条"缺失"的降级路径一行写进回复，然后开始。
   - 0：一句"检查通过"，开始。
3. WARN 行不抄进文章的卡。作者页 URL 的 WARN 由评分单作者三项直接核对作者卡。

## 输出

- `<客户库>/检查单.md`，首行带日期。

## 完成标准

- 检查单存在，退出码不是 3
- 退出码 1 时，回复里有每条缺失的降级路径
