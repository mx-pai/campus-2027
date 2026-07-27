# 2027 届互联网秋招 · 监控与投递管理系统

> 面向 **iOS 客户端 + Agent 全栈** 方向求职者的秋招情报与投递管理工具。
> 数据每 **12 小时**由自动化核查更新，并通过 GitHub Pages 自动上线，线上永远最新。

🔗 **在线体验：https://mx-pai.github.io/campus-2027/**

---

## ✨ 这是什么

一套「**调研报告 + 投递驾驶舱 + 共享数据源 + 爬虫 + 自动监控**」的秋招作战系统：

- 📊 **调研报告** —— 21 家主流企业逐一拆解（开启时间 / 投递渠道 / 截止 / 笔面试 / 薪资），整体时间线、iOS 与 Agent 专项、投递计划、关键节点速查表。
- 🎯 **投递驾驶舱** —— 可交互投递追踪表：搜索 / 筛选 / 排序、最近截止提醒、方向筛选、进度与个人备注**本地保存**、一键导出 CSV。
- 🧭 **方向可选** —— 预置 iOS / Agent / 后端 / 前端 / 算法·大模型 / 产品 6 个方向，页面与监控关键词随所选方向联动。
- 🤖 **自动监控** —— 每 12 小时：真爬虫抓取各厂官网 → AI 核对变化 → 回写数据源 → `git push` 自动部署。

## 🗂 文件结构

```
├── index.html          # 导航首页（动态显示在追踪公司数 / 7天截止 / 更新时间）
├── report.html         # 秋招调研报告
├── dashboard.html      # 投递驾驶舱
├── qiuzhao-data.js     # ★ 唯一数据源（window.QZ = { meta, companies }）
├── scraper.py          # 爬虫（多策略抓取 + 接口拦截 + 变化检测）
├── fetch-results.json  # 爬虫结构化结果（每次运行刷新）
└── fetch-summary.md    # 爬虫可读摘要（每次运行刷新）
```

两个页面都通过 `<script src="qiuzhao-data.js">` 读取同一份数据源渲染，**改数据即改两个页面**。

## ⚙️ 工作原理

```
            ┌────────────────────────────────────┐
            │  监控自动化（每 12 小时触发）          │
            └───────────────┬────────────────────┘
                            │ 1. 运行 scraper.py
                            ▼
   各公司官网 ──requests/Playwright 渲染 + 接口 JSON 拦截──► fetch-results.json
                            │ 2. 抽取日期 / 方向关键词 / 变化检测
                            ▼
                  AI 核对（偏薄源用搜索兜底）
                            │ 3. 回写
                            ▼
                  qiuzhao-data.js（唯一数据源）
                            │ 4. git commit + push
                            ▼
              GitHub Pages 自动重建 → 线上更新
```

- **变化检测**：爬虫给每家公司存文本快照（`.scrape_cache/`），页面一有更新就标记 `changed=true`，监控据此重点核对。
- **方向感知**：抽取的关键词来自 `meta.activeDirs` 对应的方向词表，聚焦你关心的岗位方向。

## 🚀 本地运行

### 环境
- Python 3.13+（建议虚拟环境），依赖：`requests` `beautifulsoup4` `lxml` `playwright`
- 安装浏览器：`python -m playwright install chromium`
- Node.js（用于把 `qiuzhao-data.js` 转成 JSON 供爬虫读取）

### 抓取
```bash
python scraper.py                 # 抓取全部公司
python scraper.py --only 米哈游,携程   # 只抓指定公司（调试）
python scraper.py --no-render     # 只用 requests（服务端渲染源，最快）
```

### 查看页面
直接用浏览器打开 `index.html` / `report.html` / `dashboard.html` 即可（三个文件与 `qiuzhao-data.js` 需在同一目录）。

## 🧭 配置追踪方向

编辑 `qiuzhao-data.js` 中的 `meta.activeDirs`（默认 `['ios','agent']`），可选值见 `meta.dirs`：
`ios` / `agent` / `backend` / `frontend` / `algo` / `product`。
每个方向的抓取关键词在 `meta.dirKw` 中维护，页面与监控会自动据此聚焦。

## 🔐 隐私说明

- 仓库内只有**公开的校招信息**与系统代码。
- 你的**投递状态与个人备注**只保存在你自己浏览器的 `localStorage`，不会进入仓库、不会被监控更新覆盖。
- `.workbuddy/`、`.scrape_cache/`、`dist/` 已通过 `.gitignore` 排除。

## ⚠️ 免责声明

- 校招时间节点变动频繁，标注「尽快投递」的为未公布统一截止日的公开通道。
- 具体开启 / 截止时间、岗位 HC 与薪资，**请以各企业官方校招渠道实时公告为准**。
- 数据来自企业官方渠道与公开报道，仅供求职规划参考，不构成任何承诺。
