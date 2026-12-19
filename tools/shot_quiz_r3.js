const puppeteer = require("puppeteer-core");
const http = require("http");
const fs = require("fs");
const path = require("path");
const ROOT = "/workspace/jp-study-quest";
const PORT = 8771;
const server = http.createServer((req, res) => {
  let url = decodeURIComponent((req.url || "/").split("?")[0]);
  if (url === "/") url = "/index.html";
  const p = path.join(ROOT, url);
  fs.readFile(p, (e, d) => {
    if (e) { res.writeHead(404); res.end(); return; }
    const ct = p.endsWith(".html") ? "text/html; charset=utf-8" : p.endsWith(".js") ? "application/javascript; charset=utf-8" : p.endsWith(".css") ? "text/css; charset=utf-8" : "application/octet-stream";
    res.writeHead(200, { "Content-Type": ct }); res.end(d);
  });
});
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  await new Promise(r => server.listen(PORT, r));
  const browser = await puppeteer.launch({ executablePath: "/usr/bin/google-chrome-stable", headless: "new", args: ["--no-sandbox"] });
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(String(e)));
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  await page.setViewport({ width: 1024, height: 620 });
  await page.goto("http://localhost:" + PORT + "/index.html?fresh=" + Date.now(), { waitUntil: "networkidle0" });
  await sleep(800);
  const clickText = async (re) => page.evaluate((src) => {
    const rx = new RegExp(src);
    const els = Array.from(document.querySelectorAll("button, .btn, [data-action]"));
    const b = els.find(x => rx.test((x.textContent || "").trim()) && !x.disabled && x.offsetParent !== null);
    if (b) { b.click(); return b.textContent.trim(); }
    return null;
  }, re);
  console.log("buttons0", await page.evaluate(() => Array.from(document.querySelectorAll("button")).map(b => b.textContent.trim()).slice(0, 15)));
  for (const re of ["新遊戲|開始|冒險開始|はじめ", "阿誠", "決定了", "微風雀", "決定這隻"]) {
    console.log("click", re, await clickText(re));
    await sleep(600);
  }
  console.log("after starter", await page.evaluate(() => document.body.innerText.slice(0, 200)));
  for (let i = 0; i < 6; i++) {
    const t = await page.evaluate(() => document.body.innerText.slice(0, 80));
    if (/地圖|地下城|出發|樓|層/.test(t) && !/名字|選擇初始/.test(t)) break;
    const c = await clickText("繼續|出發|進入|確定|下一步|開始");
    console.log("advance", c, t.replace(/\n/g, " | "));
    await sleep(500);
  }
  console.log("state", await page.evaluate(() => { const s = window.GameDebug.getState(); return s ? { party: (s.party||[]).length } : null; }));
  const forced = await page.evaluate(() => {
    try { window.GameDebug.forceDoubleGrind(); return window.GameDebug.getBattle().phase; } catch (e) { return "err " + e.message; }
  });
  console.log("forced", forced);
  await sleep(800);
  console.log("click attack", await page.evaluate(() => { const b = document.querySelector("#cmd-attack"); if (b) { b.click(); return true; } return false; }));
  await sleep(600);
  console.log("skill buttons", await page.evaluate(() => Array.from(document.querySelectorAll("#battle-bottom button")).map(b => b.textContent.trim())));
  await page.evaluate(() => {
    const n = document.querySelector("#skill-normal") || Array.from(document.querySelectorAll("button")).find(b => /普通攻擊/.test(b.textContent || ""));
    if (n) n.click();
  });
  await sleep(800);
  let info = await page.evaluate(() => {
    const q = document.querySelector("#quiz-panel");
    const bt = window.GameDebug.getBattle();
    return { quiz: !!q, phase: bt && bt.phase, text: document.body.innerText.slice(0, 500) };
  });
  console.log("QUIZ", JSON.stringify(info));
  // Prefer a grammar sentence-choice question for the screenshot
  if (info.quiz) {
    await page.evaluate(() => {
      const bt = window.GameDebug.getBattle();
      const pick = window.QUESTION_BANK.find(q => q.id === "G-N5-1590");
      if (pick) { bt.question = pick; }
    });
  }
  await page.screenshot({ path: "/tmp/jp-quiz.png" });
  const labels = await page.evaluate(() => document.body.innerText);
  console.log("school labels", /小一|小二|小三|小四|小五|小六|年級|小學/.test(labels));
  console.log("badge", (labels.match(/N[345]/g) || []).join(","));
  console.log("JS_ERRORS", errors.length ? errors : "none");
  await browser.close();
  server.close();
})().catch(e => { console.error(e); process.exit(1); });
