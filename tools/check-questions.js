#!/usr/bin/env node
"use strict";
const fs = require("fs");
const path = require("path");
const src = fs.readFileSync(path.join(__dirname, "../js/questions.js"), "utf8");
const m = src.match(/window\.QUESTION_BANK\s*=\s*(\[[\s\S]*\]);/);
if (!m) { console.error("找不到 QUESTION_BANK"); process.exit(1); }
const bank = Function("return (" + m[1] + ")")();
const subjects = ["vocab", "kanji", "grammar", "conjugation", "dialogue"];
const jlptOf = { 1: "N5", 2: "N4", 3: "N3" };
const errors = [];
const raw = Object.fromEntries(subjects.map(s => [s, 0]));
const distinct = Object.fromEntries(subjects.map(s => [s, {}]));
const tierDistinct = Object.fromEntries(subjects.map(s => [s, { 1: {}, 2: {}, 3: {} }]));
const promptSet = new Set();

bank.forEach((q, i) => {
  const where = "第 " + (i + 1) + " 題(" + (q.id || "?") + ")";
  if (!subjects.includes(q.subject)) errors.push(where + "：未知 subject " + q.subject);
  if (![1, 2, 3].includes(q.tier)) errors.push(where + "：tier 必須是 1–3");
  if (!q.jlpt || !["N5", "N4", "N3"].includes(q.jlpt)) errors.push(where + "：jlpt 必須是 N5/N4/N3");
  if (q.jlpt && jlptOf[q.tier] && q.jlpt !== jlptOf[q.tier]) errors.push(where + "：jlpt 與 tier 不一致");
  if (!q.question || !String(q.question).trim()) errors.push(where + "：缺少題幹");
  if (/練習/.test(q.question)) errors.push(where + "：含灌水「練習」標籤");
  if (/錯誤理解/.test(q.question)) errors.push(where + "：含多解「錯誤理解」題型");
  const core = String(q.question || "").trim();
  if (promptSet.has(core)) errors.push(where + "：題幹與其他題完全重複");
  promptSet.add(core);
  if (!Array.isArray(q.options) || q.options.length !== 4) errors.push(where + "：options 必須 4 個");
  else {
    const set = {};
    q.options.forEach(o => {
      const t = String(o == null ? "" : o).trim();
      if (!t) errors.push(where + "：有空白選項");
      if (/^選項\d+$/.test(t)) errors.push(where + "：佔位選項 " + t);
      set[t] = true;
    });
    if (Object.keys(set).length !== 4) errors.push(where + "：選項內容重複");
  }
  if (!Number.isInteger(q.answerIndex) || q.answerIndex < 0 || q.answerIndex > 3) errors.push(where + "：answerIndex 必須是 0–3");
  if (!q.explanation || !String(q.explanation).trim()) errors.push(where + "：缺少解釋");
  if (/____|（　）/.test(q.question) && !q.question.includes("句型重點")) {
    const filled = q.question.replace(/____|（　）/g, q.options[q.answerIndex]);
    if (/ですです|ますます/.test(filled)) errors.push(where + "：填入答案後句子不合法：" + filled);
  }

  if (subjects.includes(q.subject)) {
    raw[q.subject]++;
    distinct[q.subject][core] = true;
    if (tierDistinct[q.subject][q.tier]) tierDistinct[q.subject][q.tier][core] = true;
  }
});

subjects.forEach(s => {
  const d = Object.keys(distinct[s]).length;
  if (d < 200) errors.push(s + "：真正不同只有 " + d + " 題，少於 200");
  [1, 2, 3].forEach(t => {
    const c = Object.keys(tierDistinct[s][t]).length;
    if (c < 80) errors.push(s + " 難度 " + t + "：真正不同只有 " + c + " 題，少於 80");
  });
});

console.log("題目總數：" + bank.length + "（題幹 distinct：" + promptSet.size + "）");
subjects.forEach(s => {
  const d = Object.keys(distinct[s]).length;
  console.log("[" + s + "] distinct " + d +
    "（N5 " + Object.keys(tierDistinct[s][1]).length +
    " / N4 " + Object.keys(tierDistinct[s][2]).length +
    " / N3 " + Object.keys(tierDistinct[s][3]).length + "）");
});
if (errors.length) {
  console.log("發現問題（共 " + errors.length + " 筆，顯示前 30 筆）：");
  errors.slice(0, 30).forEach(e => console.log("  - " + e));
  process.exit(1);
}
console.log("全部檢查通過 ✔");
