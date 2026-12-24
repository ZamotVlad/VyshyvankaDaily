// Листівки /schemes/fony/: node tools/fony/cards.cjs (потрібен Playwright), потім cards.py
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "../.."), OUT = process.argv[2];
const data = JSON.parse(fs.readFileSync(ROOT + "/apps/schemes/data/fony.json", "utf8"));
const INK = "#1C1815", CREAM = "#EDE6DC";
// фон: зсув по вертикалі, верх тексту, колір, розмір, [тінь], [плашка]
const G = {
  lebedi: [510, 70, "#fff", 88, 1], maky: [330, 170, INK, 58], pivnyk: [720, 930, CREAM, 66],
  nytka: [560, 140, INK, 66], leleka: [820, 110, "#fff", 76, 1], hilka: [640, 980, CREAM, 72],
  karpaty: [600, 90, "#fff", 86, 1], "sorochka-chernivetska": [0, 1010, CREAM, 88, 0, 1], soniakhy: [520, 200, "#fff", 54, 1],
  ruzha: [620, 880, CREAM, 66], pshenytsia: [260, 170, "#fff", 49, 1], kit: [905, 1005, CREAM, 62],
};
const font = (f, file, r) => `@font-face{font-family:${f};src:url(file://${ROOT}/static/fonts/${file}.woff2)${r ? `;unicode-range:${r}` : ""}}`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  const tmp = path.join(OUT, "_card.html");
  for (const lang of ["uk", "en"]) for (const [slug, [lines, author]] of Object.entries(data[lang].lystivky.items)) {
    const [y, top, color, size, shadow, plate] = G[slug];
    const dark = color === INK;
    fs.writeFileSync(tmp, `<meta charset=utf-8><style>${font("V", "vdserif-700")}${font("V", "ptserif-700-cyrillic-ext", "U+460-52F,U+1C80-1C88")}${font("U", "unbounded")}
body{margin:0;width:1080px;height:1350px;position:relative;background:url(file://${ROOT}/static/schemes/fony/fon-z-vyshyvkoiu-${slug}-1080x2340.jpg) 0 -${y}px/1080px;color:${color};text-align:center;font:700 ${size}px/1.36 V${shadow ? ";text-shadow:0 2px 14px rgba(20,16,40,.55)" : ""}}
div{position:absolute;left:36px;right:36px;top:${top}px;white-space:nowrap${plate ? ";left:0;right:0;padding:56px 0 104px;background:#1C1815;border:solid #C23B2E;border-width:8px 0" : ""}}
i{display:block;font:500 27px U;margin-top:26px;font-style:normal;opacity:.85}
b{position:absolute;bottom:${plate ? 96 : 26}px;left:0;right:0;font:500 20px U;opacity:.8;color:${dark && slug !== "maky" ? INK : "#fff"};text-shadow:${dark && slug !== "maky" ? "none" : "0 1px 6px rgba(0,0,0,.7)"}}</style><div>${lines.join("<br>")}${author ? `<i>${author}</i>` : ""}</div><b>vyshyvankadaily.live</b>`);
    await p.goto("file://" + tmp); await p.evaluate(() => document.fonts.ready);
    const w = await p.evaluate(() => { const r = document.createRange(); r.selectNodeContents(document.querySelector("div")); return r.getBoundingClientRect().width; });
    if (w > 960) await p.addStyleTag({ content: `body{font-size:${Math.floor(size * 960 / w)}px}` });
    await p.screenshot({ path: `${OUT}/${lang}-${slug}.png` });
  }
  fs.unlinkSync(tmp); await b.close();
})();
