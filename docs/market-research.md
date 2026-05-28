# Market Research

Research date: 2026-05-28

## Public Signals Used

- OpenAI custom skills and public skill examples show a growing pattern around reusable, task-specific agent workflows.
- Existing README generators, changelog generators, and AI documentation tools show demand for developer documentation automation.
- Public developer discussions around stale docs and README drift show a persistent maintenance pain: generated or hand-written docs become untrustworthy unless checked against the repo.
- Security discussions around AI agents trusting repository text strengthen the case for verification-first workflows.

No private analytics, GitHub tokens, or scraped personal data were used.

## Candidate Skill Longlist

Risk is scored as 1 = low risk, 5 = high risk. Difficulty and maintenance cost are also scored 1 = easier/lower, 5 = harder/higher.

| # | Candidate skill | Pain | Frequency | Codex fit | Difficulty | Demo | Search | Differentiation | Maintenance | Star potential | Risk |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | README truth checker / docs drift auditor | 5 | 5 | 5 | 2 | 5 | 5 | 4 | 2 | 5 | 2 |
| 2 | Agent instructions auditor for AGENTS.md / CLAUDE.md / Cursor rules | 4 | 4 | 5 | 3 | 4 | 5 | 4 | 3 | 4 | 3 |
| 3 | Release notes and changelog drafter from local git history | 4 | 5 | 4 | 3 | 5 | 5 | 2 | 3 | 4 | 3 |
| 4 | Test failure summarizer with reproduction checklist | 5 | 5 | 4 | 3 | 4 | 4 | 3 | 3 | 4 | 3 |
| 5 | Open-source launch readiness auditor | 4 | 3 | 5 | 2 | 5 | 4 | 4 | 2 | 4 | 2 |
| 6 | API docs example checker | 5 | 4 | 4 | 4 | 4 | 4 | 3 | 4 | 4 | 3 |
| 7 | Notebook reproducibility auditor | 5 | 4 | 4 | 4 | 4 | 4 | 3 | 4 | 4 | 3 |
| 8 | Local log triage brief generator | 4 | 5 | 4 | 3 | 3 | 4 | 3 | 3 | 3 | 3 |
| 9 | GitHub issue triage brief generator | 4 | 4 | 4 | 3 | 4 | 5 | 2 | 3 | 3 | 3 |
| 10 | PR review response planner | 4 | 4 | 5 | 3 | 4 | 4 | 3 | 3 | 4 | 3 |
| 11 | PDF-to-research-notes workflow | 4 | 4 | 4 | 4 | 5 | 5 | 2 | 4 | 4 | 3 |
| 12 | CSV/Excel anomaly report skill | 4 | 4 | 4 | 3 | 5 | 5 | 2 | 4 | 3 | 3 |
| 13 | Screenshot-to-bug-report workflow | 4 | 4 | 4 | 3 | 4 | 4 | 3 | 3 | 3 | 3 |
| 14 | Figma/screenshot-to-design-token extractor | 3 | 3 | 3 | 5 | 5 | 5 | 3 | 5 | 3 | 4 |
| 15 | CLI help / docs sync checker | 4 | 4 | 4 | 3 | 4 | 4 | 4 | 3 | 4 | 2 |
| 16 | Prompt library deduplicator | 3 | 3 | 3 | 2 | 3 | 4 | 3 | 2 | 3 | 2 |
| 17 | Secret redaction assistant for examples and docs | 5 | 3 | 4 | 3 | 4 | 5 | 3 | 4 | 4 | 4 |
| 18 | License and attribution checker for small repos | 4 | 3 | 3 | 4 | 3 | 4 | 2 | 4 | 3 | 4 |
| 19 | Architecture decision record generator | 3 | 3 | 4 | 2 | 3 | 4 | 2 | 2 | 3 | 2 |
| 20 | Docs i18n sync checker | 4 | 3 | 4 | 4 | 4 | 4 | 3 | 4 | 3 | 3 |
| 21 | Local knowledge pack builder for Codex | 3 | 3 | 5 | 3 | 3 | 4 | 4 | 3 | 4 | 3 |
| 22 | Browser smoke-test script generator | 4 | 4 | 4 | 4 | 5 | 4 | 2 | 4 | 3 | 3 |
| 23 | Markdown link and code fence verifier | 4 | 5 | 4 | 2 | 4 | 5 | 2 | 2 | 3 | 2 |
| 24 | Small-team meeting notes to repo tasks | 3 | 4 | 3 | 3 | 3 | 4 | 2 | 3 | 3 | 3 |

## Decision

Selected: README truth checker / docs drift auditor.

Reasoning:

- The pain is concrete: maintainers lose trust when README commands, links, or paths drift.
- It is verification-first, not another generic generator.
- It is safe to run locally without API keys, servers, or account access.
- The demo is obvious: a broken README becomes a concrete report.
- It maps well to Codex: the agent can audit, inspect evidence, make small fixes, and re-run verification.

## Rejected Near-Misses

- Release notes generation: strong demand but crowded and more subjective.
- Agent instructions auditor: strong Codex relevance, but less universal than README drift.
- Repo launch readiness: useful, but broader than a tight MVP.
- Secret redaction: valuable but higher false-positive and trust risk.
