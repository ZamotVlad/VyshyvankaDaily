// Ескізи тату: фільтри, примірка на руці в сантиметрах, PNG у справжньому розмірі
(() => {
  const $ = (id) => document.getElementById(id);
  const D = JSON.parse($("tt-init").textContent), G = D.items, T = D.t, dg = $("tt-d");
  const RED = /#B3261E/gi, by = (s) => G.findIndex((g) => g.slug === s);
  const SKIN = [[239, 205, 180], [217, 164, 127], [168, 113, 76], [110, 69, 47]];
  // місце: скільки сантиметрів видно, половина ширини руки за висотою, центр ескізу
  const PLACE = {
    forearm: { cm: 25, half: (y) => 4.6 - 1.75 * smooth(y / 21) + .7 * smooth((y - 21.5) / 4), thumb: (y) => 1.9 * smooth((y - 21.6) / 3.4), at: 10.5, wrist: 21 },
    wrist: { cm: 13, half: (y) => 3.15 - .3 * smooth(y / 7) + .9 * smooth((y - 8) / 5), thumb: (y) => 2.2 * smooth((y - 8.2) / 4.6), at: 5, wrist: 7.8 },
    shoulder: { cm: 23, half: (y) => 6.6 - 1.5 * smooth((y - 3) / 18) - 1.7 * smooth(1 - y / 5), at: 10 },
  };
  function smooth(t) { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); }
  const cache = {};
  function load(i, ink) {
    const g = G[i], key = g.slug + ink;
    return cache[key] ||= fetch(g.svg).then((r) => r.text()).then((s) => new Promise((ok, no) => {
      const k = 2000 / Math.max(g.w, g.h), im = new Image();
      if (ink === "black") s = s.replace(RED, "#15110e");
      s = s.replace("<svg ", `<svg width="${g.w * k}" height="${g.h * k}" `);
      im.onload = () => ok(im); im.onerror = no;
      im.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(s);
    }));
  }

  function arm(c, P, skin) {
    const x = c.getContext("2d"), W = c.width, H = c.height, s = H / P.cm, C = SKIN[skin];
    const col = (k) => `rgb(${C.map((v) => Math.min(255, v * k) | 0)})`;
    x.globalCompositeOperation = "source-over"; x.globalAlpha = 1;
    x.fillStyle = "#38302a"; x.fillRect(0, 0, W, H);
    for (let y = 0; y < H; y++) {
      const h = P.half(y / s) * s, a = W / 2 - h, b = W / 2 + h + (P.thumb ? P.thumb(y / s) * s : 0), g = x.createLinearGradient(a, 0, b, 0);
      [[0, .5], [.06, .7], [.25, .93], [.45, 1.04], [.65, 1], [.86, .82], [.96, .62], [1, .45]].forEach(([p, k]) => g.addColorStop(p, col(k)));
      x.fillStyle = g; x.fillRect(a, y, b - a, 1.5);
    }
    if (P.wrist) {
      x.lineCap = "round"; x.strokeStyle = col(.68); x.globalAlpha = .55;
      [0, .55].forEach((d, i) => {
        const y = (P.wrist + d) * s, h = P.half(P.wrist) * s * (.74 - i * .16);
        x.lineWidth = s * .055; x.beginPath(); x.moveTo(W / 2 - h, y); x.quadraticCurveTo(W / 2, y + s * .28, W / 2 + h, y); x.stroke();
      });
      // подушечка великого пальця
      x.globalAlpha = .4; x.lineWidth = s * .07; x.beginPath();
      const yy = (P.wrist + 1.4) * s, hh = P.half(P.wrist) * s;
      x.moveTo(W / 2 + hh * .28, yy); x.quadraticCurveTo(W / 2 - hh * .05, yy + s * 1.4, W / 2 + hh * .12, H + 4); x.stroke();
      x.globalAlpha = 1;
    }
    return s;
  }

  // ескіз лягає на циліндр: до краю руки стискається, браслет обходить колом
  function wrap(c, im, g, P, s, cm) {
    const x = c.getContext("2d"), W = c.width, k = cm / Math.max(g.w, g.h);
    const w = g.band ? cm * g.w / g.h : g.w * k, h = g.band ? cm : g.h * k;
    const R = P.half(P.at), kx = im.width / w, bow = g.band ? .5 : 0;
    x.globalCompositeOperation = "multiply"; x.globalAlpha = .9;
    for (let px = Math.ceil(W / 2 - R * s); px < W / 2 + R * s; px++) {
      const t = (px + .5 - W / 2) / (R * s); if (Math.abs(t) > .995) continue;
      const a = Math.asin(t), a2 = Math.asin(Math.max(-1, Math.min(1, t + 1 / (R * s))));
      let u = a * R + w / 2;
      if (g.band) u = ((u % w) + w) % w; else if (u < 0 || u > w) continue;
      const sw = Math.max(1, Math.min((a2 - a) * R * kx, im.width - u * kx));
      x.drawImage(im, u * kx, 0, sw, im.height, px, (P.at - h / 2 + bow * (Math.cos(a) - .75)) * s, 1.4, h * s);
    }
    x.globalCompositeOperation = "source-over"; x.globalAlpha = 1;
  }

  const st = { i: 0, place: "forearm", ink: "red", skin: 1, cm: 12 };
  let token = 0;
  function draw() {
    const me = ++token, g = G[st.i], P = PLACE[st.place];
    load(st.i, st.ink).then((im) => { if (me === token) wrap($("tt-cv"), im, g, P, arm($("tt-cv"), P, st.skin), st.cm); });
  }
  function press(name, v) { document.querySelectorAll(`[data-${name}]`).forEach((b) => b.setAttribute("aria-pressed", b.dataset[name] === String(v))); }
  function label() {
    const g = G[st.i];
    $("tt-out").textContent = g.band ? `${Math.round(st.cm * 10)} ${T.mm}` : `${st.cm} ${T.cm}`;
    $("tt-warn").hidden = st.cm >= g.min;
  }
  function show(i) {
    const g = G[st.i = i], z = $("tt-size");
    st.place = g.place;
    $("tt-name").textContent = g.name;
    if (g.band) { z.min = .5; z.max = 5; z.step = .1; st.cm = Math.max(1.2, g.min); }
    else { z.min = 3; z.max = 20; z.step = .5; st.cm = Math.min(18, Math.max(5, g.min)); }
    z.value = st.cm; $("tt-lab").textContent = $("tt-lab").dataset[g.band ? "b" : "a"];
    document.querySelectorAll("[data-place]").forEach((b) => { b.disabled = g.band && b.dataset.place === "shoulder"; });
    $("tt-svg").href = g.svg; $("tt-svg").download = `${T.file}-${g.slug}.svg`;
    press("place", st.place); press("ink", st.ink); press("skin", st.skin); label(); draw();
  }
  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-try]");
    if (!b || !dg.showModal || e.ctrlKey || e.metaKey) return;
    e.preventDefault(); show(by(b.dataset.try)); dg.showModal();
  });
  ["place", "ink", "skin"].forEach((n) => dg.querySelectorAll(`[data-${n}]`).forEach((b) => b.addEventListener("click", () => {
    st[n] = n === "skin" ? +b.dataset.skin : b.dataset[n]; press(n, st[n]); draw();
  })));
  $("tt-size").addEventListener("input", (e) => { st.cm = +e.target.value; label(); draw(); });
  const visible = () => [...$("tt-sheet").children].filter((l) => !l.hidden).map((l) => by(l.id));
  const step = (n) => { const v = visible(), k = v.indexOf(st.i); show(v[(k + n + v.length) % v.length]); };
  $("tt-prev").addEventListener("click", () => step(-1));
  $("tt-next").addEventListener("click", () => step(1));
  $("tt-x").addEventListener("click", () => dg.close());
  dg.addEventListener("click", (e) => { if (e.target === dg) dg.close(); });
  dg.addEventListener("keydown", (e) => {
    if (e.target.id === "tt-size") return;
    if (e.key === "ArrowLeft") step(-1); else if (e.key === "ArrowRight") step(1);
  });

  document.querySelectorAll("button[data-f]").forEach((b) => b.addEventListener("click", () => {
    document.querySelectorAll("button[data-f]").forEach((o) => o.setAttribute("aria-pressed", o === b));
    [...$("tt-sheet").children].forEach((l) => { l.hidden = b.dataset.f !== "all" && !l.dataset.g.split(" ").includes(b.dataset.f); });
  }));

  // PNG з міткою 300 dpi: друк у масштабі 100 % дає справжні сантиметри
  function crc(a) { let c = ~0; for (const v of a) { c ^= v; for (let k = 0; k < 8; k++) c = c >>> 1 ^ (c & 1 ? 0xEDB88320 : 0); } return ~c >>> 0; }
  async function dpi(blob) {
    const a = new Uint8Array(await blob.arrayBuffer()), p = new Uint8Array(21), v = new DataView(p.buffer);
    v.setUint32(0, 9); p.set([112, 72, 89, 115], 4); v.setUint32(8, 11811); v.setUint32(12, 11811); p[16] = 1; v.setUint32(17, crc(p.subarray(4, 17)));
    return new Blob([a.subarray(0, 33), p, a.subarray(33)], { type: "image/png" });
  }
  $("tt-dl").addEventListener("click", async () => {
    const g = G[st.i], im = await load(st.i, st.ink), k = st.cm / 2.54 * 300 / (g.band ? g.h : Math.max(g.w, g.h)), c = document.createElement("canvas");
    c.width = Math.round(g.w * k); c.height = Math.round(g.h * k);
    c.getContext("2d").drawImage(im, 0, 0, c.width, c.height);
    c.toBlob(async (b) => {
      const a = document.createElement("a"), url = URL.createObjectURL(await dpi(b));
      a.href = url; a.download = `${T.file}-${g.slug}-${st.cm}cm.png`; a.click();
      setTimeout(() => URL.revokeObjectURL(url), 9000);
      if (window.vdCount) window.vdCount(g.svg);
    }, "image/png");
  });

  const hero = $("tt-hero");
  Promise.all([load(by("derevo"), "red"), document.readyState]).then(([im]) => {
    const P = PLACE.forearm; wrap(hero, im, G[by("derevo")], P, arm(hero, P, 1), 14.5);
  });
})();
