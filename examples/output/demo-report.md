# README Proof Report

- Project: `examples/broken-python-app`
- README: `examples/broken-python-app/README.md`
- Result: **FAIL**
- Findings: 4 errors, 3 warnings, 0 info
- README commands found: 3
- README commands executed: 2

## Findings

### ERROR RDP004

- Location: `README.md`
- Problem: README documents an editable Python install, but no Python project metadata was found.
- Evidence: `pip install -e .`
- Suggested fix: Add pyproject.toml/setup.py/setup.cfg or update the install command.

### ERROR RDP009

- Location: `README.md:13`
- Problem: README command failed when executed.
- Evidence: `python -m weather_cli --help
~/anaconda3/python.exe: No module named weather_cli`
- Suggested fix: Fix the documented command or the code path it depends on.

### ERROR RDP009

- Location: `README.md:13`
- Problem: README command failed when executed.
- Evidence: `python examples/missing_demo.py
python: can't open file 'examples/broken-python-app/examples/missing_demo.py': [Errno 2] No such file or directory`
- Suggested fix: Fix the documented command or the code path it depends on.

### ERROR RDP001

- Location: `README.md:22`
- Problem: README links to a local file that does not exist.
- Evidence: `CONTRIBUTING.md`
- Suggested fix: Create the file or update the README link.

### WARNING RDP003

- Location: `README.md`
- Problem: README is missing a clear examples section.
- Evidence: `examples`
- Suggested fix: Add a short examples section or rename an existing section so readers can find it.

### WARNING RDP010

- Location: `README.md:7`
- Problem: README install command was not executed by default.
- Evidence: `pip install -e .`
- Suggested fix: Pass --allow-install only when dependency installation is intended in this environment.

### WARNING RDP002

- Location: `README.md:21`
- Problem: README references a path that is not present in the repo.
- Evidence: `docs/api.md`
- Suggested fix: Add the referenced file or correct the path.
