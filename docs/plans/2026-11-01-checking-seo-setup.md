# checking-seo-setup 实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 新增一个只做检查的子 skill `checking-seo-setup`。它查三件事：客户卡在不在、字段齐不齐、环境密钥和工具有没有。输出一张检查单。writing-seo-articles 的"开始前"表改为一句"先跑它"。

**Architecture:** 检查逻辑全在 `check_setup.sh`，skill 文件只写跑脚本、读结果、缺什么停。脚本先写 pytest 失败用例再写。环境项每次新会话重跑，客户卡项一客户一次，检查单上分开标。

**Tech Stack:** bash + jq、pytest、Markdown。

---

## Context

试跑 1 的问题 1：skill 没有环境核查，每一步到了才发现缺工具。补丁把核查表塞进了 SKILL.md"开始前"节（10 行）。用户决定把它独立成检查型子 skill，默认客户卡已存在，只检查卡和环境，一个客户跑一次；主线程保留意见：密钥和 MCP 是会话级的，所以检查单上环境项标"每次新会话重跑"。

---

## Task 1：`check_setup.sh` 与测试

**Files:**
- Create: `skills/checking-seo-setup/scripts/check_setup.sh`
- Create: `tests/test_check_setup.py`
- Create: `tests/fixtures/client-ok/作者卡.md`、`语气卡.md`、`客户事实卡.md`（按三张模板填满）
- Create: `tests/fixtures/client-missing/作者卡.md`（只有一张卡）

**脚本约定**

```
用法：check_setup.sh --client-dir <客户目录> [--out <检查单.md>] [-h]
检查项：
  环境（每次新会话重跑）
    DATAFORSEO_LOGIN / DATAFORSEO_PASSWORD  有 → 通过；无 → 缺失，降级 mcp__dataforseo__api_request 或手贴
    FIRECRAWL_API_KEY                        有 → 通过；无 → 缺失，降级 mcp__firecrawl__firecrawl_scrape 或用户贴正文
    jq、curl                                 无 → 缺失，无降级，停
    fetch_serp.sh / fetch_keywords.sh / fetch_competitor.sh 跑 -h 退出 0 → 通过
    子代理定义 agents/competitor-reader.md、draft-reviewer.md 在仓库 → 通过；~/.claude/agents/ 里没有 → 提示"派 general-purpose 时把定义当任务文本"
  客户卡（一客户一次）
    三张卡文件存在 → 否则缺失，无降级，停
    作者卡：署名、职务 非空且不是"待补"；作者页 URL 为"待补"时记 WARN（评分单会吃 WARN）
    客户事实卡：有客户域名（形如 xxx.com）；可引流页面节至少一个 URL
    语气卡：有"禁用表达"节
    每张卡"待补"计数
输出：stdout 一张 Markdown 表 | 项 | 结果（通过 / 缺失 / WARN） | 没有时怎么办 |；--out 时同时写文件，首行带日期
退出码：0 全过（WARN 不算）；1 有缺失但都有降级路径；2 参数错误；3 有无降级的缺失（jq/curl、客户卡文件）
```

**Step 1 测试（先失败）** `tests/test_check_setup.py`：
- `-h` 退出 0 含"用法"
- `--client-dir client-ok`，环境变量全删（env 过滤 DATAFORSEO_/FIRECRAWL_）→ 退出 1，stdout 含"缺失"和"mcp__dataforseo__api_request"
- `--client-dir client-ok`，环境变量伪造非空 → 退出 0，stdout 含"| 作者卡：署名 | 通过"
- `--client-dir client-missing` → 退出 3，stdout 含"语气卡.md | 缺失"
- `--out tmp/检查单.md` → 文件存在且首行含日期

**Step 2** 跑测试全 FAIL。**Step 3** 写脚本。**Step 4** 测试全 PASS，shellcheck 无输出。**Step 5** 提交 `feat(setup): add check_setup.sh with tests`。

---

## Task 2：skill 文件

**Files:**
- Create: `skills/checking-seo-setup/SKILL.md`（60 行内）
- Create: `~/.claude/skills/checking-seo-setup` 符号链接（和另两个 skill 一样）

内容：frontmatter `name: checking-seo-setup`，description 写触发条件（检查环境、前置检查、开工检查、客户卡检查、setup check）和边界（不生成客户卡，缺卡去客户资料整理）。正文四节：输入（客户目录）；步骤（1 跑脚本带 `--out <客户目录>/检查单.md`，2 退出码 3 停下列缺失项，退出码 1 把降级路径一行写进回复继续，3 WARN 原样带进文章的待补）；输出（检查单路径）；完成标准（检查单存在、无退出码 3）。

提交 `feat(setup): add checking-seo-setup skill`。

---

## Task 3：writing-seo-articles 与仓库同步

**Files:**
- Modify: `skills/writing-seo-articles/SKILL.md` 设定"开始前"节
- Modify: `CLAUDE.md`（这是什么、常用命令、结构）
- Modify: `CHANGELOG.md` Unreleased → Added
- Modify: `README.md` 两个 skill 一节改三个

"开始前"整节替换为：

```markdown
### 开始前

先跑 checking-seo-setup，检查单退出码 3 时停下；退出码 1 时把降级路径一行写进回复再开始。环境项每次新会话重跑，客户卡项一客户一次。
```

提交 `docs: wire checking-seo-setup into writing-seo-articles and repo docs`。

---

## 验证

1. `.venv/bin/pytest tests/ -v` 全过；`shellcheck skills/*/scripts/*.sh` 无输出。
2. 用 Coofandy 客户目录真跑一次：`skills/checking-seo-setup/scripts/check_setup.sh --client-dir /Users/Kai/客户项目/Coofandy/客户卡 --out /tmp/x/检查单.md`，预期退出码 0 或 1，作者页 URL 一行 WARN。
3. `grep -n "开始前" skills/writing-seo-articles/SKILL.md` 后面只有三行。
4. 新会话里说"检查一下环境"能触发新 skill（人工）。
