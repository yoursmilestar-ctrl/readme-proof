---
name: readme-proof
description: Use this skill when a user wants to verify, fix, or publish a README, quick start guide, installation guide, demo instructions, open-source launch checklist, or repository documentation. It audits README claims against the local repo, checks stale links and file paths, and can optionally test documented shell commands when explicitly requested.
---

# README Proof

Use this skill to keep README files honest before editing, releasing, or publishing a repository.

## Core Workflow

1. Identify the project root and README path.
2. Run the bundled audit script in non-execution mode first.
3. Read the findings and inspect the referenced files before editing.
4. Make the smallest README or repo changes that fix the findings.
5. Re-run the audit. Only use command execution when the user explicitly asks or when it is safe and necessary for verification.

## Audit Command

From this skill directory:

```bash
python scripts/readme_proof.py audit --project /path/to/repo --format markdown
```

If the `readme-proof` package is installed:

```bash
readme-proof audit --project /path/to/repo --format markdown
```

## Command Execution Policy

Default audits do not run README commands. To test quick-start commands, use `--execute` only after confirming the commands are non-destructive:

```bash
readme-proof audit --project /path/to/repo --execute --timeout 20
```

Never run commands that ask for tokens, credentials, browser login, destructive file operations, publishing, deployment, or `git push` unless the user explicitly confirms the action.

## Fixing Guidance

- Prefer fixing README claims when the repo is correct and the docs are stale.
- Prefer adding missing demo files when the README promises a demo that should exist.
- Do not add speculative sections or broad rewrites.
- Keep user-facing copy factual; do not claim commands were tested unless they were executed successfully.
- Preserve the repository's existing documentation tone and structure.

## Output Expectations

When reporting back, summarize:

- Number of errors, warnings, and informational findings.
- The most important stale claim.
- What changed, if edits were made.
- The exact command used to verify the fix.
