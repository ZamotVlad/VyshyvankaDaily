// Календар: перегляд місяця зблизька
(() => {
  const $ = (id) => document.getElementById(id);
  const links = [...$("cl-list").querySelectorAll("a")], dg = $("cl-d");
  let now = 0;

  function show(i) {
    now = (i + links.length) % links.length;
    const a = links[now];
    $("cl-name").textContent = a.dataset.title;
    $("cl-find").textContent = a.dataset.find;
    $("cl-img").src = a.dataset.big;
    $("cl-img").alt = a.querySelector("img").alt;
    $("cl-dl").href = a.href;
    $("cl-dl").download = a.pathname.split("/").pop().replace(/\.[0-9a-f]{12}(?=\.jpg$)/, "");
  }
  $("cl-list").addEventListener("click", (e) => {
    const a = e.target.closest("a");
    if (!a || !dg.showModal || e.ctrlKey || e.metaKey) return;
    e.preventDefault(); show(+a.dataset.i); dg.showModal();
  });
  $("cl-prev").addEventListener("click", () => show(now - 1));
  $("cl-next").addEventListener("click", () => show(now + 1));
  $("cl-x").addEventListener("click", () => dg.close());
  dg.addEventListener("click", (e) => { if (e.target === dg) dg.close(); });
  dg.addEventListener("keydown", (e) => { if (e.key === "ArrowLeft") show(now - 1); else if (e.key === "ArrowRight") show(now + 1); });
})();
