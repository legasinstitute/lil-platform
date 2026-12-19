// Shows "My dashboard" instead of "Log in / Create account" when the visitor is signed in to the LIL portal.
// The page itself is the same for everyone (so it can be cached); only this small check is personal.
(function () {
  if (!window.fetch) return;
  fetch("https://my.legasinstitute.com/api/whoami", { credentials: "include" })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (d) {
      if (!d || !d.signed_in) return;
      document.querySelectorAll("[data-account]").forEach(function (el) {
        var a = document.createElement("a");
        a.className = "btn small";
        a.href = "https://my.legasinstitute.com/";
        a.textContent = d.onboarded ? (d.name ? "My dashboard · " + d.name : "My dashboard") : "Finish your enrolment";
        el.replaceChildren(a);
      });
    })
    .catch(function () {});
})();
