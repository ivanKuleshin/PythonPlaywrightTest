// Shared page header: nav links, the theme switcher and (on staff pages) "Log out".
// A page has <header data-area="admin|public"><h1>...</h1></header> and loads this script
// right after it. The script runs at once, so the buttons exist before theme.js wires up
// #theme-toggle on DOMContentLoaded.
(() => {
  // Every page of the app, planned ones included, so new pages never edit this file.
  const NAV = {
    admin: [
      { href: "/admin/rooms", label: "Rooms" },
      { href: "/admin/bookings", label: "Bookings" },
      { href: "/admin/users", label: "Users" },
    ],
    public: [
      { href: "/", label: "Home" },
      { href: "/about", label: "About" },
      { href: "/contact", label: "Contact" },
      { href: "/login", label: "Staff sign in" },
    ],
  };

  const header = document.querySelector("header[data-area]");
  if (!header) return;
  const area = header.dataset.area;

  function button(id, text) {
    const element = document.createElement("button");
    element.type = "button";
    element.id = id;
    element.textContent = text;
    return element;
  }

  const nav = document.createElement("nav");
  nav.setAttribute("aria-label", "Main");
  for (const item of NAV[area] ?? []) {
    const link = document.createElement("a");
    link.href = item.href;
    link.textContent = item.label;
    if (item.href === location.pathname) link.setAttribute("aria-current", "page");
    nav.append(link);
  }

  const actions = document.createElement("div");
  actions.className = "header-actions";
  actions.append(button("theme-toggle", "Theme: Auto"));
  if (area === "admin") {
    const logout = button("logout", "Log out");
    logout.addEventListener("click", async () => {
      await fetch("/api/auth/logout", { method: "POST" });
      location.href = "/login";
    });
    actions.append(logout);
  }

  header.append(nav, actions);
})();
