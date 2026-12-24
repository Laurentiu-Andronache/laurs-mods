// Language choice for Laur's Mods. English lives at the site root, other languages in /<code>/.
// Root pages redirect to the visitor's language: ?lang=xx first, then a saved pick, then navigator.languages.
// Language folders never redirect, so shared links always open in their language.
(function () {
  var CODES = ["en", "zh-Hans", "tr", "fr", "ko", "de", "es", "it", "pt-BR", "pl", "ro", "ru"];
  var KEY = "laursmods.lang";

  function norm(tag) {
    if (!tag) return null;
    var t = String(tag).toLowerCase();
    if (t === "zh" || t.indexOf("zh-hans") === 0 || t === "zh-cn" || t === "zh-sg" || t === "zh-my") return "zh-Hans";
    if (t.indexOf("zh") === 0) return null; // Traditional Chinese: not offered
    if (t.indexOf("pt") === 0) return "pt-BR";
    var base = t.split("-")[0];
    for (var i = 0; i < CODES.length; i++) if (CODES[i].toLowerCase() === base) return CODES[i];
    if (base === "mo") return "ro";
    return null;
  }
  function load() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function save(c) { try { localStorage.setItem(KEY, c); } catch (e) {} }

  var current = document.documentElement.lang || "en";
  var params = new URLSearchParams(location.search);
  var asked = params.get("lang");
  var target = null;
  // One code per campaign. Never copy visitor parameters or save a referral in the browser.
  var refs = params.getAll("ref");
  var ref = refs.length === 1 && /^[0-9a-f]{16}$/.test(refs[0]) &&
    /(?:^|&)ref=[0-9a-f]{16}(?:&|$)/.test(location.search.slice(1)) ? refs[0] : null;

  if (asked !== null) {
    target = norm(asked); // an explicit ?lang wins everywhere
    if (target === current) target = null;
  } else if (current === "en") {
    var saved = load();
    if (saved && CODES.indexOf(saved) >= 0) target = saved;
    else {
      var langs = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language];
      for (var i = 0; i < langs.length && !target; i++) target = norm(langs[i]);
    }
    if (target === "en") target = null;
  }

  if (target) {
    var page = location.pathname.split("/").pop();
    if (page === "index.html") page = "";
    var root = current === "en" ? "" : "../";
    var dest = root + (target === "en" ? "" : target + "/") + page;
    if (target === "en") params.set("lang", "en"); // keeps the root from redirecting again
    else params.delete("lang");
    if (!ref) params.delete("ref");
    var q = params.toString();
    location.replace((dest || "./") + (q ? "?" + q : "") + location.hash);
    return;
  }

  if (ref) document.addEventListener("DOMContentLoaded", function () {
    // Restrict internal navigation to the generated pages, including legal pages and new tabs.
    var base = new URL(current === "en" ? "./" : "../", location.href);
    var pages = new Map();
    CODES.forEach(function (code) {
      var dir = code === "en" ? "" : code + "/";
      ["", "index.html", "privacy.html", "refunds.html", "terms.html"].forEach(function (page) {
        pages.set(base.pathname + dir + page, code);
      });
    });
    document.querySelectorAll("a[href]").forEach(function (link) {
      var raw = link.getAttribute("href");
      if (!raw || raw.startsWith("#")) return;
      var url = new URL(raw, location.href);
      if (url.origin !== base.origin || !pages.has(url.pathname)) return;
      url.searchParams.set("ref", ref);
      if (pages.get(url.pathname) === "en") url.searchParams.set("lang", "en");
      if (link.hasAttribute("data-lang")) url.hash = location.hash;
      link.href = url.href;
    });

    window.addEventListener("hashchange", function () {
      document.querySelectorAll("a[data-lang]").forEach(function (link) {
        link.hash = location.hash;
      });
    });

    var checkout = document.querySelector("a[data-polar]");
    var notice = document.getElementById("referral");
    if (!checkout || !notice) return;
    var polar = new URL(checkout.href);
    if (polar.origin !== "https://buy.polar.sh" || !/^\/polar_cl_[a-zA-Z0-9_-]+$/.test(polar.pathname)) return;
    polar.searchParams.set("reference_id", ref);
    var clean = new URL(location.href);
    clean.search = current === "en" ? "?lang=en" : "";
    clean.hash = "pricing";
    notice.querySelector("code").textContent = ref;
    notice.querySelector("a").href = clean.href;
    notice.hidden = false;
    checkout.href = polar.href;
  });

  // Keep the current guide or section when switching language.
  document.addEventListener("click", function (e) {
    var a = e.target.closest ? e.target.closest("a[data-lang]") : null;
    if (a) {
      save(a.getAttribute("data-lang"));
      a.hash = location.hash;
    }
    var picker = document.querySelector(".lang[open]");
    if (picker && !picker.contains(e.target)) picker.open = false;
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Escape") return;
    var picker = document.querySelector(".lang[open]");
    if (picker) {
      picker.open = false;
      picker.querySelector("summary").focus();
    }
  });
})();

// Support email: stored reversed and base64-encoded so harvesters don't see it.
(function () {
  function fill() {
    var links = document.querySelectorAll("a.eml[data-e]");
    for (var i = 0; i < links.length; i++) {
      var a = links[i];
      try {
        var addr = atob(a.getAttribute("data-e")).split("").reverse().join("");
        a.href = "mailto:" + addr;
        if (a.getAttribute("data-show")) a.textContent = addr;
      } catch (e) {}
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", fill);
  else fill();
})();
