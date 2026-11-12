# 调研："去 AI 味"背后的理论，和它们该不该进 skill

日期：2026-11-09。起因：first date outfit men 草稿 V4 的文笔经用户认可，外部模型把原因归纳成四点。用户问这四点各对应什么理论、能不能加进 skill。

## 结论

1. 四点都有对应的写作理论，其中三点范文卡已经在教，不用再把理论写进 skill。
2. 用可数的指标量了五版草稿：真正把 V4 和前几版分开的只有句子长短的变化。AI 常用词、否定对举、破折号这几项，V1 到 V4 全是 0，区分不了。
3. V1 到 V3 几乎没有 25 词以上的长句，V4 有 14%，和四篇竞对文章的 13% 到 17% 一个水平。前三版是在"句长上限 25 词、平均 15 词"的语气卡下写的，V4 是取消语气卡之后写的。
4. 建议只加一样：`draft_stats.py` 列出句长标准差和长句占比，先只列不判，写满 3 篇再定线。

## 四点对应的理论

| 外部归纳的点 | 对应的理论 | 出处 | 核对程度 | skill 里现在有没有 |
|---|---|---|---|---|
| 具体的场景开头，不用宏大的开场白 | 具体胜过笼统。广告界的说法是"具体的说法比泛泛的说法可信"；心理学叫具体性效应，能在脑子里成像的话更好记 | Claude Hopkins《Scientific Advertising》；Richard Shotton 对具体性研究的转述 | 搜索摘要 | 有。范文卡第 4 条；写手定义"开头的钩子取读者此刻的场景" |
| 像同行朋友说话，不说教 | Classic style：把写作当成两个平等的人之间的对话，作者指给读者看一样东西 | Thomas 和 Turner《Clear and Simple as the Truth》；Steven Pinker《The Sense of Style》 | 搜索摘要 | 有。范文卡第 5 条；写手定义"像行家在说话" |
| 带生活摩擦感的细节 | 同上面的具体性。维基百科编辑的清单把反面叫"肤浅的分析""夸大意义" | Wikipedia:Signs of AI writing | 原页面核对（只读到前四成） | 部分有。范文卡第 2 条教写场景，没有单独一条讲细节 |
| 长短句交错，不排比不对称 | 句子长度要有变化，Gary Provost 叫"写出音乐"。检测工具把它叫 burstiness。维基百科清单里的"三连排比""否定对举"是它的反面 | Gary Provost《100 Ways to Improve Your Writing》；GPTZero 的说明；Wikipedia:Signs of AI writing | 搜索摘要；维基页面原页面核对 | 有。范文卡第 6、7 条；评审的 AI slop 一项 |

研究层面的佐证：Reinhart 等人 2025 年发在 PNAS 的论文（摘要原文核对）用同一批题目比较了人和模型写的文字，结论是两者有系统性差异，模型"struggle to match human stylistic variation"，而且这些差异在更大的模型上仍然存在，经过指令微调的模型差异更大。二手摘要说模型用名词化结构的比例是人的 1.5 到 2 倍，这个数字没核对正文。

两点保留意见：

- burstiness 是 GPTZero 早期用的指标，它自己的支持页面写明 2023 年秋天之后不再用它做检测。它不能用来判断"是不是 AI 写的"，这里只拿它当文字节奏的一个量。
- 维基百科那份清单自己说，这些特征只是可能的迹象，很多带这些特征的文字是人写的。

## 实测：这些指标能不能把 V4 分出来

只数正文段落，去掉标题、列表、表格、注释和文末来源。竞对文章的数字受抓取噪声影响，只作参照。

| 指标 | V1 超长 | V1-R3 | V2 | V3 | V4（用户认可） | 四篇竞对的范围 |
|---|---|---|---|---|---|---|
| 平均句长（词） | 12.0 | 13.3 | 12.4 | 16.4 | 17.0 | 15.4 到 22.5 |
| 句长标准差 | 6.0 | 4.9 | 5.2 | 5.6 | 7.3 | 7.0 到 19.2 |
| 短句占比（6 词以内） | 22% | 9% | 14% | 3% | 7% | 0% 到 11% |
| 长句占比（25 词以上） | 2% | 0% | 0% | 3% | 14% | 13% 到 17% |
| 否定对举，每千词 | 0.4 | 0 | 1.0 | 0 | 0 | 0 到 1.4 |
| AI 常用词，每千词 | 0 | 0 | 0 | 0 | 0 | 0 到 12.9 |
| 句尾 -ing 分句，每千词 | 0.9 | 0.9 | 1.0 | 0 | 0.5 | 1.4 到 2.7 |
| 三连并列，每千词 | 3.1 | 2.8 | 3.3 | 0 | 2.3 | 2.0 到 6.1 |
| 破折号，每千词 | 0 | 0 | 0 | 0 | 0 | 0.7 到 15.2 |

读法：

- 句长标准差和长句占比把 V4 和前四版分开了，V4 落进了竞对文章的范围。
- AI 常用词、否定对举、破折号在五版里都接近 0。写手本来就不犯这些毛病，为它们加检查没有收益。
- 第 7 名竞对 masarishop.com 每千词 12.9 个 AI 常用词，是这一项里唯一明显偏高的。
- 局限：只有一篇文章；AI 常用词表是主线程自己列的 30 来个词，不是维基百科的原表；句子切分是简单规则。

## 建议

| 做法 | 建议 | 理由 |
|---|---|---|
| 把四个理论写成理论卡或写进写手定义 | 不做 | 写手靠范文卡已经学会了；Anthropic 的 skill 指南说只加模型不知道的东西；开发文档已经比 skill 长 |
| `draft_stats.py` 加句长标准差和长句占比 | 已做（D061）：只列不判，太齐加提示 | 实测有区分力；能数的东西交给脚本；两条参考线是暂定值，等 3 篇的数据重定 |
| 加 AI 常用词、否定对举、破折号的检查 | 不做 | 实测没有区分力 |
| 恢复句长上限 | 不要 | 前三版句子齐刷刷的短，和那条上限对得上 |
| 范文卡补一条"细节" | 等下一篇 | 四点里只有这一点范文卡没有单独教；V4 已经做到了，再出问题时拿用户认可的段落补 |

## 来源

- Wikipedia:Signs of AI writing：<https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing>（原页面核对前四成）；报道见 <https://techcrunch.com/2025/11/20/the-best-guide-to-spotting-ai-writing-comes-from-wikipedia/>
- Reinhart 等，Do LLMs write like humans? Variation in grammatical and rhetorical styles，PNAS 122（2025）：<https://arxiv.org/abs/2410.16107>（摘要核对）
- GPTZero，How do I interpret burstiness or perplexity?：<https://support.gptzero.me/hc/en-us/articles/15130070230551-How-do-I-interpret-burstiness-or-perplexity>（搜索摘要）
- Gary Provost：<https://en.wikipedia.org/wiki/Gary_Provost>；"This sentence has five words"一段见 <https://vanderburg.org/etc/quotes/provost-five>（搜索摘要，各处转引的文字有出入）
- Classic style：<https://criticalthinkeracademy.com/courses/22120/lectures/315866>（搜索摘要，二手）
- 具体性：Marketing Week，To create strong memories, use concrete language：<https://www.marketingweek.com/strong-memories-concrete-language/>；Hopkins 的摘录 <https://capitalismmagazine.com/2000/09/advertising-in-one-lesson-specifics-beats-superlatives-every-time>（搜索摘要）
