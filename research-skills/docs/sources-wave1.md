# Foundation methods

| Skills | Primary reference | Implementation decision and limit |
|---|---|---|
| R010 | [W3C WebVTT](https://www.w3.org/TR/webvtt1/) | Use original character spans and cue times. Treat cross-source constant offset as a local method requiring verified shared markers. Drift, uncertain attribution and unreviewed media remain review items. |
| R058, R059 | [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) | Represent data entities, operations and actors with explicit version lineage. Locators and activity claims remain separate from meaning, methodological support and successful replay. |
| R062 | [NIST data minimization](https://csrc.nist.gov/glossary/term/minimization), [NISTIR 8053](https://www.nist.gov/publications/de-identification-personal-information) | Match purpose and audience before retrieval. Escalate contextual identifiers and withdrawal effects. The local decisions take authority and receipts as researcher inputs. |
| R072 | [Library of Congress PREMIS 3.0](https://www.loc.gov/standards/premis/v3/) | Separate objects, fixity, rights and operations. Use hashes for exact change detection and record declared lineage independently. The JSON model is a local adaptation. |
| R076 | [Agent Skills](https://agentskills.io/specification), [OpenAI evaluation best practices](https://developers.openai.com/api/docs/guides/evaluation-best-practices) | Check package structure apart from activation behavior, versioned consumer compatibility and human method review. Test data and results remain separable for regression. |
