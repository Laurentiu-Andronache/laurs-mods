# Translating the site

Source: `i18n/en.json`. Each language is `i18n/<code>.json` with exactly the same keys, list lengths and order.

Rules:
- Natural, native wording for a gaming product page, using Football Manager's own terms in that language. Check terms in `C:\dev\fm27\laur-mods-localizations\glossary\<code>.json` (no Romanian file; for Romanian grep `translations\ro\*.po`). For plugin feature wording, Grep `C:\dev\fm27\laur-mods-localizations\translations\<code>\*.po` for a specific English phrase (e.g. `TransferRoom`, `team selection`, `Meta Score`, `mentoring`); never read whole .po files, they are huge.
- Keep in English: plugin names (Better AI, First XI, Save My Time, Super Vacation, Laur Mods Localizations), Laur's Mods, Patreon, Polar, BepInEx 6, TransferRoom (unless FM's glossary localizes it), Kakao Pay, Naver Pay, Alt+C, GitHub Pages, GDPR/AEPD may use the local acronym (RGPD, DSGVO, ...).
- Keep prices, `₩14,900`, URLs, the email address and HTML tags/attributes exactly as they are; translate only text. Keep `href` values unchanged.
- Translate "Not affiliated with SEGA or Sports Interactive." naturally inside body texts.
- `common.updated`: "Last updated: 11 December 2026" with the local date format.
- `common.english_prevails` (empty in English): one sentence in the language, meaning "This is a translation. If it differs from the English version, the English version prevails."
- Legal pages: keep the meaning precise; do not add or drop obligations. Section numbers stay.
- Output valid UTF-8 JSON (no BOM), 2-space indent. Escape `"` inside strings as `\"`.
- Validate after writing: `python -c "import json,sys;json.load(open(sys.argv[1],encoding='utf-8'))" i18n/<code>.json`

## Updating changed text

When `i18n/changed-en.json` exists, translate only that file into `i18n/changed-<code>.json` (same keys, list lengths and order; each item is a [bold lead, rest] pair, translate both). Same rules as above, plus:
- Keep Zergos, Squirrel, ZaZ, DrLaser, BusttheNet Gaming, Troodon, Caiograco v1.3, HarvestGreen v3, The Micromanager, The Coach, Easy Talks, Alt+C, Alt+S, Ctrl+Alt+X, Space, Alt+Space, "DC Doe" and YouTube as they are.
- Match Better AI switch names and match help to `translations\<code>\better-ai.po`. Use the preset names before the vertical bar in `translations\<code>\super-vacation.po`.
- Other mod terms (meta score, team selection, squad depth, mentoring, In-Game Editor, Instant Result, board requests, youth intake, Player Database, Staff Database) should match the mods' own wording: Grep the relevant `translations\<code>\*.po` for the English phrase and reuse its msgstr.
- Tone: short, punchy product-page bullets.

## Skin compatibility

Edit `SKINS` in `tools/build.py` for names, versions, links and support groups.
Keep each skin's key stable when moving it to a different group. The key identifies
both the shared link (for example `#skin-calmdark`) and its translated note under
`skins.notes`. Keep the three `skins.states` entries in supported, limited,
unsupported order. Group counts come from the catalog.

Run `python tools/build.py` and commit the regenerated pages with the sources.
