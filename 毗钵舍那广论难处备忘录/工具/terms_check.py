#!/usr/bin/env python3
"""刊定：全书术语一致性扫描。列出与术语表相违之异译（排除【出处】中所录法尊原文、【校】中所引旧译）。"""
import re, glob, os, collections
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); os.chdir(ROOT)
# 禁用 → 应作
RULES = {
    '龙树': '龙猛', '毘': '毗', '上续论': '宝性论（法尊作上续论者须于注说明）', '增上行': '郁头蓝弗',
    '明句论': '显句论', '清辩': '清辨', '寂护': '静命', '莲华戒': '莲花戒', '提婆': '圣天',
    '自相成立': '自相有/以自相成就', '自性成立': '自性有/由自性成就', 
    '实有执': '谛实执', '谛实成立': '谛实成就', '名言中成立': '名言有', '胜义中成立': '胜义有/胜义成就',
    '所遮': '所破', '遮破之境': '所破', '施设处': '施设事', '共同基': '同依', '同位': '同依',
    '必要相属': '所为相属', '殊胜观': '殊胜毗钵舍那', '胜观': '毗钵舍那', '止观双运': None,
    '空性见解': None, '中观应成派': '应成派', '中观自续派': '自续派', '宗喀巴大师': '宗大师（引法尊原文者除外）',
    '因为': '以…故', '所以': '故', '但是': '然', '我们': '—', '的': '之',
}
cnt = collections.defaultdict(list)
for f in sorted(glob.glob('译稿/卷*.md')):
    v = re.search(r'卷(\d+)', f).group(1)
    unit = None
    for line in open(f, encoding='utf-8'):
        m = re.match(r'### (\d{3}-\d{2})', line)
        if m: unit = m.group(1); continue
        if line.startswith(('【出处】', '【校】')): continue
        L = re.sub(r'「[^」]*」', '', line) if '法尊' in line else line
        for bad, good in RULES.items():
            if good is None: continue
            if bad == '的' and re.search(r'目的|的确|的当', L): L = re.sub(r'目的|的确|的当', '', L)
            M = re.sub(r'瑜伽行中观自续派|经部行中观自续派|所以然|所以[取立说名]|但是[随依]', '', L)
            if bad in M: cnt[bad].append(unit)
for bad, us in cnt.items():
    print(f'「{bad}」→ 应作「{RULES[bad]}」：{len(us)} 处，如 {", ".join(us[:8])}')
if not cnt: print('术语一致性：未见违例。')
