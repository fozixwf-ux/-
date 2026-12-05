#!/usr/bin/env python3
"""CBETA API 卷 JSON → 带行号纯文本（繁、简两本）。用法: cbeta2txt.py 输入.json 输出前缀 [--simp]
每段前标 [页栏行]（如 [0732a17]），简体本以 OpenCC t2s 转换并统一“毘→毗”。"""
import json, re, sys
from html.parser import HTMLParser
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.out=[]
    def handle_starttag(s, tag, attrs):
        a=dict(attrs); cls=a.get('class','')
        if tag=='span' and cls=='lb':
            s.out.append('\x00'+a.get('id','').split('_p')[-1]+'\x00')
        if tag in ('p','div'): s.out.append('\n')
    def handle_endtag(s, tag):
        if tag=='p': s.out.append('\n')
    def handle_data(s, d): s.out.append(d)
def conv(h):
    h=re.sub(r"<div id=.cb_note.*", '', h, flags=re.S)
    p=P(); p.feed(h); t=''.join(p.out)
    t=re.sub(r'[A-Z]\d+n\d+_p[0-9a-z]+','',t)
    lines=[]
    for para in t.split('\n'):
        m=re.search(r'\x00([0-9a-z]+)\x00',para)
        txt=re.sub(r'\x00[0-9a-z]+\x00','',para).strip()
        if txt: lines.append(f'[{m.group(1)}] {txt}' if m else txt)
    # 去掉 CBETA 校注尾巴
    out=[]
    for l in lines:
        if l.startswith('【經文資訊】'): break
        out.append(l)
    return '\n'.join(out)+'\n'
if __name__=='__main__':
    inp, pre = sys.argv[1], sys.argv[2]
    d=json.load(open(inp, encoding='utf-8'))
    trad=conv(d['results'][0])
    open(pre+'.繁.txt','w',encoding='utf-8').write(trad)
    import opencc
    simp=opencc.OpenCC('t2s').convert(trad).replace('毘','毗')
    open(pre+'.简.txt','w',encoding='utf-8').write(simp)
