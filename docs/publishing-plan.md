# GitHub Publishing Plan

This plan is prepared for release, but public repository creation and push require explicit owner confirmation.

## Repository

- Name: `readme-proof`
- Visibility: public, after owner confirmation
- Description: `A Codex skill and local CLI that proves your README still matches your repo.`
- Recommended topics: `codex-skill`, `readme`, `documentation`, `docs-drift`, `developer-tools`, `open-source`, `python`, `cli`, `quality-assurance`, `agent-workflow`
- GitHub Pages: not needed for v0.1.0
- Demo GIF: optional after launch; current Markdown demo is enough for MVP

## First Commit

```text
feat: launch README Proof v0.1.0
```

## Release v0.1.0 Notes

README Proof v0.1.0 is the first public MVP of a verification-first README audit workflow.

Included:

- Codex skill instructions for README verification and repair workflows.
- Local Python CLI with no runtime dependencies.
- Checks for missing local links, stale inline paths, missing reader sections, Python/Node metadata mismatches, and optional shell command execution.
- Safe defaults: README commands are not executed unless requested, and install commands are skipped unless explicitly allowed.
- Demo fixture and generated report.
- Unit tests and contribution docs.

Known limits:

- Markdown parsing is intentionally lightweight.
- External link checking is not included yet.
- Shell command execution uses conservative screening, not a sandbox.

## Pre-publish Gate

- Git installed: yes, verified locally.
- GitHub CLI installed: no, `gh` was not found locally.
- Required before GitHub repo creation: install `gh` and run `gh auth login`, or publish manually through the GitHub web UI.
- Do not share tokens, cookies, or passwords with the agent.
