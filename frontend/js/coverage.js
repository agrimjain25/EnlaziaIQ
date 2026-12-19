/* Coverage selector: India is live; every other country is shown greyed out as planned, not selectable. */
(function () {
  var C = window.ENLAZIA_COUNTRIES || [];
  var T = {
    en: { live: "Live", title: "Coverage", sub: "India is live today. Other countries are planned and cannot be selected yet.", planned: "Planned", search: "Search countries", more: "planned", none: "No match", aria: "Country coverage" },
    hi: { live: "उपलब्ध", title: "कवरेज", sub: "आज केवल भारत उपलब्ध है। अन्य देश योजना में हैं और अभी चुने नहीं जा सकते।", planned: "योजना में", search: "देश खोजें", more: "योजना में", none: "कोई परिणाम नहीं", aria: "देश कवरेज" },
    nl: { live: "Beschikbaar", title: "Dekking", sub: "India is vandaag beschikbaar. Andere landen staan gepland en kunnen nog niet worden gekozen.", planned: "Gepland", search: "Zoek landen", more: "gepland", none: "Geen resultaat", aria: "Landendekking" },
    es: { live: "Disponible", title: "Cobertura", sub: "India está disponible hoy. Otros países están previstos y aún no se pueden elegir.", planned: "Previsto", search: "Buscar países", more: "previstos", none: "Sin resultados", aria: "Cobertura por países" }
  };
  function t() { return T[(document.documentElement.lang || "en").slice(0, 2)] || T.en; }
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function flag(code, name) { return '<img class="cov-flag" src="/assets/flags/' + code + '.svg" alt="" loading="lazy" decoding="async" width="24" height="18">'; }
  var globe = '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18"/></svg>';

  function build() {
    var row = document.querySelector(".nav .row");
    if (!row || document.getElementById("coverage")) return;
    var wrap = el("div", "cov"); wrap.id = "coverage";
    var btn = el("button", "chip cov-btn", '<span class="cov-live"><img class="cov-flag" src="/assets/flags/in.svg" alt="" width="24" height="18"><span>India</span></span><span class="cov-sep"></span><span class="cov-more">' + globe + '<span>+' + (C.length - 1) + '</span></span>');
    btn.type = "button"; btn.setAttribute("aria-haspopup", "dialog"); btn.setAttribute("aria-expanded", "false");
    var pop = el("div", "cov-pop"); pop.setAttribute("role", "dialog"); pop.hidden = true;
    var built = false;
    function label() { var s = t(); btn.setAttribute("aria-label", s.aria + ": " + cname("in", "India") + " " + s.live + ", " + (C.length - 1) + " " + s.more); btn.title = s.aria; }
    function cname(code, en) {
      var l = (document.documentElement.lang || "en").slice(0, 2);
      if (l === "en") return en;
      try { return new Intl.DisplayNames([l], { type: "region" }).of(code.toUpperCase()) || en; } catch (e) { return en; }
    }
    function fill() {
      var s = t();
      pop.innerHTML = '<div class="cov-h"><b>' + s.title + '</b><p>' + s.sub + '</p><input type="search" class="cov-q" placeholder="' + s.search + '" aria-label="' + s.search + '"></div><ul class="cov-list"></ul><p class="cov-none" hidden>' + s.none + '</p>';
      var ul = pop.querySelector(".cov-list");
      var items = [["in", "India", true]].concat(C.filter(function (c) { return c[0] !== "in"; }).map(function (c) { return [c[0], c[1], false]; }));
      items.forEach(function (c) { c[1] = cname(c[0], c[1]); });
      items.forEach(function (c) {
        var li = el("li", "cov-i" + (c[2] ? " on" : ""), flag(c[0]) + '<span class="cov-n">' + c[1] + '</span><span class="cov-b">' + (c[2] ? s.live : s.planned) + '</span>');
        if (!c[2]) { li.setAttribute("aria-disabled", "true"); li.title = c[1] + ": " + s.planned; }
        li.dataset.n = c[1].toLowerCase(); ul.appendChild(li);
      });
      pop.querySelector(".cov-q").addEventListener("input", function (e) {
        var q = e.target.value.trim().toLowerCase(), shown = 0;
        ul.querySelectorAll(".cov-i").forEach(function (li) { var ok = !q || li.dataset.n.indexOf(q) > -1; li.hidden = !ok; if (ok) shown++; });
        pop.querySelector(".cov-none").hidden = shown > 0;
      });
      built = true;
    }
    function open(v) {
      if (v && !built) fill();
      pop.hidden = !v; btn.setAttribute("aria-expanded", String(v));
      if (v) pop.querySelector(".cov-q").focus();
    }
    btn.addEventListener("click", function () { open(pop.hidden); });
    document.addEventListener("click", function (e) { if (!wrap.contains(e.target)) open(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !pop.hidden) { open(false); btn.focus(); } });
    new MutationObserver(function () { built = false; label(); if (!pop.hidden) fill(); }).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
    label(); wrap.appendChild(btn); wrap.appendChild(pop); row.insertBefore(wrap, row.firstChild);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", build); else build();
})();
