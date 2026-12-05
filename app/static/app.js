/* North Pole Connect -- snow, live countdown, gentle auto-refresh */
(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---- snow ---- */
  function snow() {
    if (reduce) return;
    var box = document.createElement("div");
    box.className = "snow";
    box.setAttribute("aria-hidden", "true");
    var flakes = window.innerWidth < 820 ? 18 : 40;
    var glyphs = ["❄", "❅", "❆", "·"];
    for (var i = 0; i < flakes; i++) {
      var f = document.createElement("i");
      f.textContent = glyphs[(Math.random() * glyphs.length) | 0];
      f.style.left = (Math.random() * 100).toFixed(2) + "vw";
      f.style.fontSize = (6 + Math.random() * 15).toFixed(1) + "px";
      f.style.animationDuration = (9 + Math.random() * 16).toFixed(1) + "s";
      f.style.animationDelay = (-Math.random() * 20).toFixed(1) + "s";
      f.style.opacity = (0.35 + Math.random() * 0.5).toFixed(2);
      box.appendChild(f);
    }
    document.body.appendChild(box);
  }

  /* ---- live countdown ---- */
  function countdown() {
    var el = document.getElementById("cdown");
    if (!el) return;
    var target = new Date(el.dataset.target).getTime();
    var slots = {
      d: el.querySelector('[data-u="d"]'), h: el.querySelector('[data-u="h"]'),
      m: el.querySelector('[data-u="m"]'), s: el.querySelector('[data-u="s"]')
    };
    function pad(n) { return n < 10 ? "0" + n : "" + n; }
    function tick() {
      var left = Math.max(0, Math.floor((target - Date.now()) / 1000));
      if (slots.d) slots.d.textContent = Math.floor(left / 86400);
      if (slots.h) slots.h.textContent = pad(Math.floor(left % 86400 / 3600));
      if (slots.m) slots.m.textContent = pad(Math.floor(left % 3600 / 60));
      if (slots.s) slots.s.textContent = pad(left % 60);
    }
    tick();
    setInterval(tick, 1000);
  }

  /* ---- auto refresh, but never while someone is typing ---- */
  function autoRefresh(seconds) {
    if (!document.body.dataset.autorefresh) return;
    setInterval(function () {
      var a = document.activeElement;
      if (a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)) return;
      if (document.hidden) return;
      location.reload();
    }, seconds * 1000);
  }

  /* ---- picture-note tiles (pre-reader "write to Santa") ---- */
  function pictureTiles() {
    document.querySelectorAll("[data-picknote]").forEach(function (tile) {
      tile.addEventListener("click", function () {
        var form = tile.closest("form");
        form.querySelector('[name="body"]').value = tile.dataset.picknote;
        form.querySelectorAll("[data-picknote]").forEach(function (t) { t.classList.remove("on"); });
        tile.classList.add("on");
      });
    });
  }

  /* ---- live value readout next to range sliders ---- */
  function sliders() {
    document.querySelectorAll('input[type="range"][data-out]').forEach(function (r) {
      var out = document.getElementById(r.dataset.out);
      if (!out) return;
      var sync = function () { out.textContent = r.value + "%"; };
      r.addEventListener("input", sync); sync();
    });
  }

  /* the floating nav overlays the page, so reserve exactly its height */
  function deskSpace() {
    var desk = document.querySelector(".desk");
    if (!desk) return;
    var apply = function () {
      var h = desk.offsetHeight + 22;
      document.documentElement.style.setProperty("--desk-h", h + "px");
    };
    apply();
    window.addEventListener("resize", apply);
    if (window.ResizeObserver) new ResizeObserver(apply).observe(desk);
  }

  document.addEventListener("DOMContentLoaded", function () {
    snow(); countdown(); pictureTiles(); sliders(); deskSpace(); autoRefresh(300);
  });
})();
