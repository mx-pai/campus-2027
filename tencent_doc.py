#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
腾讯文档智能表格抓取器
====================
抓取「远哥27秋招内推合集」的全部记录，输出 fetch-tencent.json。
由每 12h 监控自动化调用。

用法：python tencent_doc.py
输出：fetch-tencent.json（含所有公司的内推码/岗位/城市/备注）
"""
import json, base64, zlib, os, datetime
from playwright.sync_api import sync_playwright

URL = 'https://docs.qq.com/smartsheet/DTEhaVEpHaUJzTGRh?viewId=vnzTVJ'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fetch-tencent.json')

# 字段映射（通过逆向观察得到）
FIELD_MAP = {
    'ffUavT': 'name',       'fzoxgM': 'referrer',
    'fiuhHy': 'positions',  'fa7pJx': 'desc',
    'fNIP7u': 'notes',      'fOwbkZ': 'referralCode',
    'fxwJnB': 'location',   'fCdozM': 'requirements',
}

def extract_text(fv):
    if not fv: return ''
    if isinstance(fv, str): return fv
    if isinstance(fv, dict):
        k1 = fv.get('k1')
        if isinstance(k1, str): return k1
        if isinstance(k1, list):
            return ' | '.join([item.get('k2','') if isinstance(item,dict) else str(item) for item in k1])
    return ''

def scrape():
    with sync_playwright() as pw:
        b = pw.chromium.launch(headless=True)
        pg = b.new_page()
        sheet_bodies = []
        def on_resp(resp):
            if 'dop-api/get/sheet' in resp.url:
                try:
                    data = json.loads(resp.text())
                    if 'data' in data and 'initialAttributedText' in data.get('data',{}):
                        sheet_bodies.append(data['data'])
                except: pass
        pg.on('response', on_resp)
        pg.goto(URL, wait_until='domcontentloaded', timeout=30000)
        pg.wait_for_timeout(12000)
        b.close()

    # 合并所有 sheet 数据
    all_records = {}
    for sd in sheet_bodies:
        iat = sd.get('initialAttributedText', {})
        if not isinstance(iat, dict) or 'text' not in iat: continue
        text_arr = iat['text']
        if not isinstance(text_arr, list) or not text_arr: continue
        t0 = text_arr[0]
        if not isinstance(t0, dict) or 'smartsheet' not in t0: continue
        try:
            raw = base64.b64decode(t0['smartsheet'] + '==')
            dec = zlib.decompress(raw)
            sheet = json.loads(dec)
            if isinstance(sheet, list) and sheet and isinstance(sheet[0], list) and sheet[0]:
                recs = sheet[0][0].get('c',{}).get('k2',{}).get('k1',{})
                for rid, rval in recs.items():
                    if isinstance(rval, dict) and 'k1' in rval:
                        all_records[rid] = rval
        except: pass

    # 提取字段
    records = []
    for rid, rv in all_records.items():
        fields = rv.get('k1', {})
        if not isinstance(fields, dict): continue
        rec = {'id': rid}
        for fid, fname in FIELD_MAP.items():
            if fid in fields:
                rec[fname] = extract_text(fields[fid])[:400]
        if rec.get('name') and len(rec['name']) > 2:
            records.append(rec)

    # 去重
    seen = set()
    unique = []
    for r in records:
        key = r['name'][:20]
        if key not in seen:
            seen.add(key)
            unique.append(r)

    # 写出
    fetched_at = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    payload = {'fetched_at': fetched_at, 'source': URL, 'count': len(unique), 'records': unique}
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f'抓取完成: {len(unique)} 条记录 → {OUT}')
    # 摘要
    with_ref = [r for r in unique if r.get('referralCode')]
    print(f'有内推码: {len(with_ref)} 条')
    for r in unique[:5]:
        print(f'  - {r.get("name","")[:30]} | 内推码: {r.get("referralCode","—")[:20]} | 城市: {r.get("location","—")[:15]}')
    return unique

if __name__ == '__main__':
    scrape()
