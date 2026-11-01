# onboarding-seo-client 设计与实施计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 把市场和客户域名从 writing-seo-articles 的定位输入里拆出来，放进一个只跑一次的初始化 skill `onboarding-seo-client`。它写一张 `客户配置.md`，写好就锁定。定位的输入收成三样：primary keyword、买家画像、落地页。

**Architecture:** 客户配置是客户级文件，和三张客户卡放一个目录，不进卡片链。`check_setup.sh` 检查它存在且字段齐全，缺了退出码 3。写文章时市场和域名只读配置，不问用户。没有新脚本：写五个字段的文件不需要判断，模板够用。

**Tech Stack:** bash、pytest、Markdown。

---

## 背景

定位模块的输入写着"primary keyword、市场、客户域名，见取数"。市场和域名是客户级事实，一个客户只定一次，却每篇文章都要在取数节里重新确认一遍，容易在中途被改。用户决定：拆成 onboarding 初始化，明确后不再改。买家画像和落地页是每篇文章要挑的，留在定位输入里。

## 决定

| 问题 | 决定 | 理由 |
|---|---|---|
| 配置放哪 | 新文件 `<客户目录>/客户配置.md`，`- 字段：值` 格式 | `check_setup.sh` 已有这种格式的解析器；和三张卡同目录，一处找全 |
| 字段 | 客户域名、市场、location_code、language_code、device | 后三个直接对应 `fetch_serp.sh`、`fetch_keywords.sh` 的参数 |
| 改不改 | 不改。换市场或换域名就是另一个客户目录 | 用户要求"后面不再改了"；一个目录一套 SERP 口径 |
| onboarding 要不要建三张卡 | 只复制空模板，不填 | 初始化就是把目录立起来；填内容是客户资料整理，不是模型的事 |
| 买家画像、落地页 | 定位的输入，每篇一挑；用户没给就从客户事实卡里挑并写明，都没有标"待补" | 客户事实卡有十个画像、八个集合页，一篇文章只对一个 |
| 客户事实卡里的域名和市场 | 模板里删掉这两项，检查也删掉 | 不留两份，防止两处不一致 |

## Task 1：`check_setup.sh` 检查客户配置

**Files:**
- Modify: `skills/checking-seo-setup/scripts/check_setup.sh`
- Modify: `tests/test_check_setup.py`
- Create: `tests/fixtures/client-ok/客户配置.md`
- Create: `tests/fixtures/client-no-config/`（三张卡齐，没有配置）
- Modify: `tests/fixtures/client-ok/客户事实卡.md`（去掉域名行）

检查项（写进 `--help`）：

```
客户配置.md 文件存在                      缺 → 缺失，停，先跑 onboarding-seo-client
客户配置：客户域名、location_code、language_code、device 非空且不是"待补"   否则缺失，停
```

删掉"客户事实卡：客户域名"一项。"可引流页面"保留。

**Step 1 测试（先失败）：**
- `client-ok`（已加配置）伪造密钥 → 退出 0，stdout 含 `| 客户配置：客户域名 | 通过`
- `client-no-config` 伪造密钥 → 退出 3，stdout 含 `客户配置.md | 缺失` 和 `onboarding-seo-client`
- 旧断言 `客户事实卡：客户域名` 不再出现

**Step 2** 跑测试看 FAIL。**Step 3** 改脚本。**Step 4** 全 PASS，shellcheck 无输出。**Step 5** 提交 `feat(setup): check 客户配置.md in check_setup.sh`。

## Task 2：onboarding-seo-client skill

**Files:**
- Create: `skills/onboarding-seo-client/SKILL.md`（50 行内）
- Create: `skills/onboarding-seo-client/templates/客户配置.md`
- Create: `~/.claude/skills/onboarding-seo-client` 符号链接

SKILL.md 四节：输入（客户名、客户目录、市场、客户域名，缺的问用户，一次问全）；步骤（1 建目录；2 按模板写客户配置，market 翻成 location_code 和 language_code，用户确认；3 三张卡缺的复制空模板；4 告诉用户填卡后跑 checking-seo-setup）；输出；完成标准。写一条"锁定"规则：配置写好不改，改就是新客户目录。

**测试：** 派一个子代理，只给 SKILL.md 和一个场景（客户 X，英国市场，域名 x.co.uk），看它写出的配置五个字段是否齐、location_code 是否对、是否没去填三张卡。

提交 `feat(onboarding): add onboarding-seo-client skill`。

## Task 3：writing-seo-articles 和其他文件同步

**Files:**
- Modify: `skills/writing-seo-articles/SKILL.md`：开始前、取数、卡片链表说明、模块表定位行、定位输入节、第三步"下一步动作"、定位完成标准
- Modify: `skills/writing-seo-articles/templates/客户事实卡.md`（业务范围去掉市场和域名）、`定位卡.md`（下一步动作注明来自落地页）、`定位依据.md`（市场抄客户配置）
- Modify: `skills/checking-seo-setup/SKILL.md`（输入加客户配置；退出码 3 提示 onboarding）
- Modify: `skills/planning-seo-topics/SKILL.md`（市场、域名读客户配置，一行）
- Modify: `CLAUDE.md`、`README.md`、`CHANGELOG.md`

提交 `docs: wire onboarding-seo-client into skills and repo docs`。

## 验证

1. `.venv/bin/pytest tests/ -v` 全过；`shellcheck skills/*/scripts/*.sh` 无输出。
2. 给 Coofandy 客户目录补 `客户配置.md`，跑 `check_setup.sh`，预期退出码 0 或 1，不再出现"客户事实卡：客户域名"。
3. `grep -n "市场\|客户域名" skills/writing-seo-articles/SKILL.md` 只剩引用客户配置的句子和 `index.md` 标题行。
