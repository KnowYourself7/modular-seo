---
id: adr
title: ADR（Architecture Decision Record，架构决策记录）
summary: 一条记录一个决定，定了就不改，推翻时写新的一条指向旧的
kind: method
status: adopted
serves: null
source: Michael Nygard, Documenting Architecture Decisions, 2011-11；MADR 模板
applied_in:
  - log/架构决策记录-ADR.md
date: 2026-11-07
---
# ADR 笔记：架构决策记录

## 一句话

ADR（Architecture Decision Record，架构决策记录）是一条一条记"我们为什么这么定"的短文档。一条记录一个决定，定了就不改，推翻时写新的一条指向旧的。

## 从哪来

Michael Nygard 2011 年 11 月在 Cognitect 博客发表 "Documenting Architecture Decisions"，提出这个轻量格式，目的是让敏捷团队不用写大部头架构文档也能留下"为什么"。后来社区在它上面加了"考虑过的方案"等字段，成了 MADR（Markdown Any Decision Records），adr.github.io 收录了各种模板。

## Nygard 的五项

| 项 | 写什么 |
|---|---|
| 标题 | 一句话，说这个决定是什么 |
| 状态 | 提议 / 接受 / 废弃 / 被替代 |
| 背景 | 当时面对什么情况，什么力量在拉扯 |
| 决定 | 做什么，用主动句 |
| 后果 | 这么定之后变好的、变难的都写 |

MADR 多加的那项最有用：**考虑过的方案**。Nygard 的原版不要求写输家，读的人看不出当时还有什么选择。

## 三条纪律

- **一条记录一个决定**。一条里塞两个决定，以后替代其中一个时没法标。
- **记录不改，只替代**。决定错了，写新的一条，旧的状态改"被 D0xx 替代"。历史留着，看得出走过的弯路。
- **短**。每项一两句，长了说明背景该另写文档，记录里放链接。

## 为什么本仓库需要

- skill 的文件只写规则不写原因，原因在 `docs/规则卡/`。那里记的是 SEO 规则的出处，不记"我们为什么选了这个结构"。
- 之前"为什么"散在 `docs/plans/` 的各份实施计划里。计划是干活用的，干完就过时；夹在里面的决定被一起扔掉，后面讨论时又重新争一遍。
- CHANGELOG 记"改了什么"，决策记录记"为什么这么定"，两份互补，都不长。

三份文件各答一个问题，互相指：`docs/规则卡/` 答"这条规则业界或 Google 怎么说"，一条一张卡、就地改，每张卡头部的 `decisions` 指到 ADR 行；本记录答"这个结构为什么选 A 没选 B"，只追加不改，"为什么"一格依据是 SEO 规则的写"见 SEO 规则出处《节名》"；CHANGELOG 答"哪个版本改了什么"，Keep a Changelog 格式，不记原因。

## 本仓库的用法

一张表，不写长文：`log/架构决策记录-ADR.md`。七列，每格一句话：编号、日期、决定、为什么、没选的、落在哪、状态。

和 Nygard 五项的对应：决定就是标题加决定；为什么是背景压成一句；没选的是 MADR 的"考虑过的方案"；落在哪是后果里最要紧的一条，即这个决定体现在哪个文件；状态同原版。后果里其他内容不记，看 CHANGELOG。

什么时候加一行：一个问题有两个以上做法、选了一个的时候。改措辞、修 bug 不记。

## 出处

- Michael Nygard，Documenting Architecture Decisions，2011-11。模板见：https://clan.lol/docs/26.05/decisions/template
- ADR 模板汇总：https://adr.github.io/adr-templates
- MADR 和 Nygard 格式的差别：https://docs.plannotator.ai/frameworks/adr-formats.md
