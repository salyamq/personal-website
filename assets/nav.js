/* Mobile navigation menu (FR-12). The menu button only exists for JavaScript users;
   without JavaScript the navigation is always visible. */
(function () {
  "use strict";
  var button = document.querySelector(".menu-button");
  var nav = document.getElementById("site-nav");
  if (!button || !nav) return;
  var text = button.querySelector(".menu-button-text");
  var header = button.closest(".site-header");

  function setOpen(open) {
    nav.classList.toggle("is-open", open);
    // While the menu is open the header scrolls with the page, so it cannot cover
    // the focused element on short screens (review R-01).
    header.classList.toggle("menu-open", open);
    button.setAttribute("aria-expanded", String(open));
    text.textContent = button.getAttribute(open ? "data-label-close" : "data-label-open");
  }

  button.addEventListener("click", function () {
    setOpen(button.getAttribute("aria-expanded") !== "true");
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && button.getAttribute("aria-expanded") === "true") {
      setOpen(false);
      button.focus();
    }
  });
})();
