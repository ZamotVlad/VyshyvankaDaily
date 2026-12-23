// Фони: фільтри, приміряння на ноутбук і телефон
(() => {
  const $ = (id) => document.getElementById(id);
  const G = JSON.parse($("fn-init").textContent), dg = $("fn-d");
  const cells = [...$("fn-gal").children];
  const st = { sec: "all", fmt: "any", i: 0 };
  let shown = G.map((_, i) => i);

  function filter() {
    shown = [];
    cells.forEach((li, i) => {
      const g = G[i], on = (st.sec === "all" || li.dataset.sec === st.sec) && (st.fmt === "any" || g[st.fmt]);
      li.hidden = !on;
      if (!on) return;
      shown.push(i);
      const key = st.fmt === "any" ? g.main : st.fmt, img = li.querySelector("img");
      if (li.classList.contains("fn-c--" + key)) return;
      li.className = "fn-c fn-c--" + key;
      li.querySelector("a").href = g[key].file;
      img.width = g[key].w; img.height = g[key].h; img.src = g[key].thumb;
    });
    $("fn-gal").classList.toggle("is-p", st.fmt === "p");
    $("fn-empty").hidden = shown.length > 0;
  }
  ["sec", "fmt"].forEach((k) => document.querySelectorAll(`button[data-${k}]`).forEach((b) => b.addEventListener("click", () => {
    st[k] = b.dataset[k];
    document.querySelectorAll(`button[data-${k}]`).forEach((x) => x.setAttribute("aria-pressed", x === b));
    filter();
  })));

  function show(i) {
    const g = G[i]; st.i = i;
    $("fn-name").textContent = g.name;
    $("fn-lap").hidden = $("fn-base").hidden = $("fn-ld").hidden = !g.d;
    $("fn-ph").hidden = $("fn-lp").hidden = !g.p;
    $("fn-dev").classList.toggle("is-p", !g.d);
    [["d", "fn-dd", "fn-ld"], ["p", "fn-dp", "fn-lp"]].forEach(([k, im, link]) => {
      if (!g[k]) return;
      $(im).src = g[k].thumb; $(im).alt = g.alt;
      $(link).href = g[k].file; $(link).download = g[k].name;
    });
  }
  const step = (n) => { const k = shown.indexOf(st.i); show(shown[(k + n + shown.length) % shown.length]); };
  $("fn-gal").addEventListener("click", (e) => {
    const a = e.target.closest("[data-open]");
    if (!a || !dg.showModal) return;
    e.preventDefault(); show(+a.dataset.open); dg.showModal();
  });
  $("fn-prev").addEventListener("click", () => step(-1));
  $("fn-fwd").addEventListener("click", () => step(1));
  $("fn-x").addEventListener("click", () => dg.close());
  dg.addEventListener("click", (e) => { if (e.target === dg) dg.close(); });
  dg.addEventListener("keydown", (e) => { if (e.key === "ArrowLeft") step(-1); else if (e.key === "ArrowRight") step(1); });

  const by = (s) => G.find((g) => g.slug === s);
  const H = [["leleka", "kit"], ["karpaty", "sorochka-chernivetska"], ["nytka", "pysanka"], ["mlyn", "leleky"], ["chervone", "sorochka-ternopilska"], ["lebedi", "vinok"], ["khata", "rozy"], ["zirka", "tserkva"]];
  let h = 0;
  $("fn-next").hidden = false;
  $("fn-next").addEventListener("click", () => {
    const [d, p] = H[++h % H.length];
    $("fn-hd").src = by(d).d.thumb; $("fn-hd").alt = by(d).alt;
    $("fn-hp").src = by(p).p.thumb; $("fn-hp").alt = by(p).alt;
  });
})();
