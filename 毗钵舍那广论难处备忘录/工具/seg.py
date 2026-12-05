#!/usr/bin/env python3
"""藏文分词（Botok）+ 威利转写（pyewts），辅助析句。
  seg.py 'བོད་ཡིག...'     或   echo 'བོད་ཡིག' | seg.py
输出：词/词性 序列，及整句威利转写。"""
import sys, warnings
warnings.filterwarnings('ignore')
from botok import WordTokenizer
import pyewts
s = ' '.join(sys.argv[1:]) if len(sys.argv) > 1 else sys.stdin.read()
wt = WordTokenizer()
toks = wt.tokenize(s, split_affixes=True)
print(' | '.join(f'{t.text}/{t.pos}' for t in toks if t.text.strip()))
print('Wylie:', pyewts.pyewts().toWylie(s))
