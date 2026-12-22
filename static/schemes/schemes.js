(() => {
  "use strict";
  const root = document.querySelector("[data-scheme]");
  if (!root) return;
  const $ = (id) => document.getElementById(id);
  const $$ = (sel) => root.querySelectorAll(sel);
  const T = JSON.parse($("sch-i18n").textContent);
  const t = (k, o) => (T[k] || k).replace(/\{(\w+)\}/g, (_, n) => (o && n in o ? o[n] : ""));
  const initial = JSON.parse($("sch-data").textContent);

  const SYMS = "●■▲◆✚★♥◇○□△▼✕◐◑⬟⬢✦✿❖♣♠♦⊕⊗⊙⬤▣▤▥".split("");
  const FABS = [["Aida 11", 11], ["Aida 14", 14], ["Aida 16", 16], ["Aida 18", 18], [t("even") + " 28", 14]];
  const M = 32;
  let DMC = [];
  const hexRGB = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const lum = (h) => { const [r, g, b] = hexRGB(h); return (0.299 * r + 0.587 * g + 0.114 * b) / 255; };
  const dist = ([r, g, b], [R, G, B]) => 2 * (R - r) ** 2 + 4 * (G - g) ** 2 + 3 * (B - b) ** 2;
  const fx = (v, d = 1) => (document.documentElement.lang === "en" ? v.toFixed(d) : v.toFixed(d).replace(".", ","));
  let rgbCache = [];
  function nearest(h) {
    if (lum(h) < 0.13) { const i = DMC.findIndex((d) => d[0] === "310"); if (i >= 0) return i; }
    const c = hexRGB(h);
    let best = 0, bd = Infinity;
    rgbCache.forEach((d, i) => { const dd = dist(c, d); if (dd < bd) { bd = dd; best = i; } });
    return best;
  }

  // стан
  let src = root.dataset.preselect || "day", part = null, reps = 1, fab = 1, mode = "mix", cs = 12, only = null, step = 1;
  let editing = false, tool = "pen", mir = { x: true, y: false }, cur = 0, hist = [], swapK = null, img = null, crop = null;
  let over = {}; // dmc -> інша dmc або -1 (не вишивати)
  let S = { w: 1, h: 1, grid: [[null]], colors: [] }, done = new Set(), key = "";
  const cache = { [initial.slug]: initial };
  let dayData = initial, regionData = initial;
  if (src === "day" && root.dataset.preselect === "day") regionData = null;

  // орнамент з інших інструментів (/name/, /birthday/) через sessionStorage
  function readImport() {
    try {
      const d = JSON.parse(sessionStorage.getItem("vd-scheme-import"));
      const ok = d && Array.isArray(d.grid) && d.grid.length > 0 && d.grid.length <= 200 && Array.isArray(d.palette) && d.palette.length <= 12 && d.palette.every((c) => /^#[0-9a-f]{6}$/i.test(c));
      const w = ok ? d.grid[0].length : 0;
      if (!w || w > 300 || !d.grid.every((r) => r.length === w && r.every((v) => Number.isInteger(v) && v < d.palette.length))) return null;
      return { title: String(d.title || "").slice(0, 40), palette: d.palette, grid: d.grid };
    } catch (e) { return null; }
  }
  const imported = location.hash === "#import" ? readImport() : null;
  if (imported) src = "import";

  const cv = $("sch-cv"), g = cv.getContext("2d");
  const col = (k) => DMC[S.colors[k]][2];

  // побудова схеми
  function fromPart(o, rep) {
    const vertical = part === "pazukha";
    const step1 = (vertical ? o.h : o.w) - 1;
    const w = vertical ? o.w : o.w + step1 * (rep - 1);
    const h = vertical ? o.h + step1 * (rep - 1) : o.h;
    const grid = Array.from({ length: h }, () => Array(w).fill(null));
    const pal = o.palette.map(nearest);
    for (let i = 0; i < rep; i++) {
      for (const [r, c, k] of o.cells) {
        const rr = vertical ? r + i * step1 : r, cc = vertical ? c : c + i * step1;
        grid[rr][cc] = pal[k];
      }
    }
    return grid;
  }
  function fromPhoto() {
    if (!img) return Array.from({ length: 30 }, () => Array(40).fill(null));
    const c0 = crop || { x: 0, y: 0, w: 1, h: 1 };
    const sw = img.width * c0.w, sh = img.height * c0.h;
    const W = +$("sch-pw").value, H = Math.max(1, Math.round((W * sh) / sw));
    const tc = document.createElement("canvas");
    tc.width = W; tc.height = H;
    const x = tc.getContext("2d");
    x.drawImage(img, img.width * c0.x, img.height * c0.y, sw, sh, 0, 0, W, H);
    const d = x.getImageData(0, 0, W, H).data, px = [];
    for (let i = 0; i < W * H; i++) px.push(d[i * 4 + 3] < 128 ? null : [d[i * 4], d[i * 4 + 1], d[i * 4 + 2]]);
    // k-means, потім кожен центр - до найближчої нитки
    const K = +$("sch-nc").value, pts = px.filter(Boolean);
    let C = [];
    for (let i = 0; i < K; i++) C.push(pts[Math.floor(((i + 0.5) / K) * pts.length)] || [255, 255, 255]);
    for (let it = 0; it < 8; it++) {
      const sum = C.map(() => [0, 0, 0, 0]);
      for (const p of pts) {
        let bi = 0, bd = Infinity;
        C.forEach((c, i) => { const dd = dist(p, c); if (dd < bd) { bd = dd; bi = i; } });
        const s = sum[bi]; s[0] += p[0]; s[1] += p[1]; s[2] += p[2]; s[3]++;
      }
      C = C.map((c, i) => (sum[i][3] ? sum[i].slice(0, 3).map((v) => v / sum[i][3]) : c));
    }
    const toHex = (c) => "#" + c.map((v) => Math.round(v).toString(16).padStart(2, "0")).join("");
    const ids = [...new Set(C.map((c) => nearest(toHex(c))))];
    const grid = [];
    for (let r = 0; r < H; r++) {
      const row = [];
      for (let c = 0; c < W; c++) {
        const p = px[r * W + c];
        if (!p) { row.push(null); continue; }
        let bi = 0, bd = Infinity;
        ids.forEach((di, i) => { const dd = dist(p, rgbCache[di]); if (dd < bd) { bd = dd; bi = i; } });
        row.push(ids[bi]);
      }
      grid.push(row);
    }
    if ($("sch-nobg").checked) dropBackground(grid);
    if ($("sch-clean").checked) for (let i = 0; i < 2; i++) despeckle(grid);
    return grid;
  }
  // фон - колір, що переважає на краях картинки
  function dropBackground(grid) {
    const H = grid.length, W = grid[0].length, n = new Map();
    let total = 0;
    for (let r = 0; r < H; r++) for (let c = 0; c < W; c++) {
      if (r && c && r < H - 1 && c < W - 1) continue;
      const v = grid[r][c];
      total++;
      if (v !== null) n.set(v, (n.get(v) || 0) + 1);
    }
    let bg = null, best = 0;
    n.forEach((k, v) => { if (k > best) { best = k; bg = v; } });
    if (bg === null || best < total * 0.4) return;
    for (const row of grid) for (let c = 0; c < W; c++) if (row[c] === bg) row[c] = null;
  }
  // хрестик без сусідів свого кольору - під колір більшості сусідів
  function despeckle(grid) {
    const H = grid.length, W = grid[0].length, src0 = grid.map((r) => r.slice());
    for (let r = 0; r < H; r++) for (let c = 0; c < W; c++) {
      const v = src0[r][c], n = new Map();
      let same = 0;
      for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) {
        if (!dr && !dc) continue;
        const rr = r + dr, cc = c + dc;
        if (rr < 0 || cc < 0 || rr >= H || cc >= W) continue;
        const u = src0[rr][cc];
        if (u === v) same++;
        n.set(u, (n.get(u) || 0) + 1);
      }
      if (same || v === null) continue;
      let best = v, bn = 0;
      n.forEach((k, u) => { if (k > bn) { bn = k; best = u; } });
      grid[r][c] = best;
    }
  }
  // сітка з номерами DMC -> сітка з індексами кольорів
  function pack(dgrid) {
    const colors = [], map = new Map();
    const grid = dgrid.map((row) => row.map((d) => {
      if (d === null) return null;
      const o = over[d] === undefined ? d : over[d];
      if (o < 0) return null;
      if (!map.has(o)) { map.set(o, colors.length); colors.push(o); }
      return map.get(o);
    }));
    return { w: grid[0].length, h: grid.length, grid, colors };
  }
  function build() {
    if (src === "photo") S = pack(fromPhoto());
    else if (src === "import") {
      const pal = imported.palette.map(nearest);
      S = pack(imported.grid.map((r) => r.map((v) => (v < 0 ? null : pal[v]))));
    }
    else if (src === "blank") {
      const w = clamp(+$("sch-bw").value, 10, 200), h = clamp(+$("sch-bh").value, 10, 200);
      if (!S.blank || S.w !== w || S.h !== h) S = { w, h, grid: Array.from({ length: h }, () => Array(w).fill(null)), colors: [], blank: true };
    } else {
      const data = src === "day" ? dayData : regionData;
      if (!data) return;
      const parts = data.parts;
      if (!parts[part]) part = Object.keys(parts)[0];
      S = pack(fromPart(parts[part], reps));
    }
    fit();
    loadDone();
    refresh();
  }
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v || a));

  // трекер у localStorage
  function hash() {
    let h = 2166136261;
    const s = S.w + "x" + S.h + ":" + S.colors.join(",") + ":" + S.grid.map((r) => r.map((v) => (v === null ? "." : v)).join(",")).join("|");
    for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); }
    return "vd-sch-" + (h >>> 0).toString(36);
  }
  function loadDone() {
    key = hash();
    done = new Set();
    try { const v = localStorage.getItem(key); if (v) done = new Set(JSON.parse(v)); } catch (e) { /* немає сховища */ }
  }
  function saveDone() {
    try { done.size ? localStorage.setItem(key, JSON.stringify([...done])) : localStorage.removeItem(key); } catch (e) { /* немає сховища */ }
  }

  // малювання
  function counts() {
    const n = S.colors.map(() => 0);
    for (const row of S.grid) for (const v of row) if (v !== null) n[v]++;
    return n;
  }
  function draw() {
    const dpr = Math.min(2, window.devicePixelRatio || 1), w = M + S.w * cs + 12, h = M + S.h * cs + 12;
    cv.width = w * dpr; cv.height = h * dpr; cv.style.width = w + "px"; cv.style.height = h + "px";
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    renderChart(g, { x0: M, y0: M, cs, c0: 0, r0: 0, cols: S.w, rows: S.h, mode, dim: only, done, w, h });
    if (editing) {
      const cx = M + (S.w * cs) / 2, cy = M + (S.h * cs) / 2;
      g.strokeStyle = "rgba(194,59,46,.6)"; g.setLineDash([4, 4]); g.lineWidth = 1;
      if (mir.x) { g.beginPath(); g.moveTo(cx, M); g.lineTo(cx, M + S.h * cs); g.stroke(); }
      if (mir.y) { g.beginPath(); g.moveTo(M, cy); g.lineTo(M + S.w * cs, cy); g.stroke(); }
      g.setLineDash([]);
    }
  }
  // спільне для екрана, PNG і PDF
  function renderChart(x, o) {
    const { x0, y0, cs: s, c0, r0, cols, rows } = o;
    x.fillStyle = o.mode === "real" ? "#efe9df" : "#fff";
    x.fillRect(0, 0, o.w, o.h);
    if (o.mode === "real") return renderReal(x, o);
    x.textAlign = "center"; x.textBaseline = "middle";
    x.font = `${Math.round(s * 0.62)}px system-ui,"Segoe UI Symbol",sans-serif`;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const k = S.grid[r0 + r][c0 + c];
      if (k === null) continue;
      const px = x0 + c * s, py = y0 + r * s, dim = o.dim !== null && o.dim !== undefined && k !== o.dim;
      if (o.mode !== "sym") { x.globalAlpha = dim ? 0.12 : 1; x.fillStyle = col(k); x.fillRect(px, py, s, s); x.globalAlpha = 1; }
      if (s >= 9) {
        x.fillStyle = o.mode === "sym" ? (dim ? "#ccc" : "#111") : dim ? "rgba(0,0,0,.15)" : lum(col(k)) < 0.5 ? "#fff" : "#111";
        x.fillText(SYMS[k % SYMS.length], px + s / 2, py + s / 2 + 0.5);
      }
      if (o.done && o.done.has((r0 + r) * S.w + c0 + c)) {
        x.fillStyle = "rgba(255,255,255,.6)"; x.fillRect(px, py, s, s);
        x.strokeStyle = "#2a6d35"; x.lineWidth = Math.max(1.5, s * 0.12);
        x.beginPath(); x.moveTo(px + s * 0.25, py + s * 0.55); x.lineTo(px + s * 0.42, py + s * 0.72); x.lineTo(px + s * 0.76, py + s * 0.3); x.stroke();
      }
    }
    const thin = Math.max(0.6, s / 32), bold = Math.max(1.4, s / 14);
    for (let c = 0; c <= cols; c++) {
      const b = (c0 + c) % 10 === 0;
      x.strokeStyle = b ? "#333" : "#d3cdc4"; x.lineWidth = b ? bold : thin;
      x.beginPath(); x.moveTo(x0 + c * s + 0.5, y0); x.lineTo(x0 + c * s + 0.5, y0 + rows * s); x.stroke();
    }
    for (let r = 0; r <= rows; r++) {
      const b = (r0 + r) % 10 === 0;
      x.strokeStyle = b ? "#333" : "#d3cdc4"; x.lineWidth = b ? bold : thin;
      x.beginPath(); x.moveTo(x0, y0 + r * s + 0.5); x.lineTo(x0 + cols * s, y0 + r * s + 0.5); x.stroke();
    }
    x.strokeStyle = "#111"; x.lineWidth = bold * 1.4; x.strokeRect(x0, y0, cols * s, rows * s);
    const fs = o.label || 11;
    x.fillStyle = "#555"; x.font = `${fs}px system-ui,sans-serif`;
    x.textAlign = "center";
    for (let c = 0; c <= cols; c++) if ((c0 + c) % 10 === 0 && c0 + c > 0) x.fillText(c0 + c, x0 + c * s, y0 - fs);
    x.textAlign = "right";
    for (let r = 0; r <= rows; r++) if ((r0 + r) % 10 === 0 && r0 + r > 0) x.fillText(r0 + r, x0 - fs * 0.5, y0 + r * s);
    // стрілки до центру
    const a = fs * 0.55;
    x.fillStyle = "#C23B2E";
    const ccx = S.w / 2 - c0, ccy = S.h / 2 - r0;
    if (ccx >= 0 && ccx <= cols) {
      const px = x0 + ccx * s;
      tri(x, [px - a, y0 - a * 1.6], [px + a, y0 - a * 1.6], [px, y0 - 1]);
      tri(x, [px - a, y0 + rows * s + a * 1.6], [px + a, y0 + rows * s + a * 1.6], [px, y0 + rows * s + 1]);
    }
    if (ccy >= 0 && ccy <= rows) {
      const py = y0 + ccy * s;
      tri(x, [x0 - a * 1.6, py - a], [x0 - a * 1.6, py + a], [x0 - 1, py]);
      tri(x, [x0 + cols * s + a * 1.6, py - a], [x0 + cols * s + a * 1.6, py + a], [x0 + cols * s + 1, py]);
    }
  }
  function tri(x, p, q, r) { x.beginPath(); x.moveTo(...p); x.lineTo(...q); x.lineTo(...r); x.fill(); }
  function shade(h, f) {
    return "rgb(" + hexRGB(h).map((v) => Math.max(0, Math.min(255, Math.round(v + (f > 0 ? (255 - v) * f : v * f))))).join(",") + ")";
  }
  function renderReal(x, o) {
    const s = o.cs;
    for (let r = -1; r <= o.rows; r++) for (let c = -1; c <= o.cols; c++) {
      const px = o.x0 + c * s, py = o.y0 + r * s;
      x.fillStyle = "#e2d9cb"; x.fillRect(px + s * 0.06, py + s * 0.06, s * 0.88, s * 0.88);
    }
    x.lineCap = "round";
    for (let r = 0; r < o.rows; r++) for (let c = 0; c < o.cols; c++) {
      const k = S.grid[o.r0 + r][o.c0 + c];
      if (k === null) continue;
      const px = o.x0 + c * s, py = o.y0 + r * s, p = s * 0.12, cc = col(k);
      x.globalAlpha = o.dim !== null && o.dim !== undefined && k !== o.dim ? 0.15 : 1;
      [[px + p, py + s - p, px + s - p, py + p, false], [px + p, py + p, px + s - p, py + s - p, true]].forEach(([x1, y1, x2, y2, top]) => {
        const gr = x.createLinearGradient(x1, y1, x2, y2);
        gr.addColorStop(0, shade(cc, -0.25)); gr.addColorStop(0.5, shade(cc, top ? 0.18 : 0.05)); gr.addColorStop(1, shade(cc, -0.25));
        x.strokeStyle = gr; x.lineWidth = s * 0.38;
        x.beginPath(); x.moveTo(x1, y1); x.lineTo(x2, y2); x.stroke();
      });
      x.globalAlpha = 1;
    }
  }

  // матеріали
  const F = () => FABS[fab];
  const strands = (e) => (e <= 11 ? 3 : e >= 18 ? 1 : 2);
  const needle = (e) => (e <= 11 ? 22 : e <= 14 ? 24 : e <= 16 ? 26 : 28);
  function skeins(n) {
    const e = F()[1], s = 2.54 / e, m = (n * (2 * Math.SQRT2 + 2) * s * strands(e) * 1.15) / 100, sk = m / 48;
    return sk < 0.1 ? "< " + fx(0.1) : "≈ " + fx(sk);
  }
  function materials() {
    const e = F()[1], mg = +$("sch-margin").value || 0, wcm = (S.w / e) * 2.54, hcm = (S.h / e) * 2.54;
    const hoop = [10, 13, 15, 18, 20, 23, 25, 30].find((v) => v >= Math.hypot(wcm, hcm) + 2);
    return [
      [t("sizeTitle"), `${fx(wcm)} × ${fx(hcm)} ${t("cm")}`],
      [t("fabricCut"), `${Math.ceil(wcm + 2 * mg)} × ${Math.ceil(hcm + 2 * mg)} ${t("cm")}`],
      [t("strands"), String(strands(e))],
      [t("needle"), "№ " + needle(e)],
      [t("hoop"), hoop ? t("hoopFrom", { n: hoop }) : t("hoopNone")],
    ];
  }
  const PER_C = 55, PER_R = 70;
  const pageCount = () => Math.ceil(S.w / PER_C) * Math.ceil(S.h / PER_R);
  function stats() {
    const n = counts(), tot = n.reduce((a, b) => a + b, 0), e = F()[1];
    const esc = (v) => String(v).replace(/[&<>]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[ch]);
    $("sch-mat").innerHTML = materials().map(([a, b]) => `<tr><td>${esc(a)}</td><td>${esc(b)}</td></tr>`).join("");
    $("sch-sum").innerHTML = [
      `${S.w} × ${S.h}`, `${t("stitchesTotal")}: ${tot}`, `${t("colors")}: ${n.filter(Boolean).length}`,
      `${fx((S.w / e) * 2.54)} × ${fx((S.h / e) * 2.54)} ${t("cm")} · ${F()[0]}`,
    ].map((v) => `<span>${esc(v)}</span>`).join("");
    $("sch-pdfinfo").textContent = t("pdfInfo", { n: pageCount() });
  }
  function legend() {
    const L = $("sch-leg"), n = counts();
    L.innerHTML = "";
    if (!n.some(Boolean)) { L.innerHTML = `<p class="sch-hint">${t("empty")}</p>`; return; }
    S.colors.forEach((di, k) => {
      if (!n[k]) return;
      const d = DMC[di], row = document.createElement("div");
      row.className = "sch-legrow";
      const b = document.createElement("button");
      b.type = "button";
      b.setAttribute("aria-pressed", String(only === k || swapK === k));
      b.innerHTML = `<span class="sch-sw" style="background:${d[2]};color:${lum(d[2]) < 0.5 ? "#fff" : "#111"}">${SYMS[k % SYMS.length]}</span><span class="sch-nm">DMC ${d[0]}<small></small></span><span class="sch-ct">${n[k]} ${t("crosses")}<br>${skeins(n[k])} ${t("skein")}</span>`;
      b.querySelector("small").textContent = d[1];
      b.onclick = () => {
        if (step === 3) { swapK = swapK === k ? null : k; $("sch-swap").hidden = swapK === null; if (swapK !== null) $("sch-find").focus(); }
        else only = only === k ? null : k;
        legend(); draw();
      };
      row.appendChild(b);
      if (step === 3) {
        const x = document.createElement("button");
        x.type = "button"; x.className = "sch-x"; x.textContent = "×";
        x.setAttribute("aria-label", t("remove") + ": DMC " + d[0]);
        x.title = t("remove");
        x.onclick = () => { hist.push(snap()); setOver(di, -1); };
        row.appendChild(x);
      }
      L.appendChild(row);
    });
  }
  // заміна або виключення: для джерел, що перебудовуються, - через over
  function setOver(di, to) {
    for (const k of Object.keys(over)) if (over[k] === di) over[k] = to;
    if (over[di] === undefined) over[di] = to;
    const blank = S.blank;
    S = pack(S.grid.map((row) => row.map((v) => (v === null ? null : S.colors[v]))));
    S.blank = blank;
    loadDone(); refresh();
  }
  function progress() {
    const tot = counts().reduce((a, b) => a + b, 0) || 1, p = Math.round((done.size / tot) * 100);
    $("sch-pct").textContent = p + "%";
    $("sch-pbar").style.width = p + "%";
  }
  function refresh() { stats(); legend(); draw(); progress(); }
  function fit() {
    const sc = root.querySelector(".sch-scroller").clientWidth || 600;
    cs = Math.max(5, Math.min(20, Math.floor((sc - M - 14) / S.w)));
  }

  // кроки й керування
  function go(n) {
    step = n;
    $$("[data-panel]").forEach((p) => (p.hidden = +p.dataset.panel !== n));
    $$("[data-step]").forEach((b) => {
      const k = +b.dataset.step;
      if (k === n) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current");
      b.classList.toggle("is-done", k < n);
    });
    const size = src === "photo" ? "photo" : src === "blank" ? "blank" : src === "import" ? "import" : "motif";
    $$("[data-size]").forEach((e) => (e.hidden = e.dataset.size !== size));
    swapK = null; $("sch-swap").hidden = true;
    if (n === 4 && src === "blank" && !editing) toggleEdit(true);
    if (n !== 4 && editing) toggleEdit(false);
    refresh();
  }
  $$("[data-step],[data-go]").forEach((b) => b.addEventListener("click", () => {
    go(+(b.dataset.step || b.dataset.go));
    if (b.dataset.go) root.querySelector(".sch-steps").scrollIntoView({ block: "nearest", behavior: "smooth" });
  }));
  function paintParts() {
    const data = src === "day" ? dayData : regionData, el = $("sch-parts");
    if (!data || src === "import") { el.innerHTML = ""; return; }
    const keys = Object.keys(data.parts);
    if (!keys.includes(part)) part = keys[0];
    el.innerHTML = keys.map((k) => `<button type="button" data-part="${k}" aria-pressed="${k === part}">${T.parts[k] || k}</button>`).join("");
  }
  $("sch-parts").addEventListener("click", (e) => {
    const b = e.target.closest("[data-part]");
    if (!b) return;
    part = b.dataset.part; paintParts(); build();
  });
  function setSrc(v) {
    src = v; over = {}; reps = 1; only = null; hist = [];
    $$("[data-src]").forEach((x) => x.setAttribute("aria-pressed", String(x.dataset.src === v)));
    $$("[data-for]").forEach((e) => (e.hidden = !e.dataset.for.split(" ").includes(v)));
    paintReps();
    if (v === "region" && !regionData) return loadRegion($("sch-region").value);
    if (v === "photo" && !img) $("sch-file").click();
    paintParts(); build();
  }
  $$("[data-src]").forEach((b) => (b.onclick = () => setSrc(b.dataset.src)));
  function loadRegion(slug) {
    if (cache[slug]) { regionData = cache[slug]; paintParts(); return build(); }
    fetch(root.dataset.regionUrl.replace("SLUG", slug)).then((r) => r.json()).then((d) => {
      cache[slug] = d; regionData = d; paintParts(); build();
    });
  }
  $("sch-region").onchange = (e) => { over = {}; loadRegion(e.target.value); };

  // фото й кадрування
  const ccv = $("sch-cropcv"), cg = ccv.getContext("2d");
  function drawCrop() {
    if (!img) return;
    const w = Math.min(ccv.parentElement.clientWidth || 340, 340), h = Math.round((w * img.height) / img.width);
    ccv.width = w; ccv.height = h;
    cg.drawImage(img, 0, 0, w, h);
    const c = crop || { x: 0, y: 0, w: 1, h: 1 };
    cg.fillStyle = "rgba(0,0,0,.55)";
    cg.beginPath(); cg.rect(0, 0, w, h); cg.rect(c.x * w, c.y * h, c.w * w, c.h * h); cg.fill("evenodd");
    cg.strokeStyle = "#fff"; cg.setLineDash([5, 4]); cg.strokeRect(c.x * w + 0.5, c.y * h + 0.5, c.w * w - 1, c.h * h - 1); cg.setLineDash([]);
  }
  let cropStart = null;
  const rel = (e) => { const r = ccv.getBoundingClientRect(); return [clamp01((e.clientX - r.left) / r.width), clamp01((e.clientY - r.top) / r.height)]; };
  const clamp01 = (v) => Math.max(0, Math.min(1, v));
  ccv.addEventListener("pointerdown", (e) => { cropStart = rel(e); ccv.setPointerCapture(e.pointerId); });
  ccv.addEventListener("pointermove", (e) => {
    if (!cropStart) return;
    const [x, y] = rel(e);
    crop = { x: Math.min(x, cropStart[0]), y: Math.min(y, cropStart[1]), w: Math.abs(x - cropStart[0]), h: Math.abs(y - cropStart[1]) };
    drawCrop();
  });
  ccv.addEventListener("pointerup", () => {
    cropStart = null;
    if (crop && (crop.w < 0.03 || crop.h < 0.03)) crop = null;
    drawCrop(); build();
  });
  function setFile(f) {
    if (!f || !f.type.startsWith("image/")) return;
    const im = new Image();
    im.onload = () => { img = im; crop = null; $("sch-crop").hidden = false; drawCrop(); if (src !== "photo") setSrc("photo"); else build(); };
    const rd = new FileReader();
    rd.onload = () => (im.src = rd.result);
    rd.readAsDataURL(f);
  }
  $("sch-file").onchange = (e) => setFile(e.target.files[0]);
  const drop = root.querySelector(".sch-drop");
  drop.addEventListener("dragover", (e) => e.preventDefault());
  drop.addEventListener("drop", (e) => { e.preventDefault(); setFile(e.dataTransfer.files[0]); });

  // розмір
  $("sch-fabric").innerHTML = FABS.map((f, i) => `<button type="button" data-fab="${i}" aria-pressed="${i === fab}">${f[0]}</button>`).join("");
  $("sch-fabric").onclick = (e) => {
    const b = e.target.closest("[data-fab]");
    if (!b) return;
    fab = +b.dataset.fab;
    $("sch-fabric").querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    refresh();
  };
  function paintReps() {
    $("sch-reps").innerHTML = [1, 2, 3, 4].map((n) => `<button type="button" data-rep="${n}" aria-pressed="${n === reps}">${n}×</button>`).join("");
  }
  $("sch-reps").onclick = (e) => {
    const b = e.target.closest("[data-rep]");
    if (!b) return;
    reps = +b.dataset.rep; paintReps(); build();
  };
  let tmr = 0;
  const later = (fn) => { clearTimeout(tmr); tmr = setTimeout(fn, 120); };
  $("sch-pw").oninput = () => { $("sch-pwv").textContent = $("sch-pw").value; later(build); };
  $("sch-nc").oninput = () => { $("sch-ncv").textContent = $("sch-nc").value; later(build); };
  $("sch-bw").onchange = $("sch-bh").onchange = build;
  $("sch-nobg").onchange = $("sch-clean").onchange = build;
  $("sch-margin").oninput = stats;

  // палітри DMC
  function makePal(el, fn, filter) {
    const q = (filter || "").trim().toLowerCase();
    el.innerHTML = "";
    DMC.forEach((d, i) => {
      if (q && !d[0].toLowerCase().startsWith(q) && !d[1].toLowerCase().includes(q)) return;
      const b = document.createElement("button");
      b.type = "button"; b.style.background = d[2]; b.title = `DMC ${d[0]} ${d[1]}`;
      b.setAttribute("aria-label", b.title);
      b.setAttribute("aria-pressed", String(el.id === "sch-pen" && i === cur));
      b.onclick = () => { fn(i); el.querySelectorAll("button").forEach((x) => x.setAttribute("aria-pressed", String(x === b))); };
      el.appendChild(b);
    });
  }
  const swapTo = (i) => { if (swapK === null) return; const di = S.colors[swapK]; swapK = null; $("sch-swap").hidden = true; hist.push(snap()); setOver(di, i); };
  $("sch-find").oninput = (e) => makePal($("sch-pal"), swapTo, e.target.value);

  // перегляд
  $$("[data-mode]").forEach((b) => (b.onclick = () => {
    mode = b.dataset.mode;
    $$("[data-mode]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    draw();
  }));
  $("sch-zin").onclick = () => { cs = Math.min(34, cs + 3); draw(); };
  $("sch-zout").onclick = () => { cs = Math.max(4, cs - 3); draw(); };

  // редактор
  function toggleEdit(on) {
    editing = on;
    cv.style.touchAction = on ? "none" : "";
    $("sch-tools").hidden = !on;
    $("sch-edit").textContent = on ? t("editStop") : t("editStart");
    draw();
  }
  $("sch-edit").onclick = () => toggleEdit(!editing);
  $$("[data-tool]").forEach((b) => (b.onclick = () => {
    tool = b.dataset.tool;
    $$("[data-tool]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
  }));
  $$("[data-mir]").forEach((b) => (b.onclick = () => {
    mir[b.dataset.mir] = !mir[b.dataset.mir];
    b.setAttribute("aria-pressed", String(mir[b.dataset.mir]));
    draw();
  }));
  const snap = () => JSON.stringify({ S, over });
  $("sch-undo").onclick = () => {
    if (!hist.length) return;
    const o = JSON.parse(hist.pop());
    S = o.S; over = o.over; loadDone(); refresh();
  };
  const cellAt = (e) => { const r = cv.getBoundingClientRect(); return [Math.floor((e.clientY - r.top - M) / cs), Math.floor((e.clientX - r.left - M) / cs)]; };
  const inside = (r, c) => r >= 0 && c >= 0 && r < S.h && c < S.w;
  function ci() { let i = S.colors.indexOf(cur); if (i < 0) { S.colors.push(cur); i = S.colors.length - 1; } return i; }
  function paint(r, c) {
    if (!inside(r, c)) return;
    const k = tool === "erase" ? null : ci(), p = [[r, c]];
    if (mir.x) p.push([r, S.w - 1 - c]);
    if (mir.y) p.push([S.h - 1 - r, c]);
    if (mir.x && mir.y) p.push([S.h - 1 - r, S.w - 1 - c]);
    p.forEach(([a, b]) => (S.grid[a][b] = k));
  }
  function flood(r, c) {
    const i = ci(), from = S.grid[r][c];
    if (from === i) return;
    const st = [[r, c]];
    while (st.length) {
      const [a, b] = st.pop();
      if (!inside(a, b) || S.grid[a][b] !== from) continue;
      S.grid[a][b] = i;
      st.push([a + 1, b], [a - 1, b], [a, b + 1], [a, b - 1]);
    }
  }
  let down = false;
  cv.addEventListener("pointerdown", (e) => {
    const [r, c] = cellAt(e);
    if (editing) {
      hist.push(snap());
      if (hist.length > 50) hist.shift();
      if (tool === "fill") { if (inside(r, c)) flood(r, c); loadDone(); refresh(); return; }
      down = true; last = [r, c]; cv.setPointerCapture(e.pointerId); paint(r, c); draw(); return;
    }
    if (step === 4 && mode !== "real" && inside(r, c) && S.grid[r][c] !== null) {
      const i = r * S.w + c;
      if (done.has(i)) done.delete(i); else done.add(i);
      saveDone(); draw(); progress();
    }
  });
  let last = null;
  // лінія між подіями, щоб швидкий рух не лишав пропусків
  function stroke(r, c) {
    const [r0, c0] = last || [r, c], n = Math.max(Math.abs(r - r0), Math.abs(c - c0), 1);
    for (let i = 1; i <= n; i++) paint(Math.round(r0 + ((r - r0) * i) / n), Math.round(c0 + ((c - c0) * i) / n));
    last = [r, c];
  }
  cv.addEventListener("pointermove", (e) => { if (!down) return; const [r, c] = cellAt(e); stroke(r, c); draw(); });
  cv.addEventListener("pointerup", () => { if (down) { down = false; loadDone(); refresh(); } });

  // файли
  function title() {
    if (src === "photo") return t("pdfTitle");
    if (src === "import") return imported.title || t("pdfTitle");
    if (src === "blank") return t("pdfTitle");
    const d = src === "day" ? dayData : regionData;
    return `${d.region} · ${T.parts[part] || ""}`;
  }
  function slugName() {
    const d = src === "day" ? dayData : regionData;
    return "vyshyvankadaily-schema" + (d && src !== "photo" && src !== "blank" && src !== "import" ? "-" + d.slug + "-" + part : "");
  }
  function save(blob, name) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
  }
  $("sch-png").onclick = () => {
    const s = 16, w = M + S.w * s + 16, h = M + S.h * s + 16, c = document.createElement("canvas");
    c.width = w; c.height = h;
    renderChart(c.getContext("2d"), { x0: M, y0: M, cs: s, c0: 0, r0: 0, cols: S.w, rows: S.h, mode: mode === "real" ? "real" : "mix", dim: null, w, h });
    c.toBlob((b) => save(b, slugName() + ".png"), "image/png");
  };

  // PDF: сторінки малюються на canvas (200 dpi) і пакуються як JPEG
  const PW = 1654, PH = 2339, MG = 94;
  const SERIF = '"VD Serif","PT Serif",Georgia,serif', HEAD = 'Unbounded,"VD Sans",system-ui,sans-serif';
  function page() {
    const c = document.createElement("canvas");
    c.width = PW; c.height = PH;
    const x = c.getContext("2d");
    x.fillStyle = "#fff"; x.fillRect(0, 0, PW, PH);
    return [c, x];
  }
  function footer(x, n, total) {
    x.fillStyle = "#777"; x.font = `22px ${SERIF}`; x.textBaseline = "alphabetic";
    x.textAlign = "left"; x.fillText(t("site"), MG, PH - 50);
    x.textAlign = "right"; x.fillText(`${n} / ${total}`, PW - MG, PH - 50);
  }
  function wrap(x, text, X, Y, maxW, lh) {
    let line = "";
    for (const w of text.split(" ")) {
      const test = line ? line + " " + w : w;
      if (x.measureText(test).width > maxW && line) { x.fillText(line, X, Y); Y += lh; line = w; } else line = test;
    }
    if (line) x.fillText(line, X, Y);
    return Y + lh;
  }
  function coverPage(bw) {
    const [c, x] = page();
    x.fillStyle = "#C23B2E"; x.fillRect(0, 0, PW, 16);
    x.textBaseline = "alphabetic"; x.textAlign = "left";
    x.fillStyle = "#C23B2E"; x.font = `600 24px ${HEAD}`; x.fillText("VYSHYVANKADAILY", MG, MG + 10);
    x.fillStyle = "#1C1815"; x.font = `700 52px ${HEAD}`;
    let y = wrap(x, title(), MG, MG + 90, PW - 2 * MG, 64);
    x.font = `28px ${SERIF}`; x.fillStyle = "#555";
    x.fillText(`${S.w} × ${S.h} · ${t("colors")}: ${counts().filter(Boolean).length} · ${F()[0]}`, MG, y + 4);
    y += 40;
    // прев'ю
    const maxW = PW - 2 * MG, maxH = 980, s = Math.max(2, Math.min(24, Math.floor(Math.min((maxW - 60) / S.w, (maxH - 60) / S.h))));
    const pw = S.w * s + 60, ph = S.h * s + 60, pc = document.createElement("canvas");
    pc.width = pw; pc.height = ph;
    renderChart(pc.getContext("2d"), { x0: 30, y0: 30, cs: s, c0: 0, r0: 0, cols: S.w, rows: S.h, mode: bw ? "sym" : "real", dim: null, w: pw, h: ph, label: 0.01 });
    x.drawImage(pc, MG + (maxW - pw) / 2, y);
    y += ph + 50;
    // матеріали
    x.fillStyle = "#1C1815"; x.font = `700 30px ${HEAD}`; x.fillText(t("materials"), MG, y); y += 46;
    x.font = `28px ${SERIF}`;
    for (const [a, b] of materials()) {
      x.fillStyle = "#555"; x.textAlign = "left"; x.fillText(a, MG, y);
      x.fillStyle = "#1C1815"; x.textAlign = "right"; x.fillText(b, PW - MG, y);
      x.strokeStyle = "#e5ded3"; x.lineWidth = 2; x.beginPath(); x.moveTo(MG, y + 14); x.lineTo(PW - MG, y + 14); x.stroke();
      y += 50;
    }
    // карта сторінок
    const nx = Math.ceil(S.w / PER_C), ny = Math.ceil(S.h / PER_R);
    if (nx * ny > 1 && y < PH - 400) {
      y += 30; x.textAlign = "left"; x.fillStyle = "#1C1815"; x.font = `700 30px ${HEAD}`; x.fillText(t("map"), MG, y); y += 30;
      const cell = Math.min(110, (PH - 200 - y) / ny, (PW - 2 * MG) / nx);
      let n = 3 + Math.ceil(nonEmpty() / 26) - 1;
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
        x.strokeStyle = "#1C1815"; x.lineWidth = 2; x.strokeRect(MG + i * cell, y + j * cell, cell, cell);
        x.font = `600 ${Math.round(cell * 0.32)}px ${HEAD}`; x.textAlign = "center"; x.textBaseline = "middle";
        x.fillText(String(n++), MG + i * cell + cell / 2, y + j * cell + cell / 2);
      }
      x.textBaseline = "alphabetic";
    }
    x.textAlign = "left"; x.fillStyle = "#777"; x.font = `22px ${SERIF}`;
    wrap(x, t("disclaimer") + " " + t("credit"), MG, PH - 130, PW - 2 * MG, 30);
    return c;
  }
  const nonEmpty = () => counts().filter(Boolean).length;
  function legendPages(bw) {
    const n = counts(), rows = S.colors.map((di, k) => [di, k]).filter(([, k]) => n[k]), out = [], per = 26;
    for (let p = 0; p < Math.max(1, Math.ceil(rows.length / per)); p++) {
      const [c, x] = page();
      x.textBaseline = "alphabetic"; x.textAlign = "left";
      x.fillStyle = "#1C1815"; x.font = `700 40px ${HEAD}`; x.fillText(t("legend"), MG, MG + 30);
      x.font = `22px ${SERIF}`; x.fillStyle = "#777";
      const head = [t("symbol"), "DMC", t("name"), t("stitchesTotal"), t("skeinsHead")];
      const X = [MG, MG + 120, MG + 290, PW - MG - 300, PW - MG];
      head.forEach((h, i) => { x.textAlign = i >= 3 ? "right" : "left"; x.fillText(h, X[i] + (i === 3 ? 60 : 0), MG + 100); });
      let y = MG + 130;
      for (const [di, k] of rows.slice(p * per, p * per + per)) {
        const d = DMC[di];
        x.fillStyle = bw ? "#fff" : d[2]; x.fillRect(MG, y, 64, 64);
        x.strokeStyle = "#999"; x.lineWidth = 2; x.strokeRect(MG, y, 64, 64);
        x.fillStyle = bw ? "#111" : lum(d[2]) < 0.5 ? "#fff" : "#111";
        x.font = `40px system-ui,"Segoe UI Symbol",sans-serif`; x.textAlign = "center"; x.textBaseline = "middle";
        x.fillText(SYMS[k % SYMS.length], MG + 32, y + 33);
        x.textBaseline = "middle"; x.textAlign = "left"; x.fillStyle = "#1C1815";
        x.font = `700 30px ${HEAD}`; x.fillText(d[0], X[1], y + 32);
        x.font = `28px ${SERIF}`; x.fillText(d[1], X[2], y + 32);
        x.textAlign = "right"; x.fillText(String(n[k]), X[3] + 60, y + 32); x.fillText(skeins(n[k]), X[4], y + 32);
        y += 76;
      }
      x.textAlign = "left"; x.textBaseline = "alphabetic"; x.fillStyle = "#777"; x.font = `22px ${SERIF}`;
      wrap(x, t("skeinNote"), MG, PH - 130, PW - 2 * MG, 30);
      out.push(c);
    }
    return out;
  }
  function chartPages(bw) {
    const out = [], s = 26, nx = Math.ceil(S.w / PER_C), ny = Math.ceil(S.h / PER_R);
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      const [c, x] = page(), c0 = i * PER_C, r0 = j * PER_R, cols = Math.min(PER_C, S.w - c0), rows = Math.min(PER_R, S.h - r0);
      x.textBaseline = "alphabetic"; x.textAlign = "left"; x.fillStyle = "#1C1815"; x.font = `600 26px ${HEAD}`;
      x.fillText(`${title()}`, MG, MG);
      x.fillStyle = "#555"; x.font = `24px ${SERIF}`;
      x.fillText(t("pageRange", { c1: c0 + 1, c2: c0 + cols, r1: r0 + 1, r2: r0 + rows }), MG, MG + 36);
      const y0 = MG + 110, x0 = MG + 50;
      x.save();
      renderChart(x, { x0, y0, cs: s, c0, r0, cols, rows, mode: bw ? "sym" : "mix", dim: null, w: 0, h: 0, label: 20 });
      x.restore();
      out.push(c);
    }
    return out;
  }
  const jpeg = (c) => new Promise((ok) => c.toBlob((b) => b.arrayBuffer().then((a) => ok(new Uint8Array(a))), "image/jpeg", 0.9));
  function pdf(images) {
    const enc = new TextEncoder(), parts = [], offs = [];
    let len = 0;
    const put = (v) => { const b = typeof v === "string" ? enc.encode(v) : v; parts.push(b); len += b.length; };
    const obj = (n, body) => { offs[n] = len; put(`${n} 0 obj\n`); body(); put("\nendobj\n"); };
    put("%PDF-1.4\n%\xE2\xE3\xCF\xD3\n");
    const N = images.length, kids = images.map((_, i) => `${3 + i * 3} 0 R`).join(" ");
    obj(1, () => put("<< /Type /Catalog /Pages 2 0 R >>"));
    obj(2, () => put(`<< /Type /Pages /Kids [${kids}] /Count ${N} >>`));
    images.forEach((im, i) => {
      const p = 3 + i * 3, cs1 = `q 595.28 0 0 841.89 0 0 cm /I${i} Do Q`;
      obj(p, () => put(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /XObject << /I${i} ${p + 2} 0 R >> >> /Contents ${p + 1} 0 R >>`));
      obj(p + 1, () => put(`<< /Length ${cs1.length} >>\nstream\n${cs1}\nendstream`));
      obj(p + 2, () => {
        put(`<< /Type /XObject /Subtype /Image /Width ${PW} /Height ${PH} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${im.length} >>\nstream\n`);
        put(im); put("\nendstream");
      });
    });
    const total = 3 + N * 3, xref = len;
    put(`xref\n0 ${total}\n0000000000 65535 f \n`);
    for (let n = 1; n < total; n++) put(String(offs[n]).padStart(10, "0") + " 00000 n \n");
    put(`trailer\n<< /Size ${total} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF`);
    return new Blob(parts, { type: "application/pdf" });
  }
  $("sch-pdf").onclick = async () => {
    const btn = $("sch-pdf"), label = btn.textContent;
    if (!counts().some(Boolean)) return;
    btn.disabled = true; btn.textContent = t("pdfBusy");
    try {
      if (document.fonts) await document.fonts.ready;
      const bw = $("sch-bw-pdf").checked;
      const pages = [coverPage(bw), ...legendPages(bw), ...chartPages(bw)];
      const imgs = [];
      for (const [i, c] of pages.entries()) { footer(c.getContext("2d"), i + 1, pages.length); imgs.push(await jpeg(c)); }
      save(pdf(imgs), slugName() + ".pdf");
    } finally { btn.disabled = false; btn.textContent = label; }
  };

  // старт
  fetch(root.dataset.dmc).then((r) => r.json()).then((rows) => {
    DMC = rows;
    rgbCache = DMC.map((d) => hexRGB(d[2]));
    cur = Math.max(0, DMC.findIndex((d) => d[0] === "321"));
    makePal($("sch-pal"), swapTo);
    makePal($("sch-pen"), (i) => (cur = i));
    paintReps();
    if (imported) $("sch-import").textContent = imported.title;
    setSrc(src);
    go(imported ? 2 : 1);
  });
  window.addEventListener("resize", () => later(() => { fit(); draw(); }));
})();
