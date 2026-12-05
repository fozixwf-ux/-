#!/usr/bin/env python3
"""切分藏文底本：去书眉、页码，接行，分段，再按句末切成对齐单元（seg），每单元带唯一编号。
用法: python3 segment.py 原始全文.txt 输出目录
输出: segments.tsv（编号\t起页\t文本）, sections.tsv
编号形如 309-01：起始页-本页内序号。页码标记〔N〕内嵌于文本中页面转换处。"""
import re, sys, os, json
src, outdir = sys.argv[1], sys.argv[2]
t = open(src, encoding='utf-8').read()
parts = re.split(r'〔(\d+)〕\n', t)
FULL = 60  # 行长低于此值视为段末
stream = []  # (page, line, is_para_end)
heads = {}
for i in range(1, len(parts), 2):
    pg = int(parts[i]); lines = parts[i+1].split('\n')
    body = []
    # 书眉与页码：前两行（其一为书眉，其一为页码）；首页另有标题行
    k = 0
    while k < len(lines) and k < 3 and (lines[k].strip().isdigit() or (k < 2 and not lines[k].strip().isdigit() and pg != 309)):
        if not lines[k].strip().isdigit(): heads[pg] = lines[k].strip()
        k += 1
    if pg == 309:
        k = 0
        while k < len(lines) and lines[k].strip().isdigit(): k += 1
    for ln in lines[k:]:
        if not ln.strip(): continue
        body.append(ln.rstrip())
    for j, ln in enumerate(body):
        stream.append((pg, ln, len(ln) < FULL))
# 组段
paras = []; cur = []; last_pg = None
for pg, ln, end in stream:
    if last_pg is not None and pg != last_pg:
        cur.append(f'〔{pg}〕')
    if not cur or cur == [f'〔{pg}〕']:
        start_pg = pg if not cur else pg
    cur.append(ln.strip())
    last_pg = pg
    if end:
        paras.append(''.join(cur)); cur = []
if cur: paras.append(''.join(cur))
# 首页书名三行合为一段
if len(paras)>3 and paras[2].endswith('བཞུགས་སོ།།'):
    paras[0:3]=[''.join(paras[0:3])]
# 段内切句
FINAL = re.compile(r'(?<=[ོ།])(།\s*།?\s*)|(?<=[ོ])།')
def split_para(p):
    # 以“…ོ། ”“…ོ།།”等句末为候选切点
    cands = [m.end() for m in re.finditer(r'(?:[ོ]།+\s*(?:།\s*)?)|(?:[གཀ]།\s)|(?:སྙམ།\s)|(?:བརྟག\s*།+\s*)', p)]
    segs = []; s = 0
    for c in cands:
        if c - s >= 380:
            segs.append(p[s:c]); s = c
    if s < len(p):
        tail = p[s:]
        if segs and len(tail) < 120: segs[-1] += tail
        else: segs.append(tail)
    # 过长者再按任意“། ”切
    out = []
    for sg in segs:
        while len(sg) > 900:
            idx = [m.end() for m in re.finditer(r'།\s', sg)]
            cut = next((x for x in idx if x >= 500), None)
            if not cut or len(sg) - cut < 150: break
            out.append(sg[:cut]); sg = sg[cut:]
        out.append(sg)
    return out
segs = []
pg = 309
for pi, p in enumerate(paras):
    for k, sg in enumerate(split_para(p)):
        # 起页：本单元开头之前最近的页码
        m = list(re.finditer(r'〔(\d+)〕', sg))
        start = pg
        if sg.startswith('〔'):
            start = int(m[0].group(1))
        segs.append([start, sg.strip(), pi, k == 0])
        if m: pg = int(m[-1].group(1))
# 编号
from collections import defaultdict
cnt = defaultdict(int); rows = []
for start, sg, pi, first in segs:
    cnt[start] += 1
    sid = f'{start}-{cnt[start]:02d}'
    rows.append((sid, start, sg, pi, first))
with open(os.path.join(outdir, 'segments.tsv'), 'w', encoding='utf-8') as f:
    for sid, start, sg, pi, first in rows:
        f.write(f'{sid}\t{start}\t{pi}\t{int(first)}\t{sg}\n')
with open(os.path.join(outdir, 'running_heads.json'), 'w', encoding='utf-8') as f:
    json.dump(heads, f, ensure_ascii=False, indent=0)
print('paras', len(paras), 'segs', len(rows))
lens = [len(r[2]) for r in rows]
print('seg len min/max/avg', min(lens), max(lens), sum(lens)//len(lens))
