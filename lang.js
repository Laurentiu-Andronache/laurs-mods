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
    var q = params.toString();
    location.replace((dest || "./") + (q ? "?" + q : "") + location.hash);
    return;
  }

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
