# Finding Codes

README Proof uses stable finding codes so reports are easy to discuss in issues, pull requests, and future CI output.

| Code | Severity | Meaning | Typical fix |
|---|---|---|---|
| RDP001 | error | Local Markdown link points to a missing file. | Create the file or update the link. |
| RDP002 | warning | Inline path reference points to a missing file or folder. | Add the referenced path or correct the README text. |
| RDP003 | warning | README is missing a common reader section. | Add or rename a section for installation, usage, examples, or license. |
| RDP004 | error | Editable Python install is documented without Python project metadata. | Add Python metadata or change the install instructions. |
| RDP005 | error | Node package command is documented without a Node manifest. | Add `package.json` or change the command. |
| RDP006 | warning | Command execution stopped at the configured max command limit. | Increase `--max-commands` if needed. |
| RDP007 | warning | Command was skipped because it matched a destructive pattern. | Review manually before running. |
| RDP008 | error | Command timed out. | Fix the command or document expected runtime. |
| RDP009 | error | Command returned a non-zero exit code. | Fix the command or the code path it depends on. |
| RDP010 | warning | Install command was skipped during execution. | Pass `--allow-install` only when dependency installation is intended. |
