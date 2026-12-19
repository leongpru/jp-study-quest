from pathlib import Path
import re
root = Path('/workspace/jp-study-quest')
SUBJECT_MAP = {'math':'vocab','chinese':'kanji','english':'grammar','science':'conjugation','social':'dialogue'}

index = '''<!DOCTYPE html>
<html lang="zh-Hant-HK">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <meta name="description" content="日語精靈地下城：原創 GBA 像素風 JLPT N5–N3 日語答題 RPG">
  <link rel="icon" href="data:,">
  <title>日語精靈地下城</title>
  <link rel="stylesheet" href="css/style.css?v=1.0">
</head>
<body>
  <div class="desk">
    <div class="handheld" aria-label="掌上遊戲機">
      <div class="shell-top">
        <span class="power-led" aria-hidden="true"></span>
        <span class="brand">JP STUDY QUEST · N5–N3 日語冒險</span>
      </div>
      <div class="screen-bezel">
        <main class="screen" id="screen" aria-live="polite"></main>
      </div>
      <div class="shell-bottom">
        <span>◀ ▲ ▼ ▶</span>
        <span class="speaker" aria-hidden="true"></span>
        <span>A · B</span>
      </div>
    </div>
  </div>
  <script src="js/config.js?v=1.0"></script>
  <script src="js/climb.js?v=1.0"></script>
  <script src="js/questions.js?v=1.0"></script>
  <script src="js/sprites.js?v=1.0"></script>
  <script src="js/audio.js?v=1.0"></script>
  <script src="js/game.js?v=1.0"></script>
</body>
</html>
'''
(root / 'index.html').write_text(index, encoding='utf-8')
print('wrote index.html')

config = (root / 'js/config.js').read_text(encoding='utf-8')
config = config.replace('GAME_TITLE: "學識精靈地下城"', 'GAME_TITLE: "日語精靈地下城"')
config = config.replace('SAVE_KEY: "xueshi-jingling-dungeon-save-v1"', 'SAVE_KEY: "jp_study_quest_save_v1"')
config = config.replace('DEFAULT_TRAINER_NAME: "小宇"', 'DEFAULT_TRAINER_NAME: "阿誠"')
config = config.replace('五科全能：每科答對題數門檻；五科都達標才升一階，全體能力加成', '五力全能：每類答對題數門檻；五力都達標才升一階，全體能力加成')

old_subjects = '''  var SUBJECTS = {
    math:    { key: "math",    name: "數學",     element: "thunder", elementName: "雷", color: "#f2c230", dark: "#8a6410" },
    chinese: { key: "chinese", name: "國語",     element: "water",   elementName: "水", color: "#4a90e2", dark: "#1d4f8f" },
    english: { key: "english", name: "英語",     element: "wind",    elementName: "風", color: "#7cc8b8", dark: "#2f7568" },
    science: { key: "science", name: "自然科學", element: "grass",   elementName: "草", color: "#6cbf4a", dark: "#2f6e22" },
    social:  { key: "social",  name: "社會",     element: "earth",   elementName: "土", color: "#c08a4a", dark: "#6e4520" }
  };
  var SUBJECT_ORDER = ["math", "chinese", "english", "science", "social"];'''
new_subjects = '''  var SUBJECTS = {
    vocab:        { key: "vocab",        name: "語彙", element: "thunder", elementName: "雷", color: "#f2c230", dark: "#8a6410" },
    kanji:        { key: "kanji",        name: "漢字", element: "water",   elementName: "水", color: "#4a90e2", dark: "#1d4f8f" },
    grammar:      { key: "grammar",      name: "文法", element: "wind",    elementName: "風", color: "#7cc8b8", dark: "#2f7568" },
    conjugation:  { key: "conjugation",  name: "活用", element: "grass",   elementName: "草", color: "#6cbf4a", dark: "#2f6e22" },
    dialogue:     { key: "dialogue",     name: "會話", element: "earth",   elementName: "土", color: "#c08a4a", dark: "#6e4520" }
  };
  var SUBJECT_ORDER = ["vocab", "kanji", "grammar", "conjugation", "dialogue"];'''
assert old_subjects in config, 'SUBJECTS missing'
config = config.replace(old_subjects, new_subjects)
old_es = '''  var ELEMENT_SUBJECT = {
    thunder: "math", water: "chinese", wind: "english", grass: "science", earth: "social"
  };'''
new_es = '''  var ELEMENT_SUBJECT = {
    thunder: "vocab", water: "kanji", wind: "grammar", grass: "conjugation", earth: "dialogue"
  };'''
assert old_es in config, 'ELEMENT_SUBJECT missing'
config = config.replace(old_es, new_es)
config = config.replace('var TIER_NAMES = { 1: "初階", 2: "中階", 3: "高階" };', 'var TIER_NAMES = { 1: "N5", 2: "N4", 3: "N3" };')
config = config.replace('需通關第三幕、五科頂級進化', '需通關第三幕、五力頂級進化')
for old, new in SUBJECT_MAP.items():
    config = config.replace(f'subject: "{old}"', f'subject: "{new}"')
(root / 'js/config.js').write_text(config, encoding='utf-8')
print('wrote config.js')

sprites = (root / 'js/sprites.js').read_text(encoding='utf-8')
for old, new in SUBJECT_MAP.items():
    sprites = sprites.replace(f'subject: "{old}"', f'subject: "{new}"')
sprites = sprites.replace('背上花紋像台灣地圖的小蜥蜴。', '背上花紋像古老地圖的小蜥蜴。')
sprites = sprites.replace('台灣', '東亞').replace('臺灣', '東亞')
(root / 'js/sprites.js').write_text(sprites, encoding='utf-8')
print('wrote sprites.js')

climb = (root / 'js/climb.js').read_text(encoding='utf-8')
climb = climb.replace('數學題答對時傷害＋15%。', '語彙題答對時傷害＋15%。')
climb = climb.replace('國語題答對時回復效果＋15%。', '漢字題答對時回復效果＋15%。')
climb = climb.replace('英語題答對時，本場速度階級＋1（每場一次）。', '文法題答對時，本場速度階級＋1（每場一次）。')
climb = climb.replace('自然題答對時，本場防禦階級＋1（每場一次）。', '活用題答對時，本場防禦階級＋1（每場一次）。')
climb = climb.replace('社會題答對後，本回合受傷－15%。', '會話題答對後，本回合受傷－15%。')
(root / 'js/climb.js').write_text(climb, encoding='utf-8')
print('wrote climb.js')

game = (root / 'js/game.js').read_text(encoding='utf-8')
repls = [
  ('* game.js — 學識精靈地下城 主程式（v2）', '* game.js — 日語精靈地下城 主程式（v1.0）'),
  ('subjectCorrect: { math: 0, chinese: 0, english: 0, science: 0, social: 0 }', 'subjectCorrect: { vocab: 0, kanji: 0, grammar: 0, conjugation: 0, dialogue: 0 }'),
  ('var map = { math: false, chinese: false, english: false, science: false, social: false }', 'var map = { vocab: false, kanji: false, grammar: false, conjugation: false, dialogue: false }'),
  ('subject === "math"', 'subject === "vocab"'),
  ('subject === "chinese"', 'subject === "kanji"'),
  ('subject === "english"', 'subject === "grammar"'),
  ('subject === "science"', 'subject === "conjugation"'),
  ('subject === "social"', 'subject === "dialogue"'),
  ("'（國語水屬性加成）'", "'（漢字水屬性加成）'"),
  ('臺灣國小一～六年級・五科學習冒險', 'JLPT N5–N3・五力日語冒險'),
  ('學識精靈<br>地下城', '日語精靈<br>地下城'),
  ('歡迎來到學識精靈的世界！請輸入訓練家的名字。', '歡迎來到日語精靈的世界！請輸入訓練家的名字。'),
  ('var presets = ["小宇", "小晴", "阿豪", "小安"];', 'var presets = ["阿誠", "小美", "健太", "優子"];'),
  ('五科進度', '五力進度'),
  ('五科全能進度', '五力全能進度'),
  ('五科各有一隻頂級進化', '五力各有一隻頂級進化'),
  ('["新手", "五科入門", "五科均衡", "五科精通", "全能訓練家"]', '["新手", "五力入門", "五力均衡", "五力精通", "全能訓練家"]'),
  ('五科都練到下一個門檻', '五力都練到下一個門檻'),
  ('/* ======================= 五科全能進度 ======================= */', '/* ======================= 五力全能進度 ======================= */'),
  ('則會從五科隨機出題', '則會從五力隨機出題'),
  ('五科隨機出題', '五力隨機出題'),
  ('非屬性特技五科隨機', '非屬性特技五力隨機'),
  ('return subjectKey === "science" ? "自然" : (SUBJECTS[subjectKey] ? SUBJECTS[subjectKey].name : subjectKey);', 'return SUBJECTS[subjectKey] ? SUBJECTS[subjectKey].name : subjectKey;'),
  ('id: q.id, subject: q.subject, tier: q.tier, grade: q.grade, question: q.question,', 'id: q.id, subject: q.subject, tier: q.tier, jlpt: q.jlpt || D.TIER_NAMES[q.tier], question: q.question,'),
  ('D.TIER_NAMES[n.tier]', '(n.jlpt || D.TIER_NAMES[n.tier])'),
]
for a, b in repls:
    c = game.count(a)
    if c == 0: print('WARN missing:', a[:70])
    else: game = game.replace(a, b); print('ok', c, a[:40])

old_ld = '''  function levelDifficulty(level) {
    level = level || 1;
    if (level <= 7) return { tiers: [1], grades: [1, 2] };
    if (level <= 12) return { tiers: [1, 2], grades: [2, 3] };
    if (level <= 18) return { tiers: [2], grades: [3, 4] };
    if (level <= 25) return { tiers: [2, 3], grades: [4, 5] };
    return { tiers: [3], grades: [5, 6] };
  }'''
new_ld = '''  function levelDifficulty(level) {
    level = level || 1;
    // JLPT：Lv1–8 → N5；Lv9–14 → N4；Lv15+ → N3（可與樓層難度取較高）
    if (level <= 8) return { tiers: [1] };
    if (level <= 14) return { tiers: [1, 2] };
    if (level <= 18) return { tiers: [2, 3] };
    return { tiers: [3] };
  }'''
assert old_ld in game, 'levelDifficulty missing'
game = game.replace(old_ld, new_ld)
print('levelDifficulty ok')

old_filt = '''    var gradeFloor = floorTier > Math.max.apply(null, ld.tiers);
    function pickFrom(list) { return list.length ? list : null; }
    function filt(s, tiers, grades, avoidRecent) {
      return bank.filter(function (q) {
        return q.subject === s && tiers.indexOf(q.tier) >= 0 &&
          (!grades || grades.indexOf(q.grade) >= 0) &&
          (!avoidRecent || recent.indexOf(q.id) < 0);
      });
    }
    var subjects = locked ? [subj] : [subj].concat(D.SUBJECT_ORDER.filter(function (x) { return x !== subj; }));
    var list = null;
    for (var pass = 0; pass < 2 && !list; pass++) {
      var avoid = pass === 0;
      for (var i = 0; i < subjects.length && !list; i++) {
        var sj = subjects[i];
        list = pickFrom(filt(sj, allowed, gradeFloor ? null : ld.grades, avoid)) ||
               pickFrom(filt(sj, allowed, null, avoid)) ||
               pickFrom(filt(sj, [effTier], null, avoid));
        if (list) subj = sj;
      }
    }'''
new_filt = '''    function pickFrom(list) { return list.length ? list : null; }
    function filt(s, tiers, avoidRecent) {
      return bank.filter(function (q) {
        return q.subject === s && tiers.indexOf(q.tier) >= 0 &&
          (!avoidRecent || recent.indexOf(q.id) < 0);
      });
    }
    var subjects = locked ? [subj] : [subj].concat(D.SUBJECT_ORDER.filter(function (x) { return x !== subj; }));
    var list = null;
    for (var pass = 0; pass < 2 && !list; pass++) {
      var avoid = pass === 0;
      for (var i = 0; i < subjects.length && !list; i++) {
        var sj = subjects[i];
        list = pickFrom(filt(sj, allowed, avoid)) ||
               pickFrom(filt(sj, [effTier], avoid)) ||
               pickFrom(filt(sj, [1, 2, 3], avoid));
        if (list) subj = sj;
      }
    }'''
assert old_filt in game, 'filt missing'
game = game.replace(old_filt, new_filt)
print('filt ok')

# remove grade-tag badge
game2, n = re.subn(r" \+ \(q\.grade \? '<span class=\"tag grade-tag\">小' \+ \[\"\", \"一\", \"二\", \"三\", \"四\", \"五\", \"六\"\]\[q\.grade\] \+ \"</span>\" : \"\"\)", '', game)
print('grade-tag removals', n)
game = game2
game = game.replace("D.TIER_NAMES[q.tier]", "(q.jlpt || D.TIER_NAMES[q.tier])")
(root / 'js/game.js').write_text(game, encoding='utf-8')
print('wrote game.js')
print('DONE')