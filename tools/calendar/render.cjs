// node render.cjs <тека> <завдання JSON>: сцени -> a0..a12.jpg, далі html -> pdf і png сторінок
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
const [, , tmp, raw] = process.argv;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.setContent("<body></body>");
  for (const f of ["stitch.js", "scenes1.js", "scenes2.js"]) await p.addScriptTag({ path: path.join(__dirname, f) });
  for (let n = 0; n < 13; n++) {
    const d = await p.evaluate((i) => draw(i, 0.6667), n);
    fs.writeFileSync(`${tmp}/a${n}.jpg`, Buffer.from(d.split(",")[1], "base64"));
  }
  for (const [html, pdf, shot] of JSON.parse(raw)) {
    const q = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 1.5625 });
    await q.goto("file://" + html);
    await q.evaluate(() => document.fonts.ready);
    await q.waitForTimeout(400);
    await q.pdf({ path: pdf, preferCSSPageSize: true, printBackground: true });
    let i = 0;
    for (const s of await q.$$("section")) await s.screenshot({ path: `${shot}${i++}.png` });
    await q.close();
  }
  await b.close();
})();
