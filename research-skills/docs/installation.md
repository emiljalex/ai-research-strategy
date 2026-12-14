# Installation and host behavior

Use the public repository or unzip the portable release in a user-authorized
local directory. Open a shell at that checkout or bundle root. The core Python
runtime uses the standard library and supports Python 3.10 or later. The
observed test interpreter is reported with the evaluation artifacts. Text PDF
import additionally uses the optional `pypdf` dependency. Maintainers can use
the installed Skill Creator validator with PyYAML. No paid API or hosted storage
is needed for local checks.

```sh
python3 -m research_skills --version
python3 tools/package.py install --host codex
python3 tools/probe_codex.py
```

Open Codex from the repository root and use `$` to select a skill by its
package name, for example `$rs-058-evidence-provenance-claim-auditor`. Consult
the [index](../catalog/skill-index.md) for the actual folder name on disk.
The installer creates project-scoped links below `.agents/skills`. Running it
again reconciles matching links. If the host list initially appears stale,
open a fresh session. Removing the managed links uses
`python3 tools/package.py remove --host codex`. It preserves unrelated files
and refuses a destination collision. [Codex skills documentation](https://learn.chatgpt.com/docs/build-skills)

`python3 tools/package.py install --host claude-code` prepares the optional
project-scoped `.claude/skills` adapter. The packages use open Agent Skills
frontmatter and the core Python CLI is host-independent. Claude native discovery
and execution remain unverified. [Claude Code skill paths](https://code.claude.com/docs/en/skills),
[Claude platform skill surfaces](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview),
[Agent Skills specification](https://agentskills.io/specification)

## Individual packages

The [distribution catalog](../catalog/distribution.json) lists stable names, package versions, dependencies and SHA-256 fingerprints. Its ZIP names are relative to the individual archive directory. To rebuild the archives locally, run `python3 tools/distribute.py build DIRECTORY`. Run the same command with `verify` to check them against the canonical packages.

For Claude, use the custom skill upload in Customize → Skills with the single-skill ZIP. Enable the needed workspace capability first. In a ChatGPT workspace where custom skills are available, open Skills and use the file upload. Each ZIP provides instructions and package-local assets. Shared Python companions require the full collection root and a host able to run Python on that checkout. Hosted upload, activation and shared runtime paths remain unverified. [Claude custom skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude) · [ChatGPT Skills](https://help.openai.com/en/articles/20001066-skills-in-chatgpt)

Codex 0.171.0-alpha.13.2 discovered all 36 project packages. A separate synthetic study exercised selected instructions in fresh read-only Codex sessions. Claude Code link creation and individual ZIP structure were verified locally. [Discovery result](../evals/expansion/results/codex-discovery-0.3.0.json)

The native behavior runner uses read-only, ephemeral Codex sessions and accepts
only the bundled synthetic cases. It checks for existing ChatGPT CLI sign-in.
The local account’s ability to start app-server may depend on the enclosing
process sandbox. [Candidate observations](report-0.1.1.md)

Keep approved private data in the local intake or separately authorized workspace. [Archive pilot guide](archive-pilot.md)

To build a local candidate ZIP, run `python3 tools/package.py export PATH.zip`
from the canonical checkout. In a clean extraction, verify the bundled member
hashes, install the project links, run the handbook and held-out checks,
then replay the advanced cases and both sets of pilot projects. Use `python3 tools/run_expansion_demos.py --verify` for the four new demonstrations. The portable checkout
needs no NYC API call because it contains the saved public aggregate.

A portable ZIP includes source, contracts, synthetic fixtures, text
specifications and evaluation evidence. Verify its `MANIFEST.sha256`
with `shasum -a 256 -c MANIFEST.sha256` from the root after extracting into a
fresh directory. Package names and source paths are local to that directory.
