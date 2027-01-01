"""Generate the Laur's Mods site from i18n/<lang>.json.

Run from anywhere:  python tools/build.py
English goes to the site root, every other language to <code>/.
Commit the generated HTML; GitHub Pages serves it as is.
"""
import base64
from datetime import date
import html
import json
import re
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE_URL = "https://laurentiu-andronache.github.io/laurs-mods/"
PATREON = "https://www.patreon.com/c/laurmods"
POLAR = "https://buy.polar.sh/polar_cl_rU31DsLG0XD5K8KkWP06vA6AJAah1IXu6US501orlyj"
DISCORD = "https://discord.gg/cGh8Tpk8Xj"  # permanent invite; lands in #start-here (free channels; member channels need a role)
X = "https://x.com/laur_science"
YOUTUBE = "https://www.youtube.com/@Lauren%C8%9BiuAndronache"
EMAIL_B64 = "bW9jLmxpYW1nQGVoY2Fub3JkbmEudWl0bmVydWFs"  # support address, reversed + base64 so the repo source has no plain address
EMAIL = base64.b64decode(EMAIL_B64).decode()[::-1]
INSTALL = "https://www.patreon.com/LaurMods/posts/installation-175792932"
RESEARCH = "https://www.patreon.com/LaurMods/posts/fm27-research-175468082"
VIDEO_ID = "uZjoiTYCtG0"  # presentation video of all the mods
DISCLAIMER = "Not affiliated with SEGA or Sports Interactive."

# Code, native name, flag file (flags/<file>.svg). Order matches the mods' selector.
LANGS = [
    ("en", "English", "gb"),
    ("zh-Hans", "简体中文", "cn"),
    ("tr", "Türkçe", "tr"),
    ("fr", "Français", "fr"),
    ("ko", "한국어", "kr"),
    ("de", "Deutsch", "de"),
    ("es", "Español", "es"),
    ("it", "Italiano", "it"),
    ("pt-BR", "Português (Brasil)", "br"),
    ("pl", "Polski", "pl"),
    ("ro", "Română", "ro"),
    ("ru", "Русский", "ru"),
]
PAGES = ["index.html", "terms.html", "refunds.html", "privacy.html"]


def esc(s):
    return html.escape(s, quote=True)


def page_url(code, page):
    """Path of a page relative to the site root."""
    d = "" if code == "en" else code + "/"
    return d if page == "index.html" else d + page


def rel(from_code, to_code, page):
    up = "" if from_code == "en" else "../"
    return up + (page_url(to_code, page) or "./")


def selector(code, page):
    cur = next(l for l in LANGS if l[0] == code)
    up = "" if code == "en" else "../"
    items = []
    for c, name, flag in LANGS:
        attrs = ' aria-current="true"' if c == code else ""
        items.append(
            f'<li><a href="{rel(code, c, page)}" hreflang="{c}" lang="{c}" data-lang="{c}"{attrs}>'
            f'<img src="{up}flags/{flag}.svg" alt="" width="20" height="14"> {esc(name)}</a></li>'
        )
    label = T["common"]["language"]
    if page == "index.html":
        label += f" · {cur[1]}"
    return (
        f'<details class="lang"><summary aria-label="{esc(label)}">'
        f'<img src="{up}flags/{cur[2]}.svg" alt="" width="20" height="14"> {esc(cur[1])}</summary>'
        f'<ul>{"".join(items)}</ul></details>'
    )


def head(code, page, title, description=""):
    up = "" if code == "en" else "../"
    alts = "".join(
        f'\n<link rel="alternate" hreflang="{c}" href="{BASE_URL}{page_url(c, page)}">' for c, _, _ in LANGS
    )
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{BASE_URL}{page_url("en", page)}">'
    desc = f'\n<meta name="description" content="{esc(description)}">' if description else ""
    if page == "index.html":
        desc += f'\n<link rel="icon" type="image/svg+xml" href="{up}mark.svg">'
        desc += f'\n<meta property="og:type" content="website">'
        desc += f'\n<meta property="og:title" content="{esc(title)}">'
        desc += f'\n<meta property="og:description" content="{esc(description)}">'
        desc += f'\n<meta property="og:url" content="{BASE_URL}{page_url(code, page)}">'
        desc += f'\n<meta property="og:image" content="{BASE_URL}stadium.webp">'
        desc += '\n<meta name="twitter:card" content="summary_large_image">'
    return f"""<!DOCTYPE html>
<html lang="{code}">
<head>
<meta charset="utf-8">
<meta name="referrer" content="no-referrer">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>{desc}
<link rel="canonical" href="{BASE_URL}{page_url(code, page)}">{alts}
<link rel="stylesheet" href="{up}style.css">
<script src="{up}lang.js"></script>
</head>
<body>
"""


def header(code, page, links):
    nav = "".join(f'<a href="{h}">{esc(t)}</a>' for h, t in links)
    home = rel(code, code, "index.html")
    return f"""<header class="site">
  <div class="wrap">
    <a class="brand" href="{home}">Laur's <span>Mods</span></a>
    <nav>{nav}</nav>
    {selector(code, page)}
  </div>
</header>
"""


def footer(code):
    c = T["common"]
    return f"""<footer class="site">
  <div class="wrap">
    <p><a href="terms.html">{esc(c["footer_terms"])}</a> · <a href="refunds.html">{esc(c["footer_refunds"])}</a> · <a href="privacy.html">{esc(c["footer_privacy"])}</a> · <a href="mailto:{EMAIL}">{esc(c["footer_contact"])}</a></p>
    <p>© 2026 Laur's Mods. {esc(c["disclaimer"])}</p>
  </div>
</footer>
</body>
</html>
"""


def ul(items):
    return "<ul>" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"


def bullets(items):
    """Bold-led bullets: each item is [lead, rest]."""
    return '<ul class="feat">' + "".join(f"<li><strong>{esc(a)}:</strong> {esc(b)}</li>" for a, b in items) + "</ul>"


# Shared across locales. Each group corresponds to a translated support label.
SKINS = {
    "supported": [
        ("jonukas", "Jonukas Enhanced Experimental", "0.7.x", "https://skin.jonukas.de/"),
        ("golden-boy", "Golden Boy", "1.0.10", "https://sortitoutsi.net/content/78125/golden-boy-skin-for-fm27-by-bifi93"),
        ("fmu", "FMU", "2.0.3", "https://sortitoutsi.net/content/78103/fm27-fmu-skin-02-early-access"),
        ("priisek", "Priisek Retro 27", "v3.1", "https://sortitoutsi.net/content/78063/priisek-retro-27-skin"),
        ("kuvaaia", "Kuvaaia27", "3.4", "https://sortitoutsi.net/content/78077/kuvaaia27-darktheme"),
        ("fm27-light", "FM27 Light", "2.0.3 · Power", "https://sortitoutsi.net/content/78147/fm27-light-skin"),
        ("kojuro", "Kojuro", "1.4.0", "https://sortitoutsi.net/content/78383/kojuro-skin-for-fm27-101"),
    ],
    "limited": [
        ("calmdark", "CalmDark", "0.30.0", "https://sortitoutsi.net/content/78225/calmdark-0271-a-calm-dark-fm27-skin-windows-mac"),
    ],
    "unsupported": [
        ("hardcore-light", "Hardcore Light", "1.6.1", "https://sortitoutsi.net/content/78110/fm27-hardcore-light-mod-10-more-data-more-stats-and-pizza-charts"),
        ("ctrl", "CTRL 27", "1.2.0", "https://github.com/matt-wadsworth/ctrl-fm/releases/tag/v1.2.0"),
        ("hardcore", "Hardcore Mod", "1.6.1 · Full Realism", "https://sortitoutsi.net/content/78327/fm27-hardcore-mod-no-potential-attributes-as-words-more-data-pizza-charts-max-realism"),
        ("heffem", "Heffem", "2.0.6 · 2.0.9", "https://github.com/christophersemard/heffem-mods"),
    ],
}


def skin_guide():
    t = T["skins"]
    log_path = r"%USERPROFILE%\AppData\LocalLow\Sports Interactive\Football Manager 27\Player.log"
    columns = "".join(f'<th scope="col">{esc(label)}</th>' for label in t["columns"])
    jumps, groups = [], []
    for (status, skins), label in zip(SKINS.items(), t["states"], strict=True):
        jumps.append(f'<a href="#skins-{status}"><b>{len(skins)}</b> {esc(label)}</a>')
        rows = []
        for key, name, version, url in skins:
            rows.append(
                f'<tr id="skin-{key}"><th scope="row"><a href="{esc(url)}">{esc(name)}</a>'
                f'<small>{esc(version)}</small></th>'
                f'<td><span class="badge">{esc(label)}</span></td>'
                f'<td>{esc(t["notes"][key])}</td></tr>'
            )
        groups.append(f'<tbody id="skins-{status}">' + "\n".join(rows) + '</tbody>')
    return f"""
    <details class="guide" id="skins">
    <summary id="skins-title">{esc(t["title"])}<span class="chev" aria-hidden="true"></span></summary>
    <p class="recommendation">{esc(t["default"])}</p>
    <p class="muted"><strong>FM27 27.2.0+2531741 · Windows Steam · 27154886</strong><br>{esc(t["scope"])}</p>
    <div class="skin-links">{"".join(jumps)}<a href="#skin-creators">{esc(t["creators"])} ↓</a></div>
    <table aria-labelledby="skins-title">
      <thead><tr>{columns}</tr></thead>
      {"".join(groups)}
    </table>
    <div class="card" id="skin-creators">
      <h3>{esc(t["creators"])}</h3>
      <p>{esc(t["guidance"][0])}</p>
      <code>{log_path}</code>
      {ul(t["guidance"][1:])}
    </div>
    </details>
"""


def load_packs():
    packs = json.loads((ROOT / "packs/catalog.json").read_text(encoding="utf-8"))
    seen, urls = set(), set()
    for p in packs:
        name = p["country"]
        slug = name.lower().replace(" ", "-")
        image = f"packs/{slug}.webp"
        if name in seen or not re.fullmatch(r"[a-z-]+", slug) or not (ROOT / image).is_file():
            raise ValueError(f"Duplicate country or missing artwork for {name}")
        seen.add(name)
        if not isinstance(p["bytes"], int) or p["bytes"] <= 0:
            raise ValueError(f"Invalid download size for {name}")
        if set(p) != {"country", "bytes"}:
            url = p["url"]
            if url in urls or not re.fullmatch(r"https://www\.patreon\.com/LaurMods/posts/[\w-]+-\d+", url):
                raise ValueError(f"Invalid or duplicate Patreon post for {name}")
            urls.add(url)
            if not re.fullmatch(r"v\d+(?:\.\d+)+", p["version"]):
                raise ValueError(f"Invalid pack version for {name}")
            p["date"] = date.fromisoformat(p["updated"])
        p["image"] = image
    return packs


def pack_size(code, size):
    mb, gb = {"fr": ("Mo", "Go"), "ru": ("МБ", "ГБ")}.get(code, ("MB", "GB"))
    if size < 10**9:
        return f"{size / 10**6:.0f} {mb}"
    amount = f"{size / 10**9:.2f}"
    if code not in ("en", "ko", "zh-Hans"):
        amount = amount.replace(".", ",")
    return f"{amount} {gb}"


def pack_date(code, d):
    if code == "en":
        return f"{d.day} {'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[d.month-1]} {d.year}"
    if code == "zh-Hans":
        return f"{d.year}年{d.month}月{d.day}日"
    if code == "ko":
        return f"{d.year}. {d.month}. {d.day}."
    return d.strftime("%d/%m/%Y" if code in ("fr", "it", "es", "pt-BR") else "%d.%m.%Y")


def country_packs(code):
    t = T["packs"]
    up = "" if code == "en" else "../"
    if set(t["countries"]) != {p["country"] for p in PACKS}:
        raise ValueError(f"Check pack translations for {code}")

    def name(p):
        return esc(t["countries"][p["country"]])

    def image(p):
        return f'<img src="{up}{p["image"]}" alt="" loading="lazy" decoding="async" width="560" height="316">'

    def card(p):
        size = pack_size(code, p["bytes"])
        if "url" not in p:
            return f'<div class="pack">{image(p)}<b>{name(p)}</b><small>{size}</small></div>'
        return (
            f'<a class="pack" href="{esc(p["url"])}" target="_blank" rel="noopener noreferrer">{image(p)}'
            f'<span><strong>{name(p)}</strong> {esc(p["version"])}</span>'
            f'<small>{esc(t["updated"])} <time datetime="{p["updated"]}">{pack_date(code, p["date"])}</time></small>'
            f'<span class="pack-link">Patreon <span aria-hidden="true">↗</span> <b>{size}</b></span></a>'
        )

    def grid(items):
        return '<div class="pack-grid">' + "\n".join(map(card, items)) + '</div>'

    # Several releases can land on one UTC day. The newest Patreon post wins ties.
    live = sorted((p for p in PACKS if "url" in p),
                  key=lambda p: (p["date"], int(p["url"].rsplit("-", 1)[1])), reverse=True)
    upcoming = [p for p in PACKS if "url" not in p]
    groups = [grid(live[:3])] if live else []
    if len(live) > 3:
        groups.append(f'<details><summary>{esc(t["more"])} ({len(live)-3})</summary>{grid(live[3:])}</details>')
    if upcoming:
        preview = "".join(image(p) for p in upcoming[:3])
        names = " · ".join(map(name, upcoming))
        groups.append(
            f'<details class="upcoming"><summary><span class="pack-preview">{preview}</span>'
            f'{esc(t["soon"])} ({len(upcoming)})<span class="pack-list">{names}</span></summary>'
            f'{grid(upcoming)}</details>'
        )
    return f"""
  <section id="country-packs" aria-labelledby="packs-title">
    <h2 id="packs-title">{esc(t["title"])}</h2>
    <p class="muted">{esc(t["intro"])}</p>
    {"".join(groups)}
  </section>
"""


ICONS = {
    "monitor": '<rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8m-4-4v4"/>',
    "menu": '<path d="M3 5h18M3 12h18M3 19h18"/>',
    "arrow": '<path d="M3 12h18m-7-7 7 7-7 7"/>',
    "external": '<path d="M5 19 19 5M6 5h13v13"/>',
    "play": '<path stroke="none" fill="currentColor" d="M5 4a1.4 1.4 0 0 1 2-1.2l14 8a1.4 1.4 0 0 1 0 2.4l-14 8A1.4 1.4 0 0 1 5 20Z"/>',
    "super_vacation": '<path d="M12 19q3-5 0-12M3 21q9-4 18 0M12 7Q5 3 2 11q5-4 10-4Zm0 0q1-6 10-3-7 1-10 3Zm0 0q9-2 10 7-5-6-10-7ZM5 2q6-1 7 5m0 0q-6 2-5 8"/>',
    "first_xi": '<path d="M8 3 2 6l1 5 3-1v11h12V10l3 1 1-5-6-3a4 4 0 0 1-8 0Z"/><path d="m9 12 3 5m0-5-3 5m6-5v5"/>',
    "better_ai": '<path d="M4 20C4 8 19 16 19 3m-4 4 4-4 4 4M3 3l5 5m0-5L3 8"/><circle cx="18" cy="18" r="3"/>',
    "save_my_time": '<circle cx="12" cy="14" r="8.5"/><path d="M9 2h6m-3 0v3m6 3 2-2m-8 8 4-4"/>',
    "localizations": '<circle cx="12" cy="12" r="10"/><ellipse cx="12" cy="12" rx="4.3" ry="10"/><path d="M2 12h20"/>',
}


def icon(key):
    return (f'<svg aria-hidden="true" class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[key]}</svg>')


# Brand marks are filled shapes, unlike the stroked icons above.
BRAND_ICONS = {
    "Discord": "M20.317 4.37a19.791 19.791 0 0 0-4.885-1.515.074.074 0 0 0-.079.037c-.21.375-.444.864-.608 1.25a18.27 18.27 0 0 0-5.487 0 12.64 12.64 0 0 0-.617-1.25.077.077 0 0 0-.079-.037A19.736 19.736 0 0 0 3.677 4.37a.07.07 0 0 0-.032.027C.533 9.046-.32 13.58.099 18.057a.082.082 0 0 0 .031.057 19.9 19.9 0 0 0 5.993 3.03.078.078 0 0 0 .084-.028 14.09 14.09 0 0 0 1.226-1.994.076.076 0 0 0-.041-.106 13.107 13.107 0 0 1-1.872-.892.077.077 0 0 1-.008-.128c.126-.094.252-.192.372-.292a.074.074 0 0 1 .078-.01c3.928 1.793 8.18 1.793 12.061 0a.074.074 0 0 1 .079.01c.12.099.246.198.373.292a.077.077 0 0 1-.006.127 12.299 12.299 0 0 1-1.873.892.077.077 0 0 0-.041.107c.36.698.772 1.362 1.225 1.993a.076.076 0 0 0 .084.028 19.839 19.839 0 0 0 6.002-3.03.077.077 0 0 0 .032-.054c.5-5.177-.838-9.674-3.549-13.66a.061.061 0 0 0-.031-.029zM8.02 15.33c-1.183 0-2.157-1.086-2.157-2.419 0-1.333.956-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.332-.956 2.418-2.157 2.418zm7.975 0c-1.183 0-2.157-1.086-2.157-2.419 0-1.333.955-2.419 2.157-2.419 1.21 0 2.176 1.096 2.157 2.42 0 1.332-.946 2.418-2.157 2.418z",
    "X": "M18.901 1.153h3.68l-8.04 9.19L24 22.846h-7.406l-5.8-7.584-6.638 7.584H.474l8.6-9.83L0 1.154h7.594l5.243 6.932ZM17.61 20.644h2.039L6.486 3.24H4.298Z",
    "YouTube": "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z",
}


def brand_icon(key):
    return f'<svg aria-hidden="true" class="icon" viewBox="0 0 24 24" fill="currentColor"><path d="{BRAND_ICONS[key]}"/></svg>'


def index_page(code):
    t, c = T["index"], T["common"]
    up = "" if code == "en" else "../"
    links = [("#mods", c["nav_mods"]), ("#pricing", c["nav_pricing"]), ("#skins", T["skins"]["nav"]),
             ("#updates", c["nav_updates"]), ("#country-packs", T["packs"]["title"]),
             ("#support", c["nav_support"])]
    nav = "".join(f'<a href="{h}">{esc(label)}</a>' for h, label in links)
    nav += '<span class="nav-social">' + "".join(
        f'<a href="{url}" target="_blank" rel="noopener noreferrer" aria-label="{label}" title="{label}">{brand_icon(label)}</a>'
        for label, url in [("Discord", DISCORD), ("X", X), ("YouTube", YOUTUBE)]) + "</span>"
    tutorials = {
        "better_ai": "https://youtu.be/6GGdWg_SYMU",
        "first_xi": "https://youtu.be/eNrbFK3c-TA",
        "save_my_time": "https://youtu.be/eZarhebEVig",
        "super_vacation": "https://youtu.be/sS4x1pJgb_c",
    }
    cards = []
    for key, name in [("super_vacation", "Super Vacation"), ("first_xi", "First XI"),
                      ("better_ai", "Better AI"), ("save_my_time", "Save My Time"),
                      ("localizations", "Laur Mods Localizations")]:
        tutorial = ""
        if key in tutorials:
            tutorial = (f'\n        <a class="tutorial" href="{tutorials[key]}" target="_blank" rel="noopener noreferrer" '
                        f'aria-label="{esc(t["tutorial"])} · {name}" title="{esc(t["tutorials"][key])}">'
                        f'{icon("play")}{esc(t["tutorial"])}</a>')
            groups = "".join(f'<div><h3>{esc(g["h"])}</h3>{bullets(g["items"])}</div>' for g in t[key + "_groups"])
            body = f'<div class="groups">{groups}</div>'
        else:
            body = f'<p>{esc(t["localizations_p1"])} {esc(t["localizations_p2"])}</p>'
        cards.append(f"""
      <div class="plugin {key}" id="{key.replace("_", "-")}">
        <details class="mod">
          <summary>
            <span class="mod-name"><span class="mod-icon">{icon(key)}</span>{name}</span>
            <span class="intro">{esc(t[key + "_intro"])}</span>
            <span class="show">{esc(t["features"])}<span class="chev" aria-hidden="true"></span></span>
          </summary>
          <div class="body">{body}</div>
        </details>{tutorial}
      </div>""")

    return (
        head(code, "index.html", t["title"], t["description"])
        + f"""<header class="site home">
  <div class="wrap">
    <a class="brand" href="./"><img src="{up}mark.svg" width="43" height="35" alt="">Laur's Mods</a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="navigation" aria-label="{esc(t["menu"])}">{icon("menu")}</button>
    <nav id="navigation">{nav}</nav>
    {selector(code, "index.html")}
  </div>
</header>
<main class="home">
  <section class="hero">
    <img class="stadium" src="{up}stadium.webp" fetchpriority="high" width="1774" height="887" alt="">
    <div class="wrap">
      <div class="copy">
        <div class="platform">{icon("monitor")} Football Manager 27 <span>PC</span></div>
        <h1>{esc(t["h1"])} <span>{esc(t["h1_accent"])}</span></h1>
        <p class="lead">{esc(t["lead"])}</p>
        <p class="works-on"><strong>{esc(t["platforms"])}</strong> {esc(t["platforms_note"])}</p>
        <div class="buttons">
          <a class="btn primary" href="#pricing">{esc(t["join"])} {icon("arrow")}</a>
          <a class="btn secondary" id="video" href="https://www.youtube.com/watch?v={VIDEO_ID}" target="_blank" rel="noopener noreferrer">{icon("play")} {esc(t["video_link"])}</a>
        </div>
        <p class="rates"><span>Patreon {esc(t["btn_patreon_small"])}</span> <span>Polar {esc(t["btn_polar_price"])}</span></p>
      </div>
    </div>
  </section>
  <div class="wrap">
  <section id="mods">
    <div class="section-head">
      <h2>{esc(t["mods_h"])}</h2>
      <a href="{INSTALL}" target="_blank" rel="noopener noreferrer">{esc(t["install"])} {icon("external")}</a>
    </div>
    <div class="stack">{"".join(cards)}
    </div>
  </section>

  <section id="pricing">
    <div class="offer">
      <div>
        <h2>{esc(t["pricing_h"])}</h2>
        <p>{esc(t["pricing_p"])}</p>
        <ul>
          <li>{esc(t["downloads"])}</li>
          <li><a href="{RESEARCH}" target="_blank" rel="noopener noreferrer">{esc(t["research"])}</a> {esc(t["reviews"])}</li>
          <li>{esc(t["extras"])}</li>
          <li>{esc(t["member_discord"])}</li>
        </ul>
      </div>
      <div class="checkout">
        <p id="referral" hidden><strong>{esc(t["ref_label"])}</strong> <code></code><br>{esc(t["ref_note"])} <a href="#pricing">{esc(t["ref_remove"])}</a></p>
        <a class="btn primary" href="{PATREON}" target="_blank" rel="noopener noreferrer">{esc(t["btn_patreon"])}<b>{esc(t["btn_patreon_small"])}</b>{icon("external")}</a>
        <a class="btn secondary" data-polar href="{POLAR}">{esc(t["btn_polar"])}<b>{esc(t["btn_polar_price"])}</b>{icon("external")}</a>
        <p class="muted">Polar · {esc(t["btn_polar_small"])}<br>{esc(t["krw_note"])}</p>
        <p><strong>{esc(t["buy_renewal"])}</strong> {esc(t["buy_cancel"])}</p>
      </div>
    </div>
    <div class="requirements">
      <h3>{esc(t["requirements_h"])}</h3>
      {ul(t["requirements_items"])}
      <p class="muted">{esc(t["multiplayer_note"])}</p>
    </div>
    <details class="guide" id="updates">
      <summary>{esc(t["updates_h"])}<span class="chev" aria-hidden="true"></span></summary>
      <p>{esc(t["updates_p"])}</p>
      <p class="muted">{t["updates_privacy"]}</p>
    </details>
{skin_guide()}
  </section>
{country_packs(code)}
  <section id="support">
    <div class="author">
      <img src="{up}studio.webp" loading="lazy" decoding="async" width="1774" height="887" alt="">
      <div>
        <h2>{esc(t["about"])}</h2>
        <p>{esc(t["story"])}</p>
        <div class="social">
          <a class="return-offer" href="#pricing">{esc(t["join"])} {icon("arrow")}</a>
          <a href="{DISCORD}">{esc(t["community"])} {icon("external")}</a>
          <a href="{YOUTUBE}">YouTube {icon("external")}</a>
          <a href="{X}">X {icon("external")}</a>
        </div>
      </div>
    </div>
    <h3>{esc(t["support_h"])}</h3>
    <p>{esc(t["support_p"])} <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    <p class="muted">{esc(t["support_note"])}</p>
  </section>
  </div>
</main>
<script src="{up}home.js"></script>

"""
        + footer(code)
    )


def legal_page(code, page):
    key = page[:-5]
    t, c = T[key], T["common"]
    home = rel(code, code, "index.html")
    links = [(home, c["nav_home"]), ("terms.html", c["nav_terms"]), ("refunds.html", c["nav_refunds"]), ("privacy.html", c["nav_privacy"])]
    body = "\n".join((f"<h2>{esc(h)}</h2>\n" if h else "") + b for h, b in t["body"])
    prevails = f'<p class="prevails">{esc(c["english_prevails"])}</p>\n' if c.get("english_prevails") else ""
    return (
        head(code, page, f"{t['title']} | Laur's Mods")
        + header(code, page, links)
        + f"""
<main class="wrap">
  <article class="legal">
    <h1>{esc(t["title"])}</h1>
    <p class="updated">{esc(t.get("updated", c["updated"]))}</p>
{prevails}{body}
  </article>
</main>

"""
        + footer(code)
    )


def check(en, other, path=""):
    """Every language file must have the same keys and list lengths as English."""
    if isinstance(en, dict):
        for k in en:
            if k not in other:
                raise SystemExit(f"missing key {path}{k}")
            check(en[k], other[k], f"{path}{k}.")
    elif isinstance(en, list):
        if not isinstance(other, list) or len(other) != len(en):
            raise SystemExit(f"list length differs at {path}")
        for i, (a, b) in enumerate(zip(en, other)):
            check(a, b, f"{path}{i}.")


def hide_email(html, label):
    """Keep the support address out of the HTML: lang.js rebuilds it in the browser."""
    import base64
    enc = base64.b64encode(EMAIL[::-1].encode()).decode()
    def repl(m):
        shown = m.group(1) == EMAIL
        text = esc(label) if shown else m.group(1)
        show = ' data-show="1"' if shown else ""
        return f'<a class="eml" href="#contact" data-e="{enc}"{show}>{text}</a>'
    html = re.sub(r'<a href="mailto:' + re.escape(EMAIL) + r'">([^<]*)</a>', repl, html)
    if EMAIL in html or EMAIL.split("@")[0] + "@" in html:
        raise SystemExit("email address left in page")
    return html


if __name__ == "__main__":
    PACKS = load_packs()
    en = json.loads((ROOT / "i18n" / "en.json").read_text(encoding="utf-8"))
    for code, _, _ in LANGS:
        T = json.loads((ROOT / "i18n" / f"{code}.json").read_text(encoding="utf-8").replace("@@EMAIL@@", EMAIL))
        check(en, T, f"{code}:")
        out = ROOT if code == "en" else ROOT / code
        out.mkdir(exist_ok=True)
        for page in PAGES:
            text = index_page(code) if page == "index.html" else legal_page(code, page)
            text = hide_email(text, T["common"]["footer_contact"])
            (out / page).write_text(text, encoding="utf-8", newline="\n")
        print("built", code)
