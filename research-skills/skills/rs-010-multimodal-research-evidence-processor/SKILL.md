---
name: rs-010-multimodal-research-evidence-processor
description: Convert authorized transcripts, screen observations, and media-derived notes into source-located evidence. Use for evidence units, speaker uncertainty, timestamp alignment, or distinguishing actions described in audio from observed behavior.
metadata:
  skill-id: R010
  version: "0.3.0"
---

# Multimodal Research Evidence Processor

Work on pre-extracted text and verified alignment markers supplied from authorized recordings or notes. Use R072 for inventory and source recovery, or R058 for checking a claim already drafted.

1. Confirm the capture purpose, principal, allowed source versions, pseudonyms, modality, and available media. Keep identity keys separate. Record absent or inaccessible items without guessing their contents.
2. Preserve raw transcript, OCR, or notes as versioned sources. Put readability edits or human corrections in a separate derivative. Mark ambiguous speakers, overlapping talk, redactions, and missing ranges.
3. Prepare `sources`, `segments`, `purpose`, and `principal` as described in [preparation and review](references/method.md). Reject a segment modality that conflicts with the source manifest. Compare verified markers before and after a possible edit to determine where a single offset is valid.
4. From the collection root, run `python3 -m research_skills run R010 input.json`. Review `evidence`, `unresolved`, `alignments`, and `excluded`. A rejected quote remains in the review queue. For high-consequence uses, recheck consequential timing and citations against the original media.
5. Pass the authorized evidence and supplied source version references to R058 or an analytical skill. Keep time alignment and speaker uncertainties attached to the relevant session.

Run the local companion with this [synthetic input](assets/example.json) to see the returned artifact.

For two authorized prepared captures, use `python3 -m research_skills inspect-media manifest.json` to inspect marker timing. Read [paired-media verification](../../docs/raw-media.md) before passing its alignment to R010.

For authorized local PNG or JPEG images on macOS, use `python3 -m research_skills inspect-screenshots MANIFEST.json`. OCR yields text candidates with image coordinates and declared timestamps. Verify against original pixels before using them as evidence. [Media method](../../docs/media-0.3.0.md)
