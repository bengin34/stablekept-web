# stablekept.com

Static marketing site for Stablekept, the horse care and cost log. No framework, cookies, analytics or third-party requests. GitHub Pages serves the repo root.

- Copy: `content/home.json`; guides: `content/guides/<lang>/<slug>.html` (first line is JSON metadata). Templates: `scripts/build.py`.
- `python3 scripts/build.py` regenerates every page, the sitemap, robots.txt and CNAME, and fails on broken internal links. Never edit generated HTML.
- `node scripts/selftest.mjs` checks the planner, calculator and calendar logic.
- Before launch the site must not claim the app is available. At launch: replace the "Tell me at launch" button with store links, add app store IDs to the structured data.
- Adding analytics or a form means updating `/privacy/` first.
- Fonts: Sofia Sans, SIL Open Font License (`assets/fonts/OFL.txt`).
- Guides with `"draft"` in the metadata are not built. The vaccination and deworming guides wait for a vet's review; remove the key to publish them.
