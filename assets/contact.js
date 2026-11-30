/* Contact form (FR-09): validates input with messages in the page language and opens the
   visitor's mail app. Nothing is sent to or stored by the website (DD-2, NFR-04).
   User input is only read as text and never inserted into the page as HTML (NFR-05). */
(function () {
  "use strict";
  var form = document.querySelector(".contact-form");
  if (!form) return;

  // Without JavaScript the browser's built-in validation protects the form (R-03); once this
  // script runs it takes over with messages in the page language.
  form.noValidate = true;

  var EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  var status = form.querySelector(".form-status");
  var fields = {
    name: form.elements.namedItem("name"),
    email: form.elements.namedItem("email"),
    message: form.elements.namedItem("message")
  };

  function message(key) { return form.getAttribute("data-err-" + key); }

  function problem(name, value) {
    if (value === "") return message("required");
    if (name === "name" && (value.length < 2 || value.length > 80)) return message("name");
    // The browser's own e-mail check catches cases the pattern allows, e.g. a comma (R-02).
    if (name === "email" && (!EMAIL_PATTERN.test(value) || fields.email.validity.typeMismatch)) return message("email");
    if (name === "message" && (value.length < 10 || value.length > 1500)) return message("message");
    return "";
  }

  function show(name) {
    var input = fields[name];
    var error = problem(name, input.value.trim());
    var box = document.getElementById(input.id + "-error");
    box.textContent = error;
    if (error) input.setAttribute("aria-invalid", "true");
    else input.removeAttribute("aria-invalid");
    return error === "";
  }

  Object.keys(fields).forEach(function (name) {
    fields[name].addEventListener("blur", function () {
      if (fields[name].value !== "") show(name);
    });
    fields[name].addEventListener("input", function () {
      if (fields[name].getAttribute("aria-invalid") === "true") show(name);
    });
  });

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    status.textContent = "";
    var firstInvalid = null;
    Object.keys(fields).forEach(function (name) {
      if (!show(name) && !firstInvalid) firstInvalid = fields[name];
    });
    if (firstInvalid) {
      firstInvalid.focus();
      return;
    }
    var body = fields.message.value.trim() + "\n\n— " + fields.name.value.trim() + " <" + fields.email.value.trim() + ">";
    var url = "mailto:" + form.getAttribute("data-email") +
      "?subject=" + encodeURIComponent(form.getAttribute("data-subject")) +
      "&body=" + encodeURIComponent(body);
    status.textContent = form.getAttribute("data-sent");
    window.location.href = url;
  });
})();
