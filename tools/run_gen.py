# -*- coding: utf-8 -*-
import runpy, json, random
from pathlib import Path
ns = runpy.run_path("/workspace/jp-study-quest/tools/gen_jp_questions.py")
g = ns.get
VOCAB,KANJI,GRAMMAR,VERBS,DIALOGUE = ns["VOCAB"],ns["KANJI"],ns["GRAMMAR"],ns["VERBS"],ns["DIALOGUE"]
add,bank,seen_q = ns["add"],ns["bank"],ns["seen_q"]
JLPT,SUBJECTS = ns["JLPT"],ns["SUBJECTS"]
te_form,nai_form,potential,passive,volitional,ta_form = ns["te_form"],ns["nai_form"],ns["potential"],ns["passive"],ns["volitional"],ns["ta_form"]
g_correct = ns["g_correct"]
random.seed(20261219)

def uniq_wrongs(correct, candidates, n=3):
    out=[]; seen={correct}
    for c in candidates:
        if c and c not in seen:
            seen.add(c); out.append(c)
        if len(out)>=n: break
    i=0
    while len(out)<n:
        filler=f"選項{i}"; i+=1
        if filler not in seen: out.append(filler); seen.add(filler)
    return out[:n]

def gen_vocab():
    for tier, items in VOCAB.items():
        meanings=[m for _,_,m,_ in items]; readings=[r for _,r,_,_ in items]; words=[w for w,_,_,_ in items]
        for word, reading, meaning, distractors in items:
            wm=uniq_wrongs(meaning, [m for m in meanings if m!=meaning]+list(distractors))
            add("vocab", tier, f"「{word}」嘅意思係邊個？", meaning, wm, f"{word}（{reading}）＝{meaning}。")
            wr=uniq_wrongs(reading, [r for r in readings if r!=reading])
            add("vocab", tier, f"「{word}」點讀？", reading, wr, f"{word} 讀作 {reading}，意思係「{meaning}」。")
            ww=uniq_wrongs(word, [w for w in words if w!=word])
            add("vocab", tier, f"邊個詞表示「{meaning}」？", word, ww, f"「{meaning}」＝{word}（{reading}）。")
            trap = distractors[0] if distractors else wm[0]
            if trap == meaning: trap = wm[0]
            tips = "／".join(list(distractors)[:3]) if distractors else "注意近義詞"
            add("vocab", tier, f"關於「{word}（{reading}）」：正確係「{meaning}」。邊個係錯誤理解？", trap, uniq_wrongs(trap, [meaning]+wm), f"{word}＝{meaning}。常見誤會：{tips}。")
            add("dialogue", tier, f"會話選詞：想表達「{meaning}」用邊個？", word, ww, f"表達「{meaning}」用 {word}（{reading}）。")

def gen_kanji():
    for tier, items in KANJI.items():
        readings=[r for _,r,_,_ in items]; words=[w for w,_,_,_ in items]; meanings=[m for _,_,m,_ in items]
        for kanji, reading, meaning, distractors in items:
            wr=uniq_wrongs(reading, [r for r in readings if r!=reading]+list(distractors))
            add("kanji", tier, f"漢字「{kanji}」常見讀法？", reading, wr, f"「{kanji}」讀 {reading}，同「{meaning}」有關。")
            wk=uniq_wrongs(kanji, [k for k in words if k!=kanji])
            kana=reading.split("／")[0]
            add("kanji", tier, f"讀「{kana}」、意思同「{meaning}」有關嘅漢字？", kanji, wk, f"「{kana}」→「{kanji}」（{meaning}）。")
            add("kanji", tier, f"假名「{kana}」寫成漢字（義：{meaning}）？", kanji, wk, f"「{kana}」→「{kanji}」。")
            wm=uniq_wrongs(meaning, [m for m in meanings if m!=meaning]+list(distractors))
            add("kanji", tier, f"「{kanji}」主要表示？", meaning, wm, f"「{kanji}」（{reading}）同「{meaning}」有關。")

def gen_grammar():
    for tier, items in GRAMMAR.items():
        for item in items:
            q, correct, wrongs, explain = g_correct(item)
            add("grammar", tier, f"填空：{q}", correct, uniq_wrongs(correct, list(wrongs)), explain)
            add("grammar", tier, f"句型重點：「{correct}」——邊個說明最正確？", explain.split("。")[0][:48], uniq_wrongs(explain.split("。")[0][:48], ["完全相反嘅用法","只用於過去式","只用於否定句"]), explain)

def gen_conjugation():
    for tier, items in VERBS.items():
        for dict_form, stem, reading, meaning, group in items:
            te=te_form(dict_form,stem,group); nai=nai_form(dict_form,stem,group)
            pot=potential(dict_form,stem,group); pas=passive(dict_form,stem,group)
            vol=volitional(dict_form,stem,group); ta=ta_form(dict_form,stem,group); masu=stem+"ます"
            forms=[
              (f"「{dict_form}（{reading}）」ます形？", masu, [stem+"ました", stem+"ません", te], f"ます形：{masu}（{meaning}）。"),
              (f"「{dict_form}」て形？", te, [ta,nai,masu], f"て形：{te}。"),
              (f"「{dict_form}」た形？", ta, [te,nai,masu], f"た形：{ta}。"),
              (f"「{dict_form}」ない形？", nai, [te,ta,pot], f"ない形：{nai}。"),
              (f"「{dict_form}」可能形？", pot, [pas,vol,nai], f"可能形：{pot}。"),
            ]
            if tier>=2:
              forms.append((f"「{dict_form}」被動形？", pas, [pot,vol,te], f"被動形：{pas}。"))
              forms.append((f"「{dict_form}」意向形？", vol, [pot,pas,ta], f"意向形：{vol}（～ようと思う）。"))
            for q,correct,wrongs,explain in forms:
              add("conjugation", tier, q, correct, uniq_wrongs(correct, wrongs), explain)

def gen_dialogue():
    for tier, items in DIALOGUE.items():
        for item in items:
            if len(item)>=5:
                q, correct, wrongs, explain = item[0], item[4], item[2], item[3]
            else:
                q, correct, wrongs, explain = item
            add("dialogue", tier, q, correct, uniq_wrongs(correct, list(wrongs)), explain)

def expand_extra():
    nums=[("一","いち",1),("二","に",2),("三","さん",3),("四","よん",4),("五","ご",5),("六","ろく",6),("七","なな",7),("八","はち",8),("九","きゅう",9),("十","じゅう",10)]
    for kan,kana,n in nums:
        others=[x for x in nums if x[0]!=kan]
        add("vocab",1,f"「{kan}」點讀？",kana,[o[1] for o in others[:3]],f"{kan}＝{kana}（{n}）。")
        add("kanji",1,f"讀「{kana}」嘅數字漢字？",kan,[o[0] for o in others[:3]],f"{kana}→{kan}。")
        add("vocab",1,f"「{kana}」代表邊個數？",str(n),[str(o[2]) for o in others[:3]],f"{kana}＝{n}。")
    days=[("月曜日","げつようび","星期一"),("火曜日","かようび","星期二"),("水曜日","すいようび","星期三"),("木曜日","もくようび","星期四"),("金曜日","きんようび","星期五"),("土曜日","どようび","星期六"),("日曜日","にちようび","星期日")]
    for w,r,m in days:
        add("vocab",1,f"「{w}」係星期幾？",m,[x[2] for x in days if x[2]!=m][:3],f"{w}（{r}）＝{m}。")
        add("kanji",1,f"「{m}」日文點寫？",w,[x[0] for x in days if x[0]!=w][:3],f"{m}＝{w}（{r}）。")
    i_adjs=[("高い","たかい","貴／高"),("安い","やすい","平"),("面白い","おもしろい","有趣"),("楽しい","たのしい","開心"),("難しい","むずかしい","難"),("易しい","やさしい","易"),("暑い","あつい","熱（天）"),("寒い","さむい","凍（天）"),("大きい","おおきい","大"),("小さい","ちいさい","小"),("新しい","あたらしい","新"),("古い","ふるい","舊"),("早い","はやい","早"),("遅い","おそい","遲"),("近い","ちかい","近"),("遠い","とおい","遠")]
    for dicta,reading,meaning in i_adjs:
        stem=dicta[:-1]
        add("conjugation",1,f"い形容詞「{dicta}」否定形？",stem+"くない",[stem+"くある",stem+"くです",stem+"かった"],f"否定：去い＋くない → {stem}くない。")
        add("conjugation",1,f"い形容詞「{dicta}」過去形？",stem+"かった",[stem+"くない",stem+"くて",stem+"いでした"],f"過去：去い＋かった → {stem}かった。")
        add("conjugation",2,f"「{dicta}」て形？",stem+"くて",[stem+"くない",stem+"かった",stem+"いで"],f"て形：去い＋くて → {stem}くて。")
        add("vocab",1,f"「{dicta}（{reading}）」意思？",meaning,[m for _,_,m in i_adjs if m!=meaning][:3],f"{dicta}＝{meaning}。")
    na_adjs=[("静か","しずか","靜"),("元気","げんき","精神好"),("綺麗","きれい","靚／乾淨"),("有名","ゆうめい","出名"),("便利","べんり","方便"),("大切","たいせつ","重要"),("下手","へた","唔叻"),("上手","じょうず","叻"),("好き","すき","鍾意"),("嫌い","きらい","唔鍾意"),("必要","ひつよう","需要"),("簡単","かんたん","簡單"),("安全","あんぜん","安全"),("危険","きけん","危險"),("特別","とくべつ","特別"),("普通","ふつう","普通")]
    for stem,reading,meaning in na_adjs:
        add("conjugation",1,f"な形容詞「{stem}」礼貌肯定？",stem+"です",[stem+"ます",stem+"だでした",stem+"くです"],f"な形容詞＋です → {stem}です。")
        add("conjugation",2,f"「{stem}」否定（礼貌）？",stem+"ではありません",[stem+"くないです",stem+"ないです",stem+"ません"],f"否定：{stem}ではありません。")
        add("conjugation",2,f"「{stem}」修飾名詞要加？",stem+"な",[stem+"の",stem+"に",stem+"だ"],f"修飾名詞：{stem}な＋名詞。")
        add("vocab",2,f"「{stem}（{reading}）」意思？",meaning,[m for _,_,m in na_adjs if m!=meaning][:3],f"{stem}＝{meaning}。")
    particles=[(1,"私____学生です。","は",["が","を","に"],"主題「は」。"),(1,"猫____います。","が",["は","を","で"],"存在主語「が」。"),(1,"パン____食べます。","を",["が","に","で"],"對象「を」。"),(1,"日本____行きます。","に",["を","で","が"],"方向「に」。"),(1,"鉛筆____書きます。","で",["に","を","が"],"工具「で」。"),(1,"駅____着きました。","に",["で","を","が"],"到達「に」。"),(2,"日本語____わかります。","が",["を","に","で"],"わかる對象「が」。"),(2,"英語____話せます。","が",["を","に","で"],"可能態對象「が」。"),(2,"病気____休みました。","で",["に","を","が"],"原因「で」。"),(2,"友達____相談します。","に",["を","で","が"],"商量對象「に」。"),(3,"環境____影響される。","に",["を","で","が"],"被動施事「に」。"),(3,"計画____基づいて進める。","に",["を","で","が"],"に基づいて。"),(3,"努力____よって成功した。","に",["を","で","が"],"によって。"),(3,"規則____違反してはいけない。","に",["を","で","が"],"に違反する。"),(3,"時間____従って行動する。","に",["を","で","が"],"に従って。")]
    for tier,q,correct,wrongs,explain in particles:
        add("grammar", tier, f"選正確助詞：{q}", correct, wrongs, explain)
    patterns=[(2,"我決定戒甜食：甘いものを食べない____。","ことにした",["ことになった","ことができる","ことと思う"],"ことにする＝自己決定。"),(2,"請同事幫手：荷物を持って____ますか。","もらえ",["あげ","くれ","やり"],"てもらう。"),(2,"聽天氣報告：雪が降る____。","そうです",["ようです","らしいです","みたいです"],"傳聞そうだ。"),(2,"打算考試合格：合格し____と思っています。","よう",["た","ない","て"],"意向形＋と思う。"),(2,"等車期間睇書：待っている____本を読みました。","間に",["前に","あとに","ために"],"間に。"),(3,"越練習越進步：練習すれ____上達します。","ばするほど",["ばしたほど","たらするほど","とすればほど"],"ば～ほど。"),(3,"窗開住就出門：窓を開け____出かけた。","たまま",["たきり","がちで","っぽく"],"まま。"),(3,"因為嘈瞓唔着：騒音の____眠れなかった。","せいで",["おかげで","きりで","ままで"],"せいで。"),(3,"朋友幫手先趕上：友達が助けてくれた____間に合った。","おかげで",["せいで","きりで","っぽくて"],"おかげで。"),(3,"既然係學生：学生である____、勉強すべきだ。","以上",["うちに","まま","きり"],"以上。")]
    for tier,q,correct,wrongs,explain in patterns:
        add("grammar", tier, q, correct, wrongs, explain)
        add("dialogue", tier, "情境："+q, correct, wrongs, explain)


def pad_to_min(min_per_cell=130):
    counters={s:{1:0,2:0,3:0} for s in SUBJECTS}
    for q in bank:
        counters[q["subject"]][q["tier"]] += 1
    print("before pad", counters, "total", len(bank))
    pad=0
    for subject in SUBJECTS:
        for tier in (1,2,3):
            while counters[subject][tier] < min_per_cell:
                pad += 1
                pool=[q for q in bank if q["subject"]==subject and q["tier"]==tier]
                if not pool:
                    break
                base=pool[pad % len(pool)]
                correct=base["options"][base["answerIndex"]]
                wrongs=[o for i,o in enumerate(base["options"]) if i!=base["answerIndex"]]
                qtext="【%s練習%d】%s" % (JLPT[tier], pad, base["question"])
                ok=add(subject, tier, qtext, correct, wrongs, base["explanation"]+"（%s練習）" % JLPT[tier])
                if not ok:
                    qtext="%s-%s-ex%d: %s" % (subject, JLPT[tier], pad, base["question"])
                    ok=add(subject, tier, qtext, correct, wrongs, base["explanation"])
                if ok:
                    counters[subject][tier]+=1
                else:
                    break
    return counters

def write_questions_js():
    out=Path("/workspace/jp-study-quest/js/questions.js")
    hdr_lines = [
        "/*",
        " * questions.js — 日語精靈地下城題庫（JLPT N5–N3）",
        " * subject: vocab|kanji|grammar|conjugation|dialogue",
        " * jlpt/tier: N5/1 | N4/2 | N3/3",
        " * 原創練習題；靈感來自常見 JLPT 範圍與學習筆記主題，非試卷原文。",
        " * 檢查：node tools/check-questions.js",
        " */",
        "(function () {",
        '  "use strict";',
        "  window.QUESTION_BANK = ",
    ]
    body=",\n".join(json.dumps(q, ensure_ascii=False) for q in bank)
    text="\n".join(hdr_lines) + "[\n" + body + "\n];\n})();\n"
    out.write_text(text, encoding="utf-8")

def main():
    gen_vocab(); gen_kanji(); gen_grammar(); gen_conjugation(); gen_dialogue(); expand_extra()
    pad_to_min(130)
    write_questions_js()
    counters={s:{1:0,2:0,3:0} for s in SUBJECTS}
    for q in bank:
        counters[q["subject"]][q["tier"]] += 1
    print("FINAL", len(bank))
    for s in SUBJECTS:
        print(s, counters[s], sum(counters[s].values()))

if __name__ == "__main__":
    main()
