# Design Notes

## Product

README Proof is a Codex skill plus local CLI for checking whether README claims still match the repository.

## Non-goals

- It is not a README generator.
- It does not use an LLM or external API.
- It does not execute README commands unless `--execute` is explicitly passed.
- It does not publish, deploy, push, or authenticate.

## Checks in v0.1.0

- Missing local Markdown links.
- Missing inline path references such as `docs/api.md`.
- Missing common README sections: installation, usage, examples, license.
- Python editable install commands without Python project metadata.
- Node package commands without `package.json`.
- Optional execution of shell code fences with basic destructive-command screening.

## Error Model

- `error`: likely broken for readers or CI.
- `warning`: likely stale or incomplete, but may be intentional.
- `info`: reserved for future low-severity notes.

## Exit Codes

- `0`: audit passed for the selected fail level.
- `1`: audit completed and found blocking issues.
- `2`: the tool could not run, such as a missing project or README path.
