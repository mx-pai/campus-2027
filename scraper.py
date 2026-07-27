#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2027 届秋招 · 岗位级爬虫（v2）
================================
核心升级：不再只抓首页文本，而是抓到**具体岗位的直接投递链接**。

三种策略（按公司配置）：
  1) direct_api  — 直接 GET 职位搜索 API（最快，腾讯已验证）
  2) pw_api      — Playwright 打开职位列表页，拦截 XHR 拿职位 JSON（字节已验证）
  3) pw_dom      — Playwright 渲染后从 DOM 提取职位卡片链接（兜底）

输出 fetch-results.json：每家公司含 matchedJobs[{title, url, city}]
最佳匹配的 deepLink 会回写到 qiuzhao-data.js 的 url 字段。
"""
import os, re, sys, json, argparse, datetime, subprocess, hashlib
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_JS = os.path.join(HERE, 'qiuzhao-data.js')
OUT_JSON = os.path.join(HERE, 'fetch-results.json')
OUT_MD = os.path.join(HERE, 'fetch-summary.md')
CACHE = os.path.join(HERE, '.scrape_cache')
os.makedirs(CACHE, exist_ok=True)

H = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36',
     'Accept': 'application/json,text/plain,*/*', 'Accept-Language': 'zh-CN,zh;q=0.9'}

# ---------- 读取数据源 ----------
def load_qz():
    node = '/Users/bytedance/.workbuddy/binaries/node/versions/22.22.2/bin/node'
    script = "global.window={};require(%s);console.log(JSON.stringify(window.QZ))" % json.dumps(DATA_JS)
    try:
        out = subprocess.run([node, '-e', script], capture_output=True, text=True, timeout=20)
        if out.returncode == 0 and out.stdout.strip():
            return json.loads(out.stdout)
    except: pass
    return {'meta':{}, 'companies':[]}

# ---------- 关键词 ----------
IOS_KW = ['iOS', 'Swift', 'Objective-C', 'SwiftUI', '客户端', '移动端']
AGENT_KW = ['Agent', '智能体', '大模型', 'LLM', 'RAG', 'MCP', 'AIGC', 'AI应用', 'AI 应用', '全栈']

def kw_match(title, keywords):
    t = title.lower()
    return any(k.lower() in t for k in keywords)

def match_dirs(title, active_dirs):
    hits = []
    if 'ios' in active_dirs and kw_match(title, IOS_KW):
        hits.append('ios')
    if 'agent' in active_dirs and kw_match(title, AGENT_KW):
        hits.append('agent')
    return hits

# ============================================================
# 公司级抓取配置
# ============================================================
SOURCES = {
    '字节跳动': {
        'type': 'pw_api',
        'url': 'https://jobs.bytedance.com/campus/position?keywords={kw}',
        'api_pattern': 'search/job/posts',
        'extract': lambda data: [{
            'title': p.get('title', ''),
            'url': f"https://jobs.bytedance.com/campus/position/{p.get('id','')}/detail",
            'city': p.get('city', ''),
        } for p in data.get('data', {}).get('job_post_list', [])],
    },
    '腾讯': {
        'type': 'direct_api',
        'url': 'https://careers.tencent.com/tencentcareer/api/post/Query?keyword={kw}&pageIndex=1&pageSize=20',
        'extract': lambda data: [{
            'title': p.get('RecruitPostName', ''),
            'url': f"https://careers.tencent.com/jobdesc.html?postId={p.get('PostId', '')}",
            'city': p.get('LocationName', ''),
        } for p in data.get('Data', {}).get('Posts', [])],
    },
    # 以下公司用 Playwright 渲染 + DOM 提取
    '美团': {
        'type': 'pw_dom',
        'url': 'https://zhaopin.meituan.com/web/position/list?appType=1&keyword={kw}',
        'selectors': {
            'cards': '[class*="position-item"], [class*="job-item"], .job-card, .position-card, a[href*="position/detail"]',
            'title': 'h3, .title, .job-title, .position-name',
            'link': 'a[href*="detail"], a[href*="position"]',
        },
    },
    '阿里巴巴': {
        'type': 'pw_dom',
        'url': 'https://talent.alibaba.com/off-campus/position-list?lang=zh&keyword={kw}',
        'selectors': {
            'cards': '[class*="position"], [class*="job-item"], .position-card, a[href*="position"]',
            'title': '.title, .job-title, .position-name, h3',
            'link': 'a[href*="position"], a[href*="detail"]',
        },
    },
    '携程': {
        'type': 'pw_dom',
        'url': 'https://careers.ctrip.com/m/#/campus/position/list?keyWord={kw}',
        'selectors': {
            'cards': '[class*="position"], [class*="job"], .job-item, a[href*="position"]',
            'title': '.title, .job-title, .name, h3',
            'link': 'a[href*="position"], a[href*="detail"]',
        },
    },
    '小红书': {
        'type': 'pw_dom',
        'url': 'https://campus.xiaohongshu.com/jobs?keyword={kw}',
        'selectors': {
            'cards': '[class*="job"], [class*="position"], .job-card, a[href*="job"]',
            'title': '.title, .job-title, .name, h3',
            'link': 'a[href*="job"], a[href*="detail"]',
        },
    },
    '拼多多': {
        'type': 'pw_dom',
        'url': 'https://careers.pddglobalhr.com/jobs?keyword={kw}',
        'selectors': {
            'cards': '[class*="job"], [class*="position"], a[href*="job"]',
            'title': '.title, .job-title, .name, h3',
            'link': 'a[href*="job"], a[href*="detail"]',
        },
    },
    '快手': {
        'type': 'pw_dom',
        'url': 'https://campus.kuaishou.cn/position/list?keyword={kw}',
        'selectors': {
            'cards': '[class*="position"], [class*="job"], a[href*="position"]',
            'title': '.title, .job-title, .name, h3',
            'link': 'a[href*="position"], a[href*="detail"]',
        },
    },
    '网易互娱': {
        'type': 'pw_dom',
        'url': 'https://campus.game.163.com/position/list?keyword={kw}',
        'selectors': {
            'cards': '[class*="position"], [class*="job"], a[href*="position"]',
            'title': '.title, .job-title, .name, h3',
            'link': 'a[href*="position"], a[href*="detail"]',
        },
    },
    '米哈游': {
        'type': 'pw_dom',
        'url': 'https://jobs.mihoyo.com/m/?#/campus/position?keywords={kw}',
        'selectors': {
            'cards': '[class*="position"], [class*="job"], a[href*="position"]',
            'title': '.title, .job-title, .name, h3',
            'link': 'a[href*="position"], a[href*="detail"]',
        },
    },
    '哔哩哔哩': {
        'type': 'pw_dom',
        'url': 'https://jobs.bilibili.com/campus/position?keywords={kw}',
        'selectors': {
            'cards': '[class*="position"], [class*="job"], a[href*="position"]',
            'title': '.title, .job-title, .name, h3',
            'link': 'a[href*="position"], a[href*="detail"]',
        },
    },
    '华为': {
        'type': 'pw_dom',
        'url': 'https://career.huawei.com/reccampportal/portal5/campus-recruitment.html?keyword={kw}',
        'selectors': {
            'cards': '[class*="position"], [class*="job"], a[href*="position"]',
            'title': '.title, .job-title, .name, h3',
            'link': 'a[href*="position"], a[href*="detail"]',
        },
    },
}

# ---------- 抓取：direct_api ----------
def fetch_direct_api(cfg, kw):
    url = cfg['url'].format(kw=requests.utils.quote(kw))
    try:
        r = requests.get(url, headers=H, timeout=15)
        if r.status_code == 200 and 'json' in r.headers.get('content-type', ''):
            return cfg['extract'](r.json())
    except Exception as e:
        print(f"    direct_api err: {e}")
    return []

# ---------- 抓取：pw_api（Playwright 拦截 API JSON） ----------
def fetch_pw_api(cfg, kw):
    from playwright.sync_api import sync_playwright
    url = cfg['url'].format(kw=requests.utils.quote(kw))
    pattern = cfg.get('api_pattern', '')
    jobs = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True)
        pg = b.new_page()
        captured = []
        def on_resp(resp):
            if pattern in resp.url:
                try:
                    captured.append(resp.json())
                except: pass
        pg.on('response', on_resp)
        try:
            pg.goto(url, wait_until='domcontentloaded', timeout=25000)
        except: pass
        pg.wait_for_timeout(8000)
        b.close()
    for data in captured:
        try:
            jobs.extend(cfg['extract'](data))
        except: pass
    return jobs

# ---------- 抓取：pw_dom（Playwright 渲染后从 DOM 提取） ----------
def fetch_pw_dom(cfg, kw):
    from playwright.sync_api import sync_playwright
    url = cfg['url'].format(kw=requests.utils.quote(kw))
    sel = cfg.get('selectors', {})
    jobs = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True)
        pg = b.new_page()
        # 也拦截 API 作为补充
        api_jobs = []
        def on_resp(resp):
            try:
                ct = resp.headers.get('content-type', '')
                if 'json' in ct and resp.status == 200:
                    body = resp.text()
                    if any(k in body[:2000] for k in ['title', 'RecruitPostName', 'jobName', 'positionName']):
                        api_jobs.append(body)
            except: pass
        pg.on('response', on_resp)
        try:
            pg.goto(url, wait_until='domcontentloaded', timeout=25000)
        except: pass
        pg.wait_for_timeout(6000)
        # 滚动触发懒加载
        for _ in range(3):
            try:
                pg.mouse.wheel(0, 1200)
                pg.wait_for_timeout(1500)
            except: break
        # 从 DOM 提取职位卡片
        cards = pg.query_selector_all(sel.get('cards', 'a[href]'))
        for card in cards[:30]:
            try:
                title_el = card.query_selector(sel.get('title', ''))
                title = title_el.inner_text().strip() if title_el else card.inner_text().strip()
                link = card.get_attribute('href') or ''
                if not link:
                    a = card.query_selector('a')
                    link = a.get_attribute('href') if a else ''
                if title and link:
                    if link.startswith('/'):
                        from urllib.parse import urlparse
                        base = urlparse(url)
                        link = f"{base.scheme}://{base.netloc}{link}"
                    jobs.append({'title': title[:100], 'url': link, 'city': ''})
            except: pass
        b.close()
    # 如果 API 拦截到了，优先用 API 数据
    if api_jobs:
        for body in api_jobs[:3]:
            try:
                data = json.loads(body)
                if isinstance(data, dict):
                    # 尝试多种 JSON 结构
                    for key_path in [['data', 'job_post_list'], ['Data', 'Posts'], ['data', 'list'], ['data', 'jobs']]:
                        try:
                            lst = data
                            for k in key_path:
                                lst = lst[k]
                            for item in lst[:20]:
                                title = item.get('title') or item.get('RecruitPostName') or item.get('jobName') or item.get('positionName') or ''
                                id_val = item.get('id') or item.get('PostId') or item.get('jobId') or ''
                                if title:
                                    if 'bytedance' in url:
                                        link = f"https://jobs.bytedance.com/campus/position/{id_val}/detail"
                                    elif 'tencent' in url:
                                        link = f"https://careers.tencent.com/jobdesc.html?postId={id_val}"
                                    else:
                                        link = item.get('url', '') or url
                                    jobs.append({'title': title, 'url': link, 'city': item.get('city') or item.get('LocationName', '')})
                        except: pass
            except: pass
    # 去重
    seen = set()
    deduped = []
    for j in jobs:
        if j['url'] not in seen:
            seen.add(j['url'])
            deduped.append(j)
    return deduped

# ---------- 变化检测 ----------
def detect_change(co, text):
    p = os.path.join(CACHE, hashlib.md5(co.encode('utf-8')).hexdigest() + '.txt')
    h = hashlib.md5(text.encode('utf-8')).hexdigest()
    old = None
    if os.path.exists(p):
        with open(p, 'r', encoding='utf-8') as f:
            old = f.read().split('\n', 1)[0]
    with open(p, 'w', encoding='utf-8') as f:
        f.write(h + '\n' + text[:4000])
    return old is not None and old != h

# ---------- 单公司抓取 ----------
def scrape_company(c, active_dirs):
    co = c.get('co')
    src = SOURCES.get(co)
    res = {'co': co, 'url': c.get('url'), 'ok': False, 'matchedJobs': [],
           'bestJob': None, 'deepLink': None, 'changed': False, 'error': None, 'method': None}

    if not src:
        res['error'] = 'no source config'
        return res

    # 对每个方向搜索
    all_jobs = []
    search_kws = []
    if 'ios' in active_dirs:
        search_kws.append('iOS')
    if 'agent' in active_dirs:
        search_kws.append('Agent')

    for kw in search_kws:
        try:
            if src['type'] == 'direct_api':
                jobs = fetch_direct_api(src, kw)
                res['method'] = 'direct_api'
            elif src['type'] == 'pw_api':
                jobs = fetch_pw_api(src, kw)
                res['method'] = 'pw_api'
            elif src['type'] == 'pw_dom':
                jobs = fetch_pw_dom(src, kw)
                res['method'] = 'pw_dom'
            else:
                jobs = []
            all_jobs.extend(jobs)
        except Exception as e:
            res['error'] = f"{src['type']}: {type(e).__name__}: {e}"

    # 关键词匹配 + 去重
    seen_urls = set()
    matched = []
    for j in all_jobs:
        url = j.get('url', '')
        if url in seen_urls:
            continue
        seen_urls.add(url)
        dirs = match_dirs(j.get('title', ''), active_dirs)
        if dirs:
            j['dirs'] = dirs
            matched.append(j)

    res['ok'] = bool(all_jobs)
    res['matchedJobs'] = matched[:10]
    # 选最佳匹配（优先同时命中 ios+agent，否则第一个）
    if matched:
        best = max(matched, key=lambda j: len(j.get('dirs', [])))
        res['bestJob'] = {'title': best['title'], 'url': best['url']}
        res['deepLink'] = best['url']
    res['changed'] = detect_change(co, json.dumps(matched[:5], ensure_ascii=False))
    return res

# ---------- 主流程 ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--workers', type=int, default=3)
    args = ap.parse_args()

    qz = load_qz()
    meta = qz.get('meta', {})
    companies = qz.get('companies', [])
    active = meta.get('activeDirs', ['ios', 'agent'])

    if args.only:
        want = set(args.only.split(','))
        companies = [c for c in companies if c.get('co') in want]

    print(f'追踪方向: {active} | 公司 {len(companies)} 家')
    print('-' * 70)

    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(scrape_company, c, active): c for c in companies}
        for fut in futs:
            r = fut.result()
            results.append(r)
            mark = 'OK ' if r['ok'] else 'ERR'
            n = len(r['matchedJobs'])
            best = r['bestJob']['title'][:30] if r['bestJob'] else '—'
            dl = r['deepLink'][:60] + '...' if r['deepLink'] else '—'
            print(f'[{mark}] {r["co"]:<8} method={r["method"] or "—":<10} matched={n:<3} best={best} | link={dl}')

    # 保持数据源中的公司顺序
    order = {c.get('co'): i for i, c in enumerate(qz.get('companies', []))}
    results.sort(key=lambda r: order.get(r['co'], 999))

    fetched_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    payload = {'fetched_at': fetched_at, 'activeDirs': active, 'results': results}
    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    ok = [r for r in results if r['ok']]
    with_jobs = [r for r in results if r['matchedJobs']]
    changed = [r for r in results if r['changed']]
    with open(OUT_MD, 'w', encoding='utf-8') as f:
        f.write(f'# 秋招岗位级抓取摘要 · {fetched_at}\n\n')
        f.write(f'- 追踪方向：{"+".join(active)}\n- 成功抓取 {len(ok)}/{len(results)} 家\n')
        f.write(f'- 有匹配岗位 {len(with_jobs)} 家\n- 内容有变化 {len(changed)} 家\n\n')
        for r in results:
            f.write(f'## {r["co"]}（{r["method"] or "—"}）\n')
            if r['matchedJobs']:
                f.write(f'- 匹配岗位 {len(r["matchedJobs"])} 个\n')
                for j in r['matchedJobs'][:5]:
                    f.write(f'  - [{",".join(j.get("dirs",[]))}] {j["title"]} → {j["url"]}\n')
            elif r['error']:
                f.write(f'- 错误：{r["error"][:100]}\n')
            else:
                f.write('- 未匹配到 iOS/Agent 岗位\n')
            f.write('\n')

    print(f'\n写出: {OUT_JSON}, {OUT_MD}')
    print(f'成功 {len(ok)}/{len(results)}，有匹配岗位 {len(with_jobs)} 家，变化 {len(changed)} 家')

if __name__ == '__main__':
    main()
