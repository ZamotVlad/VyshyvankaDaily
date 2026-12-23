// Старовинні вишиванки: фільтри, перегляд зі збільшенням, порівняння
(() => {
  const $ = (id) => document.getElementById(id);
  const P = JSON.parse($("ph-init").textContent), wall = $("ph-wall"), dg = $("ph-d"), view = $("ph-view");
  const cells = [...wall.children];
  let color = "all", cur = 0, shown = P.map((_, i) => i);

  // Рядки однакової ширини без порожніх місць: ділимо фото так, щоб висоти рядків були близькі
  function layout() {
    const lis = [...wall.children].filter((li) => !li.hidden);
    lis.forEach((li) => { li.style.width = li.style.flex = ""; li.classList.remove("is-last"); });
    if (!lis.length) return;
    if (matchMedia("(max-width:575px)").matches) {
      if (lis.length % 2) lis[lis.length - 1].classList.add("is-last");
      return;
    }
    const W = wall.clientWidth, gap = 14, H = innerWidth < 861 ? 220 : 300;
    const r = lis.map((li) => { const p = P[li.dataset.i]; return p.sw / p.sh; });
    const height = (a, b) => (W - gap * (b - a - 1)) / r.slice(a, b).reduce((s, x) => s + x, 0);
    const best = [[0, 0]];
    for (let b = 1; b <= r.length; b++) {
      best[b] = [Infinity, 0];
      for (let a = Math.max(0, b - 8); a < b; a++) {
        const cost = best[a][0] + (Math.min(height(a, b), 900) / H - 1) ** 2;
        if (cost < best[b][0]) best[b] = [cost, a];
      }
    }
    for (let b = r.length; b > 0; b = best[b][1]) {
      const a = best[b][1], h = Math.min(height(a, b), H * 1.7);
      for (let i = a; i < b; i++) { lis[i].style.flex = "none"; lis[i].style.width = Math.floor(h * r[i] * 10) / 10 + "px"; }
    }
  }
  function filter() {
    const region = $("ph-region").value, old = $("ph-sort").value === "old";
    const order = cells.slice();
    if (old) order.sort((a, b) => (P[a.dataset.i].year || 9999) - (P[b.dataset.i].year || 9999));
    shown = [];
    order.forEach((li) => {
      const ok = (color === "all" || li.dataset.color === color) && (!region || li.dataset.region.split(" ").includes(region));
      li.hidden = !ok;
      if (ok) shown.push(+li.dataset.i);
      wall.append(li);
    });
    $("ph-n").textContent = shown.length;
    $("ph-empty").hidden = shown.length > 0;
    layout();
  }
  layout();
  let w = wall.clientWidth;
  addEventListener("resize", () => { if (wall.clientWidth !== w) { w = wall.clientWidth; layout(); } });
  document.querySelectorAll("button[data-color]").forEach((b) => b.addEventListener("click", () => {
    color = b.dataset.color;
    document.querySelectorAll("button[data-color]").forEach((x) => x.setAttribute("aria-pressed", x === b));
    filter();
  }));
  $("ph-region").addEventListener("change", filter);
  $("ph-sort").addEventListener("change", filter);

  function zoom(on, x = 0.5, y = 0.3) {
    view.classList.toggle("is-zoom", on);
    $("ph-zoom").textContent = $("ph-zoom").dataset[on ? "on" : "off"];
    if (on) { view.scrollLeft = (view.scrollWidth - view.clientWidth) * x; view.scrollTop = (view.scrollHeight - view.clientHeight) * y; }
  }
  function show(i) {
    const p = P[i]; cur = i; zoom(false);
    const img = $("ph-img");
    img.src = p.image; img.alt = p.alt; img.width = p.w; img.height = p.h;
    $("ph-name").textContent = p.name;
    $("ph-where").textContent = p.where;
    $("ph-look").textContent = p.look;
    $("ph-tech").textContent = p.tech; $("ph-tech").hidden = !p.tech;
    $("ph-museum").textContent = p.museum;
    $("ph-author").textContent = p.author;
    $("ph-lic").textContent = p.license_name; $("ph-lic").href = p.license_url;
    $("ph-source").href = p.source_url;
    $("ph-links").replaceChildren(...p.links.map(([url, label]) => Object.assign(document.createElement("a"), { href: url, textContent: label })));
  }
  const step = (n) => { const k = shown.indexOf(cur); show(shown[(k + n + shown.length) % shown.length]); };
  const open = (i) => { show(i); dg.showModal(); };
  wall.addEventListener("click", (e) => {
    const a = e.target.closest("[data-open]");
    if (!a || !dg.showModal) return;
    e.preventDefault(); open(+a.dataset.open);
  });
  view.addEventListener("click", (e) => {
    const r = $("ph-img").getBoundingClientRect();
    zoom(!view.classList.contains("is-zoom"), (e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
  });
  $("ph-zoom").addEventListener("click", () => zoom(!view.classList.contains("is-zoom")));
  $("ph-prev").addEventListener("click", () => step(-1));
  $("ph-next").addEventListener("click", () => step(1));
  $("ph-x").addEventListener("click", () => dg.close());
  dg.addEventListener("click", (e) => { if (e.target === dg) dg.close(); });
  dg.addEventListener("keydown", (e) => { if (e.key === "ArrowLeft") step(-1); else if (e.key === "ArrowRight") step(1); });

  document.querySelectorAll("select[data-side]").forEach((s) => s.addEventListener("change", () => {
    const p = P[s.value], f = s.closest("div").querySelector("figure"), img = f.querySelector("img");
    img.src = p.image; img.alt = p.alt; img.width = p.w; img.height = p.h;
    f.querySelector("b").textContent = p.where;
    f.querySelector("figcaption span").textContent = p.look;
  }));
})();
