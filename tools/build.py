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
EMAIL_B64 = "bW9jLmxpYW1nQGVoY2Fub3JkbmEudWl0bmVydWFs"  # support address, reversed + base64 so the repo source has no plain address
EMAIL = base64.b64decode(EMAIL_B64).decode()[::-1]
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
    return (
        f'<details class="lang"><summary aria-label="{esc(T["common"]["language"])}">'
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
    return f"""<!DOCTYPE html>
<html lang="{code}">
<head>
<meta charset="utf-8">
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
  <section id="skins" aria-labelledby="skins-title">
    <h2 id="skins-title">{esc(t["title"])}</h2>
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
  </section>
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


def index_page(code):
    t, c = T["index"], T["common"]
    links = [("#mods", c["nav_mods"]), ("#pricing", c["nav_pricing"]), ("#skins", T["skins"]["nav"]),
             ("#updates", c["nav_updates"]), ("#country-packs", T["packs"]["title"]),
             ("#support", c["nav_support"]), (DISCORD, "Discord")]
    def card(name, intro, body):
        """A mod card that shows its name and intro and expands to the full feature list on click."""
        return (f'<details class="card mod"><summary><h3>{name}</h3><p>{intro}</p>'
                f'<span class="chev" aria-hidden="true"></span></summary><div class="body">{body}</div></details>')

    tutorials = {
        "better_ai": "https://youtu.be/6GGdWg_SYMU",
        "first_xi": "https://youtu.be/6GGdWg_SYMU",
        "save_my_time": "https://youtu.be/eZarhebEVig",
        "super_vacation": "https://youtu.be/sS4x1pJgb_c",
    }
    cards = []
    for name, key in [("Better AI", "better_ai"), ("First XI", "first_xi"),
                      ("Save My Time", "save_my_time"), ("Super Vacation", "super_vacation")]:
        groups = "".join(f'<div><h4>{esc(g["h"])}</h4>{bullets(g["items"])}</div>' for g in t[key + "_groups"])
        body = f'<div class="groups">{groups}</div>'
        if key in tutorials:
            body += f'<p><a href="{tutorials[key]}">{esc(t["tutorials"][key])}</a></p>'
        cards.append(card(name, esc(t[key + "_intro"]), body))
    cards.append(card("Laur Mods Localizations", esc(t["localizations_p1"]), f'<p>{esc(t["localizations_p2"])}</p>'))
    buy = (
        f'<a class="btn primary" href="{PATREON}" target="_blank" rel="noopener noreferrer">{esc(t["btn_patreon"])}<small>{esc(t["btn_patreon_small"])}</small></a>\n'
        f'      <a class="btn secondary" href="{POLAR}">{esc(t["btn_polar"])}<small>{esc(t["btn_polar_price"])} · {esc(t["btn_polar_small"])}</small></a>'
    )
    buy_notice = (
        f'<p class="buy-notice">{esc(t["buy_thanks"])}<br>'
        f'<strong>{esc(t["buy_renewal"])}</strong> {esc(t["buy_cancel"])}</p>'
    )
    return (
        head(code, "index.html", t["title"], t["description"])
        + header(code, "index.html", links)
        + f"""
<main class="wrap">
  <section class="hero">
    <h1>{esc(t["h1"])}</h1>
    <p class="lead">{esc(t["lead"])}</p>
    <div class="buttons">
      {buy}
    </div>
    {buy_notice}
  </section>

  <section id="mods">
    <h2>{esc(t["mods_h"])}</h2>
    <p class="lead">{esc(t["mods_intro"])}</p>
    <div class="stack">
      {"".join(cards)}
    </div>
  </section>

  <section id="pricing">
    <h2>{esc(t["pricing_h"])}</h2>
    <div class="grid">
      <div class="card">
        <p class="muted">{esc(t["krw_note"])}</p>
        <p>{esc(t["pricing_p"])}</p>
        <div class="buttons">{buy}</div>
        {buy_notice}
      </div>
      <div class="card">
        <h3>{esc(t["requirements_h"])}</h3>
        {ul(t["requirements_items"])}
        <p class="muted">{esc(t["multiplayer_note"])}</p>
        <a href="#skins">{esc(T["skins"]["title"])} ↓</a>
      </div>
    </div>
  </section>

{skin_guide()}
  <section id="updates">
    <h2>{esc(t["updates_h"])}</h2>
    <div class="card">
      <p>{esc(t["updates_p"])}</p>
      <p class="muted">{t["updates_privacy"]}</p>
    </div>
  </section>

  <section id="video">
    <h2>{esc(t["video_h"])}</h2>
    <div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{VIDEO_ID}" title="{esc(t["video_title"])}" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>
    <p><a href="https://www.youtube.com/watch?v={VIDEO_ID}">{esc(t["video_link"])}</a></p>
  </section>

{country_packs(code)}
  <section id="support">
    <h2>{esc(t["support_h"])}</h2>
    <div class="card">
      <p>{esc(t["support_p"])} <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <p class="muted">{esc(t["support_note"])}</p>
    </div>
  </section>
</main>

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
    <p class="updated">{esc(c["updated"])}</p>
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
