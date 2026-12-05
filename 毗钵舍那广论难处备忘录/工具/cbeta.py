#!/usr/bin/env python3
"""CBETA 联网全文检索（cbdata.dila.edu.tw）。输出转简体。
  cbeta.py find 词句 [--rows 10] [--canon T|B|X...]   列出命中的经论·卷·命中数，并附前若干条上下文
  cbeta.py kwic 经号 卷 词句 [--around 60]             取某经某卷内的上下文（经号如 T1564、B0067）
  cbeta.py juan 经号 卷                                 打印整卷纯文本（简体，带行号）"""
import sys, json, urllib.parse, urllib.request, argparse, re, ssl
API = 'https://cbdata.dila.edu.tw/stable/'
try:
    import opencc; cv = opencc.OpenCC('t2s').convert; tv = opencc.OpenCC('s2t').convert
except Exception:
    cv = tv = lambda s: s
def get(path, **q):
    url = API + path + '?' + urllib.parse.urlencode(q)
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'cbeta-cli'}), timeout=60) as r:
        return json.load(r)
ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('args', nargs='+')
ap.add_argument('--rows', type=int, default=10); ap.add_argument('--around', type=int, default=60)
ap.add_argument('--canon')
a = ap.parse_args()
if a.cmd == 'find':
    q = tv(a.args[0])  # CBETA 以繁体检索
    kw = dict(q=q, rows=a.rows)
    if a.canon: kw['canon'] = a.canon
    d = get('search', **kw)
    print(f'共 {d.get("num_found")} 卷命中（检索词：{q}）')
    for r in d.get('results', []):
        print(f'- {r["work"]} 卷{r["juan"]} 《{cv(r["title"])}》 {cv(r.get("byline",""))}  命中{r.get("term_hits")}')
    for r in d.get('results', [])[:3]:
        k = get('search/kwic', q=q, work=r['work'], juan=r['juan'], around=a.around)
        for x in k.get('results', [])[:3]:
            print(f'    [{r["work"]}:{x.get("lb")}] {cv(re.sub("<[^>]+>","",x.get("kwic","")))}')
elif a.cmd == 'kwic':
    work, juan, q = a.args[0], a.args[1], tv(a.args[2])
    k = get('search/kwic', q=q, work=work, juan=juan, around=a.around)
    for x in k.get('results', []):
        print(f'[{work}:{x.get("lb")}] {cv(re.sub("<[^>]+>","",x.get("kwic","")))}')
elif a.cmd == 'juan':
    import os, sys as _s
    _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from cbeta2txt import conv
    d = get('juans', work=a.args[0], juan=a.args[1])
    print(cv(conv(d['results'][0])).replace('毘', '毗'))
