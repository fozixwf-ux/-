#!/usr/bin/env python3
"""监护：核对译稿与底本单元一一对应、页码标记齐全、注释标签合规、无白话虚词。
用法：check.py 卷号（如 07）| all"""
import re, sys, os, glob
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def units(path):
    t = open(path, encoding='utf-8').read()
    parts = re.split(r'^### (\d{3}-\d{2})[^\n]*\n', t, flags=re.M)
    return {parts[i]: parts[i+1] for i in range(1, len(parts), 2)}, [parts[i] for i in range(1, len(parts), 2)]
BAD = ['因为', '所以', '但是', '这个', '那个', '就是说', '的', '了，', '了。', '吗', '呢', '我们', '他们', '它']
TAGS = ('【出处】', '【校】', '【按】', '【科】')
def check(v):
    src = os.path.join(ROOT, '底本', '分卷', f'卷{v}.md'); tr = os.path.join(ROOT, '译稿', f'卷{v}.md')
    if not os.path.exists(tr): return [f'卷{v}: 译稿缺']
    S, so = units(src); T, to = units(tr); errs = []
    if so != to:
        miss = [x for x in so if x not in T]; extra = [x for x in to if x not in S]
        if miss: errs.append(f'缺单元: {miss}')
        if extra: errs.append(f'多单元: {extra}')
        if not miss and not extra: errs.append('单元次序不一致')
    for k in so:
        if k not in T: continue
        body = T[k]
        main = '\n'.join(l for l in body.split('\n') if not l.startswith(TAGS))
        if not main.strip(): errs.append(f'{k}: 正文空')
        for pg in re.findall(r'〔(\d+)〕', S[k]):
            if f'〔{pg}〕' not in main: errs.append(f'{k}: 缺页码〔{pg}〕')
        for l in body.split('\n'):
            if l.startswith('【') and not l.startswith(TAGS): errs.append(f'{k}: 未知注签 {l[:8]}')
        for b in BAD:
            if b in main.replace('目的', '').replace('的确', ''):
                errs.append(f'{k}: 疑白话「{b}」')
        # 长度比：汉字数/藏文字符数，过低疑漏译
        zh = len(re.findall(r'[一-鿿]', main)); bo = len(re.findall(r'[ༀ-࿿]', S[k]))
        if bo > 150 and zh / bo < 0.15: errs.append(f'{k}: 译文偏短（汉{zh}/藏{bo}），疑有漏译')
    return [f'卷{v}: {e}' for e in errs]
vs = sorted(re.findall(r'卷(\d+)\.md', ' '.join(os.listdir(os.path.join(ROOT, '底本', '分卷'))))) if sys.argv[1] == 'all' else [sys.argv[1].zfill(2)]
allerr = []
for v in vs: allerr += check(v)
print('\n'.join(allerr) if allerr else '通过：单元、页码、注签俱合。')
