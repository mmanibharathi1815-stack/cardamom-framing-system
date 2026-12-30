(function () {
  "use strict";

  var body = document.body;
  var toggleBtn = document.querySelector("[data-sidebar-toggle]");

  function setSidebar(open) {
    body.classList.toggle("sidebar-open", open);
    if (toggleBtn) toggleBtn.setAttribute("aria-expanded", open ? "true" : "false");
  }

  function closeMenus(except) {
    document.querySelectorAll("details.user-menu[open]").forEach(function (menu) {
      if (menu !== except) menu.removeAttribute("open");
    });
  }

  function hideAlert(alert) {
    if (!alert) return;
    alert.classList.add("is-hiding");
    setTimeout(function () { alert.remove(); }, 300);
  }

  document.addEventListener("click", function (event) {
    var target = event.target;

    if (target.closest("[data-sidebar-toggle]")) {
      setSidebar(!body.classList.contains("sidebar-open"));
      return;
    }
    if (target.closest("[data-sidebar-close]")) {
      setSidebar(false);
      return;
    }

    var pwButton = target.closest("[data-toggle-password]");
    if (pwButton) {
      var input = pwButton.parentElement.querySelector("input");
      var show = input.type === "password";
      input.type = show ? "text" : "password";
      pwButton.setAttribute("aria-label", show ? "Hide password" : "Show password");
      var use = pwButton.querySelector("use");
      if (use) use.setAttribute("href", show ? "#i-eye-off" : "#i-eye");
      return;
    }

    var dismiss = target.closest("[data-dismiss]");
    if (dismiss) {
      hideAlert(dismiss.closest(".alert"));
      return;
    }

    closeMenus(target.closest("details.user-menu"));
  });

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      setSidebar(false);
      closeMenus(null);
    }
  });

  // Close the mobile drawer when the screen grows to desktop size.
  var desktop = window.matchMedia("(min-width: 992px)");
  var onResize = function (mq) { if (mq.matches) setSidebar(false); };
  if (desktop.addEventListener) desktop.addEventListener("change", onResize);
  else if (desktop.addListener) desktop.addListener(onResize);

  // Auto-hide success/info messages.
  document.querySelectorAll("[data-autodismiss]").forEach(function (alert) {
    setTimeout(function () { hideAlert(alert); }, 6000);
  });

  // Prevent double submits and show progress on marked forms.
  document.querySelectorAll("form[data-loading-form]").forEach(function (form) {
    form.addEventListener("submit", function () {
      var button = form.querySelector("[type=submit]");
      if (!button) return;
      button.disabled = true;
      if (button.dataset.loadingText) button.textContent = button.dataset.loadingText;
    });
  });
})();
