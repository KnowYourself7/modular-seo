---
name: checking-seo-setup
description: Checks that a client's three cards and the local environment are ready before any SEO writing or planning work. It runs one script and writes a check sheet. Use when the user says 检查环境, 前置检查, 开工检查, 客户卡检查, 环境核查 or setup check, or before starting writing-seo-articles for a client. It does not create client cards. Missing cards are made from the templates in writing-seo-articles first.
---

# 开工前检查

只检查不生成。一个客户的卡查一次；环境每次新会话重查，脚本几秒钟。

## 输入

- 客户目录：里面要有 `作者卡.md`、`语气卡.md`、`客户事实卡.md`。没有目录就问用户。

## 步骤

1. 跑脚本，检查项、结果取值和退出码见 `--help`：

   ```bash
   <skill 目录>/scripts/check_setup.sh --client-dir <客户目录> --out <客户目录>/检查单.md
   ```

2. 看退出码：
   - 3：停下。把检查单里"停"的行列给用户，缺的卡用 `writing-seo-articles/templates/` 里的模板整理好再跑。
   - 1：把每条"缺失"的降级路径一行写进回复，然后开始。
   - 0：一句"检查通过"，开始。
3. WARN 行原样带进文章：作者页 URL 的 WARN 写进定位卡"待补"，评分单作者三项会用到。

## 输出

- `<客户目录>/检查单.md`，首行带日期。

## 完成标准

- 检查单存在，退出码不是 3
- 退出码 1 时，回复里有每条缺失的降级路径
