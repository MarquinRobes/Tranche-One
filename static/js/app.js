// Celestia Passage portal behaviours. External file only (CSP forbids inline scripts).
(function () {
  "use strict";
  var root = document.documentElement;

  // ---- theme
  var stored = null;
  try { stored = localStorage.getItem("celestia-theme"); } catch (e) {}
  var dark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  root.dataset.theme = stored || (dark ? "dark" : "light");
  function syncIcons() {
    var isDark = root.dataset.theme === "dark";
    var moon = document.querySelector(".i-moon"), sun = document.querySelector(".i-sun");
    if (moon) moon.hidden = isDark;
    if (sun) sun.hidden = !isDark;
  }

  document.addEventListener("DOMContentLoaded", function () {
    syncIcons();
    var tt = document.querySelector(".theme-toggle");
    if (tt) tt.addEventListener("click", function () {
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      try { localStorage.setItem("celestia-theme", root.dataset.theme); } catch (e) {}
      syncIcons();
    });

    // ---- mobile menu
    var mb = document.querySelector(".menu-toggle"), mm = document.querySelector(".mobile-menu");
    if (mb && mm) mb.addEventListener("click", function () {
      var open = mm.classList.toggle("open");
      mb.setAttribute("aria-expanded", String(open));
      mb.querySelector(".i-menu").hidden = open;
      mb.querySelector(".i-close").hidden = !open;
    });

    // ---- hide broken images (colour block behind them acts as the fallback)
    function hideIfBroken(img) { if (img.complete && img.naturalWidth === 0) img.style.visibility = "hidden"; }
    document.querySelectorAll("img").forEach(function (img) {
      hideIfBroken(img);
      img.addEventListener("error", function () { img.style.visibility = "hidden"; });
    });
    document.querySelectorAll("video").forEach(function (vd) {
      vd.addEventListener("error", function () { vd.style.display = "none"; }, true);
      var s = vd.querySelector("source"); if (s) s.addEventListener("error", function () { vd.style.display = "none"; });
    });

    // ---- confirm dialogs (data-confirm) on forms
    document.addEventListener("submit", function (e) {
      var msg = e.target.getAttribute && e.target.getAttribute("data-confirm");
      if (msg && !window.confirm(msg)) e.preventDefault();
    });

    // ---- print button
    document.querySelectorAll(".print-btn").forEach(function (b) { b.addEventListener("click", function () { window.print(); }); });

    // ---- live countdowns
    var cds = document.querySelectorAll(".countdown[data-target]");
    function fmt(ms) {
      var s = Math.floor(ms / 1000), d = Math.floor(s / 86400); s -= d * 86400;
      var h = Math.floor(s / 3600); s -= h * 3600; var m = Math.floor(s / 60); s -= m * 60;
      return (d ? d + "d " : "") + h + "h " + m + "m" + (d ? "" : " " + s + "s");
    }
    function tick() {
      cds.forEach(function (el) {
        var ms = new Date(el.dataset.target).getTime() - Date.now();
        var out = el.querySelector(".cd-text");
        if (isNaN(ms) || !out) return;
        if (ms <= 0) { out.textContent = el.dataset.done; el.classList.add("is-overdue"); }
        else { out.textContent = fmt(ms); el.classList.toggle("is-urgent", ms < 6 * 3600 * 1000 && el.dataset.done === "Deadline passed"); }
      });
    }
    if (cds.length) { tick(); setInterval(tick, 1000); }

    // ---- live price estimate on the booking form
    var form = document.getElementById("book-form");
    if (form) {
      var base = parseFloat(form.dataset.price) || 0;
      var trav = form.querySelector('input[name="travelers"]');
      var out = document.getElementById("booking-total");
      var peso = new Intl.NumberFormat("en-PH", { style: "currency", currency: "PHP", maximumFractionDigits: 0 });
      var recalc = function () {
        var n = Math.min(10, Math.max(1, parseInt(trav.value, 10) || 1));
        var total = base * n;
        form.querySelectorAll('input[name="addon"]:checked').forEach(function (a) {
          total += parseFloat(a.dataset.price) * (a.dataset.type === "per_person" ? n : 1);
        });
        out.textContent = peso.format(total);
      };
      form.addEventListener("input", recalc); form.addEventListener("change", recalc); recalc();
    }

    // ---- itinerary: one open at a time
    var days = document.querySelectorAll(".itinerary-details");
    days.forEach(function (d) { d.addEventListener("toggle", function () {
      if (d.open) days.forEach(function (o) { if (o !== d) o.open = false; });
    }); });
  });
})();
