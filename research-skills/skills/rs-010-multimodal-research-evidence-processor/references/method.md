# Multimodal Research Evidence Processor methods

Each segment has `id`, `source_id`, `source_version`, `start`, `end`, and `kind`. Character offsets refer to the supplied source text and use zero-based, half-open Unicode ranges. Optional fields include `text`, `modality`, `speaker`, `speaker_uncertain`, `overlap`, `behavior_channel`, and `extraction_method`. Exact quotes require caller-provided `text` and `verification: "verified"`. The utility checks the slice independently. Authored transcriptions still require manual comparison to audio. Ambiguous attribution uses a null speaker. Classify a participant describing a click as `reported_action`. Use `behavior_channel: "audible"` for a sound directly audible in an accessible source. Verify a described visual action against a second, observational source.

Put the declared modality on the versioned source. A segment with a
conflicting value is excluded with `source_modality_conflict`. An
`audible` observation requires a source explicitly identified as audio.
Use stable matched events at both sides of a suspected edit to check
whether an offset is constant. Captions supply time-located text while
speaker attribution and observed behavior require their own source checks.
[W3C WebVTT draft](https://www.w3.org/TR/webvtt1/)

For each `alignments` row, supply `source_id`, `reference_id`, integer `tolerance_ms`, and at least two distinct `anchors`. Each verified anchor contains `local_ms` and `reference_ms` for the same event. Use unambiguous single versions and keep anchors spread over the relevant interval. The method estimates a constant offset and reports excess residual or missing correspondences. Edited media, drift, and timebase changes may require separate alignment or manual review. Provide an authorized transcript, WebVTT file content, OCR result, or observation record as input. A source with `text_format: "vtt"` also produces literal pending `cues` with original character offsets and start and end milliseconds. Confirm cue speaker and media fidelity separately.

In a worked example, the audio says “I clicked Submit.” An evidence unit describing that behavior remains a reported action. A separately observed screen action uses its own locator. Tie the two together as an analytical relationship with confidence stated. With local/reference pairs of 3000/3250 and 8000/8250 ms, the offset from local to reference is +250 ms.

Method source: W3C’s 2026 Candidate Recommendation Draft defines timed text tracks and cue timing. The project applies a local constant-offset rule and preserves verbatim cue text and its locator. [WebVTT specification](https://www.w3.org/TR/webvtt1/)
