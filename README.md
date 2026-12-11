# Enjazati website

Static Arabic and English service website, deployed to GitHub Pages from `main`.

## Content and build

`content/*.html` contains paired Arabic/English copy. `content/pages.json` holds titles, descriptions, script requirements, indexing choices and verified branch structured data. `templates/base.html` and `scripts/build-site.py` provide the shared header, footer, metadata and language routes. Generated HTML contains only its intended language. Edit the source and run:

```
python -m pip install -r requirements-build.txt
python scripts/build-site.py
python tests/static.py
node tests/calculators.cjs
```

Commit generated pages with their sources. CI rebuilds and checks them, then deploys only `_site`, excluding source files, tests and internal documentation. The live `/deployment.json` identifies the deployed commit.

## Browser validation

Install test-only dependencies with `npm ci`. Run a local HTTP server on port 8000, then `node tests/browser.cjs`. `TEST_ORIGIN` selects production for read-only checks. Tests cover Arabic and English templates at 1440, 820, 390 and 320 CSS pixels, navigation, search, calculators, missing-JavaScript and failed-fetch fallbacks, plus axe WCAG checks. No browser-test dependency is shipped to customers.

## Verified business information

Branch 2 is **059 305 4414 / +966593054414**, explicitly confirmed by the owner. Do not replace it with older records. Branch opening hours and telephone numbers were preserved from production revision `dc60dc32d833f5cb1d02f9ed387b323279e15f6e`. Only owner-confirmed changes should update them.

The main and real estate original logos in `assets/brand/` are the untouched files retrieved from the approved Drive folders. Never redraw, recolour, distort or frame them. `assets/brand/SOURCES.md` records provenance. Interface SVGs use Lucide; social symbols use Simple Icons with upstream attribution. No platform logo is simulated with a generic icon.

## Services and privacy

`assets/portal/catalogue.json` contains reviewed procedure references, search aliases and links to substantive service landing pages. Inclusion is not a guarantee of eligibility or completion. Never invent fees, documents or completion times. Directory input is processed locally; JavaScript search uses URL fragments to avoid sending query text to hosting logs. Calculator inputs remain in the browser. No marketing analytics or cookies were introduced.

## Properties and reviews

Keep unpublished, unlicensed and private property data outside the public repository. Only publish owner-approved available properties with genuine cleared photos and verified, unexpired advertisement licences. Preserve the validation in `properties.js`; a numeric licence alone is not verification. Do not expose an empty catalogue as a main navigation item.

Google review links lead to the confirmed branch listings. No testimonial text, reviewer identities, star ratings or aggregate counts are embedded without a verified compliant source. Do not add self-serving aggregate review markup.

## Rollback

The remote branch `backup/pre-transformation-20261211` preserves the pre-change production revision. Revert the release commit(s) on main to restore previous content through the normal deployment workflow; avoid rewriting shared history.
