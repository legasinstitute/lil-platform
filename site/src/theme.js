// Light and dark. Without a choice the pages follow the device. A choice is kept in a cookie for the website and the learner portal.
// Loaded in the head, before the page is drawn, so that nothing flashes. Without JavaScript the pages still follow the device.
(function () {
  "use strict";
  var root = document.documentElement, NAME = "lil_theme";
  var kept = (document.cookie.match(/(?:^|; )lil_theme=(light|dark)(?:;|$)/) || [])[1];
  var device = window.matchMedia("(prefers-color-scheme: dark)");
  if (kept) { root.setAttribute("data-theme", kept); }
  function now() { return root.getAttribute("data-theme") || (device.matches ? "dark" : "light"); }
  document.addEventListener("DOMContentLoaded", function () {
    var bar = document.querySelector("header.site .wrap");
    if (!bar) { return; }
    var b = document.createElement("button");
    b.type = "button";
    b.className = "theme";
    function show() {
      var to = now() === "dark" ? "light" : "dark";
      b.textContent = to === "dark" ? "Dark" : "Light";
      b.setAttribute("aria-label", "Switch to " + to + " colours");
      b.title = b.getAttribute("aria-label");
    }
    b.addEventListener("click", function () {
      var to = now() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", to);
      var home = /(^|\.)legasinstitute\.com$/.test(location.hostname) ? "; domain=.legasinstitute.com; secure" : "";
      document.cookie = NAME + "=" + to + "; path=/; max-age=31536000; samesite=lax" + home;
      show();
    });
    device.addEventListener("change", show);
    show();
    bar.appendChild(b);
  });
})();
