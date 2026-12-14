# AI Research Strategy

The source for [airesearchstrategy.com](https://airesearchstrategy.com/), an independent field guide organized around Craft, Systems and Influence. The current edition comes from the approved RC03 source package.

## Local build and checks

Use Python 3.9+ for the site build and Node 18+ for JavaScript tests. The build uses the Python standard library. The browser smoke test uses a local Chrome or Chromium executable.

```sh
python3 scripts/build.py --production
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
python3 -m unittest discover -s tests -v
node --test tests/*.test.js
node tests/rc03-browser.mjs
```

Use `python3 scripts/build.py` for a preview with search indexing disabled. The production build emits canonical URLs, social metadata, a sitemap, HTTP headers and static route aliases. It keeps the original published articles, Labs, tool profile routes, comparison deep links and CSV downloads available. RC03 navigation supports browser back/forward and reload via address fragments. The earlier production build remains recoverable by Git commit and Pages deployment. [Cutover and rollback record](docs/rc03-production.md)

## Maintain the source

| Path | Contents |
| --- | --- |
| `site/rc03/shell.html`, `site/rc03/site.css` | RC03 document structure and stylesheet |
| `site/rc03/parts/`, `site/rc03/scripts.json` | Ordered illustrations, editorial rendering, application, Skills, Tools, and Research Data Management |
| `site/rc03/data/` | Reviewed RC03 tool snapshot, logos, workflows and the synthetic RDM example |
| `scripts/rc03_site.py` | Page aliases, static resources, metadata and publication controls |
| `scripts/rc03_skills.py` | Validated build-time join to the library’s canonical release manifest |
| `research-skills/` | Public library, versioned manifest tooling, methods, and evidence |
| `content/`, `assets/` | Established public articles, Labs, catalogue source, brand provenance and assets |

The original RC03 package independently rebuilt to the same 2,265,440 bytes as the supplied standalone. The production source separates the reviewed template, styles, data and application sections. The build omits private study routes, externalizes local asset bytes, and pulls skill links from the pinned library manifest. The approved original remains in the owner's intake custody.

### Skills Library

The current manifest at `research-skills/catalog/website-integration.json` and its sibling `distribution.json` are the published 0.3.0 artifacts. The builder verifies per-package SHA-256, identifiers, release paths and status against those artifacts. Visitors can browse the library without a live GitHub request. Individual downloads go to the published release.

For a subsequent approved library release, generate its manifest with `research-skills/tools/build_website_manifest.py`, publish the matching release assets and checksums, update both catalog files from the same reviewed release, then rebuild and run the browser check. If the registry's scope or schema changes, update the integration expectations as part of that release. Keep earlier version tags and assets.

### Tools and public content

The RC03 interactive Tools view uses the reviewed November 25 snapshot under `site/rc03/data/`. It distinguishes full, partial, unsupported, unknown and unassessed states. For a reviewed refresh, regenerate the RC03 tool projection from the same approved catalogue that feeds the permanent profiles and comparison routes, preserving tool IDs, task definitions, evidence URLs and brand provenance. Use `python3 scripts/import_atlas.py /path/to/extracted-catalogue` to refresh the established public records and inspect the impact before changing the interactive snapshot.

For a new journal entry, put the reviewed Markdown in the appropriate public content directory with its existing `title`, `description`, `kind`, `status` and `order` fields. The site build accepts `published` and fictional `example` entries. Maintain the RC03 navigation and short view summaries in the matching source fragment.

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
