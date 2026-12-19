# -*- coding: utf-8 -*-
"""Rebuild JLPT question bank: no padding, no placeholders, single correct answers."""
import json, random, re
from pathlib import Path
random.seed(20261219)

ROOT = Path('/workspace/jp-study-quest')
SEED = ROOT / 'tools' / 'seeds'
JLPT = {1: 'N5', 2: 'N4', 3: 'N3'}
TIER = {'N5': 1, 'N4': 2, 'N3': 3}
bank = []
seen = set()

def uniq_opts(correct, wrongs, fallback=None):
    opts = []; seen_o = {str(correct).strip()}
    for w in list(wrongs) + list(fallback or []):
        w = str(w).strip()
        if not w or w in seen_o or w.startswith('選項'): continue
        if w in ('まだです','もうです','とてもです','たぶんです','きっとです','あまりです','ぜんぜんです','ゆっくりです'):
            continue
        seen_o.add(w); opts.append(w)
        if len(opts) >= 3: break
    if len(opts) < 3:
        return None  # caller must supply better wrongs
    choices = [str(correct).strip()] + opts[:3]
    random.shuffle(choices)
    return choices, choices.index(str(correct).strip())

def add(subject, jlpt, question, correct, wrongs, explain):
    q = re.sub(r'\s+', ' ', str(question)).strip()
    if not q or q in seen: return False
    if '練習' in q: return False
    correct = str(correct).strip()
    if not correct or correct.startswith('選項'): return False
    # reject doubled です pattern
    if '____' in q or '（　）' in q:
        filled = q.replace('____', correct).replace('（　）', correct)
        if 'ですです' in filled or 'ますます' in filled: return False
    got = uniq_opts(correct, wrongs)
    if not got: return False
    choices, ans = got
    if len(set(choices)) != 4: return False
    if any(c.startswith('選項') for c in choices): return False
    seen.add(q)
    prefix = {'vocab':'V','kanji':'K','grammar':'G','conjugation':'C','dialogue':'D'}[subject]
    bank.append({
        'id': f'{prefix}-{jlpt}-{len(bank)+1:04d}',
        'subject': subject,
        'tier': TIER[jlpt],
        'jlpt': jlpt,
        'question': q,
        'options': choices,
        'answerIndex': ans,
        'explanation': str(explain).strip(),
    })
    return True

# ---- conjugation helpers ----
def te_form(d, stem, g):
    if g == 3:
        if d.endswith('する'): return d[:-2] + 'して'
        if d == '来る': return '来て'
        return stem + 'て'
    if g == 2: return stem + 'て'
    if d == '行く': return '行って'
    if d.endswith(('う','つ','る')): return d[:-1] + 'って'
    if d.endswith(('む','ぶ','ぬ')): return d[:-1] + 'んで'
    if d.endswith('く'): return d[:-1] + 'いて'
    if d.endswith('ぐ'): return d[:-1] + 'いで'
    if d.endswith('す'): return d[:-1] + 'して'
    return stem + 'て'

def nai_form(d, stem, g):
    if g == 3:
        if d.endswith('する'): return d[:-2] + 'しない'
        if d == '来る': return '来ない'
    if g == 2: return stem + 'ない'
    m = {'う':'わ','く':'か','ぐ':'が','す':'さ','つ':'た','ぬ':'な','ぶ':'ば','む':'ま','る':'ら'}
    for end, a in m.items():
        if d.endswith(end): return d[:-1] + a + 'ない'
    return stem + 'ない'

def ta_form(d, stem, g):
    te = te_form(d, stem, g)
    return te[:-1] + ('だ' if te.endswith('で') else 'た')

def potential(d, stem, g):
    if g == 3:
        if d.endswith('する'): return d[:-2] + 'できる'
        if d == '来る': return '来られる'
    if g == 2: return stem + 'られる'
    m = {'う':'え','く':'け','ぐ':'げ','す':'せ','つ':'て','ぬ':'ね','ぶ':'べ','む':'め','る':'れ'}
    for end, e in m.items():
        if d.endswith(end): return d[:-1] + e + 'る'
    return stem + 'られる'

def passive(d, stem, g):
    if g == 3:
        if d.endswith('する'): return d[:-2] + 'される'
        if d == '来る': return '来られる'
    if g == 2: return stem + 'られる'
    m = {'う':'わ','く':'か','ぐ':'が','す':'さ','つ':'た','ぬ':'な','ぶ':'ば','む':'ま','る':'ら'}
    for end, a in m.items():
        if d.endswith(end): return d[:-1] + a + 'れる'
    return stem + 'られる'

def causative(d, stem, g):
    if g == 3:
        if d.endswith('する'): return d[:-2] + 'させる'
        if d == '来る': return '来させる'
    if g == 2: return stem + 'させる'
    m = {'う':'わ','く':'か','ぐ':'が','す':'さ','つ':'た','ぬ':'な','ぶ':'ば','む':'ま','る':'ら'}
    for end, a in m.items():
        if d.endswith(end): return d[:-1] + a + 'せる'
    return stem + 'させる'

def causative_passive(d, stem, g):
    # simplified common forms
    cau = causative(d, stem, g)
    if cau.endswith('させる'): return cau[:-3] + 'させられる'  # 食べさせる -> 食べさせられる
    if cau.endswith('せる'): return cau[:-2] + 'される'  # 書かせる -> 書かされる
    return cau + 'られる'

def volitional(d, stem, g):
    if g == 3:
        if d.endswith('する'): return d[:-2] + 'しよう'
        if d == '来る': return '来よう'
    if g == 2: return stem + 'よう'
    m = {'う':'お','く':'こ','ぐ':'ご','す':'そ','つ':'と','ぬ':'の','ぶ':'ぼ','む':'も','る':'ろ'}
    for end, o in m.items():
        if d.endswith(end): return d[:-1] + o + 'う'
    return stem + 'よう'

def ba_form(d, stem, g):
    if g == 3:
        if d.endswith('する'): return d[:-2] + 'すれば'
        if d == '来る': return '来れば'
    if g == 2: return stem + 'れば'
    m = {'う':'え','く':'け','ぐ':'げ','す':'せ','つ':'て','ぬ':'ね','ぶ':'べ','む':'め','る':'れ'}
    for end, e in m.items():
        if d.endswith(end): return d[:-1] + e + 'ば'
    return stem + 'れば'

def imperative(d, stem, g):
    if g == 3:
        if d.endswith('する'): return d[:-2] + 'しろ'
        if d == '来る': return '来い'
    if g == 2: return stem + 'ろ'
    m = {'う':'え','く':'け','ぐ':'げ','す':'せ','つ':'て','ぬ':'ね','ぶ':'べ','む':'め','る':'れ'}
    for end, e in m.items():
        if d.endswith(end): return d[:-1] + e
    return stem + 'ろ'

def prohibition(d, stem, g):
    return d + 'な'

def form_pool(d, stem, g):
    return {
        'masu': stem + 'ます',
        'masen': stem + 'ません',
        'te': te_form(d, stem, g),
        'ta': ta_form(d, stem, g),
        'nai': nai_form(d, stem, g),
        'pot': potential(d, stem, g),
        'pas': passive(d, stem, g),
        'vol': volitional(d, stem, g),
        'ba': ba_form(d, stem, g),
        'cau': causative(d, stem, g),
        'caup': causative_passive(d, stem, g),
        'imp': imperative(d, stem, g),
        'proh': prohibition(d, stem, g),
    }



def gen_vocab():
    data = json.loads((SEED/'vocab.json').read_text(encoding='utf-8'))
    for jlpt, items in data.items():
        words=[w for w,_,_,_ in items]
        readings=[r for _,r,_,_ in items]
        meanings=[m for _,_,m,_ in items]
        for word, reading, meaning, distractors in items:
            wm=[m for m in meanings if m!=meaning]+list(distractors)
            random.shuffle(wm)
            add('vocab', jlpt, f'「{word}」嘅意思係邊個？', meaning, wm[:3],
                f'{word}（{reading}）＝{meaning}。')
            wr=[r for r in readings if r!=reading]
            random.shuffle(wr)
            add('vocab', jlpt, f'「{word}」點讀？', reading, wr[:3],
                f'{word} 讀作 {reading}，意思係「{meaning}」。')
            ww=[w for w in words if w!=word]
            random.shuffle(ww)
            add('vocab', jlpt, f'邊個詞表示「{meaning}」？', word, ww[:3],
                f'「{meaning}」＝{word}（{reading}）。')
            # usage discrimination (single correct)
            add('vocab', jlpt,
                f'下列邊個係「{word}（{reading}）」嘅正確理解？',
                meaning,
                distractors[:3] if len(distractors)>=3 else wm[:3],
                f'{word}（{reading}）＝{meaning}。其他係近義／易撈亂詞。')

def gen_kanji():
    data = json.loads((SEED/'kanji.json').read_text(encoding='utf-8'))
    for jlpt, items in data.items():
        ks=[k for k,_,_,_ in items]
        rs=[r for _,r,_,_ in items]
        ms=[m for _,_,m,_ in items]
        for kanji, reading, meaning, distractors in items:
            wr=[r for r in rs if r!=reading]+list(distractors)
            random.shuffle(wr)
            # Always show FULL reading string in prompts
            add('kanji', jlpt, f'漢字「{kanji}」常見讀法係邊個？', reading, wr[:3] if len([x for x in wr if x!=reading])>=3 else wr+['おんよみ','くんよみ','不明'],
                f'「{kanji}」讀 {reading}，意思同「{meaning}」有關。')
            # Prefer kun-yomi full form: take first segment but expand single-kana using meaning hints
            parts = [p for p in reading.split('／') if p]
            # choose best ask-reading: longest part, or whole reading if all short
            ask = max(parts, key=len) if parts else reading
            if len(ask) <= 1 and len(reading) > 1:
                ask = reading  # e.g. お／しゅう -> show full
            wk=[k for k in ks if k!=kanji]
            random.shuffle(wk)
            # If ask is still 1 kana, ask from kanji->reading instead of reading->kanji
            if len(ask.replace('／','')) <= 1:
                add('kanji', jlpt, f'「{kanji}」點讀？（意思同「{meaning}」有關）', reading,
                    [r for r in rs if r!=reading][:3] or distractors[:3],
                    f'「{kanji}」讀 {reading}。')
            else:
                add('kanji', jlpt, f'讀作「{ask}」、意思同「{meaning}」有關嘅漢字係？', kanji, wk[:3],
                    f'「{ask}」→「{kanji}」（{meaning}）。讀法全寫：{reading}。')
            add('kanji', jlpt, f'假名／讀法「{reading}」對應邊個漢字（義：{meaning}）？', kanji, wk[:3],
                f'「{reading}」→「{kanji}」。')
            wm=[m for m in ms if m!=meaning]+list(distractors)
            # filter out single-char distractors that are other kanji readings fragments; use meanings
            wm = [m for m in wm if m and m != meaning and m != 'まだです']
            random.shuffle(wm)
            # Ensure 3 meaning-like wrongs
            if len(wm) < 3:
                wm = wm + [x for x in ms if x != meaning and x not in wm]
            add('kanji', jlpt, f'「{kanji}」呢個漢字主要表示咩？', meaning, wm[:3],
                f'「{kanji}」（{reading}）同「{meaning}」有關。')

def gen_grammar():
    data = json.loads((SEED/'grammar.json').read_text(encoding='utf-8'))
    for jlpt, items in data.items():
        for prompt, correct, wrongs, explain in items:
            explain = re.sub(r'（空白唔好[^）]*）', '', explain).strip()
            explain = explain.replace('空白唔好再填です造成重複', '').strip(' 。') + '。'
            add('grammar', jlpt, f'填空：{prompt}', correct, wrongs, explain)

def gen_conjugation():
    raw = json.loads((SEED/'verbs.json').read_text(encoding='utf-8'))
    verbs = raw['verbs']; pairs = raw['trans_pairs']; keigo = raw['keigo']

    for d, stem, reading, meaning, g in verbs['N5']:
        f = form_pool(d, stem, g)
        forms = [
            (f'「{d}（{reading}）」嘅ます形係？', f['masu'], [f['masen'], f['nai'], f['te']], f'ます形：{f["masu"]}。意思：{meaning}。'),
            (f'「{d}」嘅て形係？', f['te'], [f['ta'], f['nai'], f['masu']], f'て形：{f["te"]}。'),
            (f'「{d}」嘅た形（過去）係？', f['ta'], [f['te'], f['nai'], f['masu']], f'た形：{f["ta"]}。'),
            (f'「{d}」嘅ない形係？', f['nai'], [f['te'], f['ta'], f['masu']], f'ない形：{f["nai"]}。'),
            (f'「{d}」嘅ます形否定係？', f['masen'], [f['masu'], f['nai'], f['te']], f'ます形否定：{f["masen"]}。'),
        ]
        for q,c,w,e in forms:
            add('conjugation','N5',q,c,w,e)

    for d, stem, reading, meaning, g in verbs['N4']:
        f = form_pool(d, stem, g)
        # For ichidan, pot==pas; diversify distractors
        pot_w = [f['vol'], f['nai'], f['te'], f['ba'], f['masu']]
        pas_w = [f['vol'], f['te'], f['nai'], f['ba'], f['masen']]
        if f['pot'] != f['pas']:
            pot_w = [f['pas']] + pot_w
            pas_w = [f['pot']] + pas_w
        forms = [
            (f'「{d}（{reading}）」嘅可能形係？', f['pot'], pot_w, f'可能形：{f["pot"]}（能夠～）。'),
            (f'「{d}」嘅被動形係？', f['pas'], pas_w, f'被動形：{f["pas"]}。'),
            (f'「{d}」嘅意向形（～よう）係？', f['vol'], [f['pot'], f['pas'], f['ta']], f'意向形：{f["vol"]}。可用於「～ようと思う」。'),
            (f'「{d}」嘅ば形（條件）係？', f['ba'], [f['te'], f['nai'], f['vol']], f'ば形：{f["ba"]}。'),
            (f'「{d}」嘅て形係？', f['te'], [f['ta'], f['nai'], f['pot']], f'て形：{f["te"]}（可用於～てみる／～ておく）。'),
            (f'「{d}」嘅ない形係？', f['nai'], [f['te'], f['pot'], f['pas']], f'ない形：{f["nai"]}。'),
        ]
        for q,c,w,e in forms:
            add('conjugation','N4',q,c,w,e)

    for d, stem, reading, meaning, g in verbs['N3']:
        f = form_pool(d, stem, g)
        pot_w = [f['cau'], f['vol'], f['nai'], f['te'], f['ba']]
        pas_w = [f['cau'], f['caup'], f['vol'], f['te'], f['nai']]
        if f['pot'] != f['pas']:
            pot_w = [f['pas']] + pot_w
            pas_w = [f['pot']] + pas_w
        forms = [
            (f'「{d}（{reading}）」嘅使役形係？', f['cau'], [f['pas'], f['pot'], f['caup'], f['vol'], f['nai']], f'使役形：{f["cau"]}（叫／讓人做）。'),
            (f'「{d}」嘅使役被動形係？', f['caup'], [f['cau'], f['pas'], f['pot'], f['vol'], f['nai']], f'使役被動：{f["caup"]}（被迫做）。'),
            (f'「{d}」嘅命令形係？', f['imp'], [f['vol'], f['pot'], f['proh'], f['nai'], f['te']], f'命令形：{f["imp"]}。'),
            (f'「{d}」嘅禁止形（～な）係？', f['proh'], [f['imp'], f['nai'], f['vol'], f['te'], f['masu']], f'禁止形：{f["proh"]}。'),
            (f'「{d}」嘅可能形係？', f['pot'], pot_w, f'可能形：{f["pot"]}。唔好同被動撈亂。'),
            (f'「{d}」嘅被動形係？', f['pas'], pas_w, f'被動形：{f["pas"]}。'),
        ]
        for q,c,w,e in forms:
            add('conjugation','N3',q,c,w,e)

    def teiru(dict_form):
        # rough progressive for distractors
        if dict_form.endswith('する'):
            return dict_form[:-2] + 'している'
        if dict_form.endswith('る') and len(dict_form) >= 2:
            # treat as ichidan-like for distractor purposes when ends with eru/iru kana; else godan って/んで approx via te_form if possible
            return dict_form[:-1] + 'ている'
        return dict_form + 'ている'
    for a,b,reading,note in pairs:
        add('conjugation','N3',
            f'自他動詞：表示「{note}」入面「人主動令狀態改變」嘅係邊個？',
            b, [a] + [pr[0] for pr in pairs if pr[0] not in (a, b) and pr[1] not in (a, b)][:2],
            f'他動詞「{b}」（{reading}）：{note}。')
        add('conjugation','N3',
            f'自他動詞：表示「自己發生／狀態本身變化」嘅係邊個？（{note}）',
            a, [b] + [pr[1] for pr in pairs if pr[0] not in (a, b) and pr[1] not in (a, b)][:2],
            f'自動詞「{a}」（{reading}）：{note}。')

    for plain, honor, kind, note in keigo:
        wrongs = [x[1] for x in keigo if x[1]!=honor]
        random.shuffle(wrongs)
        add('conjugation','N3',
            f'敬語：普通語「{plain}」對應嘅{kind}係？',
            honor, wrongs[:3],
            f'{kind}：{plain} → {honor}（{note}）。')
        add('dialogue','N3',
            f'商務／禮貌會話：想用{kind}表達「{plain}」時，用邊個？',
            honor, wrongs[:3],
            f'{kind}「{honor}」對應普通語「{plain}」。')

def gen_dialogue():
    data = json.loads((SEED/'dialogue.json').read_text(encoding='utf-8'))
    for jlpt, items in data.items():
        for prompt, correct, wrongs, explain in items:
            add('dialogue', jlpt, prompt, correct, wrongs, explain)
    extra = SEED/'dialogue_situations.json'
    if extra.exists():
        data = json.loads(extra.read_text(encoding='utf-8'))
        for jlpt, items in data.items():
            for prompt, correct, wrongs, explain in items:
                add('dialogue', jlpt, prompt, correct, wrongs, explain)

def gen_extra_vocab_patterns():
    nums=[('一','いち',1),('二','に',2),('三','さん',3),('四','よん',4),('五','ご',5),
           ('六','ろく',6),('七','なな',7),('八','はち',8),('九','きゅう',9),('十','じゅう',10)]
    for kan,kana,n in nums:
        others=[x for x in nums if x[0]!=kan]
        add('vocab','N5', f'數字漢字「{kan}」點讀？', kana, [o[1] for o in others[:3]], f'{kan}＝{kana}（{n}）。')
        add('kanji','N5', f'讀「{kana}」嘅數字漢字係？', kan, [o[0] for o in others[:3]], f'{kana}→{kan}。')
        add('vocab','N5', f'「{kana}」代表邊個數目？', str(n), [str(o[2]) for o in others[:3]], f'{kana}＝{n}。')
    days=[('月曜日','げつようび','星期一'),('火曜日','かようび','星期二'),('水曜日','すいようび','星期三'),
          ('木曜日','もくようび','星期四'),('金曜日','きんようび','星期五'),('土曜日','どようび','星期六'),('日曜日','にちようび','星期日')]
    for w,r,m in days:
        add('vocab','N5', f'「{w}」係星期幾？', m, [x[2] for x in days if x[2]!=m][:3], f'{w}（{r}）＝{m}。')
        add('kanji','N5', f'「{m}」日文點寫？', w, [x[0] for x in days if x[0]!=w][:3], f'{m}＝{w}（{r}）。')

    i_adjs=[('高い','たかい','貴／高'),('安い','やすい','平'),('面白い','おもしろい','有趣'),
            ('楽しい','たのしい','開心'),('難しい','むずかしい','難'),('易しい','やさしい','易'),
            ('暑い','あつい','熱（天）'),('寒い','さむい','凍（天）'),('大きい','おおきい','大'),
            ('小さい','ちいさい','小'),('新しい','あたらしい','新'),('古い','ふるい','舊'),
            ('早い','はやい','早'),('遅い','おそい','遲'),('近い','ちかい','近'),('遠い','とおい','遠'),
            ('重い','おもい','重'),('軽い','かるい','輕'),('明るい','あかるい','光猛'),('暗い','くらい','暗')]
    for dicta, reading, meaning in i_adjs:
        stem=dicta[:-1]
        add('conjugation','N5', f'い形容詞「{dicta}」否定形係？', stem+'くない', [stem+'くある', stem+'くです', stem+'かった'],
            f'い形容詞否定：去い＋くない → {stem}くない。')
        add('conjugation','N5', f'い形容詞「{dicta}」過去形係？', stem+'かった', [stem+'くない', stem+'くて', dicta+'でした'],
            f'過去：去い＋かった → {stem}かった。')
        add('conjugation','N4', f'い形容詞「{dicta}」て形係？', stem+'くて', [stem+'くない', stem+'かった', stem+'いで'],
            f'て形：去い＋くて → {stem}くて。')
        add('conjugation','N4', f'い形容詞「{dicta}」ば形係？', stem+'ければ', [stem+'かったら', stem+'くば', stem+'くなら'],
            f'ば形：去い＋ければ → {stem}ければ。')
        add('vocab','N5', f'「{dicta}（{reading}）」意思？', meaning, [m for _,_,m in i_adjs if m!=meaning][:3], f'{dicta}＝{meaning}。')

    na_adjs=[('静か','しずか','靜'),('元気','げんき','精神好'),('綺麗','きれい','靚／乾淨'),
             ('有名','ゆうめい','出名'),('便利','べんり','方便'),('大切','たいせつ','重要'),
             ('下手','へた','唔叻'),('上手','じょうず','叻'),('好き','すき','鍾意'),('嫌い','きらい','唔鍾意'),
             ('必要','ひつよう','需要'),('簡単','かんたん','簡單'),('安全','あんぜん','安全'),
             ('危険','きけん','危險'),('特別','とくべつ','特別'),('普通','ふつう','普通'),
             ('不便','ふべん','唔方便'),('暇','ひま','得閒'),('真面目','まじめ','認真'),('親切','しんせつ','親切')]
    for stem, reading, meaning in na_adjs:
        add('conjugation','N5', f'な形容詞「{stem}」礼貌肯定係？', stem+'です', [stem+'ます', stem+'だでした', stem+'くです'],
            f'な形容詞＋です → {stem}です。')
        add('conjugation','N4', f'「{stem}」否定（礼貌）係？', stem+'ではありません', [stem+'くないです', stem+'ないです', stem+'ません'],
            f'な形容詞否定：{stem}ではありません。')
        add('conjugation','N4', f'「{stem}」修飾名詞時要加邊個？', stem+'な', [stem+'の', stem+'に', stem+'だ'],
            f'修飾名詞：{stem}な＋名詞。')
        add('conjugation','N3', f'「{stem}」變成樣態「看起來～」係？', stem+'そう', [stem+'らしい', stem+'よう', stem+'みたい'],
            f'な形容詞樣態：語幹＋そう → {stem}そう。')
        add('vocab','N4', f'「{stem}（{reading}）」意思？', meaning, [m for _,_,m in na_adjs if m!=meaning][:3], f'{stem}＝{meaning}。')

GLOSS_FIX = {
    '煲滾（水）': '煲滾', '（雨雪）停': '停', '（技術）進步': '進步',
    '學校（校）': '學校', '哥哥（自己）': '哥哥', '姐姐（自己）': '姐姐',
    '選擇（択）': '挑選', '環（環境）': '環繞',
    '熱（天）': '熱', '凍（天）': '凍',
}
# 「進歩」本身意思已經係「進步」，所以上達用「技術上嘅進步」區分，避免兩題題幹撞名
PROMPT_GLOSS_FIX = {'（技術）進步': '技術上嘅進步'}


def _plain(o):
    n = GLOSS_FIX.get(o, o)
    if '（' in n:
        n = re.sub(r'（[^）]*）', '', n).strip()
    return n

def strip_option_glosses():
    """選項只保留本身內容，唔附括號註解；題幹入面嘅讀音括號保留。"""
    for q in bank:
        ans = q['options'][q['answerIndex']]
        new_opts = [_plain(o) for o in q['options']]
        ans_plain = _plain(ans)
        for i, n in enumerate(new_opts):
            if new_opts[i] == ans_plain and q['options'][i] == ans:
                continue
            others = [x for j, x in enumerate(new_opts) if j != i]
            if n in others or n == ans_plain:
                pool = []
                for q2 in bank:
                    if q2['subject'] == q['subject'] and q2['jlpt'] == q['jlpt']:
                        pool += [_plain(x) for x in q2['options']]
                repl = next((c for c in pool if c and c not in new_opts and c != ans_plain), None)
                new_opts[i] = repl
        q['options'] = new_opts
        q['answerIndex'] = new_opts.index(ans_plain)
    prompts = {}
    for q in bank:
        prompts.setdefault(q['question'], q)
    for q in bank:
        for a, b in list(GLOSS_FIX.items()) + list(PROMPT_GLOSS_FIX.items()):
            if a in q['question']:
                cand = q['question'].replace(a, b)
                if cand not in prompts or prompts[cand] is q:
                    prompts.pop(q['question'], None)
                    q['question'] = cand
                    prompts[cand] = q
            q['explanation'] = q['explanation'].replace(a, b)

def write_out():
    out = ROOT/'js'/'questions.js'
    hdr = [
        '/*',
        ' * questions.js — 日語精靈地下城題庫（JLPT N5–N3）',
        ' * subject: vocab|kanji|grammar|conjugation|dialogue',
        ' * jlpt/tier: N5/1 | N4/2 | N3/3',
        ' * 原創練習題；無洩底句型重點；無假選項。',
        ' * 檢查：node tools/check-questions.js',
        ' */',
        '(function () {',
        '  "use strict";',
        '  window.QUESTION_BANK = ',
    ]
    body = ',\n'.join(json.dumps(q, ensure_ascii=False) for q in bank)
    text = '\n'.join(hdr) + '[\n' + body + '\n];\n})();\n'
    out.write_text(text, encoding='utf-8')

def report():
    from collections import defaultdict
    c = defaultdict(lambda: defaultdict(int))
    for q in bank:
        c[q['subject']][q['jlpt']] += 1
    print('TOTAL', len(bank))
    for s in ['vocab','kanji','grammar','conjugation','dialogue']:
        print(s, dict(c[s]), 'sum', sum(c[s].values()))

def main():
    gen_vocab()
    gen_kanji()
    gen_grammar()
    gen_conjugation()
    gen_dialogue()
    gen_extra_vocab_patterns()
    strip_option_glosses()
    write_out()
    report()
    assert all('練習' not in q['question'] for q in bank)
    assert all(not any(str(o).startswith('選項') for o in q['options']) for q in bank)
    assert all('まだです' not in q['options'] for q in bank)
    assert all('若答案係' not in q['question'] for q in bank)
    assert all('句型重點' not in q['question'] for q in bank)
    assert all('空白唔好' not in (q['question']+q['explanation']) for q in bank)
    assert all(len(set(q['options']))==4 for q in bank)
    # no single-kana 讀作「x」 truncations
    bad = [q for q in bank if re.search(r'讀作「[^」]{1}」、', q['question'])]
    assert not bad, bad[:3]
    print('integrity OK')

if __name__ == '__main__':
    main()
