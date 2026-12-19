# -*- coding: utf-8 -*-
import runpy, json, random, copy
from pathlib import Path

# Load seed module namespace
ns = runpy.run_path('/workspace/jp-study-quest/tools/gen_jp_questions.py')
VOCAB = ns['VOCAB']; KANJI = ns['KANJI']; GRAMMAR = ns['GRAMMAR']
VERBS = ns['VERBS']; DIALOGUE = ns['DIALOGUE']
add = ns['add']; bank = ns['bank']; seen_q = ns['seen_q']
JLPT = ns['JLPT']; SUBJECTS = ns['SUBJECTS']
te_form = ns['te_form']; nai_form = ns['nai_form']
potential = ns['potential']; passive = ns['passive']
volitional = ns['volitional']; ta_form = ns['ta_form']
g_correct = ns['g_correct']
random.seed(20261219)

def gen_vocab():
    for tier, items in VOCAB.items():
        meanings = [m for _,_,m,_ in items]
        readings = [r for _,r,_,_ in items]
        words = [w for w,_,_,_ in items]
        for word, reading, meaning, distractors in items:
            wrong_m = [m for m in meanings if m != meaning] + list(distractors)
            random.shuffle(wrong_m)
            add('vocab', tier, f'「{word}」嘅意思係邊個？', meaning, wrong_m[:3], f'{word}（{reading}）＝{meaning}。')
            wrong_r = [r for r in readings if r != reading]
            random.shuffle(wrong_r)
            add('vocab', tier, f'「{word}」點讀？', reading, wrong_r[:3] or ['あいう','えおか','きくけ'], f'{word} 讀作 {reading}，意思係「{meaning}」。')
            wrong_w = [w for w in words if w != word]
            random.shuffle(wrong_w)
            add('vocab', tier, f'邊個詞表示「{meaning}」？', word, wrong_w[:3] or ['行く','来る','見る'], f'「{meaning}」＝{word}（{reading}）。')
            trap = distractors[0] if distractors else (wrong_m[0] if wrong_m else '其他')
            add('vocab', tier, f'「{word}（{reading}）」正確意思係「{meaning}」。邊項係常見錯誤理解？', trap, [meaning]+wrong_m[:2], f'{word}＝{meaning}。常見誤會：{"/" .join(distractors[:3]) if distractors else "無"}。'.replace('/" .join','WRONG'))