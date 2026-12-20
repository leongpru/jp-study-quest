/*
 * hints.js — v1.2 日語精靈地下城 婉轉提示（絕不洩漏正確答案）
 * 依科目＋題型給出間接解題思路；絕不讀取 explanation，絕不抄入正解選項。
 * 對外：window.SoftHints.forQuestion(q)
 */
(function () {
  "use strict";

  var H = {
    v_meaning_kanji: [
      "先睇詞語入面嘅漢字字面意思，再配合常用日語場合排除明顯唔合語境嘅選項。",
      "試下拆開漢字偏旁或聯想平時見到呢個詞嘅生活場景，搵出最貼近嘅意思。"
    ],
    v_meaning_kana: [
      "先喺心入面讀一次假名發音，聯想動畫、旅遊或日常對話入面聽過嘅語境。",
      "注意詞尾特徵（係咪動詞、形容詞定副詞），再逐一排除詞性唔夾嘅選項。"
    ],
    v_reading_num: [
      "數字讀法要特別留意促音、濁音同音變（特別係常見變音數字）。",
      "回想日語數數時嘅基本音讀同特殊讀法，先排除明顯唔啱嘅聲母。"
    ],
    v_reading_kanji: [
      "先判斷係音讀（多數雙字熟語）定訓讀（單字或帶送假名），再留意長音、促音同濁音。",
      "試下用同一個漢字組成嘅其他常見詞語推斷讀音，再檢查拗音同長短音。"
    ],
    v_jp_from_zh: [
      "先分清楚要搵嘅係動作、物件定形容詞，再回想對應嘅日語漢字寫法或常用說法。",
      "注意中文同日語詞義有時會有少少差別，逐個選項諗返佢原本嘅意思去排除。"
    ],
    v_weekday: [
      "回想「月火水木金土日」七曜日順序，對應星期一至星期日就唔會搞亂。",
      "記住星期日同星期一嘅開頭漢字，再按順序數落去。"
    ],
    v_generic: [
      "先辨認詞性同語境，用排除法刪走意思明顯偏離嘅選項。",
      "留意字形、假名結尾同常用搭配，唔好被意思相近嘅干擾項混淆。"
    ],
    k_reading: [
      "先分清楚呢個漢字常見嘅訓讀（日常單用）同音讀（熟語組合），留意長音與濁音。",
      "試下諗一個有呢個漢字嘅常見詞語，靠熟語讀音排除其他選項。"
    ],
    k_from_reading: [
      "先睇清題目比嘅意思同讀音線索，再從部首同字形結構搵出最合理嘅漢字。",
      "留意日語新字體同繁體字有時寫法略有不同，先刪走字義明顯無關嘅字。"
    ],
    k_meaning: [
      "觀察漢字嘅部首同偏旁（例如水、手、心、言等），往往直接暗示字義方向。",
      "試下將呢個漢字代入熟悉嘅中文或日語雙字詞，推敲佢嘅核心含義。"
    ],
    k_number: [
      "對照基本數字漢字同對應讀音，留意讀音長短同促音變化。",
      "從基本數字同百千萬嘅基本讀法逐一核對，排除唔對應嘅數字。"
    ],
    k_weekday: [
      "日語星期幾都係用「〇曜日」寫法，按「月火水木金土日」對應星期一至日。",
      "先確定對應邊個自然元素漢字，再檢查後面寫法。"
    ],
    k_generic: [
      "由漢字部首、常見熟語同音訓讀規律入手，逐步收窄範圍。",
      "比較四個選項嘅字形同讀音特徵，先刪走明顯唔相關嘅。"
    ],
    g_particle: [
      "先分清前後詞語嘅關係：係主語、動作對象、場所、方向、時間點，定係工具手段？",
      "逐個助詞代入句子讀一次，睇邊個最自然咁連接前後語意同動詞。"
    ],
    g_polite_tense: [
      "留意句子嘅時態（過去／現在／進行中）同禮貌程度（丁寧體定普通體），再睇前面詞性。",
      "先分清前面係名詞、形容詞定動詞，再配合句尾語氣揀對應形式。"
    ],
    g_adj_mod: [
      "先判斷係い形容詞定な形容詞，再留意修飾名詞或者連接後句時嘅接續方式。",
      "檢查形容詞同後面名詞之間需要邊種連接形式，避免兩種形容詞撈亂。"
    ],
    g_clause: [
      "先理順前後兩半句嘅邏輯關係：因果、轉折、條件假設，定係時間先後？",
      "留意接續詞前面要求嘅動詞形態（普通形、辭書形定て形），再對應句意。"
    ],
    g_n3_pattern: [
      "呢題考中級句型：先睇前半句嘅語氣（原因、基準、對象、推論定變化），再配對固定接續。",
      "留意空格前面係名詞、動詞普通形定助詞，唔同句型對前接詞性要求唔同。"
    ],
    g_generic: [
      "先睇清空格前後嘅詞性同句尾時態，將選項代入整句感受語氣係咪順暢。",
      "留意日語助詞、接續形態同語氣搭配，用排除法刪走語法唔通嘅選項。"
    ],
    c_masu: [
      "變禮貌形時，先分清係五段動詞（詞尾轉い段再接）定一段動詞（去る再接），同埋留意兩個不規則動詞。",
      "先判斷動詞屬於邊一類，再按「連用形＋禮貌助動詞」嘅規則變化。"
    ],
    c_masu_neg: [
      "禮貌否定要喺禮貌形語幹後面轉做否定結尾，唔好同普通否定撈亂。",
      "先諗出佢嘅禮貌肯定形，再將結尾換成對應嘅禮貌否定式。"
    ],
    c_nai: [
      "普通否定要睇動詞分類：五段動詞詞尾轉あ段（詞尾う轉わ）、一段去る，仲要留意不規則動詞。",
      "先分清楚五段定一段，再檢查詞尾轉音有冇特殊情況。"
    ],
    c_te_ta: [
      "呢個形態要靠音便規律判斷：五段動詞按詞尾分組（促音便、撥音便、い音便等），一段直接去る，仲要留意「行く」嘅例外。",
      "先分清動詞分類同詞尾假名，留意濁音同促音嘅配對規則。"
    ],
    c_ba: [
      "條件形重點係將五段動詞詞尾轉去え段再接條件詞尾；一段動詞去る再接對應詞尾。",
      "先分清係動詞定形容詞，再回想條件假設句嘅標準詞尾變化。"
    ],
    c_potential: [
      "可能形表示「能夠做得到」：五段詞尾轉え段再變，一段要留意唔好同被動形或使役形搞混。",
      "先確定動詞分類，再區分「能夠做」同「被動承受」嘅詞尾差別。"
    ],
    c_passive: [
      "被動形表示「被……做」：五段動詞詞尾轉あ段再接，一段同不規則動詞有固定接法。",
      "留意唔好同可能形、使役形混淆，先確定動作承受者嘅詞尾結構。"
    ],
    c_causative: [
      "使役形表示「令／俾人去做」：五段動詞轉あ段再接使役詞尾，一段去る再接。",
      "分清楚使役（「令人做」）同被動（「被人做」）嘅語尾差異。"
    ],
    c_causative_passive: [
      "使役被動表示「被迫去做」，結構係先變使役再轉被動（留意五段嘅縮約形式）。",
      "將「使役」同「被動」兩層意思合埋一齊睇，檢查詞尾係咪包含兩層結構。"
    ],
    c_imperative: [
      "命令形語氣較強：五段動詞詞尾轉え段，一段動詞去る加對應命令詞尾，留意不規則動詞。",
      "先分動詞類別，排除禮貌或否定語氣嘅選項。"
    ],
    c_prohibitive: [
      "禁止形係最直接嘅結構：用動詞原形（辭書形）直接接禁止助詞，唔使改動詞本身詞尾。",
      "記住禁止形係保留動詞基本原形，唔需要轉あ段或者去る。"
    ],
    c_volitional: [
      "意向形表示「一齊做／打算做」：五段動詞詞尾轉お段加長音，一段去る再接對應詞尾。",
      "先分清五段定一段，再諗下平時提議「不如一齊……」點樣變尾音。"
    ],
    c_transitivity: [
      "區分自動詞同他動詞：自動詞強調自然發生或狀態，他動詞強調人為去做（常配受詞助詞）。",
      "留意成對自他動詞嘅字尾規律，再配合題目情境揀。"
    ],
    c_iadj: [
      "い形容詞變化嘅關鍵係先去掉詞尾個い，再按否定、過去、連接或條件接上對應詞尾（留意特殊語幹）。",
      "檢查選項係咪正確處理咗い形容詞嘅詞尾，唔好同な形容詞嘅接法撈亂。"
    ],
    c_naadj: [
      "な形容詞嘅肯定、否定同過去禮貌變化，基本跟名詞句型一樣，詞尾唔會出現い形容詞式變化。",
      "回想名詞句點樣做禮貌肯定同禮貌否定，套用落去就唔會錯。"
    ],
    c_generic: [
      "先判斷詞性（五段／一段／不規則動詞，或い／な形容詞），再按目標形態嘅詞尾規則排除。",
      "留意五段假名段位轉換同音便規則，逐個排除唔符合目標形態嘅選項。"
    ],
    d_sonkeigo: [
      "呢題考尊敬語：用嚟抬高對方（長輩、上司、客人）嘅動作，唔好揀咗降格自己嘅謙讓語。",
      "先分清楚動作主體係對方定自己，尊敬語係對對方表示敬意。"
    ],
    d_kenjougo: [
      "呢題考謙讓語：用嚟放低自己嘅動作以示禮貌，唔好同抬高對方嘅尊敬語撈亂。",
      "記住謙讓語只用喺自己（或己方）嘅動作，先排除用嚟稱呼對方動作嘅講法。"
    ],
    d_greeting: [
      "先睇清時間、地點同說話對象（屋企人、朋友定初次見面），揀最貼合當下場景嘅寒暄語。",
      "留意日語寒暄有固定對應（出門／返屋企、開飯前後、早午晚），先排除唔啱時段嘅選項。"
    ],
    d_polite_decline: [
      "日語拒絕別人通常好委婉，會先致歉、交代原因或者留餘地，好少直接生硬講唔得。",
      "從語氣最體貼、有交代立場同顧及對方感受嘅講法入手。"
    ],
    d_request_service: [
      "睇清你係客人、店員、朋友定同事：請求同點單會用委婉請求語氣，接待會用客氣敬語。",
      "代入對話雙方身份，先排除立場調轉或者語氣太隨便嘅選項。"
    ],
    d_response: [
      "細心睇對方上一句講咩（道謝、道歉、邀請定問候），揀一句自然接續而且立場啱嘅回應。",
      "留意兩人關係親疏同禮貌層級，保持對話語氣一致。"
    ],
    d_generic: [
      "先確認說話場合、雙方關係同你嘅目的（道謝、道歉、邀請、婉拒定詢問），再排除唔合禮節嘅選項。",
      "代入真實日語生活情境，揀語氣最自然、符合主客立場嘅一句。"
    ]
  };

  var SAFE_FALLBACK = {
    vocab: "先由詞性、漢字偏旁同生活語境入手，用排除法刪走意思明顯唔夾嘅選項。",
    kanji: "從漢字部首、常見熟語同音訓讀規律思考，先排除明顯無關嘅選項。",
    grammar: "先睇清空格前後嘅詞性同邏輯關係，代入整句檢查邊個最通順。",
    conjugation: "先判斷詞性同動詞分類，再按目標形態嘅詞尾規則逐步排除。",
    dialogue: "先分清楚場合、雙方身分同禮貌層級，揀語氣最自然貼切嘅表達。"
  };

  function norm(s) { return String(s || "").trim().toLowerCase(); }

  function extractAnswerTokens(ans) {
    var tokens = [];
    var full = norm(ans);
    if (!full) return tokens;
    tokens.push(full);
    var stripped = full.replace(/[。．.！!？?、，,\s]+$/g, "");
    if (stripped && stripped !== full) tokens.push(stripped);
    var parts = full.split(/[／/、，,（）()「」『』\s]+/);
    for (var i = 0; i < parts.length; i++) {
      var p = parts[i].trim();
      if (!p) continue;
      if (p.length >= 2 || /[\u4e00-\u9fff]/.test(p)) {
        if (tokens.indexOf(p) < 0) tokens.push(p);
      }
    }
    return tokens;
  }

  function leaksAnswer(hint, q) {
    if (!hint || !q || !Array.isArray(q.options)) return false;
    var ans = q.options[q.answerIndex];
    if (ans == null) return false;
    var h = norm(hint);
    var tokens = extractAnswerTokens(ans);
    for (var i = 0; i < tokens.length; i++) {
      var t = tokens[i];
      if (!t) continue;
      if (h.indexOf(t) >= 0) return true;
    }
    return false;
  }

  function classify(q) {
    var subj = q.subject || "vocab";
    var stem = String(q.question || "");
    var opts = Array.isArray(q.options) ? q.options : [];
    var joinedOpts = opts.join(" ");
    if (subj === "vocab") {
      if (/星期/.test(stem)) return "v_weekday";
      if (/數字漢字|數目/.test(stem)) return "v_reading_num";
      if (/點讀/.test(stem)) return "v_reading_kanji";
      if (/邊個詞表示/.test(stem)) return "v_jp_from_zh";
      var m = /「([^」]+)」/.exec(stem);
      if (m && /[\u4e00-\u9fff]/.test(m[1])) return "v_meaning_kanji";
      if (/意思|正確理解/.test(stem)) return "v_meaning_kana";
      return "v_generic";
    }
    if (subj === "kanji") {
      if (/星期/.test(stem)) return "k_weekday";
      if (/數字/.test(stem)) return "k_number";
      if (/常見讀法|點讀/.test(stem)) return "k_reading";
      if (/主要表示咩/.test(stem)) return "k_meaning";
      if (/對應邊個漢字|有關嘅漢字|日文點寫/.test(stem)) return "k_from_reading";
      return "k_generic";
    }
    if (subj === "grammar") {
      var allShortKana = opts.length > 0 && opts.every(function (o) {
        return /^[ぁ-ん]{1,3}$/.test(String(o || "").trim());
      });
      var hasParticle = opts.some(function (o) {
        return /^(は|が|を|に|で|へ|と|の|も|や|から|まで|より|か|ね|よ)$/.test(String(o || "").trim());
      });
      if (allShortKana && hasParticle) return "g_particle";
      if (/(です|ます|でした|ません|ている|ていました|だった|じゃない)/.test(joinedOpts)) return "g_polite_tense";
      if (/(きれいな|静かな|元気な|有名な|親切な|大きい|高い|新しい|おいしい|楽しい|寒い|暑い)/.test(joinedOpts)) return "g_adj_mod";
      if (/(ので|のに|けど|けれど|ても|たら|なら|ながら|前に|あとで|とき|てから)/.test(joinedOpts)) return "g_clause";
      if (q.jlpt === "N3" || q.tier >= 3) return "g_n3_pattern";
      return "g_generic";
    }
    if (subj === "conjugation") {
      if (/自他動詞/.test(stem)) return "c_transitivity";
      if (/い形容詞/.test(stem)) return "c_iadj";
      if (/な形容詞|礼貌肯定|否定（礼貌）/.test(stem)) return "c_naadj";
      if (/使役被動/.test(stem)) return "c_causative_passive";
      if (/使役形/.test(stem)) return "c_causative";
      if (/被動形/.test(stem)) return "c_passive";
      if (/可能形/.test(stem)) return "c_potential";
      if (/ます形否定/.test(stem)) return "c_masu_neg";
      if (/ます形/.test(stem)) return "c_masu";
      if (/ない形/.test(stem)) return "c_nai";
      if (/て形|た形/.test(stem)) return "c_te_ta";
      if (/ば形/.test(stem)) return "c_ba";
      if (/命令形/.test(stem)) return "c_imperative";
      if (/禁止形/.test(stem)) return "c_prohibitive";
      if (/意向形/.test(stem)) return "c_volitional";
      return "c_generic";
    }
    if (subj === "dialogue") {
      if (/尊敬語/.test(stem)) return "d_sonkeigo";
      if (/謙讓語/.test(stem)) return "d_kenjougo";
      if (/打招呼|早上|日間|夜晚|臨瞓|食飯|出門|返到屋企|歡迎/.test(stem)) return "d_greeting";
      if (/婉拒|拒絕|唔可以|唔得閒|未能/.test(stem)) return "d_polite_decline";
      if (/點餐|咖啡|買|商務|客人|電話|拜託|請問|餐廳|送客/.test(stem)) return "d_request_service";
      if (/^A：|問你|多謝你|邀請你|道歉/.test(stem)) return "d_response";
      return "d_generic";
    }
    return "v_generic";
  }

  function forQuestion(q) {
    if (!q) return "先看清楚題目問什麼，找出關鍵線索再逐步排除。";
    var key = classify(q);
    var list = H[key] || [];
    for (var i = 0; i < list.length; i++) {
      if (!leaksAnswer(list[i], q)) return list[i];
    }
    var fb = SAFE_FALLBACK[q.subject] || "睇清題目關鍵線索，用排除法刪走唔合理嘅選項。";
    if (!leaksAnswer(fb, q)) return fb;
    var ultra = [
      "細心比較四個選項嘅細微差別，逐個排除明顯唔啱語境嘅選項。",
      "由題幹嘅情境同語感入手，逐個核對每個選項嘅合理程度。"
    ];
    for (var j = 0; j < ultra.length; j++) {
      if (!leaksAnswer(ultra[j], q)) return ultra[j];
    }
    return "逐一比較各個選項，排除唔合語境嘅答案。";
  }

  window.SoftHints = { forQuestion: forQuestion, classify: classify, leaksAnswer: leaksAnswer };
})();
