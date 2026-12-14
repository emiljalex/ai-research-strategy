# Verify local withdrawal receipts

R062 and R072 identify which declared derivatives need review. The local
verifier checks claimed dispositions against a scoped file store. R061 evaluates
whether a fresh search excludes a withdrawn source. Use both checks when a
historical search result may have been persisted as an export or summary.

Place an approved manifest beside the declared directories. Supply a
purpose and principal from the workspace authorization. Scopes must have
nonoverlapping directory paths relative to the manifest location. The
verifier uses each scope policy for directory inventory and each derivative
policy for file inspection. The local runtime does not authenticate the
principal, receipt issuer, or audience.

```json
{
  "purpose": "withdrawal_review",
  "principal": "archive-owner",
  "source_ids": ["study-A"],
  "withdrawn_ids": ["study-A"],
  "scopes": [
    {
      "id": "outputs",
      "directory": "stores/outputs",
      "policy": {"purposes": ["withdrawal_review"], "principals": ["archive-owner"]}
    }
  ],
  "tracked_derivatives": [
    {
      "id": "research-export",
      "inputs": ["study-A"],
      "scope_id": "outputs",
      "file": "exports/export-A.json",
      "policy": {"purposes": ["withdrawal_review"], "principals": ["archive-owner"]}
    }
  ],
  "dispositions": [{"id": "research-export", "status": "removed", "receipt": "receipt-12"}]
}
```

From the repository root, run:

```sh
python -m research_skills verify-withdrawal path/to/manifest.json
```

List the dependency IDs of each extract, summary, export, or index in
`inputs`. Give each dependency a declared ID in `source_ids` or
`tracked_derivatives`. An out-of-scope store or artifact can stay in the
graph without `scope_id` and `file`. This keeps the action visible and
unresolved. For a `rederived` receipt, supply the expected lowercase
SHA-256 under `sha256`, obtained from the authorized disposition record.
Retain the record independently of this inspection.

- `local_observation_agrees` means the known path was absent or its bytes
  matched the declared SHA-256 during inspection.
- `receipt_contradicted` means a known path remained present when the claim
  was `removed`, or the expected replacement was missing or different.
- `unresolved` covers missing authorization, local inspection failures,
  incomplete dispositions, and access restrictions that this verifier
  cannot confirm.

Directory inventory counts unlisted regular files without opening them or
reporting their names. Symlinks, special files, failed reads, and bounded
scans stay unresolved. The local reader requires descriptor-relative POSIX
access and limits each scope to 10,000 entries and each digest to 64 MiB.

A passing local inventory describes the supplied dependency graph and
directories at inspection time. Review the receipt’s authority, absence
from uninspected backups or provider state, and whether matching replacement
bytes actually exclude the withdrawn information before closing the case.
