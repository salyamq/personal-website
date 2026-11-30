/* Language handling (FR-02, FR-03).
   Loaded synchronously in <head> so the root page can redirect before it paints.
   Stores only the chosen language code in localStorage (NFR-04). */
(function () {
  "use strict";
  var SUPPORTED = ["kk", "ru", "en"];
  var KEY = "lang";
  var root = document.documentElement;
  root.classList.add("js");

  function saved() {
    try {
      var value = window.localStorage.getItem(KEY);
      return SUPPORTED.indexOf(value) !== -1 ? value : null;
    } catch (e) {
      return null; // storage blocked (private mode, settings): fall back to browser language
    }
  }

  function remember(lang) {
    try { window.localStorage.setItem(KEY, lang); } catch (e) { /* ignore */ }
  }

  function fromBrowser() {
    var list = navigator.languages || [navigator.language || ""];
    for (var i = 0; i < list.length; i++) {
      var code = String(list[i]).toLowerCase().slice(0, 2);
      if (SUPPORTED.indexOf(code) !== -1) return code;
    }
    return "en";
  }

  // Root page: open the visitor's language. Links stay on the page as a fallback.
  if (root.hasAttribute("data-root")) {
    window.location.replace((saved() || fromBrowser()) + "/index.html");
    return;
  }

  // Any page: remember the language only when the visitor picks it in the selector.
  // Opening a page by a direct link is not a choice and must not overwrite it (R-05).
  document.addEventListener("click", function (event) {
    var link = event.target.closest ? event.target.closest("a[data-lang]") : null;
    if (link) remember(link.getAttribute("data-lang"));
  });
})();
