"""Verify every localized pack section against the catalog, locally or on GitHub Pages."""
import argparse
import hashlib
import json
import re
from urllib.request import urlopen

import build


def section(page):
    match = re.search(r'(<section id="country-packs".*?</section>)\s*<section id="support">', page, re.S)
    if not match or page.count('href="#country-packs"') != 1:
        raise ValueError("Check navigation or placement before Support")
    return match[1]


def verify(online):
    build.PACKS = build.load_packs()
    live = [p for p in build.PACKS if "url" in p]
    for code, _, _ in build.LANGS:
        build.T = json.loads((build.ROOT / "i18n" / f"{code}.json").read_text(encoding="utf-8"))
        path = build.page_url(code, "index.html")
        page = (build.ROOT / path / "index.html").read_text(encoding="utf-8")
        actual = section(page)
        if actual != build.country_packs(code).strip():
            raise ValueError(f"{code}: run tools/build.py first")
        if sorted(re.findall(r'<a class="pack" href="([^"]+)"', actual)) != sorted(p["url"] for p in live):
            raise ValueError(f"{code}: unexpected post links")
        if actual.count('class="pack"') != len(build.PACKS) or actual.count("<time ") != len(live):
            raise ValueError(f"{code}: incorrect card or update count")
        for p in build.PACKS:
            if p["image"] not in actual or build.pack_size(code, p["bytes"]) not in actual:
                raise ValueError(f"{code}: check {p['country']} artwork and size")
        if online:
            revision = hashlib.sha256(actual.encode()).hexdigest()[:12]
            with urlopen(f"{build.BASE_URL}{path}?packs={revision}", timeout=20) as response:
                remote = response.read().decode("utf-8").replace("\r\n", "\n")
            if section(remote) != actual:
                raise ValueError(f"{code}: deployed section differs from local build")
        print(code, "online" if online else "local", len(live), "published,", len(build.PACKS)-len(live), "upcoming")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Also compare the public site")
    verify(parser.parse_args().live)
