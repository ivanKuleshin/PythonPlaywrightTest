// Shared page header: nav links, the theme switcher and "Log out" (on staff pages, and on
// public pages when /api/auth/me shows the visitor is signed in; there "Sign-in" becomes
// the "Rooms" link). On public pages "Log out" keeps the page and restores the signed-out header;
// on staff pages it opens /login.
// A page has <header data-area="admin|public"><h1>...</h1></header> and loads this script
// right after it. The script runs at once, so the buttons exist before theme.js wires up
// #theme-toggle on DOMContentLoaded.
// Error details are plain strings (409, 401) or a list of validation problems (422).
// A validation problem becomes "<Field>: <message>"; problems are joined with "; ".
// Staff pages use this; it is a global function so each page script can call it.
const FIELD_LABELS = {
  number: "Number",
  type: "Type",
  price: "Price",
  accessible: "Accessible",
  description: "Description",
  max_guests: "Max guests",
  amenities: "Amenities",
  available_from: "Available from",
  available_to: "Available to",
  room_id: "Room",
  guest_name: "Guest name",
  checkin: "Check-in",
  checkout: "Check-out",
  username: "Username",
  password: "Password",
  role: "Role",
};

function describe(detail) {
  if (!Array.isArray(detail)) return detail;
  return detail
    .map((problem) => {
      const key = String(problem.loc?.[problem.loc.length - 1] ?? "");
      const label = FIELD_LABELS[key] ?? key.replace(/_/g, " ").replace(/^./, (c) => c.toUpperCase());
      return label ? `${label}: ${problem.msg}` : problem.msg;
    })
    .join("; ");
}

(() => {
  // Every page of the app, planned ones included, so new pages never edit this file.
  const NAV = {
    admin: [
      { href: "/", label: "Home" },
      { href: "/admin/rooms", label: "Rooms" },
      { href: "/admin/bookings", label: "Bookings" },
      { href: "/admin/users", label: "Users", roles: ["admin"] },
    ],
    public: [
      { href: "/", label: "Home" },
      { href: "/about", label: "About" },
      { href: "/contact", label: "Contact" },
      { href: "/login", label: "Sign-in" },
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

  const staffSignIn = NAV.public.find((item) => item.href === "/login");
  const staffRooms = NAV.admin.find((item) => item.href === "/admin/rooms");

  let staffSignInLink = null;
  const nav = document.createElement("nav");
  nav.setAttribute("aria-label", "Main");
  for (const item of NAV[area] ?? []) {
    const link = document.createElement("a");
    link.href = item.href;
    link.textContent = item.label;
    if (item.href === location.pathname) link.setAttribute("aria-current", "page");
    // Hidden until /api/auth/me confirms the role, so a receptionist never sees the link.
    if (item.roles) {
      link.hidden = true;
      link.dataset.roles = item.roles.join(",");
    }
    nav.append(link);
    if (item === staffSignIn) staffSignInLink = link;
  }

  // POST /api/auth/logout; true only when the server confirmed it.
  async function requestLogout() {
    try {
      const response = await fetch("/api/auth/logout", { method: "POST" });
      return response.ok;
    } catch {
      return false;
    }
  }

  // Staff pages: sign out, then open the sign-in page (also when the request failed, as before).
  function staffLogoutButton() {
    const logout = button("logout", "Log out");
    logout.addEventListener("click", async () => {
      await requestLogout();
      location.href = "/login";
    });
    return logout;
  }

  // Public pages: sign out and stay on the page; the header goes back to the signed-out one.
  function publicLogoutButton() {
    const logout = button("logout", "Log out");
    logout.addEventListener("click", async () => {
      if (!(await requestLogout())) return;
      logout.remove();
      if (staffSignInLink) {
        staffSignInLink.href = staffSignIn.href;
        staffSignInLink.textContent = staffSignIn.label;
      }
    });
    return logout;
  }

  const actions = document.createElement("div");
  actions.className = "header-actions";
  actions.append(button("theme-toggle", "Theme: Auto"));
  if (area === "admin") actions.append(staffLogoutButton());

  header.append(nav, actions);

  if (area === "admin") {
    const ROLE_LABELS = { admin: "Admin", receptionist: "Receptionist" };
    fetch("/api/auth/me")
      .then((response) => (response.ok ? response.json() : null))
      .then((me) => {
        if (!me) return;
        for (const link of nav.querySelectorAll("a[data-roles]")) {
          if (link.dataset.roles.split(",").includes(me.role)) link.hidden = false;
        }
        const current = document.createElement("span");
        current.id = "current-user";
        current.textContent = `Signed in as ${me.username} (${ROLE_LABELS[me.role] ?? me.role})`;
        actions.prepend(current);
      });
  } else {
    // The token cookie is HttpOnly, so ask the server. Signed out (401) or a failed request
    // leaves the header as it is. Signed in: "Sign-in" becomes the link to Rooms.
    fetch("/api/auth/me")
      .then((response) => {
        if (!response.ok) return;
        actions.append(publicLogoutButton());
        if (staffSignInLink) {
          staffSignInLink.href = staffRooms.href;
          staffSignInLink.textContent = staffRooms.label;
        }
      })
      .catch(() => {});
  }
})();
