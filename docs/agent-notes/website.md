# Website edits and publishing

## Before editing

- Run `git status --short --branch`. Preserve unrelated work and coordinate shared files, especially during releases. For a release, follow [Super Vacation's website checklist](../../../super-vacation/docs/release-policy.md#laurs-mods-website).
- **Country Packs has a separate maintainer.** Unless assigned, preserve `packs/`, pack translations, generator functions, dedicated styles and rendered content. Keep one navigation link to `#country-packs` and the section immediately before Support.
- Check feature claims against the [plugin guides](../../AGENTS.md#product-references) and released builds. Verify defaults, shortcuts, supported builds, online restrictions and any In-Game Editor requirement. Keep PC, BepInEx 6, online update requirements and the SEGA and Sports Interactive independence disclaimer visible.
- Check [English source](../../i18n/en.json), [terms](../../terms.html) and [refunds](../../refunds.html) for prices, Korean pricing, monthly renewal, cancellation and access. Respect [privacy commitments](../../privacy.html). The site uses no analytics, trackers, third-party scripts or remote fonts.

## Make the next step easy

On a phone, can a first-time visitor see what the plugins do, watch a demo, compare prices and join through either store? Can a returning player go straight to support or a free pack? Keep feature lists and skin details expandable. Preserve direct links and language switching. Use real tutorials to demonstrate the product. The stadium and studio artwork are illustrations.

| Change | Edit |
| --- | --- |
| Structure, shared links, videos and skin catalog | [tools/build.py](../../tools/build.py) |
| Layout and homepage interactions | [style.css](../../style.css) and [home.js](../../home.js) |
| Language selection and contact links | [lang.js](../../lang.js) |
| Copy | [i18n/en.json](../../i18n/en.json) and all 11 translations together per [TRANSLATING.md](../../i18n/TRANSLATING.md) |

## Verify and publish

1. HTML is generated. For site changes run `python -B tools/build.py` and `python -B tools/check_packs.py` from the repo root. Inspect the diff, including generated pages and unrelated pack changes. For instructions-only edits, check the text and links.
2. Check mobile and desktop layouts, keyboard navigation, language switching, tutorial destinations and both membership paths. Confirm translated text fits and fragment links reach the right sections.
3. GitHub Pages serves [the live site](https://laurentiu-andronache.github.io/laurs-mods/) from `main`. When publishing, commit sources and generated pages together, verify upstream parity, wait for that deployment, compare all 12 live homepages against the build and run `python -B tools/check_packs.py --live`.
