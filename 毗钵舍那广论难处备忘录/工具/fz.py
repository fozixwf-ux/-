#!/usr/bin/env python3
"""本地检索法尊译本参考库（参考/*/*.简.txt）。
  fz.py 词1 [词2 ...] [--in 广论|善说藏|密意疏|七十空性] [--ctx 120] [--max 15]
      所有词须同在一段；列出 文件·行号·片段（以第一词为中心）。
  fz.py --ref 0737b17 [--in 广论]      打印该行号所在整段。
检索前自动做繁简统一（输入繁体亦可）。"""
import sys, os, re, glob, argparse
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '参考')
ALIAS = {'广论': '法尊译菩提道次第广论', '善说藏': '法尊译辨了不了义善说藏论',
         '密意疏': '法尊译入中论善显密意疏', '七十空性': '法尊七十空性论科摄'}
ap = argparse.ArgumentParser()
ap.add_argument('words', nargs='*'); ap.add_argument('--in', dest='src')
ap.add_argument('--ctx', type=int, default=120); ap.add_argument('--max', type=int, default=15)
ap.add_argument('--ref')
a = ap.parse_args()
try:
    import opencc; cv = opencc.OpenCC('t2s').convert
except Exception:
    cv = lambda s: s
dirs = [ALIAS.get(a.src, a.src)] if a.src else list(ALIAS.values())
files = []
for d in dirs:
    files += sorted(glob.glob(os.path.join(ROOT, d, '*.简.txt')))
words = [cv(w).replace('毘', '毗') for w in a.words]
n = 0
for f in files:
    tag = os.path.basename(os.path.dirname(f)).replace('法尊译', '') + '·' + os.path.basename(f).replace('.简.txt', '')
    for line in open(f, encoding='utf-8'):
        line = line.rstrip('\n')
        if a.ref:
            if line.startswith('[' + a.ref + ']'):
                print(f'【{tag}】{line}\n'); n += 1
            continue
        if words and all(w in line for w in words):
            m = re.match(r'\[(\w+)\]', line); ref = m.group(1) if m else '-'
            i = line.find(words[0]); s = max(0, i - a.ctx); e = min(len(line), i + len(words[0]) + a.ctx)
            print(f'【{tag} {ref}】…{line[s:e]}…\n'); n += 1
            if n >= a.max: sys.exit(0)
if n == 0: print('（无结果：可减少关键词、改用同义词，或改用 cbeta.py 联网检索）')
