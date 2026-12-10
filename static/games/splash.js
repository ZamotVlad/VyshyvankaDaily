// Заставка гри: знак вишивається від центру, потім назва; торкнись - пропустити
(() => {
  const el = document.querySelector("[data-game-splash]");
  if (!el) return;
  const hide = () => {
    el.classList.add("is-gone");
    setTimeout(() => el.remove(), 500);
  };
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return hide();
  el.querySelectorAll("rect").forEach((r) => {
    const d = Math.hypot(r.getAttribute("x") - 120, r.getAttribute("y") - 120) / 130;
    r.style.animationDelay = (d * 0.6).toFixed(2) + "s";
  });
  el.classList.add("is-run");
  el.addEventListener("click", hide);
  setTimeout(hide, 2300);
})();
