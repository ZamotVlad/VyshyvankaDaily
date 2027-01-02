(function () {
  "use strict";
  var root = document.getElementById("st");
  var source = document.getElementById("st-init");
  if (!root || !source) return;
  var init = JSON.parse(source.textContent);
  var items = init.items;
  var t = init.t;
  var NS = "http://www.w3.org/2000/svg";
  var all = function (s) { return Array.prototype.slice.call(root.querySelectorAll(s)); };
  var byId = function (id) { return document.getElementById(id); };
  var hits = all(".st-hit");
  var dots = all(".st-dot");
  var chips = all(".st-chips a");
  var cards = all("article.st-card");
  var tabs = all(".st-tabs button");
  var nav = root.querySelector(".st-nav");
  var holes = byId("st-holes");
  var lines = byId("st-lines");
  var bar = byId("st-bar");
  var tag = byId("st-tag");
  var mode = "look";
  var current = -1;
  var queue = [];
  var misses = 0;
  var locked = false;
  var timer = 0;

  function path(parent, i, cls, fill) {
    var el = document.createElementNS(NS, "path");
    el.setAttribute("d", hits[i].getAttribute("d"));
    el.setAttribute("fill-rule", "evenodd");
    if (cls) el.setAttribute("class", cls);
    if (fill) el.setAttribute("fill", fill);
    parent.appendChild(el);
  }

  function light(list, outline) {
    holes.textContent = "";
    lines.textContent = "";
    list.forEach(function (i) { path(holes, i, null, "#000"); });
    if (outline >= 0) path(lines, outline, "st-stitch");
    root.classList.toggle("st-lit", list.length > 0);
  }

  function mark(i) {
    [dots, chips].forEach(function (group) {
      group.forEach(function (el, k) { el.setAttribute("aria-current", k === i ? "true" : "false"); });
    });
  }

  function only(card) {
    all(".st-card").forEach(function (el) { el.classList.toggle("is-on", el === card); });
  }

  function range(n) {
    return items.slice(0, n).map(function (_, k) { return k; });
  }

  function show(i) {
    var dress = mode === "dress";
    current = i;
    only(cards[i]);
    mark(i);
    light(dress ? range(i + 1) : [i], i);
    chips.forEach(function (el, k) { el.classList.toggle("st-done", dress && k < i); });
    bar.style.width = ((i + 1) / items.length) * 100 + "%";
    tag.textContent = items[i].name;
    cards[i].querySelector(".st-num__word").textContent = dress ? t.step : t.item;
    var row = chips[i].parentNode;
    row.scrollTo({ left: chips[i].offsetLeft - row.offsetLeft - 40, behavior: "smooth" });
    nav.hidden = false;
    byId("st-prev").textContent = t.prev;
    byId("st-next").textContent = dress && i === items.length - 1 ? t.toquiz : t.next;
  }

  function intro() {
    current = -1;
    only(byId("st-intro"));
    mark(-1);
    light([], -1);
    chips.forEach(function (el) { el.classList.remove("st-done"); });
    tag.textContent = "";
    nav.hidden = true;
  }

  function ask() {
    var answered = items.length - queue.length;
    var solved = range(items.length).filter(function (k) { return queue.indexOf(k) < 0; });
    var over = !queue.length;
    locked = false;
    light(solved, -1);
    root.classList.add("st-lit");
    mark(-1);
    bar.style.width = (answered / items.length) * 100 + "%";
    byId("st-qn").textContent = over ? t.done : t.q + " " + (answered + 1) + " " + t.of + " " + items.length;
    byId("st-qt").textContent = over ? items.length + " " + t.of + " " + items.length : items[queue[0]].question;
    byId("st-qp").textContent = over ? (misses ? t.miss + ": " + misses + "." : t.nomiss) : t.tap;
    byId("st-fb").textContent = "";
    byId("st-end").hidden = !over;
    tag.textContent = !over && items[queue[0]].question.length < 34 ? items[queue[0]].question : "";
  }

  function answer(i) {
    if (!queue.length || locked) return;
    var fb = byId("st-fb");
    var name = items[i].name.toLowerCase();
    if (i === queue[0]) {
      locked = true;
      queue.shift();
      light(range(items.length).filter(function (k) { return queue.indexOf(k) < 0; }), i);
      fb.className = "st-fb st-ok";
      fb.textContent = t.right + ": " + name + ".";
      timer = setTimeout(ask, 1000);
    } else if (queue.indexOf(i) >= 0) {
      misses += 1;
      fb.className = "st-fb st-no";
      fb.textContent = t.wrong + ": " + name + ". " + t.again;
    }
  }

  function setMode(next) {
    clearTimeout(timer);
    mode = next;
    tabs.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.m === next ? "true" : "false"); });
    root.classList.toggle("st-quizzing", next === "quiz");
    root.classList.toggle("st-dressing", next === "dress");
    if (next === "quiz") {
      queue = range(items.length);
      for (var i = queue.length - 1; i > 0; i--) {
        var j = Math.floor(Math.random() * (i + 1));
        var swap = queue[i];
        queue[i] = queue[j];
        queue[j] = swap;
      }
      misses = 0;
      current = -1;
      only(byId("st-quiz"));
      nav.hidden = true;
      ask();
    } else if (next === "dress") {
      show(0);
    } else {
      intro();
    }
  }

  function index(id) {
    for (var k = 0; k < items.length; k++) if (items[k].id === id) return k;
    return -1;
  }

  function pick(i) {
    if (mode === "quiz") answer(i);
    else show(i);
  }

  function step(by) {
    if (mode === "quiz" || current < 0) return;
    if (by > 0 && mode === "dress" && current === items.length - 1) setMode("quiz");
    else show((current + by + items.length) % items.length);
  }

  hits.forEach(function (el, i) { el.addEventListener("click", function () { pick(i); }); });
  [dots, chips].forEach(function (group) {
    group.forEach(function (el, i) {
      el.addEventListener("click", function (e) { e.preventDefault(); pick(i); });
    });
  });
  tabs.forEach(function (b) { b.addEventListener("click", function () { setMode(b.dataset.m); }); });
  all("[data-go]").forEach(function (b) { b.addEventListener("click", function () { setMode(b.dataset.go); }); });
  Array.prototype.forEach.call(document.querySelectorAll("[data-jump]"), function (el) {
    el.addEventListener("click", function (e) {
      e.preventDefault();
      if (mode === "quiz") setMode("look");
      show(index(el.hash.slice(1)));
      root.scrollIntoView();
    });
  });
  byId("st-prev").addEventListener("click", function () { step(-1); });
  byId("st-next").addEventListener("click", function () { step(1); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "ArrowRight") step(1);
    if (e.key === "ArrowLeft") step(-1);
  });

  var start = index(location.hash.slice(1));
  if (start >= 0) show(start);
  else intro();
})();
