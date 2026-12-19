#!/usr/bin/env node
"use strict";
const puppeteer = require("puppeteer-core");
const http = require("http");
const fs = require("fs");
const path = require("path");
const { spawn } = require("child_process");

const ROOT = "/workspace/jp-study-quest";
const PORT = 8766;

function contentType(p) {
  if (p.endsWith(".html")) return "text/html; charset=utf-8";
  if (p.endsWith(".js")) return "application/javascript; charset=utf-8";
  if (p.endsWith(".css")) return "text/css; charset=utf-8";
  return "application/octet-stream";
}

const server = http.createServer((req, res) => {
  let url = decodeURIComponent((req.url || "/").split("?")[0]);
  if (url === "/") url = "/index.html";
  const fp = path.join(ROOT, url);
  if (!fp.startsWith(ROOT) || !fs.existsSync(fp) || fs.statSync(fp).isDirectory()) {
    res.writeHead(404); res.end("no"); return;
  }
  res.writeHead(200, { "Content-Type": contentType(fp) });
  fs.createReadStream(fp).pipe(res);
});

function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

(async () => {
  await new Promise(r => server.listen(PORT, "127.0.0.1", r));
  const browser = await puppeteer.launch({
    executablePath: "/usr/bin/google-chrome-stable",
    headless: "new",
    args: ["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"]
  });
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(String(e.message || e)));
  page.on("console", msg => {
    if (msg.type() === "error") errors.push("console.error: " + msg.text());
  });

  async function shot(name, w, h) {
    await page.setViewport({ width: w, height: h, deviceScaleFactor: 1 });
    await sleep(400);
    await page.screenshot({ path: "/tmp/" + name, captureBeyondViewport: false });
    console.log("shot", name, w + "x" + h);
  }

  await page.setViewport({ width: 1024, height: 620 });
  await page.goto("http://127.0.0.1:" + PORT + "/?v=1.0", { waitUntil: "networkidle0", timeout: 30000 });
  await sleep(800);

  // Clear any old save
  await page.evaluate(() => { try { localStorage.removeItem("jp_study_quest_save_v1"); localStorage.removeItem("xueshi-jingling-dungeon-save-v1"); } catch(e){} });
  await page.reload({ waitUntil: "networkidle0" });
  await sleep(600);
  await shot("jp-title.png", 1024, 620);

  // Start new game
  await page.evaluate(() => {
    const b = document.querySelector("#btn-new, button.btn-primary, button.btn");
    if (b) b.click();
  });
  await sleep(500);
  // Confirm name
  await page.evaluate(() => {
    const ok = document.querySelector("#name-ok");
    if (ok) ok.click();
  });
  await sleep(600);
  // Pick starter
  await page.evaluate(() => {
    const cards = document.querySelectorAll("[data-sid], .starter-card, .btn");
    // try click first starter option
    const s = document.querySelector("[data-sid]");
    if (s) s.click();
    else {
      const btns = Array.from(document.querySelectorAll("button"));
      const pick = btns.find(b => /選擇|決定|選/.test(b.textContent||"")) || btns[0];
      if (pick) pick.click();
    }
  });
  await sleep(400);
  await page.evaluate(() => {
    const ok = Array.from(document.querySelectorAll("button")).find(b => /決定|出發|開始|確認|好/.test(b.textContent||""));
    if (ok) ok.click();
  });
  await sleep(900);
  await shot("jp-hub-ipad.png", 1024, 620);

  // Check mapping text / title content
  const hubHtml = await page.evaluate(() => document.body.innerText.slice(0, 500));
  console.log("HUB_TEXT_SAMPLE:", JSON.stringify(hubHtml.slice(0, 200)));

  // Try open chart for mapping
  await page.evaluate(() => {
    const b = document.querySelector("#btn-chart");
    if (b) b.click();
  });
  await sleep(400);
  const chart = await page.evaluate(() => document.body.innerText);
  console.log("HAS_MAP", /雷＝語彙/.test(chart), /水＝漢字/.test(chart), /風＝文法/.test(chart), /草＝活用/.test(chart), /土＝會話/.test(chart));
  await page.evaluate(() => {
    const x = Array.from(document.querySelectorAll("button")).find(b => /關閉|OK|確定|返回/.test(b.textContent||""));
    if (x) x.click();
  });
  await sleep(300);

  // Force a battle via internal API if exposed
  const battleOk = await page.evaluate(() => {
    try {
      if (window.Game && typeof window.Game.debugStartBattle === "function") {
        window.Game.debugStartBattle();
        return "debug";
      }
      // try climb first node
      const n = document.querySelector("[data-node], .climb-node, .node");
      if (n) { n.click(); return "node"; }
      const go = Array.from(document.querySelectorAll("button")).find(b => /冒險|出發|挑戰|進入|地圖/.test(b.textContent||""));
      if (go) { go.click(); return "go"; }
      return "none";
    } catch (e) { return "err:" + e.message; }
  });
  console.log("BATTLE_TRIGGER", battleOk);
  await sleep(800);

  // Try more climb interactions
  await page.evaluate(() => {
    const nodes = document.querySelectorAll(".node, .climb-node, [data-id], .map-node");
    if (nodes[0]) nodes[0].click();
  });
  await sleep(600);
  await page.evaluate(() => {
    const b = Array.from(document.querySelectorAll("button")).find(x => /戰鬥|挑戰|進入|確認|出發/.test(x.textContent||""));
    if (b) b.click();
  });
  await sleep(1000);

  // If battle commands exist, attack to open quiz
  const phase = await page.evaluate(() => {
    const t = document.body.innerText;
    return {
      hasCmd: !!document.querySelector("#cmd-attack, .cmd-attack, [data-cmd='attack']"),
      text: t.slice(0, 300)
    };
  });
  console.log("PHASE", JSON.stringify(phase).slice(0, 400));

  if (phase.hasCmd || /攻擊|防禦|精靈球/.test(phase.text)) {
    await page.evaluate(() => {
      const a = document.querySelector("#cmd-attack, [data-cmd='attack']") ||
        Array.from(document.querySelectorAll("button")).find(b => /攻擊/.test(b.textContent||""));
      if (a) a.click();
    });
    await sleep(500);
    // maybe skill normal
    await page.evaluate(() => {
      const n = document.querySelector("#skill-normal") ||
        Array.from(document.querySelectorAll("button")).find(b => /普通攻擊/.test(b.textContent||""));
      if (n) n.click();
    });
    await sleep(700);
  }

  // If no natural battle, inject quiz via QUESTION_BANK sample render by forcing internal state
  const injected = await page.evaluate(() => {
    try {
      const bank = window.QUESTION_BANK || [];
      const g = window.Game;
      // Find N5/N4/N3 samples
      const samples = {
        N5: bank.find(q => q.jlpt === "N5"),
        N4: bank.find(q => q.jlpt === "N4"),
        N3: bank.find(q => q.jlpt === "N3")
      };
      return {
        bank: bank.length,
        subjects: [...new Set(bank.map(q => q.subject))],
        samples: Object.fromEntries(Object.entries(samples).map(([k,q]) => [k, q && { id:q.id, subject:q.subject, q:q.question.slice(0,60), jlpt:q.jlpt }])),
        saveKey: (window.Dungeon && window.Dungeon.CONFIG && window.Dungeon.CONFIG.SAVE_KEY) || (window.CFG && window.CFG.SAVE_KEY) || null,
        title: document.title
      };
    } catch (e) { return { err: e.message }; }
  });
  console.log("META", JSON.stringify(injected, null, 2));

  // Try to open quiz modal by clicking attack paths again / or open mastery
  await shot("jp-quiz.png", 1024, 620);

  // Double battle screenshot attempt at larger size
  await shot("jp-double.png", 1180, 740);

  // Hub at 1180 too for overflow check
  await page.setViewport({ width: 1180, height: 740 });
  await sleep(300);
  const overflow = await page.evaluate(() => {
    const screen = document.querySelector("#screen, .screen, main.screen");
    if (!screen) return { err: "no screen" };
    const r = screen.getBoundingClientRect();
    return {
      screenW: r.width, screenH: r.height,
      scrollW: screen.scrollWidth, scrollH: screen.scrollHeight,
      bodyScroll: document.body.scrollHeight > window.innerHeight + 2
    };
  });
  console.log("OVERFLOW", JSON.stringify(overflow));

  console.log("JS_ERRORS", errors.length ? errors.slice(0, 20) : "none");

  await browser.close();
  server.close();
  if (errors.length) process.exit(2);
})().catch(e => { console.error(e); process.exit(1); });
