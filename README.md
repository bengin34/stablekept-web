# stablekept.com

Static marketing site for Stablekept, the horse care and cost log. No framework, cookies, analytics or third-party requests. GitHub Pages serves the repo root.

- Copy: `content/home.json` (`demo.first` and `demo.say` are the no-script first state; `selftest.mjs` fails if they drift); guides: `content/guides/<lang>/<slug>.html` (first line is JSON metadata). Templates: `scripts/build.py`.
- `python3 scripts/build.py` regenerates every page, the sitemap, robots.txt and CNAME, and fails on broken internal links. Never edit generated HTML.
- `node scripts/selftest.mjs` checks the planner, calculator and calendar logic.
- The app is on the App Store (`APP` in `scripts/build.py`), not on Google Play yet: do not claim Android until it is live.
- Flu jab checker: texts in `content/checker.json` (8 languages), rule in `flu()` in `assets/js/site.js`. The rule is a copy of `src/domain/show.ts` in the app repo; `content/checker-vectors.json` holds answers from there. Change both together. Rules checked 2026-12-25 against FN LPO 2024 and FEI 2027.
- Adding analytics or a form means updating `/privacy/` first.
- Home photos: Anefo 157-0311 (`jump`, cut out) and 157-0307 (`ring`), 1956, CC0, Wikimedia Commons.
- Fonts: Sofia Sans, SIL Open Font License (`assets/fonts/OFL.txt`).
- Guides with `"draft"` in the metadata are not built. The vaccination and deworming guides wait for a vet's review; remove the key to publish them.
