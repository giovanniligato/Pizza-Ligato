/* Pizza Ligato — theme and language toggles.
   The initial theme/lang are applied by the inline head snippet before CSS
   loads (no flash); this file only wires the header controls. */
(function () {
  "use strict";

  var root = document.documentElement;

  function store(key, value) {
    try { localStorage.setItem(key, value); } catch (e) { /* private mode */ }
  }
  function stored(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }

  /* ----- Theme ----- */
  var themeBtn = document.getElementById("theme-toggle");

  /* Single-state accessible name ("Dark theme"), so aria-pressed=true
     unambiguously means dark mode is on; localized on language change. */
  function labelThemeBtn() {
    if (themeBtn) {
      themeBtn.setAttribute("aria-label", root.lang === "it" ? "Tema scuro" : "Dark theme");
    }
  }

  function applyTheme(theme, persist) {
    root.dataset.theme = theme;
    if (persist) store("pl-theme", theme);
    if (themeBtn) themeBtn.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
    var meta = document.querySelector('meta[name="theme-color"]:not([media])');
    if (meta) meta.content = theme === "dark" ? "#151210" : "#faf7f2";
  }

  applyTheme(root.dataset.theme === "dark" ? "dark" : "light", false);

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      applyTheme(root.dataset.theme === "dark" ? "light" : "dark", true);
    });
  }

  /* Users with no stored choice keep following the OS setting */
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", function (e) {
    if (!stored("pl-theme")) applyTheme(e.matches ? "dark" : "light", false);
  });

  /* ----- Language ----- */
  var langBtn = document.getElementById("lang-toggle");

  function applyLang(lang, persist) {
    root.lang = lang;
    if (persist) store("pl-lang", lang);
    if (langBtn) {
      langBtn.setAttribute("aria-label",
        lang === "it" ? "Switch to English" : "Passa all'italiano");
    }
    labelThemeBtn();
    /* Images carry per-language alt text via data attributes */
    document.querySelectorAll("[data-alt-it]").forEach(function (img) {
      var alt = img.getAttribute(lang === "it" ? "data-alt-it" : "data-alt-en");
      if (alt) img.alt = alt;
    });
  }

  applyLang(root.lang === "en" ? "en" : "it", false);

  if (langBtn) {
    langBtn.addEventListener("click", function () {
      applyLang(root.lang === "it" ? "en" : "it", true);
    });
  }
})();
