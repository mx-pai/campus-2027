#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2027 届秋招 · 爬虫抓取器（生产可用）
=================================================
数据源 = 同目录 qiuzhao-data.js（window.QZ），通过 node 转成 JSON 读取，
因此抓取目标（公司/官网）与抓取关键词（activeDirs + dirKw）永远和页面/监控一致。

抓取能力：
  1) requests 直抓（服务端渲染页快路径）
  2) Playwright 无头渲染（JS 单页 SPA），并【拦截接口 JSON】提取职位列表信号
  3) 日期抽取（截止/网申/开启/笔试/面试） + 方向关键词命中（按追踪方向）
  4) 内容变化检测（与上次快照比对，changed=true 表示该公司页面有更新，需重点核对）

输出：
  fetch-results.json   结构化结果（供监控自动化 reconcile 进 qiuzhao-data.js）
  fetch-summary.md     人类可读摘要
  .scrape_cache/       每家公司的文本快照（用于变化检测）

用法：
  python scraper.py              # 抓取全部公司
  python scraper.py --only 米哈游,携程   # 只抓指定公司（调试用）
  python scraper.py --no-render  # 只用 requests（最快，用于 SSR 源 smoke test）
"""
import os, re, sys, json, hashlib, argparse, datetime, subprocess
from concurrent.futures import ThreadPoolExecutor

import requests
from bs4 import BeautifulSoup

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_JS = os.path.join(HERE, 'qiuzhao-data.js')
OUT_JSON = os.path.join(HERE, 'fetch-results.json')
OUT_MD = os.path.join(HERE, 'fetch-summary.md')
CACHE = os.path.join(HERE, '.scrape_cache')
os.makedirs(CACHE, exist_ok=True)

HEADERS = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36',
           'Accept-Language': 'zh-CN,zh;q=0.9'}
REQ_TIMEOUT = 15
RENDER_WAIT = 2600
RENDER_THRESHOLD = 300   # requests 拿到的可见文本少于此值 -> 判定为 SPA，走无头渲染

# ---------- 读取数据源（node 把 window.QZ 转 JSON） ----------
def load_qz():
    node_candidates = [
        '/Users/bytedance/.workbuddy/binaries/node/versions/22.22.2/bin/node',
        'node',
    ]
    script = "global.window={};require(%s);console.log(JSON.stringify(window.QZ))" % json.dumps(DATA_JS)
    last = None
    for node in node_candidates:
        try:
            out = subprocess.run([node, '-e', script], capture_output=True, text=True, timeout=20)
            if out.returncode == 0 and out.stdout.strip():
                return json.loads(out.stdout)
            last = out.stderr
        except Exception as e:
            last = e
    raise RuntimeError('无法通过 node 读取 qiuzhao-data.js: %s' % last)

# ---------- 文本抽取 ----------
def visible_text(html):
    return BeautifulSoup(html, 'lxml').get_text(' ', strip=True)

def rich_text(html):
    """可见文本 + <title> + meta description/keywords/og:*（SPA 常把校招关键词放在 meta）"""
    soup = BeautifulSoup(html, 'lxml')
    parts = []
    if soup.title and soup.title.string:
        parts.append(soup.title.string)
    for m in soup.find_all('meta'):
        name = (m.get('name') or '').lower()
        prop = (m.get('property') or '').lower()
        if name in ('description', 'keywords') or prop.startswith('og:'):
            c = m.get('content')
            if c:
                parts.append(c)
    parts.append(soup.get_text(' ', strip=True))
    return ' '.join(parts)

DATE_RE = re.compile(r'(20\d{2}\s*[年\-/\.]\s*\d{1,2}\s*[月\-/\.]\s*\d{1,2}\s*日?|\d{1,2}\s*月\s*\d{1,2}\s*日|\d{4}-\d{1,2}-\d{1,2})')
DEADLINE_LINE_RE = re.compile(r'[^。\n]{0,40}(截止|截至|网申|报名|开启|启动|笔试|面试|测评|offer|发放|招满即止)[^。\n]{0,40}')

def extract_dates(text, limit=12):
    seen, out = set(), []
    for m in DATE_RE.finditer(text):
        d = re.sub(r'\s+', '', m.group(1))
        if d not in seen:
            seen.add(d); out.append(d)
        if len(out) >= limit: break
    return out

def extract_deadline_lines(text, limit=8):
    lines, seen = [], set()
    for m in DEADLINE_LINE_RE.finditer(text):
        s = re.sub(r'\s+', ' ', m.group(0)).strip()
        if 6 <= len(s) <= 90 and s not in seen:
            seen.add(s); lines.append(s)
        if len(lines) >= limit: break
    return lines

def kw_hits(text, kw_map):
    low = text.lower()
    hits = {}
    for d, kws in kw_map.items():
        c = sum(low.count(k.lower()) for k in kws)
        if c: hits[d] = c
    return hits

# ---------- 抓取：requests ----------
def fetch_requests(url):
    r = requests.get(url, headers=HEADERS, timeout=REQ_TIMEOUT, allow_redirects=True)
    r.encoding = r.apparent_encoding or r.encoding
    return r.status_code, r.text

# ---------- 抓取：Playwright 渲染 + 接口 JSON 拦截 ----------
def fetch_render(url):
    from playwright.sync_api import sync_playwright
    api_chunks = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True)
        pg = b.new_page(user_agent=HEADERS['User-Agent'])
        def on_response(resp):
            try:
                ct = (resp.headers.get('content-type') or '')
                if 'json' in ct and resp.status == 200:
                    body = resp.text()
                    if body and len(body) < 800000:
                        api_chunks.append(body)
            except Exception:
                pass
        pg.on('response', on_response)
        try:
            pg.goto(url, wait_until='domcontentloaded', timeout=25000)
        except Exception:
            pass
        pg.wait_for_timeout(RENDER_WAIT)
        # 轻滚动触发懒加载
        for _ in range(2):
            try:
                pg.mouse.wheel(0, 1800); pg.wait_for_timeout(700)
            except Exception:
                break
        html = pg.content()
        b.close()
    api_text = ' '.join(api_chunks)
    return html, api_text

# ---------- 变化检测 ----------
def snapshot_path(co):
    return os.path.join(CACHE, hashlib.md5(co.encode('utf-8')).hexdigest() + '.txt')

def detect_change(co, text):
    p = snapshot_path(co)
    h = hashlib.md5(text.encode('utf-8')).hexdigest()
    old = None
    if os.path.exists(p):
        with open(p, 'r', encoding='utf-8') as f:
            old = f.read().split('\n', 1)[0]
    with open(p, 'w', encoding='utf-8') as f:
        f.write(h + '\n' + text[:4000])
    return (old is not None and old != h)

# ---------- 单公司抓取 ----------
def scrape_company(c, kw_map, use_render=True):
    co, url = c.get('co'), c.get('url')
    res = {'co': co, 'url': url, 'ok': False, 'method': None, 'status': None,
           'textLen': 0, 'changed': False, 'dates': [], 'deadlineLines': [],
           'kwHits': {}, 'apiHits': 0, 'excerpt': '', 'error': None}
    if not url:
        res['error'] = 'no url'; return res
    text = ''
    # 1) requests 快路径
    try:
        st, html = fetch_requests(url)
        res['status'] = st
        text = rich_text(html)
        res['method'] = 'requests'
    except Exception as e:
        res['error'] = 'requests: %s' % type(e).__name__
    # 2) SPA -> 无头渲染 + API 拦截
    if use_render and len(text) < RENDER_THRESHOLD:
        try:
            html, api_text = fetch_render(url)
            t2 = rich_text(html)
            if len(t2) > len(text):
                text = t2
            res['method'] = 'playwright'
            if api_text:
                res['apiHits'] = len(api_text)
                text = text + ' ' + visible_text(api_text)
        except Exception as e:
            res['error'] = (res['error'] or '') + ' render: %s' % type(e).__name__
    if not text:
        return res
    res['ok'] = True
    res['textLen'] = len(text)
    res['dates'] = extract_dates(text)
    res['deadlineLines'] = extract_deadline_lines(text)
    res['kwHits'] = kw_hits(text, kw_map)
    res['changed'] = detect_change(co, text)
    res['excerpt'] = text[:220]
    return res

# ---------- 主流程 ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    ap.add_argument('--no-render', action='store_true')
    ap.add_argument('--workers', type=int, default=4)
    args = ap.parse_args()

    qz = load_qz()
    meta = qz.get('meta', {})
    companies = qz.get('companies', [])
    active = meta.get('activeDirs', ['ios', 'agent'])
    dirkw = meta.get('dirKw', {})
    kw_map = {d: dirkw.get(d, []) for d in active if d in dirkw}
    flat_kw = sorted({k for v in kw_map.values() for k in v})

    if args.only:
        want = set(args.only.split(','))
        companies = [c for c in companies if c.get('co') in want]

    use_render = not args.no_render
    print('追踪方向: %s | 关键词 %d 个 | 公司 %d 家 | 渲染=%s' % (active, len(flat_kw), len(companies), use_render))

    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(scrape_company, c, kw_map, use_render): c for c in companies}
        for fut in futs:
            r = fut.result()
            results.append(r)
            mark = 'OK ' if r['ok'] else 'ERR'
            chg = ' *CHANGED*' if r['changed'] else ''
            print('[%s] %-8s %-9s len=%-6d dates=%d kw=%s%s' % (
                mark, r['co'], r['method'], r['textLen'], len(r['dates']), r['kwHits'], chg))

    # 保持数据源中的公司顺序
    order = {c.get('co'): i for i, c in enumerate(qz.get('companies', []))}
    results.sort(key=lambda r: order.get(r['co'], 999))

    fetched_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    payload = {'fetched_at': fetched_at, 'activeDirs': active, 'kw': flat_kw, 'results': results}
    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    changed = [r for r in results if r['changed']]
    ok = [r for r in results if r['ok']]
    with open(OUT_MD, 'w', encoding='utf-8') as f:
        f.write('# 秋招抓取摘要 · %s\n\n' % fetched_at)
        f.write('- 追踪方向：%s\n- 成功 %d/%d 家，内容有变化 %d 家\n\n' % ('+'.join(active), len(ok), len(results), len(changed)))
        for r in results:
            f.write('## %s（%s）\n' % (r['co'], r['url']))
            f.write('- 状态：%s | 方式：%s | 文本 %d 字%s\n' % ('成功' if r['ok'] else '失败', r['method'], r['textLen'], ' | **有变化**' if r['changed'] else ''))
            if r['dates']: f.write('- 抽取日期：%s\n' % '、'.join(r['dates'][:8]))
            if r['deadlineLines']: f.write('- 关键行：%s\n' % ' / '.join(r['deadlineLines'][:4]))
            if r['kwHits']: f.write('- 方向命中：%s\n' % r['kwHits'])
            if r['error']: f.write('- 错误：%s\n' % r['error'])
            f.write('\n')
    print('\n写出: %s, %s' % (OUT_JSON, OUT_MD))
    print('成功 %d/%d，变化 %d 家: %s' % (len(ok), len(results), len(changed), [r['co'] for r in changed]))

if __name__ == '__main__':
    main()
