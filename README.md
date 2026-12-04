# AI Research Strategy

The editable source for [airesearchstrategy.com](https://airesearchstrategy.com/), an independent field guide to UX and product research in the age of AI. The [Tools atlas](https://airesearchstrategy.com/tools/) is part of the same static site.

## Build and check

Python 3.9+ builds the site using the standard library. The two existing Lab models use Node 18+ for their tests. The deployed site needs no backend, API keys, database or external JavaScript.

```sh
python3 -m unittest discover -s tests -v
node --test tests/*.test.js
python3 scripts/build.py --production
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

The build validates every local route, fragment, image reference, page heading and main landmark. It stages output before replacing a recognized build directory. Use `python3 scripts/build.py` for a preview with no indexing. The production build includes canonical URLs and a sitemap.

For browser checks, install Playwright in a development environment and run `playwright install chromium`, followed by `python3 scripts/check_browser.py`. Pass `--chromium /absolute/path/to/chromium` to use an existing Chromium binary or `--url https://airesearchstrategy.com` to exercise a deployment. The checks cover 320, 390, 768 and 1440 pixel layouts, original logo decoding, comparison data, navigation, filters, the synthetic evidence exercise, keyboard access and reduced motion.

## Edit the site

| Path | Contents |
| --- | --- |
| `content/perspectives/`, `content/methods/`, `content/field-notes/` | Public essays, worksheets and reproducible studies in Markdown. The filename is the route slug. |
| `scripts/editorial.py`, `assets/figures/` | Three Fronts home, source notes, editorial diagrams and the connected-evidence exercise. |
| `content/examples/onboarding.json`, `assets/evidence.js` | Four invented records with sampling and join limits, plus the exercise rules. |
| `content/atlas/products/`, `sources.json`, `taxonomy.json` | One record per product, public citations and task definitions. Snapshot dated 25 November 2026. |
| `content/atlas/views/`, `content/atlas/views.json` | Published comparison rows and their column definitions. |
| `assets/brands/` | Selected official artwork. Source URL, identity scope, retrieval date, rights status and SHA-256 live in the product record. |
| `scripts/atlas.py`, `assets/atlas.js`, `assets/compare.js` | Product and browse pages, task filtering and pairwise comparisons. |
| `scripts/pages.py`, `scripts/build.py`, `scripts/content.py` | Shared navigation, existing journal and Lab, Markdown rendering and static publication. |
| `assets/field.css`, `assets/site.css`, `assets/fonts/` | Field guide styling, original components and locally served fonts with their licences. |

Published Markdown accepts `title`, `description`, `kind`, `status`, `order` and optional `series` in the existing front-matter format. Use `published` for editorial work and `example` for teaching scenarios. Drafts stay outside the public checkout. To preview drafts, run `python3 scripts/build.py --review-dir ../drafts`. Only `dist/` is a deployment output.

The atlas imports a small public projection from an extracted, independently maintained catalogue. A normal build reads the committed projection and never needs the original archive. To refresh from a reviewed export of the same schema, run `python3 scripts/import_atlas.py /path/to/extracted-catalogue` and inspect the diff. Include only reviewed public fields and brand files. Confirm published lifecycle status, source retrieval method, unsupported or unknown capability entries, and asset scope. Compare source digests before promoting a refresh.

The snapshot covers 245 products, 91 research tasks and 1,423 task assessments. The public citation index contains 1,082 URL-backed records. None of the tools received independent effectiveness testing. The 30 comparison views preserve missing values and their original qualifications. The reference-category comparison contains the published article subset. For inline vendor SVGs missing a namespace, the build adds the SVG namespace to the served copy. The archived source bytes and digest remain inspectable. The catalogue records unverified brand usage rights. Product or organization marks identify their documented entities.

## Cloudflare Pages

The canonical project is `ai-research-strategy` in the owner's existing Cloudflare account. It uses `emiljalex/ai-research-strategy`, production branch `main`, the repository root, no framework preset, and output directory `dist`. Configure this build command:

```sh
if [ "$CF_PAGES_BRANCH" = "main" ]; then python3 scripts/build.py --production; else python3 scripts/build.py; fi
```

Push an approved change to `main`. Check the matching commit in the Pages deployment history, then open the custom domain, a product profile and a comparison. The older Direct Upload project `ai-research-strategy-preview` is a historical preview. The website build never copies project planning documents, private source bundles, cache files or the external draft directory into production.

## Editorial and asset history

| Material | Use in this edition |
| --- | --- |
| Three Fronts study | Central argument, three investigations and the original convergence diagram adapted for two viewport layouts. |
| V9 field guide | Parallel analysis and review diagram, moderation comparison, and the decision-timing question. |
| Data-first and Beyond the Brief studies | Fictional onboarding evidence exercise and the public Carer’s Allowance case. |
| Process provenance study | Systems proposal distinguishing the histories of evidence, analytical activity and decisions. |
| Earlier public implementation | Existing Markdown publisher, permanent journal routes, Intervention Lab, rollout rehearsal and tests. |
| Reviewed tools archive | Public profile records, selected original artwork and 30 comparative views. |
| Earlier design studies | Design references. |
| Canonical project documents and original research bundles | Private planning and source material. |
| Separate 30-product Mac atlas | Awaiting a verified package for reconciliation with the public catalogue. |

No general licence is asserted for the editorial work or third-party marks. Font licences are in `assets/fonts/`.
