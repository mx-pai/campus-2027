/* ============================================================
 * 2027 届秋招 · 唯一数据源（Single Source of Truth）
 * 报告页与投递驾驶舱都从这里读取，监控自动化只改这个文件。
 * 结构：window.QZ = { meta, companies:[...] }
 * 字段说明见文件末尾注释。修改后请同步 bump meta.lastUpdated 并 unshift 一条 changelog。
 * ============================================================ */
window.QZ = {
  meta: {
    lastUpdated: '2026-07-26',
    season: '2027届（2026招聘季）',
    /* 当前追踪方向（监控/爬虫据此聚焦；页面以此为默认视图）。可改成 dirs 里的任意组合。 */
    activeDirs: ['ios', 'agent'],
    /* 方向注册表：label 显示名 / icon 图标 */
    dirs: {
      ios:     { label: 'iOS 客户端',  icon: '' },
      agent:   { label: 'Agent 全栈', icon: '🧠' },
      backend: { label: '后端开发',    icon: '⚙️' },
      frontend:{ label: '前端开发',    icon: '🎨' },
      algo:    { label: '算法/大模型', icon: '📊' },
      product: { label: '产品经理',    icon: '📋' }
    },
    /* 每个方向的抓取/检索关键词（爬虫与监控用来判断岗位相关性、聚焦搜索） */
    dirKw: {
      ios:     ['iOS', 'Swift', 'Objective-C', 'SwiftUI', '客户端', '移动端', 'Cocoa'],
      agent:   ['Agent', '智能体', '大模型', 'LLM', 'RAG', 'MCP', 'AIGC', 'LangChain', 'AI 应用', '全栈'],
      backend: ['后端', 'Java', 'Go', 'Golang', '分布式', '微服务', '服务端', 'C++'],
      frontend:['前端', 'React', 'Vue', 'TypeScript', '大前端', 'Web 前端'],
      algo:    ['算法', '机器学习', '深度学习', 'NLP', 'CV', '推荐', '多模态'],
      product: ['产品', '产品经理', 'PM', '需求分析']
    },
    changelog: [
      { date: '2026-07-26', text: '初版：收录 21 家公司，覆盖互联网大厂 + 硬科技 + 游戏 + AI + 跨境；新增可切换方向体系。' }
    ]
  },

  /* dir: ios | agent | both ; badgeClass: dl-urgent | dl-soon | dl-ok */
  companies: [
    { co:'米哈游', en:'miHoYo', dir:'ios', hot:true, ai:false, urgent:true,
      batch:'提前批', role:'客户端开发(Unity/C++/iOS)', deadline:'2026-07-27',
      badge:'技术提前批 7.27 截', badgeClass:'dl-urgent',
      url:'https://jobs.mihoyo.com/m', site:'jobs.mihoyo.com',
      channelHtml:'<a href="https://jobs.mihoyo.com/m">jobs.mihoyo.com</a>',
      keyNodes:'<b>技术提前批 7.6–7.27（本周截止，最紧急）</b>，免笔试直通面试特权；正式批预计 8 月初启动（八大类岗位全面开放）。',
      relevant:'<b>客户端开发（Unity/C++/iOS/Android）</b>是核心岗；服务端/引擎/图形学/渲染/AI 算法/大模型应用。普遍 16 薪+，六险一金+补充公积金；限投 1 岗，建议优先投客户端/iOS。',
      openNote:'技术提前批 7.6', quickNote:'<b style="color:#e11d48">7.27 截</b>（免笔试直通）',
      note:'技术提前批7.27截！免笔试直通' },

    { co:'京东', en:'JD', dir:'both', hot:true, ai:false, urgent:true,
      batch:'提前批', role:'TET 技术管培（客户端/iOS）', deadline:'2026-07-31',
      badge:'TET 7.31 截', badgeClass:'dl-urgent',
      url:'https://campus.jd.com', site:'campus.jd.com',
      channelHtml:'<a href="https://campus.jd.com">campus.jd.com</a>',
      keyNodes:'<b>TET 管培生提前批 7.3 开启，7.31 截</b>；技术/运营/供应链三方向。',
      relevant:'技术岗总包 44–64 万（20 薪结构）。截止在即，最紧急之一。',
      openNote:'7.3 TET', quickNote:'<b style="color:#e11d48">7.31 截</b>',
      note:'7.31截，最紧急；内推加速' },

    { co:'美团', en:'Meituan', dir:'both', hot:true, ai:true, urgent:true,
      batch:'提前批', role:'客户端开发 / 北斗·LongCat', deadline:'2026-07-31',
      badge:'技术专项 7 月底', badgeClass:'dl-urgent',
      url:'https://zhaopin.meituan.com', site:'zhaopin.meituan.com',
      channelHtml:'<a href="https://zhaopin.meituan.com">zhaopin.meituan.com</a>（北斗计划 /web/beidouprogram）',
      keyNodes:'<b>北斗计划 6.3 启动</b>（网申 6.3–7.3，技术岗专项 7 月底正式开启）；LongCat 大模型人才校招全球启动。北斗/LongCat 顶尖人才多免笔试直通。',
      relevant:'大模型/自动驾驶/无人机/具身智能/智能决策；客户端开发、AI 应用研发均在列，AI 岗占比约 75%+，base 北京/上海/深圳/成都/香港。',
      openNote:'北斗 6.3 / LongCat 已开', quickNote:'<b style="color:#e11d48">技术专项 7 月底</b>',
      note:'北斗6.3-7.3；技术专项7月底' },

    { co:'字节跳动', en:'ByteDance', dir:'both', hot:true, ai:true, urgent:false,
      batch:'提前批', role:'iOS AI产品研发 / Seed大模型', deadline:'2026-08-02',
      badge:'AI PM 早鸟 8.2 截', badgeClass:'dl-soon',
      url:'https://jobs.bytedance.com/campus', site:'jobs.bytedance.com/campus',
      channelHtml:'<a href="https://jobs.bytedance.com/campus">jobs.bytedance.com/campus</a>',
      keyNodes:'Seed 2027 大模型校招（实习 4 月、全职约 7 月启动）；<b>AI 产品经理早鸟通道 8.2 截</b>（上海/北京/深圳巡面，最快 2 天直通 Offer）。可同时投多个意向岗位，流程约 2–3 周。',
      relevant:'客户端/iOS（如「iOS AI 产品研发」20–40K·15 薪、国际支付 iOS 实习 350–500 元/天）；2026 战略「勇攀高峰」，AI 人才配「豆包股」激励。',
      openNote:'Seed 7 月 / AI PM 早鸟已开', quickNote:'AI PM 早鸟 8.2 截',
      note:'AI PM早鸟8.2截；Seed约7月开' },

    { co:'小米', en:'Xiaomi', dir:'both', hot:true, ai:true, urgent:true,
      batch:'提前批', role:'客户端/大前端 / AI Agent', deadline:'2026-08-04',
      badge:'顶尖提前批 8.4 截', badgeClass:'dl-soon',
      url:'https://www.mi.com', site:'小米招聘公众号',
      channelHtml:'「小米招聘」公众号 / 校招门户',
      keyNodes:'<b>全球顶尖人才提前批 6.5 启动，8.4 截</b>；正式批网申 9 月启动（网申→笔试(部分技术岗)→面试 2–3 轮→Offer）。',
      relevant:'顶尖人才专项明确含「AI Agent 工程师」「客户端/大前端」；方向覆盖 AI/大模型/具身智能、操作系统/芯片、智能驾驶、人车家全生态·AI Agent。雷军 6.5 官宣，简历突出 AI Agent+客户端架构经验。',
      openNote:'顶尖人才提前批 6.5', quickNote:'8.4 截',
      note:'顶尖人才提前批8.4截；雷军官宣' },

    { co:'阿里巴巴', en:'Alibaba', dir:'both', hot:true, ai:true, urgent:false,
      batch:'提前批', role:'客户端开发 / AI Agent优化工程师', deadline:'2026-08-23',
      badge:'T-Star 8.23 截', badgeClass:'dl-soon',
      url:'https://talent.alibaba.com', site:'talent.alibaba.com',
      channelHtml:'<a href="https://talent.alibaba.com">talent.alibaba.com</a>',
      keyNodes:'<b>阿里星顶尖人才计划 6.29 启动</b>（覆盖 2026.11–2027.10 毕业）；<b>淘天 T-Star 网申 6.23–8.23</b>，星计划/T-Star 通道可投至 12.31。综面→专业面→面谈→Offer。',
      relevant:'<b>AI 岗占比超 80%</b>，新增「AI Agent 优化工程师 / Agent Infra 工程师」等 7 类岗位；iOS 客户端常规岗同步开放，base 杭州/北京/上海/新加坡。',
      openNote:'阿里星 6.29 / T-Star 6.23', quickNote:'T-Star 8.23 截，星计划至 12.31',
      note:'T-Star 8.23截；阿里星至12.31' },

    { co:'腾讯', en:'Tencent', dir:'both', hot:true, ai:true, urgent:false,
      batch:'提前批', role:'iOS开发(腾讯会议) / 青云·AI应用', deadline:'2026-09-30',
      badge:'测评至 9 月', badgeClass:'dl-ok',
      url:'https://join.qq.com', site:'join.qq.com',
      channelHtml:'<a href="https://join.qq.com">join.qq.com</a>（青云计划 join.qq.com/m/qingyun.html）',
      keyNodes:'<b>青云计划 2027 简历投递 7.15 全球启动</b>；TEG 技术提前批 7.11；实习 3 月已启动（10000+ 实习 Offer、技术岗扩招 36%）。网申→在线测评（至 9 月）→多轮面试→Offer 滚动发放。',
      relevant:'iOS 开发（腾讯会议等）要求 OC/Swift/C++、音视频优先；AI 应用开发岗扩招。「无限复活」可随时切岗/并行面。',
      openNote:'青云 7.15 / TEG 7.11', quickNote:'测评至 9 月',
      note:'青云7.15起；测评至9月' },

    { co:'携程', en:'Trip.com', dir:'both', hot:true, ai:true, urgent:false,
      batch:'实习转正式', role:'移动端(iOS) / Agent开发', deadline:'2026-09-30',
      badge:'招满即止', badgeClass:'dl-ok',
      url:'https://careers.ctrip.com/m/#/campus', site:'careers.ctrip.com',
      channelHtml:'<a href="https://careers.ctrip.com/m/#/campus">careers.ctrip.com 校招</a>',
      keyNodes:'2027 届留用实习生网申 <b>3 月起招满即止</b>；正式校招预计 8–9 月启动（网申→在线测评→AI 面试→专业笔试(研发/设计)→面试→Offer 滚动）。',
      relevant:'<b>同时命中两端</b>：移动端开发工程师（iOS/Android）+ <b>Agent 开发工程师（一站式 AI Agent 交付平台）</b>。技术类实习约 300 元/天+20 补贴，上海总部。',
      openNote:'留用实习 3 月 / 正式 8–9 月', quickNote:'招满即止',
      note:'27届留用实习3月起；正式批8-9月' },

    { co:'哔哩哔哩', en:'Bilibili', dir:'ios', hot:true, ai:false, urgent:false,
      batch:'提前批', role:'跨平台开发(C端,iOS优先)', deadline:'2026-09-30',
      badge:'网申至 11 月', badgeClass:'dl-ok',
      url:'https://jobs.bilibili.com/campus', site:'jobs.bilibili.com/campus',
      channelHtml:'<a href="https://jobs.bilibili.com/campus">jobs.bilibili.com/campus</a>',
      keyNodes:'B-UP 顶尖技术人才项目+27 届暑期实习已启动；正式秋招网申 8 月初–11 月，笔试 8 月中旬起，面试 8 月中旬起，Offer 8 月下旬起。',
      relevant:'跨平台开发工程师（C 端业务，含 iOS/Android）明确要求「兼会 iOS」优先；后端/多媒体中台/搜索大模型算法/游戏。每人限 2 个志愿，内推优先筛选。',
      openNote:'B-UP 顶尖技术已开 / 正式 8 月初', quickNote:'网申至 11 月',
      note:'B-UP顶尖技术项目；正式批8月初' },

    { co:'快手', en:'Kuaishou', dir:'both', hot:true, ai:true, urgent:false,
      batch:'提前批', role:'快Star·音视频/AI架构', deadline:'2026-10-15',
      badge:'快 Star 7.14 起', badgeClass:'dl-ok',
      url:'https://campus.kuaishou.cn', site:'campus.kuaishou.cn',
      channelHtml:'<a href="https://campus.kuaishou.cn">campus.kuaishou.cn</a>',
      keyNodes:'<b>快 Star 顶尖技术计划 7.14</b>；实习 3.12 起（网申→笔试→面试 3.16 起→Offer）。1–2 轮业务面+HR 面，部分游戏岗笔试、其余认知测评；一次限投 1 岗、结束可重投。',
      relevant:'工程/算法/音视频/AI 架构等方向。',
      openNote:'7.14 快 Star', quickNote:'实习 3.12 起',
      note:'快Star 7.14起' },

    { co:'网易互娱', en:'NetEase', dir:'ios', hot:true, ai:false, urgent:false,
      batch:'提前批', role:'游戏客户端(iOS)技术', deadline:'2026-10-15',
      badge:'雷火正式批 10.15 截', badgeClass:'dl-ok',
      url:'https://campus.game.163.com', site:'campus.game.163.com',
      channelHtml:'<a href="https://campus.game.163.com">campus.game.163.com</a>',
      keyNodes:'<b>互娱 2027 校招 7.21 网申开启</b>（广州/上海/杭州），多批次笔试 7 月下旬起；雷火正式批 10.15 截；招聘约 2000 人。',
      relevant:'客户端/iOS 游戏客户端技术岗，高转正率实习专项；互娱年薪约 25 万/年。',
      openNote:'7.21', quickNote:'雷火正式批 10.15 截',
      note:'7.21开；雷火正式批10.15截' },

    { co:'滴滴', en:'DiDi', dir:'both', hot:true, ai:false, urgent:false,
      batch:'提前批', role:'客户端/iOS研发', deadline:'2026-10-15',
      badge:'提前批 7.17', badgeClass:'dl-ok',
      url:'https://campus.didiglobal.com', site:'campus.didiglobal.com',
      channelHtml:'<a href="https://campus.didiglobal.com">campus.didiglobal.com</a>',
      keyNodes:'',
      relevant:'客户端/iOS 研发岗，提前批 7.17 开启。',
      openNote:'7.17', quickNote:'—',
      note:'提前批7.17' },

    { co:'小红书', en:'XHS', dir:'ios', hot:true, ai:false, urgent:false,
      batch:'实习转正式', role:'iOS社区技术 / Product Engineer', deadline:'2026-10-15',
      badge:'转正 8–10 月', badgeClass:'dl-ok',
      url:'https://campus.xiaohongshu.com', site:'campus.xiaohongshu.com',
      channelHtml:'<a href="https://campus.xiaohongshu.com">campus.xiaohongshu.com</a>',
      keyNodes:'',
      relevant:'工程研发实习 3 月起、转正 8–10 月；Product Engineer 计划；<b>iOS 社区技术 25–50K·16 薪</b>。',
      openNote:'实习 3 月 / 转 8–10 月', quickNote:'iOS 25–50K×16',
      note:'iOS 25-50K×16；转正8-10月' },

    { co:'蚂蚁集团', en:'Ant', dir:'agent', hot:true, ai:true, urgent:false,
      batch:'提前批', role:'金融科技·AI研发', deadline:'2026-10-15',
      badge:'金融科技 7.21', badgeClass:'dl-ok',
      url:'https://www.antgroup.com', site:'蚂蚁集团招聘公众号',
      channelHtml:'蚂蚁集团招聘公众号 / 官网',
      keyNodes:'',
      relevant:'金融科技提前批 7.21，AI 研发方向。',
      openNote:'7.21 金融科技', quickNote:'—',
      note:'金融科技提前批7.21' },

    { co:'SHEIN希音', en:'SHEIN', dir:'agent', hot:true, ai:false, urgent:false,
      batch:'正式批', role:'信息技术·算法/后台', deadline:'2026-10-15',
      badge:'网申 8.28 起', badgeClass:'dl-ok',
      url:'https://careers.shein.cn', site:'careers.shein.cn',
      channelHtml:'<a href="https://careers.shein.cn">careers.shein.cn</a>',
      keyNodes:'27 届秋招：网申 8.28 起，测评 9.1、笔试(部分岗)9 中旬、面试 9 中旬、Offer 10 上旬。',
      relevant:'信息技术类（Java/前端/后台/Go/算法/数据挖掘/测试/安全）；移动端岗位较少，更偏后端/算法/前端，Agent 全栈可投算法/后台。base 广州/南京/深圳/上海。',
      openNote:'正式批 8.28 网申', quickNote:'Offer 10 上旬起',
      note:'网申8.28起；iOS岗稀缺' },

    { co:'拼多多', en:'PDD', dir:'ios', hot:true, ai:false, urgent:false,
      batch:'提前批', role:'客户端研发工程师(iOS)', deadline:'2026-11-30',
      badge:'至 11 月底', badgeClass:'dl-ok',
      url:'https://careers.pddglobalhr.com', site:'careers.pddglobalhr.com',
      channelHtml:'<a href="https://careers.pddglobalhr.com">careers.pddglobalhr.com</a>（云帆计划）',
      keyNodes:'2027 届秋招提前批 7 月中旬开启、持续至 11 月底；笔试密集于 9–11 月、多轮技术面，HC 多但节奏快强度高。',
      relevant:'客户端研发工程师 25–45K·16 薪，明确要 iOS/Android 经验、Swift/OC/C++、组件化与<b>端上 AI（AIGC/端智能）</b>。总包白菜档 48–54 万、SSP 63–72 万。',
      openNote:'7 月中旬', quickNote:'至 11 月底',
      note:'云帆计划；25-45K×16' },

    { co:'华为', en:'Huawei', dir:'both', hot:true, ai:true, urgent:false,
      batch:'提前批', role:'终端客户端 / 天才少年·AI', deadline:'2026-12-31',
      badge:'招满即止', badgeClass:'dl-ok',
      url:'https://career.huawei.com', site:'career.huawei.com',
      channelHtml:'<a href="https://career.huawei.com">career.huawei.com</a>',
      keyNodes:'<b>2027 届实习生招聘 3.15 启动</b>；<b>顶尖 AI 人才专项 5.19 启动</b>；天才少年计划常年开放。校招页已更新 2027 届应届生范围（海外毕业生 2026.01–2027.12）。',
      relevant:'终端 BG 客户端（鸿蒙/Android）、车 BU（座舱/智驾）、2012 实验室 AI（NetGPT、昇腾）；终端/车机客户端与盘古 Agent 平台研发均在列。技术岗偏长期通道、招满即止，建议尽早内推（华为无付费内推，谨防诈骗）。',
      openNote:'实习生 3.15 / 顶尖 AI 5.19', quickNote:'招满即止(长期通道)',
      note:'实习生3.15起；顶尖AI专项5.19；招满即止' },

    { co:'大疆', en:'DJI', dir:'both', hot:true, ai:true, urgent:false,
      batch:'提前批', role:'AI全栈 / 大前端开发', deadline:'2026-12-31',
      badge:'招满即止 · 限投 1 岗', badgeClass:'dl-ok',
      url:'https://careers.dji.com', site:'careers.dji.com',
      channelHtml:'<a href="https://careers.dji.com">careers.dji.com</a>',
      keyNodes:'<b>「拓疆者」2027 校招 6.25 启动，招满即止</b>；初筛 7 上–9 中，面试 8 下–10 中，反馈 10 下–11 下。',
      relevant:'AI 全栈开发工程师、大前端开发工程师、C++/后端、机器学习/计算机视觉算法、嵌入式。AI 全栈+大前端（含客户端）贴合全栈背景，base 深圳/上海/北京。',
      openNote:'拓疆者 6.25', quickNote:'招满即止(限投1岗)',
      note:'拓疆者6.25起招满即止；限投1岗' },

    { co:'科大讯飞', en:'iFlytek', dir:'agent', hot:true, ai:true, urgent:false,
      batch:'提前批', role:'飞星计划·AI Agent/大模型', deadline:'2026-12-31',
      badge:'窗口至 2027.6', badgeClass:'dl-ok',
      url:'https://campus.iflytek.com', site:'campus.iflytek.com',
      channelHtml:'<a href="https://campus.iflytek.com">campus.iflytek.com</a>（飞星计划 iflytek.zhiye.com）',
      keyNodes:'<b>「飞星计划」6.14 启动</b>（2027 届硕博 AI 算法专项，300 人，40 万/年起）；「飞凡计划」未来领导者同步；未过可再投秋招，机会不唯一。',
      relevant:'AI 研究算法工程师（语音/语音大模型/NLP/认知大模型/CV/多模态/大模型训推优化）；Agent 与大模型应用研发强匹配，base 合肥/北京/西安/广州/上海，内推码优先处理。',
      openNote:'飞星计划 6.14', quickNote:'窗口至 2027.6',
      note:'飞星6.14起；AI硕博40万+/年' },

    { co:'DeepSeek', en:'深度求索', dir:'agent', hot:true, ai:true, urgent:false,
      batch:'已开', role:'算法/研发/产品', deadline:'2026-12-31',
      badge:'长期', badgeClass:'dl-ok',
      url:'https://app.mokahr.com', site:'app.mokahr.com',
      channelHtml:'<a href="https://app.mokahr.com">app.mokahr.com</a>',
      keyNodes:'',
      relevant:'覆盖算法/研发/产品/职能，HC 偏算法。',
      openNote:'已开', quickNote:'—',
      note:'官网校招；HC偏算法' },

    { co:'百度', en:'Baidu', dir:'agent', hot:true, ai:true, urgent:false,
      batch:'提前批', role:'AIDU·AI大模型 / 客户端', deadline:'2027-06-30',
      badge:'窗口至 2027.6', badgeClass:'dl-ok',
      url:'https://talent.baidu.com', site:'talent.baidu.com',
      channelHtml:'<a href="https://talent.baidu.com">talent.baidu.com</a>',
      keyNodes:'<b>2027 校招 7.9 网申开启，持续至 2027.6</b>；AIDU 计划（AI 大模型/自动驾驶）7.9 同步开启，多免笔试直通。',
      relevant:'<b>AI 岗占比超 90%</b>、开放职位同比 +35%；技术岗校招总包约 15–25 万（非 SSP）。网申窗口极长，可从容投递。',
      openNote:'7.9 网申', quickNote:'窗口至 2027.6',
      note:'窗口极长；AI岗占比90%+' }
  ]
};

/* 字段说明：
 * co/en 公司中英文名；dir 方向(ios/agent/both)；hot 已开岗；ai 含AI专项；urgent 近截止(用于报告"近截止"筛选)；
 * batch 批次；role 建议投递岗位(驾驶舱)；deadline 截止日期 YYYY-MM-DD(驾驶舱倒计时，长期用年末/2027-06-30)；
 * badge/badgeClass 报告右上角截止徽标及样式(dl-urgent红/dl-soon橙/dl-ok灰)；
 * url 投递入口；site 官网文字(速查表)；channelHtml 报告"投递渠道"行(可含<a>)；
 * keyNodes 报告"关键节点"(可含HTML, 无则该行隐藏)；relevant 报告"与你相关"(可含HTML)；
 * openNote 速查表"开启"列；quickNote 速查表"截止/备注"列(可含HTML)；note 驾驶舱默认备注。
 */
