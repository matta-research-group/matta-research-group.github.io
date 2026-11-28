/* MOSAIC site script: light/dark button, PhD year, open positions, publication search */
(function () {
  var root = document.documentElement;
  var isDark = function () { return root.dataset.theme === "dark"; };
  var btn = document.getElementById("modeBtn");
  function upd() {
    if (!btn) return;
    var d = isDark();
    btn.textContent = d ? "☀" : "☾";
    btn.title = d ? "Light mode" : "Dark mode";
    btn.setAttribute("aria-label", d ? "Switch to light mode" : "Switch to dark mode");
  }
  if (btn) btn.addEventListener("click", function () {
    var m = isDark() ? "light" : "dark";
    root.dataset.theme = m;
    try { localStorage.setItem("mode", m); } catch (e) {}
    upd();
  });
  upd();

  /* PhD year from start year; the academic year starts on 1 October */
  var now = new Date();
  var acad = now.getMonth() >= 9 ? now.getFullYear() : now.getFullYear() - 1;
  document.querySelectorAll(".phd-year[data-start]").forEach(function (el) {
    el.textContent = "Year " + (acad - parseInt(el.dataset.start, 10) + 1);
  });

  /* hide positions whose deadline has passed since the last build */
  var pos = document.getElementById("positions");
  if (pos) {
    var today = now.toISOString().slice(0, 10), open = 0;
    pos.querySelectorAll(".pos[data-deadline]").forEach(function (el) {
      if (el.dataset.deadline < today) el.hidden = true; else open++;
    });
    var none = pos.querySelector(".none");
    if (none) none.hidden = open > 0;
  }

  /* publication search and filter */
  var q = document.getElementById("q"), list = document.getElementById("pubs");
  if (q && list) {
    var filt = "all", btns = document.querySelectorAll(".seg button");
    var run = function () {
      var t = q.value.trim().toLowerCase(), any = false;
      list.querySelectorAll(".yr-group").forEach(function (g) {
        var shown = 0;
        g.querySelectorAll(".pub").forEach(function (p) {
          var ok = (filt === "all" || p.dataset.kind.split(" ").indexOf(filt) >= 0) &&
                   (!t || p.textContent.toLowerCase().indexOf(t) >= 0);
          p.classList.toggle("pubs-hidden", !ok);
          if (ok) shown++;
        });
        g.classList.toggle("pubs-hidden", !shown);
        if (shown) any = true;
      });
      document.getElementById("pubsNone").hidden = any;
    };
    q.addEventListener("input", run);
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        filt = b.dataset.f;
        btns.forEach(function (x) { x.setAttribute("aria-pressed", x === b); });
        run();
      });
    });
  }
})();
