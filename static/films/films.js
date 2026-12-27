document.querySelectorAll(".fl-stage").forEach(function (stage) {
  var img = stage.querySelector("img");
  var play = stage.querySelector(".fl-play");
  var verb = play.querySelector("[data-verb]");
  var lines = stage.querySelectorAll(".fl-lines button");
  lines.forEach(function (line) {
    line.addEventListener("click", function () {
      lines.forEach(function (x) {
        x.setAttribute("aria-pressed", x === line);
      });
      img.srcset = line.dataset.srcset;
      img.src = line.dataset.src;
      img.alt = line.firstElementChild.textContent;
      verb.textContent = verb.dataset.from;
      play.querySelector(".vd-film__time").textContent = line.lastElementChild.textContent;
      play.dataset.start = line.dataset.sec;
      stage.querySelector(".fl-disc").hidden = true;
    });
  });
});
