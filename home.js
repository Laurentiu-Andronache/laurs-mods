const toggle = document.querySelector(".menu-toggle");
const menu = document.getElementById("navigation");

function setMenu(open) {
  toggle.setAttribute("aria-expanded", String(open));
  menu.classList.toggle("expanded", open);
}

toggle.addEventListener("click", () => setMenu(!menu.classList.contains("expanded")));
document.addEventListener("click", e => {
  if (!toggle.contains(e.target)) setMenu(false);
});
document.addEventListener("keydown", e => {
  if (e.key === "Escape" && menu.classList.contains("expanded")) {
    setMenu(false);
    toggle.focus();
  }
});
document.addEventListener("focusin", e => {
  if (!toggle.contains(e.target) && !menu.contains(e.target)) setMenu(false);
});
toggle.closest("header").classList.add("collapsible");

// A direct link can point at a closed guide, a skin group, or an individual row.
function revealGuide() {
  const target = document.getElementById(location.hash.slice(1));
  const guide = target?.closest("details.guide");
  if (guide && !guide.open) {
    guide.open = true;
    target.scrollIntoView();
  }
}
window.addEventListener("hashchange", revealGuide);
document.querySelectorAll('a[href^="#"]').forEach(link => {
  link.addEventListener("click", () => {
    if (link.hash === location.hash) revealGuide();
  });
});
revealGuide();
