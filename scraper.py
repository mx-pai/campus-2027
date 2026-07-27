#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
2027 届秋招 · 岗位级爬虫（v3 — 基于 jobhunt-cli）
=================================================
使用 jobhunt-cli（npm 包，已逆向好所有大厂 API）抓取岗位级数据。
每 12h 由监控自动化调用，更新 qiuzhao-data.js 中的 deepLink + matchedJobs。

用法：
  python scraper.py                    # 抓取全部公司
  python scraper.py --only 字节跳动,腾讯  # 只抓指定公司
"""
import os, sys, json, argparse, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
NPX = '/Users/bytedance/.workbuddy/binaries/node/versions/22.22.2/bin/npx'
DATA_JS = os.path.join(HERE, 'qiuzhao-data.js')
OUT_JSON = os.path.join(HERE, 'fetch-results.json')
OUT_MD = os.path.join(HERE, 'fetch-summary.md')

# 公司 -> jobhunt-cli site id
SITE_MAP = {
    '字节跳动': 'bytedance', '腾讯': 'tencent', '阿里巴巴': 'taotian',
    '美团': 'meituan', '百度': 'baidu', '京东': 'jd', '快手': 'kuaishou',
    '网易互娱': 'netease', '滴滴': 'didi', '小红书': 'xiaohongshu',
    '蚂蚁集团': 'ant', '哔哩哔哩': 'bilibili', '携程': 'ctrip',
    '华为': 'huawei', '大疆': 'dji', '米哈游': 'mihoyo',
    '小米': 'xiaomi', 'DeepSeek': 'deepseek',
}

# 搜索关键词（中文+英文）
SEARCH_KWS = ['iOS', '客户端', 'Agent']

# 方向匹配
IOS_KW = ['ios', '客户端', '移动端', 'swift', 'objective-c']
AGENT_KW = ['agent', '智能体', '大模型', 'llm', 'rag', 'aigc', 'ai应用', 'ai 应用']

def match_dirs(title):
    t = (title or '').lower()
    dirs = []
    if any(k in t for k in IOS_KW): dirs.append('ios')
    if any(k in t for k in AGENT_KW): dirs.append('agent')
    return dirs

def run_search(site, kw, nature='campus', limit=5):
    """调用 jobhunt-cli 搜索岗位，返回 JSON 列表"""
    cmd = [NPX, 'jobhunt-cli', site, 'search', kw, '--nature', nature,
           '--limit', str(limit), '--format', 'json']
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=45, cwd=HERE)
        if r.returncode == 0 and r.stdout.strip().startswith('['):
            return json.loads(r.stdout)
    except: pass
    # 校招没有就试社招
    if nature == 'campus':
        return run_search(site, kw, 'social', limit)
    return []

def scrape_company(co, site_id):
    """抓取单家公司的岗位"""
    all_jobs = []
    for kw in SEARCH_KWS:
        jobs = run_search(site_id, kw, 'campus', 5)
        for j in jobs:
            j['dirs'] = match_dirs(j.get('name', ''))
            all_jobs.append(j)

    # 去重
    seen = set()
    deduped = []
    for j in all_jobs:
        jid = j.get('id', '')
        if jid and jid not in seen:
            seen.add(jid)
            deduped.append(j)

    # 选最佳：优先 ios+agent 都命中
    best = (next((j for j in deduped if len(j.get('dirs', [])) >= 2), None)
            or next((j for j in deduped if 'ios' in j.get('dirs', [])), None)
            or next((j for j in deduped if 'agent' in j.get('dirs', [])), None)
            or (deduped[0] if deduped else None))

    return {
        'co': co, 'site': site_id, 'ok': bool(deduped),
        'totalJobs': len(deduped),
        'matchedJobs': [{'title': j['name'], 'url': j.get('url', ''),
                         'dirs': j.get('dirs', [])} for j in deduped[:5]],
        'bestJob': {'title': best['name'], 'url': best.get('url', ''),
                    'dirs': best.get('dirs', [])} if best else None,
        'deepLink': best.get('url') if best else None,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', default='')
    args = ap.parse_args()

    companies = list(SITE_MAP.items())
    if args.only:
        want = set(args.only.split(','))
        companies = [(c, s) for c, s in companies if c in want]

    print(f'抓取 {len(companies)} 家公司，关键词: {SEARCH_KWS}')
    print('-' * 70)

    results = []
    for co, site in companies:
        r = scrape_company(co, site)
        results.append(r)
        mark = '✓' if r['ok'] else '✗'
        best = r['bestJob']['title'][:30] if r['bestJob'] else '—'
        dl = (r['deepLink'][:60] + '...') if r['deepLink'] else '—'
        print(f'{mark} {co:<8} ({site:<12}) {r["totalJobs"]:>2}岗 best={best} | {dl}')

    # 写出
    import datetime
    fetched_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    payload = {'fetched_at': fetched_at, 'results': results}
    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    ok = [r for r in results if r['ok']]
    with open(OUT_MD, 'w', encoding='utf-8') as f:
        f.write(f'# 秋招岗位级抓取摘要 · {fetched_at}\n\n')
        f.write(f'- 成功 {len(ok)}/{len(results)} 家\n')
        f.write(f'- 总岗位数 {sum(r["totalJobs"] for r in results)}\n\n')
        for r in results:
            f.write(f'## {r["co"]}（{r["site"]}）\n')
            if r['matchedJobs']:
                f.write(f'- 匹配岗位 {len(r["matchedJobs"])} 个\n')
                for j in r['matchedJobs'][:5]:
                    dirs = ','.join(j.get('dirs', [])) or '—'
                    f.write(f'  - [{dirs}] {j["title"]} → {j["url"]}\n')
            else:
                f.write('- 未匹配到岗位\n')
            f.write('\n')

    print(f'\n写出: {OUT_JSON}, {OUT_MD}')
    print(f'成功 {len(ok)}/{len(results)}，总岗位 {sum(r["totalJobs"] for r in results)}')

if __name__ == '__main__':
    main()
