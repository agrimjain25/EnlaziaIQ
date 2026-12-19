/* Keeps the header on ONE line at desktop widths without overlap: it first widens the gaps/font down step by step
   (long Dutch/Spanish labels), and only on narrow screens (<=960px, where styles.css already stacks it) does it use two rows. */
(function () {
  var nav = document.querySelector("header.nav");
  if (!nav) return;
  var queued = false;
  var STEPS = [[13, 26], [12.5, 20], [12, 16], [11.5, 12], [11, 9], [10.5, 7]];
  function overflows() {
    var links = nav.querySelector("nav");
    return nav.scrollWidth > nav.clientWidth + 1 || (links && links.scrollWidth > links.clientWidth + 1);
  }
  function fit() {
    queued = false;
    nav.classList.remove("nav-wrap");
    nav.style.removeProperty("--nav-fs"); nav.style.removeProperty("--nav-gap");
    if (window.innerWidth <= 960) return;
    for (var i = 0; i < STEPS.length; i++) {
      nav.style.setProperty("--nav-fs", STEPS[i][0] + "px");
      nav.style.setProperty("--nav-gap", STEPS[i][1] + "px");
      if (!overflows()) return;
    }
    nav.classList.add("nav-wrap"); /* last resort, still never overlapping */
  }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(fit); } }
  window.addEventListener("resize", queue);
  new MutationObserver(queue).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
  new MutationObserver(queue).observe(nav, { childList: true, subtree: true, characterData: true });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(queue);
  window.addEventListener("load", queue);
  queue();
})();
