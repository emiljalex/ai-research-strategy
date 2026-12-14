# RC03 source and production recovery

The release uses the approved December 14 RC03 source archive. Its SHA-256 is `c4648f70ab4062a4bb580b19e626e136a936c6a9a10bfcaf0154149ce45bce52`. Its own build reproduced the supplied HTML byte for byte, SHA-256 `7d1b234c8f8b4f7113a162ac68cb7c64856895c508b3e6affdba0147e8e300f6`. The original archives remain in local custody. Public code retains the working RDM example and authorized public-scope source and data. It replaces embedded skills with their verified, versioned downloads and omits private design study views. The formative, illustrative and synthetic status of research materials remains visible.

## Prior production baseline

- Git SHA `9f45fae7ac4c88f25579f87fb4afbadce636406e`.
- Cloudflare Pages project `ai-research-strategy`, production branch `main`, build output `dist`.
- [Immutable Pages deployment](https://b0b45d77.ai-research-strategy.pages.dev/), deployment ID `b0b45d77-d06d-4832-a0a2-99c8a447f6b2`.
- A clean build of that commit reproduced the public home, Tools, robots and sitemap bytes. All 30 published comparison CSVs matched clean built bytes.

For an incident that requires immediate reversal, select the prior successful production deployment for this project using the documented Cloudflare rollback control. Verify the domain against that deployment after rollback. Reconcile Git afterwards through a new corrective or revert commit so a later build cannot silently reintroduce the incident. Preserve the public library tag and assets during a site rollback. [Cloudflare rollback instructions](https://developers.cloudflare.com/pages/configuration/rollbacks/)

## Release checks

Before changing main, build from the reviewed integration commit, run the regression suite and browser smoke checks, and verify the Pages preview where available. After promotion, compare the public `/assets/rc03/release.json` receipt against the expected approval and manifest digests. Check the public homepage, representative mobile navigation, exact skill downloads, Tools comparison, worked example and older permanent routes.

The public domain's existing Cloudflare Web Analytics beacon is injected by Pages in production. RC03's content security policy allows its documented script and versioned subpath. Application scripts and the proxied analytics endpoint retain same-origin checks. No Cloudflare account settings were changed. [Cloudflare Web Analytics data collection](https://developers.cloudflare.com/web-analytics/data-metrics/data-origin-and-collection/)
