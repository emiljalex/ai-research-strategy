# Research Repository Intelligence methods

FAIR findability and interoperability support clear versioned source identifiers and qualified relationships. Accessibility can be authenticated and authorized; the identity and use purpose in a local request must come from a trusted caller. Keep availability metadata separate from private records where collection policy permits it.

**Mechanics.** R061 checks source/version access before matching and extracts a window around dense lexical matches. Exact token matching handles case and common English stopwords. Historical synonyms, stemming, cross-lingual matching, and semantic ranking require separate review. Report coverage and avoid treating rank as evidential strength. Dates and incomplete method fields stay visible. No persistent index or result cache is written.

**Revocation.** Supply refreshed ACLs for every affected version on every run. The tool can suppress the source before search; local snapshots, exported files, database indexes, or host chat transcripts already retained require a separate scoped lifecycle process. Verify no snippets or derived outputs survive within the system you control. Historical slides can support author-report claims but cannot supply missing primary evidence.

**Source.** Wilkinson et al., *The FAIR Guiding Principles for scientific data management and stewardship* (2016), Scientific Data 3:160018. Principles A1.2 and I3 inform gate and reference design. The paper does not prescribe an enterprise research access policy. [Scientific Data](https://www.nature.com/articles/sdata201618)

## Advanced cases

For governed derivatives supply `derived_from` entries containing `source_id` and `source_version`. All declared ancestry must be provided and authorized. Missing, denied or cyclic ancestry is not emitted. Standalone records without ancestry metadata still require intake verification. `origin_id` can keep duplicate copies from occupying all retrieval slots. Search rank is not evidence quality and distinct declared origins are not proven independent. Keep external export and index withdrawal a separate operational check. [W3C PROV-O](https://www.w3.org/TR/prov-o/)
