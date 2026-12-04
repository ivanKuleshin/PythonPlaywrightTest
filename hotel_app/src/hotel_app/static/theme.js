// Theme switcher. "auto" follows the browser (prefers-color-scheme); "light" and "dark"
// override it. Loaded in <head> so the saved theme applies before the page is drawn.
(() => {
  const STORAGE_KEY = "hotel-theme";
  const MODES = ["auto", "light", "dark"];
  const LABELS = { auto: "Theme: Auto", light: "Theme: Light", dark: "Theme: Dark" };

  // localStorage can be blocked (private mode, strict settings): fall back to "auto".
  function savedMode() {
    try {
      const value = localStorage.getItem(STORAGE_KEY);
      return MODES.includes(value) ? value : "auto";
    } catch {
      return "auto";
    }
  }

  function apply(mode) {
    if (mode === "auto") {
      document.documentElement.removeAttribute("data-theme");
    } else {
      document.documentElement.dataset.theme = mode;
    }
  }

  let mode = savedMode();
  apply(mode);

  document.addEventListener("DOMContentLoaded", () => {
    const button = document.getElementById("theme-toggle");
    if (!button) return;
    button.textContent = LABELS[mode];
    button.addEventListener("click", () => {
      mode = MODES[(MODES.indexOf(mode) + 1) % MODES.length];
      try {
        localStorage.setItem(STORAGE_KEY, mode);
      } catch {
        // Not saved; the theme still changes for this page.
      }
      apply(mode);
      button.textContent = LABELS[mode];
    });
  });
})();
