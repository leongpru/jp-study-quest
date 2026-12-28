/*
 * help.js — 日語精靈地下城 v1.2.5 全局「❓ 說明」功能模組
 * 參考學識精靈地下城的說明介面，但內容按日語版實際規則撰寫。
 * 首頁有「❓ 遊戲說明」掣；其他畫面右下角有浮動「❓ 說明」，營地右側亦有「❓ 說明」。
 * 會根據目前所在畫面（標題／戰鬥／其他）自動切換到最相關的說明分頁。
 */
(function () {
  "use strict";

  var HELP_TABS = [
    {
      id: "quick",
      title: "快速上手",
      html:
        "<h3>🎮 如何開始與繼續遊玩</h3>" +
        "<ol>" +
        "<li><b>首頁</b>：第一次遊玩請按「開始冒險」，輸入名字並選一隻初始精靈；若已有進度，按「繼續冒險」就會接著玩。</li>" +
        "<li><b>分岔地圖（知識巨塔）</b>：在營地左側地圖點選亮起的可前往節點，再按「進入選中節點」。節點有：⚔ 普通敵人、💀 精英、🔥 火焰精英、🏕 休息處、🪙 商店、📦 寶箱、❓ ？？？（問號事件）、👑 頭目。</li>" +
        "<li><b>休息處</b>：可選「睡覺回復」（全體 HP 與異常狀態回復）或「鍛造強化」（選一隻夥伴小幅提升能力）。</li>" +
        "<li><b>寶箱</b>：獲得金幣和一件遺物。<b>問號事件</b>：可能變成戰鬥、寶箱、商店，或遇到好事（補品、金幣、刪去卡、提示卡）。</li>" +
        "<li><b>商店</b>：地圖上有商店節點；營地右側的「🪙 商店」也隨時可以開啟。</li>" +
        "<li><b>同層刷怪</b>：覺得目前樓層有點吃力，可以按「🔁 同層刷怪」練等級與賺金幣，不會前進地圖。</li>" +
        "<li><b>換裝置繼續玩</b>：按「💾 存檔轉移」可複製存檔碼（JPQ12-…），或下載 <code>.json</code> 存檔檔做長期備份。</li>" +
        "</ol>"
    },
    {
      id: "battle",
      title: "戰鬥與屬性",
      html:
        "<h3>⚔️ 戰鬥操作與特色</h3>" +
        "<ul>" +
        "<li><b>答題發動行動</b>：選擇「攻擊、防禦、治療、特技、捕捉」後，回答一題日語題目。第一次答對發揮完整威力；第二次才答對，效果減半。答錯兩次，該行動失敗。</li>" +
        "<li><b>屬性對應五力</b>：使用屬性特殊技能時，只會出現對應科目的題目；「普通攻擊」則從五力隨機出題。<ul>" +
        "<li>雷＝語彙｜水＝漢字（含治療）｜風＝文法｜草＝活用｜土＝會話</li>" +
        "<li>題目難度：N5、N4、N3。</li></ul></li>" +
        "<li><b>治療</b>：只有水屬性的精靈才能使用治療。</li>" +
        "<li><b>道具</b>：回復藥水、萬能解藥不用答題；道具裡的精靈球、超級球、高級球也可以用來捕捉。</li>" +
        "<li><b>連擊暴擊</b>：連續答對題目會累積連擊，提高暴擊率，暴擊時傷害 <b>×2</b>！第一次答錯就會斷連擊；之後第二次才答對，連擊由 1 重新計算。</li>" +
        "<li><b>雙打</b>：有些戰鬥會同時出現兩隻野生精靈，我方最多派出兩隻精靈，每隻各自選行動、各自答題。可以先按「瞄準」選擇要攻擊的敵人；每隻的暴擊結果各自計算。</li>" +
        "<li><b>捕捉精靈</b>：頭目以外的野生精靈，當 HP 低於 35%（顯示「可捕捉！」）時可以捕捉。隱藏稀有精靈較難捕捉；捉到後會回到 Lv1、第一階，要重新養成。</li>" +
        "<li><b>提示卡與刪去卡</b>：第一、二幕答題時，可用「💡 提示卡」看婉轉提示（不會直接講答案），或用「🪙 刪去卡」刪去 2 個錯誤選項。<b>第三幕與終幕不能使用提示</b>，智慧羽筆也不會自動顯示提示。</li>" +
        "<li><b>魔王前哨</b>：第三幕與終幕，頭目前面 5 列是「魔王前哨」，答錯會受到額外傷害。</li>" +
        "<li><b>逃跑</b>：按「🏃 逃跑」會退回營地、停在原本的階梯，HP 全部回復，但不會推進進度。</li>" +
        "<li><b>鍵盤快捷鍵</b>：戰鬥中可按數字鍵 <code>1–8</code> 選指令，答題時按 <code>1–4</code> 選答案，按 <code>Enter</code>／空白鍵繼續對話。</li>" +
        "</ul>"
    },
    {
      id: "features",
      title: "遊戲特色",
      html:
        "<h3>✨ 特色系統</h3>" +
        "<ul>" +
        "<li><b>五力全能進度</b>：語彙、漢字、文法、活用、會話都答對到同一個門檻（10、25、50、80 題），會提升「全體能力倍率」，讓整支隊伍變強。營地的「五力進度」可以查看。</li>" +
        "<li><b>培育與進化</b>：每隻精靈都有種族值、個體值（IV）、努力值（EV）與性格。答對該精靈對應科目的題目，並且等級達到門檻，就會進化。</li>" +
        "<li><b>錯題筆記</b>：同一題答錯兩次，會自動存進「錯題筆記」，附上正解與解說，隨時可以複習。</li>" +
        "<li><b>保管箱換金幣</b>：隊伍最多 6 隻，放滿後捉到的精靈會送到保管箱；保管箱裡不再需要的精靈可以換成少量金幣（1～4 金）。</li>" +
        "<li><b>遺物</b>：精英、火焰精英和寶箱會給遺物，帶來各種加成。營地的「遺物」可以查看。</li>" +
        "<li><b>終幕・全知星龍</b>：要同時做到三件事：① 通關第三幕；② 五力各有一隻頂級進化的精靈；③ 打倒火焰精英，集齊 3 把火焰鑰匙 🔥。營地的「終幕條件」可以查看進度。</li>" +
        "</ul>"
    },
    {
      id: "save",
      title: "存檔與常見問題",
      html:
        "<h3>💾 存檔與疑難排解</h3>" +
        "<ul>" +
        "<li><b>進度會不會不見？</b>：遊戲會自動存檔在瀏覽器。建議定期用「💾 存檔轉移 → 下載存檔檔」備份 <code>.json</code> 檔，最安心。</li>" +
        "<li><b>換裝置怎麼接續？</b>：在原本的裝置按「複製存檔碼」，到另一部裝置打開遊戲，按「存檔轉移」，貼上後按「讀取存檔碼」。也可以改用存檔檔。</li>" +
        "<li><b>存檔碼貼錯會怎樣？</b>：錯誤的存檔碼不會影響目前進度。「學識精靈地下城」的存檔不能在這裡使用。</li>" +
        "<li><b>沒有精靈球卡關？</b>：如果所有球都用完了，會自動補 1 顆基本精靈球。</li>" +
        "<li><b>逃跑或戰敗會怎樣？</b>：都會回到營地、停在原本的階梯，不會推進進度。遇到隱藏稀有精靈時逃跑或戰敗，下一次再進入同一處會換成普通怪物。</li>" +
        "</ul>"
    }
  ];

  function detectDefaultTab() {
    var view = window.GameDebug && window.GameDebug.getView ? window.GameDebug.getView() : "title";
    if (view === "battle") return "battle";
    if (view === "title" || view === "name" || view === "starter") return "quick";
    return "features";
  }

  function openHelpModal(tabId) {
    var old = document.getElementById("global-help-modal");
    if (old) old.remove();

    var activeTab = tabId || detectDefaultTab();
    var bd = document.createElement("div");
    bd.className = "modal-backdrop";
    bd.id = "global-help-modal";
    bd.style.zIndex = "9999";

    function render(currentId) {
      var tabObj = HELP_TABS.filter(function (t) { return t.id === currentId; })[0] || HELP_TABS[0];
      var tabsHtml = HELP_TABS.map(function (t) {
        var cls = "btn btn-small" + (t.id === currentId ? " btn-primary" : "");
        return '<button class="' + cls + '" data-help-tab="' + t.id + '">' + t.title + "</button>";
      }).join("");

      bd.innerHTML =
        '<div class="modal" role="dialog" aria-modal="true" aria-label="遊戲說明" style="max-width:680px">' +
        '<div class="modal-head"><h2>❓ 遊戲說明與攻略</h2><button class="btn btn-small" id="help-close">關閉</button></div>' +
        '<div class="modal-body" style="line-height:1.65;font-size:14px">' +
        '<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px;padding-bottom:8px;border-bottom:2px dashed #c9bd97">' + tabsHtml + "</div>" +
        '<div class="help-content">' + tabObj.html + "</div>" +
        "</div>" +
        '<div class="modal-foot"><button class="btn btn-primary" id="help-ok">我知道了</button></div>' +
        "</div>";

      var closeBtn = bd.querySelector("#help-close");
      var okBtn = bd.querySelector("#help-ok");
      if (closeBtn) closeBtn.onclick = closeHelp;
      if (okBtn) okBtn.onclick = closeHelp;
      Array.prototype.slice.call(bd.querySelectorAll("[data-help-tab]")).forEach(function (b) {
        b.onclick = function () { render(b.getAttribute("data-help-tab")); };
      });
    }

    function closeHelp() {
      if (bd.parentNode) bd.remove();
    }

    bd.onclick = function (ev) {
      if (ev.target === bd) closeHelp();
    };

    render(activeTab);
    document.body.appendChild(bd);
    var focusBtn = bd.querySelector("#help-close");
    if (focusBtn) focusBtn.focus();
  }

  /* 首頁已有「❓ 遊戲說明」、營地右側已有「❓ 說明」，
     而且手機闊度時浮動掣會遮住營地的「音效」掣，所以首頁與營地隱藏浮動掣；
     戰鬥、命名、選初始精靈等畫面照常顯示。 */
  function syncFloatingButton() {
    var btn = document.getElementById("global-help-fab");
    if (!btn) return;
    var onTitle = !!document.querySelector("#screen .title-scene");
    var onHub = !!document.querySelector("#screen .hub-scene");
    btn.style.display = (onTitle || onHub) ? "none" : "";
  }

  function watchScreen() {
    var screen = document.getElementById("screen");
    if (screen && typeof MutationObserver === "function") {
      new MutationObserver(syncFloatingButton).observe(screen, { childList: true });
    }
    syncFloatingButton();
  }

  function injectFloatingButton() {
    if (document.getElementById("global-help-fab")) return;
    var btn = document.createElement("button");
    btn.id = "global-help-fab";
    btn.type = "button";
    btn.className = "btn btn-small";
    btn.textContent = "❓ 說明";
    btn.title = "隨時查看遊戲說明與玩法";
    btn.setAttribute("aria-label", "開啟遊戲說明");
    btn.style.cssText =
      "position:fixed;right:16px;bottom:16px;z-index:9000;" +
      "border-radius:999px;padding:8px 14px;font-weight:800;" +
      "box-shadow:0 4px 12px rgba(0,0,0,0.28);background:#fff6d6;color:#3b2f1e;border:2px solid #8a6d3b;";
    btn.onclick = function () { openHelpModal(); };
    document.body.appendChild(btn);
    watchScreen();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", injectFloatingButton);
  } else {
    injectFloatingButton();
  }

  /* 說明開著時，攔截鍵盤：Esc 關閉說明；數字鍵、Enter、空白鍵不會傳到後面的遊戲
     （避免在答題或首頁時誤選答案或誤按「開始冒險」）。用捕獲階段，先於遊戲本身的鍵盤處理。 */
  document.addEventListener("keydown", function (ev) {
    var m = document.getElementById("global-help-modal");
    if (!m) return;
    if (ev.key === "Escape") {
      m.remove();
      ev.preventDefault();
      ev.stopPropagation();
      return;
    }
    if (ev.key === "Tab") return;
    ev.preventDefault();
    ev.stopPropagation();
  }, true);

  window.GameHelp = { open: openHelpModal };
})();
