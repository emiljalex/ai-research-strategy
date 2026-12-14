# Research Data Pipeline Engineer methods

Supply source `id`, `version`, `kind`, `text`, and `policy` plus request `purpose` and `principal`. Provide `study_id` if known and record format and extraction evidence outside the original. `kind: "historical_report"` preserves a report-only evidence ceiling. Absent date, sample size, and consent reference remain null. A policy allowing current use does not reconstruct consent metadata.

Use `text_format` for supplied textual content: text, markdown, vtt, csv, or json. CSV and JSON are additionally parsed. Office, PDF, images, and media need an authorized extractor before this runtime. Source fingerprints cover the supplied UTF-8 text. Verify original byte identity by hashing the originals and establishing study lineage separately. The utility reports separate declared-origin groups.

Provide `previous_manifest` from the prior successful ingest. For changed sources, include `prior_heads` with the active `id` and `version`. A reused version with changed manifest metadata is rejected. A new version links to the stated predecessor. Mark confirmed removals with explicit `removed_ids` and a `tracked_derivatives` graph with `id` and `inputs` for each dependent. Review `affected` and add verified dispositions as in R062.

In a worked example, a presentation extract reaches the project with its transcript, date, sample, and consent record unavailable. Ingest as `historical_report`, preserve the missing metadata, and flag it as report-only. If a corrected extract arrives, retain the old version and use the changed manifest to identify dependent records awaiting reprocessing.

Method source: PREMIS 3.0 distinguishes objects, events, rights and agents. The project applies this separation and tracks fixity of extracted text. PREMIS conformance and authenticity assessment remain separate. [Library of Congress PREMIS Data Dictionary 3.0](https://www.loc.gov/standards/premis/v3/)
JSON object members must be unambiguous. A file with repeated field names,
including nested repetitions, is excluded from the normalized layer with
`malformed_structured_text`. Preserve the untouched source and request an
authoritative correction instead of allowing the parser to choose a value.
[IETF JSON specification, object members](https://www.rfc-editor.org/rfc/rfc8259#section-4)
