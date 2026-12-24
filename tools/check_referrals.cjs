// Offline check of the shipped HTML and lang.js. Run with node tools/check_referrals.cjs.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const root = path.resolve(__dirname, "..");
const script = new vm.Script(fs.readFileSync(path.join(root, "lang.js"), "utf8"), { filename: "lang.js" });
const base = "https://example.test/laurs-mods/";
const ref = "0123456789abcdef";
const pages = ["index.html", "privacy.html", "refunds.html", "terms.html"];
const locales = fs.readdirSync(path.join(root, "i18n")).filter(f => /^[a-z]{2}(?:-[A-Za-z]+)?\.json$/.test(f))
  .map(f => f.slice(0, -5));
assert.equal(locales.length, 12);

function events() {
  const handlers = {};
  return {
    addEventListener(type, handler) { (handlers[type] ??= []).push(handler); },
    fire(type, event) { for (const handler of handlers[type] || []) handler(event); }
  };
}

// Model just the generated anchors, preserving raw hrefs separately from resolved URLs.
function visit(relative, { saved, blocked = false, language = "en" } = {}) {
  const location = new URL(relative, base);
  location.replace = dest => { location.replaced = new URL(dest, location).href; };
  const file = location.pathname.slice(new URL(base).pathname.length);
  const html = fs.readFileSync(path.join(root, file.endsWith("/") || !file ? file + "index.html" : file), "utf8");
  const lang = html.match(/<html lang="([^"]+)"/)[1];
  assert.match(html, /<meta name="referrer" content="no-referrer">/, file);
  const noticeStart = html.indexOf('<p id="referral" hidden>');
  const links = [...html.matchAll(/<a\s+([^>]+)>/g)].map(match => {
    const tag = match[1];
    const attrs = Object.fromEntries([...tag.matchAll(/([\w-]+)(?:="([^"]*)")?/g)]
      .map(([, key, value]) => [key, (value || "").replaceAll("&amp;", "&")]));
    return {
      original: attrs.href,
      insideNotice: noticeStart >= 0 && match.index > noticeStart && match.index < html.indexOf("</p>", noticeStart),
      getAttribute: key => attrs[key] ?? null,
      hasAttribute: key => Object.hasOwn(attrs, key),
      get href() { return new URL(attrs.href, location).href; },
      set href(value) { attrs.href = value; },
      set hash(value) { const url = new URL(this.href); url.hash = value; this.href = url.href; }
    };
  });
  const picker = links.filter(a => a.hasAttribute("data-lang"));
  const checkout = links.find(a => a.hasAttribute("data-polar"));
  const clean = links.find(a => a.insideNotice);
  const code = { textContent: "" };
  const notice = noticeStart >= 0 && {
    hidden: true, querySelector: key => ({ code, a: clean })[key]
  };
  const document = {
    ...events(), documentElement: { lang }, readyState: "loading",
    querySelectorAll: selector => ({
      "a[href]": links, "a[data-lang]": picker,
      "a.eml[data-e]": links.filter(a => a.hasAttribute("data-e"))
    })[selector],
    querySelector: selector => selector === "a[data-polar]" ? checkout : null,
    getElementById: id => id === "referral" ? notice : null
  };
  const writes = [];
  const localStorage = {
    getItem(key) { if (blocked) throw Error("blocked"); assert.equal(key, "laursmods.lang"); return saved; },
    setItem(key, value) { if (blocked) throw Error("blocked"); writes.push([key, value]); }
  };
  const window = events();
  script.runInNewContext({ document, window, location, navigator: { languages: [language] },
    URL, URLSearchParams, localStorage, atob });
  if (!location.replaced) document.fire("DOMContentLoaded");
  return { links, picker, checkout, clean, notice, code, location, writes, document, window };
}

// Exercise the real automatic redirect, including the English anti-loop parameter.
for (const [from, settings, to] of [
  ["?ref=" + ref + "#pricing", { language: "zh-CN", blocked: true }, "zh-Hans/?ref=" + ref + "#pricing"],
  ["index.html?lang=pt&ref=" + ref, { saved: "de" }, "pt-BR/?ref=" + ref],
  ["terms.html?ref=" + ref, { saved: "tr" }, "tr/terms.html?ref=" + ref],
  ["ko/privacy.html?lang=en&ref=" + ref + "#terms", {}, "privacy.html?lang=en&ref=" + ref + "#terms"],
  ["?lang=tr&ref=" + ref + "&ref=invalid#pricing", {}, "tr/#pricing"],
  ["?lang=ro&ref=%30" + ref.slice(1), {}, "ro/"]
]) {
  const first = visit(from, settings);
  assert.equal(first.location.replaced, new URL(to, base).href, from);
  assert.deepEqual(first.writes, []);
  assert.equal(visit(to, settings).location.replaced, undefined, to);
}

// Follow the actual links with no storage available, including a return to English.
let route = visit("fr/?ref=" + ref + "#pricing", { blocked: true, language: "ko" });
for (const href of ["terms.html", "refunds.html", "privacy.html", "../fr/"]) {
  const link = route.links.find(a => a.original === href && !a.hasAttribute("data-lang"));
  assert(link, href);
  route = visit(link.href, { blocked: true, language: "ko" });
  assert.equal(route.location.searchParams.get("ref"), ref);
}
const english = route.picker.find(a => a.getAttribute("data-lang") === "en");
route.document.fire("click", { target: { closest: () => english } });
const back = visit(english.href, { blocked: true, language: "ko" });
assert.equal(back.location.replaced, undefined);
assert.equal(new URL(back.checkout.href).searchParams.get("reference_id"), ref);

const remembered = visit("?lang=en&ref=" + ref + "#country-packs", { saved: "ru" });
const turkish = remembered.picker.find(a => a.getAttribute("data-lang") === "tr");
remembered.document.fire("click", { target: { closest: () => turkish } });
assert.deepEqual(remembered.writes, [["laursmods.lang", "tr"]]);
assert.equal(turkish.href, base + "tr/?ref=" + ref + "#country-packs");

for (const locale of locales) {
  const folder = locale === "en" ? "" : locale + "/";
  for (const page of pages) {
    const file = folder + page;
    const view = visit(file + "?bad=extra&ref=" + ref + "#pricing", { blocked: true });
    const { checkout, links, clean, notice, code, picker, location } = view;
    assert.equal(picker.length, 12, file);
    assert.equal(links.filter(a => a.hasAttribute("data-polar")).length, page === "index.html" ? 1 : 0, file);
    assert(links.some(a => a.hasAttribute("data-e")), file);
    for (const link of links) {
      const dest = new URL(link.original, location);
      if (link === checkout) {
        assert.equal(dest.origin, "https://buy.polar.sh");
        dest.searchParams.set("reference_id", ref);
      } else if (link.hasAttribute("data-e")) {
        dest.href = "mailto:" + atob(link.getAttribute("data-e")).split("").reverse().join("");
      } else if (link === clean) {
        dest.search = locale === "en" ? "?lang=en" : "";
      } else if (dest.origin === location.origin && !link.original.startsWith("#")) {
        dest.searchParams.set("ref", ref);
        if (link.getAttribute("data-lang") === "en" || (!link.hasAttribute("data-lang") && locale === "en")) {
          dest.searchParams.set("lang", "en");
        }
        if (link.hasAttribute("data-lang")) dest.hash = "#pricing";
      }
      assert.equal(link.href, dest.href, file + " " + link.original);
    }
    if (checkout) {
      assert(links.some(a => a.original.includes("patreon.com/")), file);
      assert.equal(notice.hidden, false);
      assert.equal(code.textContent, ref);
      const removed = visit(clean.href, { language: "tr" });
      assert.equal(removed.checkout.href, checkout.original);
      assert.equal(removed.notice.hidden, true);
    }
    location.hash = "#skins";
    view.window.fire("hashchange");
    for (const link of picker) assert.equal(new URL(link.href).hash, "#skins", file);
    view.document.fire("click", { target: { closest: () => picker[0] } });
    assert.deepEqual(view.writes, []);
  }
}

for (const query of ["", "ref=", "ref=short", "ref=" + ref + "a", "ref=" + ref.toUpperCase(),
  "ref=%30" + ref.slice(1), "ref=" + ref + "%0a", "ref=" + ref + "%26x=1", "ref=%ZZ", "ref=" + ref + "&ref=" + ref,
  "ref=" + ref + "&r%65f=", "reference_id=" + ref]) {
  const page = visit("tr/?" + query + "#pricing");
  assert.equal(page.checkout.href, page.checkout.original, query);
  assert.equal(page.notice.hidden, true, query);
  assert(page.picker.every(a => !new URL(a.href).searchParams.has("ref")), query);
}

console.log("Referral links checked across 48 generated pages.");
