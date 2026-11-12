# 调研：博客正文里的外链和引用怎么放

日期：2026-11-09。起因：first date outfit men 草稿 V1 正文约 30 个外链，用户指出"放了竞对的超链接"；主线程随后把规则写成"正文一个外链都不放"（D054），超出了用户的要求。这份调研用来重新定规则。

## 结论

1. 可以放外链，Google 明说引用来源能建立可信度。它不是排名因素，不用为了 SEO 硬加。
2. 外链放在行内，贴着它支撑的那句话。文末的来源清单是补充，不是替代。
3. 只链读者会想核对的事实：数字、调查结果、反常识的说法。数量少而准。
4. 不链竞对：和本文抢同一个搜索词的页面、卖同类产品的品牌和零售商。要提就点名不加链接。
5. 这个搜索词排在前面的品牌博客几乎不放引用类外链，站内链接很多。
6. 引一句有名有姓的原话是可以的，对 AI 搜索的可见度还有帮助。
7. 链接属性：信得过的来源用普通链接；`nofollow` 只给信不过的来源；付费或联盟链接标 `sponsored`。

## 依据

### Google 官方（2026-11-09 打开原页面核对）

页面：Link best practices for Google，"External links: link to other sites"一节。原文：

> Linking to other sites isn't something to be scared of; in fact, using external links can help establish trustworthiness (for example, citing your sources). Link out to external sites when it makes sense, and provide context to your readers about what they can expect.

> Use `nofollow` only when you don't trust the source, and not for every external link on your site.

同一页给的"好例子"是把研究的出处写在句子里并链过去，是行内引用，不是文末清单。

同一页对锚文本的要求：描述性、简短、和两头的页面都相关；不要塞关键词；链接之间留出文字，不要连成一串。对数量："There's no magical ideal number of links a given page should contain. However, if you think it's too much, then it probably is."

### Google 的人怎么说（搜索摘要，没打开原文）

John Mueller 2016 年说外链不是排名因素，链到别的网站不会让你排得更好；多家媒体转述他的立场是外链该为读者服务。Search Engine Journal 指出他 2019 年的一段视频说法略有出入。

### 行内还是文末（搜索摘要，都是从业者博客，没有 Google 出处）

通行的建议是两者并用：具体的事实和数字用行内链接，离它支撑的那句话越近越好；引用的研究多时文末再加一份简短的来源清单。普通博客文章以行内链接为主，脚注式引用适合几十条参考文献的页面。

### 要不要链竞对（搜索摘要）

Semrush 建议不要链到竞对，尤其是和你抢同一个关键词的页面。Rank Math 建议链到互补的资源和权威站点。Neil Patel 的说法是可以提到别的品牌和网站但不加链接。这些是谨慎的惯例，没有对照实验。

### AI 搜索时代（论文摘要打开核对；分项数字来自二手摘要）

Aggarwal 等人的 GEO 论文（KDD 2024，arXiv 2311.09735）摘要原文说，优化手法能让内容在生成式搜索的回答里可见度最多提高 40%。二手摘要说其中效果最好的三种是加引语、加统计数字、标明来源。分项百分比各家说法不一，没核对正文表格。

### 这个词的 SERP 里实际怎么做（2026-11-09 用已抓的正文统计）

| 页面 | 正文词数 | 站内链接 | 外部链接 | 外链是什么 |
|---|---|---|---|---|
| 第 2 名 theessentialman.com（独立博客） | 约 2,900 | 6 | 32 | 15 个联盟购物链接，几个品牌，1 个研究出处 |
| 第 5 名 hockerty.com（品牌） | 约 2,900 | 59 | 66 | 54 个 Instagram 嵌入，其余是社交分享和姐妹品牌，引用类 0 |
| 第 7 名 masarishop.com（品牌） | 约 2,500 | 13 | 2 | 支付服务商，引用类 0 |
| 第 8 名 menswearhouse.com（品牌） | 约 1,600 | 23 | 0 | 无 |
| COOFANDY 旧文 | 约 2,600 | 15 | 3 | 2 个验证码服务，1 个链到第 2 名的竞对 |

没有一篇有文末来源清单。品牌博客的做法是站内链接多、引用类外链接近零。唯一引用研究的是独立博客。COOFANDY 旧文里有一条链到了排第 2 名的竞对。

## 给 COOFANDY 的建议

| 事项 | 建议 | 理由 |
|---|---|---|
| 正文放不放外链 | 放，3 到 5 条 | Google 说引用来源有助于可信度；竞对都不放，这是差异 |
| 链给谁 | 研究、调查、官方数据的原始页面 | 一手来源，和我们不抢词、不抢客 |
| 男装媒体（GQ、Esquire 等） | 点名不加链接 | 它们和我们抢读者，页面上还有别的品牌的购物链接。这一条要用户确认 |
| 其他男装品牌、零售商、抢同一个词的页面 | 不链，也尽量不提 | 行业惯例 |
| 链在哪 | 行内，贴着那句话 | Google 的例子和行业建议都是这样 |
| 文末 Resources | 保留，列全部来源 | 用户要求；没加行内链接的来源也能在这里查到 |
| 引原句 | 可以，全文一两处，写明是谁 | 作者卡允许引第三方并注明媒体；对 AI 搜索可见度有帮助 |
| 链接属性 | 普通链接；不加 nofollow | Google 说 nofollow 只给信不过的来源 |

## 来源

- Google Search Central，Link best practices for Google：<https://developers.google.com/search/docs/crawling-indexing/links-crawlable>（原页面核对）
- Aggarwal 等，GEO: Generative Engine Optimization：<https://arxiv.org/abs/2311.09735>（摘要核对）
- Search Engine Journal，Google: Linking to authoritative sites won't help SEO：<https://www.searchenginejournal.com/google-linking-to-authoritative-sites-wont-help-seo/492850>（搜索摘要）
- Search Engine Roundtable，Google: Outbound Links Are Not A Ranking Factor：<https://www.seroundtable.com/google-says-outbound-links-are-not-a-ranking-factor-21545.html>（搜索摘要）
- Search Engine Journal，Outbound links and SEO：<https://www.searchenginejournal.com/outbound-links-and-seo/422048/>（搜索摘要）
- Health Writer Hub，Referencing in consumer health writing：<https://www.healthwriterhub.com/referencing-in-consumer-health-writing/>（搜索摘要）
- Semrush，Reciprocal links：<https://semrush.com/blog/reciprocal-links>（搜索摘要）
- Lockedown SEO，Link to competitors：<https://lockedownseo.com/link-to-competitors-seo/>（搜索摘要）
- HubSpot，External linking best practices：<https://blog.hubspot.com/blog/tabid/6307/bid/235/no-website-is-an-island-why-and-how-to-link-to-others.aspx>（搜索摘要）
