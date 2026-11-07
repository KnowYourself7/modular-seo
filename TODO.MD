# TODO List
- 模板加载需要提前加载，不能在每一步骤最后的输出清单才加载
- check_setup.sh 第 56 行用 `pwd` 推仓库根，经 `~/.claude/skills/` 软链接运行时算成 `~/.claude`，三个子代理被误报"缺失"（退出码 3）。改 `pwd -P`，补软链接下运行的测试（2026-11-02，sweater-vest-outfits-for-men 发现）
- PERPLEXITY_API_KEY 开工就拦，但增益规划第 3 步才用；本次用 Exa 替代取二手材料。待定：降为 WARN 或支持 Exa 作为 fetch_research.sh 的后端
- fetch_serp.sh 摘要表"客户页面"同一个 URL 列了两次（AI 概览引用重复），要去重
- 定位第三步"不是博客为主就停下"和"混合意图选一种"两条规则没有判定门槛，sweater vest 一词（博客 2 / 分类页 3 / 社交帖子 2）两条都能套；需要写清：社交帖子算不算信息型、"占多数"是过半还是最多
- 客户事实卡"买家画像"只摘了户外聚会相关的 3 个（为 Memorial Day 一篇写的），换题就不够用；客户事实卡应收全部画像或只写指针
- 落地页和关键词品类不一致时（sweater vest 词 → suit vests 页），"落地页帮不到任务句结果就停下"的判据不清：用户坚持时怎么写进定位卡
- 覆盖第 1 步：primary keyword 不在 DataForSEO Labs 词库时（keyword_info null，suggestions/related 都 items 为空，退出码 4），skill 没写怎么办。本次用户选种子词 "sweater vest outfit men"（880/月，最近的收录变体）。待定：fetch_keywords.sh 退出码 4 时提示"种子词未收录"，SKILL.md 加一条"先 overview 查近义变体，换种子词，primary keyword 不变，种子词记进需求面原料"
- 竞对共有的结构元素可能落进定位卡"不能写成"（两篇都有文末推荐单品 vs "不能写成单品购物清单"），聚焦第 5 步没写这种情况先按哪个
- 共识门槛已改"不少于一半"并列出各篇数的门槛；竞对不足 3 篇时，社交帖子（Reddit）可否补位做阅读，待定
- 一篇一个阅读员实例，同一需求面由不同实例评"充分 / 薄弱"，尺度没有校准；缺口分精度只到档，不到小数。先接受，三篇写完看偏差（2026-11-03）
- 知识卡 index.md 没有模板，第一次建要自己按 SKILL.md 列的 8 个字段拼；加 templates/知识卡index.md，或让 onboarding-seo-client 建空表
- 一级来源五类（研究、标准、行业报告、官方数据、行业权威出版物）里放不下"大学就业中心着装规范"这类机构指南，本次归"标准"
- 增益规划第 3 步 d 的核实链 WebFetch → Exa 常用：Permanent Style 对 WebFetch 返回 403，Real Men Real Style 断连，都靠 Exa web_fetch 取到
- 客户不卖关键词对应的品类时（COOFANDY 无毛衣背心），阶梯表前两级（客户一手、内部人原话）天然为空，skill 没提示这种情况要不要在定位时就预警
- brief 组装：待补不进 brief（用户 2026-11-02 定）。复制各卡时去掉"待补"节，合并成单独一张 `05-待补.md`，每条标 [卡名]；brief 剩七节。要改 SKILL.md 大纲第 0 步、templates/brief.md，新增 templates/待补.md，卡片链表加一行
- draft-writer 规则"品牌名只出现在内链锚文本句和作者自介里，不写卖点句"和答题卡必放组件"文末推荐单品"（竞对共有，用户确认放）冲突；skill 没写推荐单品节怎么写
- 增益卡"引用的知识卡"不再复制四行（用户 2026-11-02 定）：位置表只写 K<NNN>，派写手和评审时任务文本加知识卡目录路径，按编号读卡。要改 SKILL.md 卡片链"两个例外"、增益规划第 4 步和完成标准、templates/增益卡.md、agents/draft-writer.md 和 draft-reviewer.md 的输入与出链检查
- 核心立场说太满（"里面配白或浅蓝衬衫，只换裤子和鞋"），和周末、90s 搭配矛盾，到评审 R1 才被"论点一致"抓出，3 处硬伤同源。增益规划完成标准加一条：立场对照答题卡全部必答话题过一遍，不能有话题和它冲突
- 元信息合同的图片 alt 由大纲写，没对照增益卡的知识卡口径（灰背心配 charcoal 裤撞 K007），写手才发现；大纲轮 2 校对加"alt 描述的搭配不违反引用的知识卡"
- 写手回复要求"只报一句"，实际回了一段（含口径冲突说明）；冲突这类信息有用，考虑让写手写进草稿待补注释，回复仍一句
- 成稿像论文：写手规则"原句取自引用的知识卡，不改主体和确定程度"让写手只敢逐字引用（"X says: '...'"），阶梯表"翻译研究"没落实。改为：结论用读者场景里的话转述，出处做行内链接，原句只在必要时引一次
- 取材只按"一级、可核实"选来源，不看和读者问题贴不贴（Permanent Style 讲一般针织、Northwestern 讲求职面试），写手被迫补免责句（"its 'vest' can mean any kind of vest"）。增益规划第 3 步加"贴题"判据；禁止推导由写手遵守，不写进正文当免责声明
- 核心立场的"反共识"支撑逼出假想敌（"That's why 'it goes with anything' is the wrong rule"），反驳的是竞对而不是读者的想法。立场应针对读者的顾虑或现在的做法，不针对竞对原话
- 落地页和关键词品类不一致（毛衣背心 vs 西装马甲）在成稿里变成硬拐（"the same tie rule applies to men's suit vests"）；定位时标的疑问没有拦截力，应当定位阶段就停
- 评审主观六条不衡量"读起来像不像人话"：引文堆砌、免责句、假想敌都没扣分，"语言节奏"给了 3 分。加一条"读感/口吻"：像懂行的人在说话，不像引文汇编
- draft-reviewer 把 bucket brigade（"Sound familiar?"、"Here's the thing:"）记成 AI slop 扣分，和用户要的口语化写法冲突。AI slop 定义要区分"零信息套话"和"承接短句"；语气卡可加一行是否允许 bucket brigade
- 定位时把"客户事实卡没写毛衣背心"当成"客户不卖毛衣背心"，没打开落地页核实；实际 mens-suit-vests 有 4 款针织背心（$31.99–$58.99，含 argyle 款）。错误一路传到增益卡（没用客户一手）、大纲（Shop the Pieces 不推背心）、草稿（每个图位写"图中背心非本品牌产品"）。定位第三步"落地页帮不到任务句结果就停"必须先打开落地页看在售商品，不能只读客户事实卡
- 客户事实卡"品类"和"可引流页面"缺毛衣背心；onboarding 或客户卡核验应以官网集合页为准补全
- 旧文处理是盲选：定位只停下问"新写替换还是修订"，不读旧文（462cf8e 去掉了抓旧文）。外部评审发现旧文 2026-09-17 才发、有 6 张实拍、FAQ、比例矩阵、7 条站内链接、被 AI 概览引用；不看旧文没法做这个决定。考虑恢复"抓旧文，出一张旧文事实卡（发布日、H 结构、图数、内链、是否被 AI 概览引用）"再问
- 外部 SEO 评审指出：Gentleman's Gazette "keep them under your vest" 原文语境是西装马甲（waistcoat），不是毛衣背心；K003 适用条件写成"马甲或背心"偏宽，取材核实时没把语境读全
- 写手规则缺用户要的对话式写法（2026-11-02 三轮反馈）：开头 introduction 问答直答；Key Takeaways 放 intro 之后（语气卡和大纲现在默认放文末）；H2 首句自问自答；段间 bucket brigade；节尾按用户旅程引下一节；引客户页用 "If you're looking for X, take a look at our Y"（现规则禁"我们的产品"）；规则类内容写成段落，不是加粗要点。要改 agents/draft-writer.md、大纲节骨架规则、draft-reviewer 的 AI slop 和"每节首句独立成答"两处判据
- writing-seo-articles/SKILL.md 去重后仍有 617 行，Anthropic skill 写法指南建议 SKILL.md 不超过 500 行，参考材料拆成单独文件按需读。等三篇文章写完，看哪些节每次都要读、哪些只在某个模块用（候选：定位第四步格式表、增益规划阶梯表和增益类型表、大纲元信息合同表），再拆

## 文章写作：内容和衔接需求（2026-11-03 汇总，细化第 25、27、29、30、35 条）

来源是 sweater-vest-outfits-for-men 一篇的三轮反馈。目标一句：像懂行的人在说话，一段勾着一段往下读，不是信息堆积或引文汇编。要改的文件：`agents/draft-writer.md`、`agents/draft-reviewer.md`、`templates/语气卡.md`、`templates/brief.md`、SKILL.md 大纲轮 1 骨架规则。

- 开头 introduction：第一段用问答直接回答原话问题（"Wondering how to…? Start with…"），50 词上下，兼做精选摘要段；后面两三段用 bucket brigade 把读者带进正文。现在 draft-writer 没有 introduction 规则
- Key Takeaways 放 introduction 之后，不放文末。语气卡、大纲轮 1、draft-writer 三处的默认位置都要改
- H2 首句：用读者会问的小问题开头，紧接着自己回答。draft-reviewer 现判"每节首句独立成答"，改为"首句或问答对里的答句能独立成答"，否则问句开头会被扣分
- 段间 bucket brigade：从第二段起，每段开头是一个钩子或上一段引出的问题（"But here's the catch:"、"What about navy?"、"Do you even need a tie?"），不平铺事实。draft-reviewer 的 AI slop 定义要分开"零信息套话"和"承接短句"，承接短句不扣分；语气卡加一行"允许 bucket brigade：是 / 否"
- 节尾过渡：每节最后一句按读者解决问题的先后引出下一节（"Once you've settled on a color, the next decision is the neckline."）。大纲节可加一列"引出下一节的问题"，让写手照着接
- 引客户页面：用 "If you're looking for X, take a look at our Y" 这类自然句式，允许 our。和 draft-writer"品牌名只出现在内链锚文本句和作者自介里"冲突，要放宽为"内链句可用 our，不写卖点"
- 来源写法：结论用读者场景里的话转述，出处做行内链接，原句只在必要时引一次；不写 "X says: '…'" 的引文堆砌，不写免责式防御句（知识卡的禁止推导由写手遵守，不进正文）
- 规则类内容写成段落，不写成加粗要点清单；加粗要点只留给 Key Takeaways
- 核心立场针对读者的顾虑或现在的做法，不针对竞对原话，不树假想敌
- 评审加"读感 / 口吻"一条：引文堆砌、免责句、假想敌、平铺事实都在这条扣分
- 行业库多客户共用：同行业两个客户引用同一张知识卡，两篇文章会不会同质化、互相成为"对手写得出来的"。index 已记 `<客户>/<slug>`，规则（换补法、限次数）等调研结果再定（2026-11-03）
