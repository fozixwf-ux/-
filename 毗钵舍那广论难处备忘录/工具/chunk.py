#!/usr/bin/env python3
"""把 segments.tsv 分成若干“卷”（工作单元），优先在段落起点切分，目标约 7500 字符。
输出：底本/分卷/卷NN.md（每单元：### 编号 + 藏文），底本/分卷/plan.json"""
import json, os, re, sys
rows = [l.rstrip('\n').split('\t') for l in open('底本/segments.tsv', encoding='utf-8') if l.strip()]
heads = json.load(open('底本/running_heads.json', encoding='utf-8'))
TARGET, LO, HI = 7500, 5000, 10500
chunks = []; cur = []; size = 0
for r in rows:
    sid, start, pi, first, text = r[0], int(r[1]), int(r[2]), r[3] == '1', r[4]
    if cur and ((first and size >= TARGET) or (size >= HI)):
        chunks.append(cur); cur = []; size = 0
    cur.append(r); size += len(text)
if cur:
    if size < LO and chunks: chunks[-1] += cur
    else: chunks.append(cur)
os.makedirs('底本/分卷', exist_ok=True)
plan = []
for i, ch in enumerate(chunks, 1):
    ids = [r[0] for r in ch]
    pages = sorted({int(p) for r in ch for p in [r[1]] + re.findall(r'〔(\d+)〕', r[4])})
    head = heads.get(str(pages[-1] if pages[-1] % 2 else pages[-1] - 1), '')
    chars = sum(len(r[4]) for r in ch)
    plan.append(dict(vol=i, first=ids[0], last=ids[-1], n=len(ids), pages=f'{pages[0]}–{pages[-1]}', chars=chars, head=head))
    with open(f'底本/分卷/卷{i:02d}.md', 'w', encoding='utf-8') as f:
        f.write(f'# 分卷{i:02d}　底本页〔{pages[0]}〕–〔{pages[-1]}〕　单元 {ids[0]} … {ids[-1]}（共{len(ids)}单元）\n')
        f.write(f'> 书眉科目：{head}\n\n')
        for r in ch:
            f.write(f'### {r[0]}' + ('　¶' if r[3] == '1' else '') + f'\n{r[4]}\n\n')
json.dump(plan, open('底本/分卷/plan.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for p in plan: print(p['vol'], p['pages'], p['n'], p['chars'], p['head'])
print(len(plan), 'vols')
