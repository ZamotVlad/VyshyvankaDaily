// Бібліотека узорів: кольори, фільтри, PNG, передача в «Схеми»
(() => {
  const $ = (id) => document.getElementById(id);
  const I = JSON.parse($("uz-init").textContent), T = I.t;
  const LINEN = "#F4EFE6", DARK = "#A4957F";
  const st = { slug: null, view: "motif", look: "x", pal: "red" };
  const all = (s) => document.querySelectorAll(s);
  const press = (attr, v) => all(`[data-${attr}]`).forEach((b) => b.setAttribute("aria-pressed", b.dataset[attr] === v));
  const shade = (h, f) => "rgb(" + [1, 3, 5].map((i) => Math.round(parseInt(h.slice(i, i + 2), 16) * f)).join() + ")";
  const bgOf = (pal) => (pal === "white" ? DARK : LINEN);

  // Готова смуга не повторюється ще раз, фон складається з рядів
  function layout(slug, view) {
    const g = I.patterns[slug].grid, w = g[0].length, h = g.length, strip = w / h > 3;
    if (view === "motif" || (view === "band" && strip)) return g;
    const gap = Math.max(2, Math.round(Math.min(w, h) / 7));
    const nx = strip ? 2 : view === "band" ? 4 : Math.max(3, Math.min(8, Math.round(100 / (w + gap))));
    const line = (r) => Array(nx).fill(r).join(".".repeat(gap));
    const band = g.map(line);
    if (view === "band") return band;
    const W = band[0].length, ny = Math.max(2, Math.round((W * 0.75) / (h + gap))), out = [];
    const half = Math.floor((w + gap) / 2);
    for (let y = 0; y < ny; y++) {
      if (y) for (let i = 0; i < gap; i++) out.push(".".repeat(W));
      band.forEach((r) => out.push(y % 2 && !strip ? (r + ".".repeat(gap)).slice(half) + r.slice(0, half - gap) : r));
    }
    return out;
  }

  function draw(cv, grid, palKey, look, bg, side) {
    const pal = I.palettes[palKey], w = grid[0].length, h = grid.length, pad = 2;
    const s = Math.max(4, Math.floor(side / (Math.max(w, h) + pad * 2)));
    cv.width = (w + pad * 2) * s; cv.height = (h + pad * 2) * s;
    const x = cv.getContext("2d");
    if (bg) { x.fillStyle = bg; x.fillRect(0, 0, cv.width, cv.height); }
    if (look === "cells") {
      grid.forEach((r, j) => [...r].forEach((k, i) => { if (k !== ".") { x.fillStyle = pal[k]; x.fillRect((i + pad) * s, (j + pad) * s, s, s); } }));
      for (const [n, vert] of [[w, 1], [h, 0]]) for (let i = 0; i <= n; i++) {
        const t = i % 10 === 0 || i === n ? Math.max(2, s / 9) : 1, p = (i + pad) * s - t / 2;
        x.fillStyle = i % 10 === 0 || i === n ? "#3a322d" : "rgba(58,50,45,.4)";
        if (vert) x.fillRect(p, pad * s, t, h * s); else x.fillRect(pad * s, p, w * s, t);
      }
      return;
    }
    x.lineCap = "round"; x.lineWidth = s * 0.31;
    const a = s * 0.17, b = s * 0.83, dark = pal.map((c) => shade(c, palKey === "white" ? 0.86 : 0.72));
    for (const top of [0, 1]) grid.forEach((r, j) => [...r].forEach((k, i) => {
      if (k === ".") return;
      const X = (i + pad) * s, Y = (j + pad) * s;
      x.strokeStyle = top ? pal[k] : dark[k]; x.beginPath();
      x.moveTo(X + (top ? a : b), Y + a); x.lineTo(X + (top ? b : a), Y + b); x.stroke();
    }));
  }

  function png(slug, view, look, pal, clear) {
    const cv = document.createElement("canvas");
    draw(cv, layout(slug, view), pal, look, clear ? null : look === "cells" && pal !== "white" ? "#fff" : bgOf(pal), 1600);
    cv.toBlob((b) => {
      const a = document.createElement("a");
      a.href = URL.createObjectURL(b);
      a.download = `vyshyvankadaily-${slug}${view === "motif" ? "" : "-" + view}.png`;
      document.body.append(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    }, "image/png");
  }

  // Картки: стандартний колір - готові картинки, решту малює браузер
  function thumb(li) {
    if (li.dataset.shown === st.pal) return;
    li.dataset.shown = st.pal;
    const img = li.querySelector("img"), orig = li.querySelector(".uz-a").getAttribute("href");
    if (st.pal === "red") { img.src = orig; return; }
    const g = I.patterns[li.id].grid, w = g[0].length, h = g.length, cv = document.createElement("canvas"), c2 = document.createElement("canvas");
    const strip = w / h > 3;
    draw(c2, g, st.pal, "x", null, strip ? 1400 : Math.max(w, h) < 13 ? 420 : 560);
    cv.width = cv.height = 600;
    const x = cv.getContext("2d"), k = strip ? (25 * (w + 4)) / c2.width : Math.min(1, 560 / Math.max(c2.width, c2.height));
    x.fillStyle = bgOf(st.pal); x.fillRect(0, 0, 600, 600);
    x.drawImage(c2, 300 - (c2.width * k) / 2, 300 - (c2.height * k) / 2, c2.width * k, c2.height * k);
    img.loading = "eager";
    img.src = cv.toDataURL("image/png");
  }
  const cards = [...all(".uz-c")];
  cards.forEach((c) => { c.dataset.shown = "red"; });
  let queue = [], busy = false;
  // по одній картці за крок, щоб сторінка не підвисала
  function step() {
    const c = queue.shift();
    if (!c) { busy = false; return; }
    thumb(c);
    setTimeout(step, 0);
  }
  function setPal(p) {
    st.pal = p; press("pal", p);
    const near = (c) => Math.abs(c.getBoundingClientRect().top - innerHeight / 2);
    queue = cards.map((c) => [c.hidden ? 1e9 : near(c), c]).sort((a, b) => a[0] - b[0]).map((x) => x[1]);
    if (!busy) { busy = true; step(); }
    if (st.slug) show();
  }

  const num = (v) => v.toFixed(1).replace(".", document.documentElement.lang === "en" ? "." : ",");
  function show() {
    const p = I.patterns[st.slug], g = p.grid, w = g[0].length, h = g.length, pal = I.palettes[st.pal];
    const count = {};
    g.join("").split("").forEach((k) => { if (k !== ".") { const n = I.threads[pal[k]].join(" "); (count[n] ||= [0, pal[k]])[0]++; } });
    draw($("uz-cv"), layout(st.slug, st.view), st.pal, st.look, null, 1000);
    $("uz-cv").setAttribute("aria-label", p.name);
    $("uz-cv").parentElement.classList.toggle("is-white", st.pal === "white");
    $("uz-name").textContent = p.name;
    $("uz-meta").textContent = `${w} × ${h} ${T.crosses}, ${p.level}. ${p.place[0].toUpperCase() + p.place.slice(1)}.`;
    const a = $("uz-sym"); a.hidden = !p.url; if (p.url) { a.href = p.url; a.textContent = p.meaning; }
    $("uz-size").textContent = [14, 16].map((n) => `${T.aida} ${n}: ${num((w * 2.54) / n)} × ${num((h * 2.54) / n)} ${T.cm}`).join(", ");
    $("uz-th").replaceChildren(...Object.entries(count).sort((x, y) => y[1][0] - x[1][0]).map(([n, [q, c]]) => {
      const li = document.createElement("li"), i = document.createElement("i"), em = document.createElement("em");
      i.style.background = c; em.textContent = `${q} ${T.st}`; li.title = n; li.append(i, n.split(" ")[0], em); return li;
    }));
    $("uz-msg").textContent = "";
    press("view", st.view); press("look", st.look); press("pal", st.pal);
  }
  const d = $("uz-d");
  function open(slug) {
    st.slug = slug; st.view = "motif"; st.look = "x"; show();
    if (!d.open) d.showModal();
    d.scrollTop = 0;
  }
  const close = () => d.close();
  d.addEventListener("close", () => { st.slug = null; if (location.hash) history.replaceState(null, "", location.pathname + location.search); });
  d.addEventListener("click", (e) => { if (e.target === d) close(); });
  $("uz-x").addEventListener("click", close);

  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-open],[data-png],[data-pal],[data-view],[data-look],[data-filter]");
    if (!b || e.ctrlKey || e.metaKey) return;
    const v = b.dataset;
    if (v.open) { e.preventDefault(); open(v.open); }
    else if (v.png) png(v.png, "motif", "x", st.pal, false);
    else if (v.pal) setPal(v.pal);
    else if (v.view) { st.view = v.view; show(); }
    else if (v.look) { st.look = v.look; show(); }
    else {
      press("filter", v.filter);
      cards.forEach((c) => { c.hidden = v.filter !== "all" && c.dataset.group !== v.filter && c.dataset.level !== v.filter; });
    }
  });
  $("uz-png").addEventListener("click", () => png(st.slug, st.view, st.look, st.pal, $("uz-nobg").checked));
  $("uz-scheme").addEventListener("click", () => {
    const grid = layout(st.slug, st.view).map((r) => [...r].map((k) => (k === "." ? -1 : +k)));
    try {
      sessionStorage.setItem("vd-scheme-import", JSON.stringify({ title: I.patterns[st.slug].name, palette: I.palettes[st.pal], grid }));
      location.href = I.schemes + "#import";
    } catch (_) { $("uz-msg").textContent = T.no_store; }
  });
  function fromHash() { const s = location.hash.slice(1); if (Object.hasOwn(I.patterns, s)) open(s); }
  addEventListener("hashchange", fromHash);
  fromHash();
})();
