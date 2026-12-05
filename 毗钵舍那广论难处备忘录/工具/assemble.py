#!/usr/bin/env python3
"""合成：由 译稿/卷NN.md 与 底本/segments.tsv 生成
  汉译定本.md（正文＋注）、汉译读本.md（净本）、藏汉对照本.md、校勘记.md
同一藏文段落之诸单元合为一段；【科】出为标题。"""
import re, os, glob
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
os.chdir(ROOT)
rows = [l.rstrip('\n').split('\t') for l in open('底本/segments.tsv', encoding='utf-8') if l.strip()]
seg = {r[0]: dict(page=int(r[1]), para=int(r[2]), first=r[3] == '1', bo=r[4]) for r in rows}
order = [r[0] for r in rows]
tr = {}
for f in sorted(glob.glob('译稿/卷*.md')):
    t = open(f, encoding='utf-8').read()
    parts = re.split(r'^### (\d{3}-\d{2})[^\n]*\n', t, flags=re.M)
    for i in range(1, len(parts), 2):
        tr[parts[i]] = parts[i+1].strip('\n')
def split(body):
    ke, main, notes = [], [], []
    for l in body.split('\n'):
        s = l.strip()
        if not s: main.append(''); continue
        if s.startswith('【科】'): ke.append(s[4:].strip())
        elif s.startswith(('【出处】', '【校】', '【按】')): notes.append(s)
        else: main.append(l.rstrip())
    txt = '\n'.join(main).strip()
    return ke, txt, notes
TITLE = split(tr['309-01'])[1] if '309-01' in tr else '毗钵舍那广论诸难处备忘录　深密意显明灯'
HEAD = f'# {TITLE}\n\n**夏玛班智达·根敦丹增嘉措　著**\n\n'
done = [k for k in order if k in tr]
missing = [k for k in order if k not in tr]
status = f'> 本稿收 {len(done)}/{len(order)} 单元。' + ('' if not missing else f'未译单元：{missing[0]} 等 {len(missing)} 个。') + '\n\n'
ding, du, dui, jiao = [HEAD + status], [HEAD + status], [HEAD + '藏汉对照本\n\n' + status], ['# 校勘记\n\n> 汇录全书【校】注：底本订正、引文异文、法尊译改订。\n\n']
buf_txt, buf_notes, cur_para = [], [], None
def flush():
    global buf_txt, buf_notes
    if buf_txt:
        p = ''.join(buf_txt)
        ding.append(p + '\n\n'); du.append(re.sub(r'〔\d+〕', '', p) + '\n\n')
        for n in buf_notes: ding.append(f'> {n}\n>\n')
        if buf_notes: ding[-1] = ding[-1].rstrip('>\n') + '\n\n'
    buf_txt, buf_notes = [], []
for k in done:
    if k == '309-01':
        continue
    ke, txt, notes = split(tr[k])
    s = seg[k]
    if s['para'] != cur_para or ke:
        flush(); cur_para = s['para']
    for h in ke:
        ding.append(f'## {h}\n\n'); du.append(f'## {h}\n\n'); dui.append(f'## {h}\n\n')
    if '\n\n' in txt:  # 偈颂等多段，原样保留
        flush(); ding.append(txt + '\n\n'); du.append(re.sub(r'〔\d+〕', '', txt) + '\n\n')
        for n in notes: ding.append(f'> {n}\n>\n')
        if notes: ding[-1] = ding[-1].rstrip('>\n') + '\n\n'
    else:
        buf_txt.append(txt); buf_notes += notes
    dui.append(f'### {k}\n\n> {s["bo"]}\n\n{txt}\n\n' + ''.join(f'- {n}\n' for n in notes) + '\n')
    for n in notes:
        if n.startswith('【校】'): jiao.append(f'- **{k}**　{n[3:]}\n')
flush()
for name, buf in [('汉译定本.md', ding), ('汉译读本.md', du), ('藏汉对照本.md', dui), ('校勘记.md', jiao)]:
    open(name, 'w', encoding='utf-8').write(''.join(buf))
print('合成完毕：', len(done), '单元；缺', len(missing))
