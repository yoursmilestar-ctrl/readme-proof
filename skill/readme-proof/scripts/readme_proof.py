"""README Proof: audit README claims against a local repository."""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from pathlib import PurePosixPath
from typing import Iterable, List, Optional, Sequence
from urllib.parse import unquote


VERSION = "0.1.0"

SHELL_LANGUAGES = {
    "bash",
    "console",
    "powershell",
    "ps1",
    "shell",
    "sh",
    "terminal",
    "zsh",
}

SECTION_GROUPS = {
    "installation": ("install", "installation", "setup"),
    "usage": ("usage", "quick start", "quickstart", "getting started"),
    "examples": ("example", "examples", "demo", "demos"),
    "license": ("license", "licence"),
}

DESTRUCTIVE_PATTERNS = [
    r"\brm\s+-rf\b",
    r"\brmdir\b",
    r"\bdel\s+[/\\]?[fqsa]*\b",
    r"\bformat\b",
    r"\bshutdown\b",
    r"\bgit\s+push\b",
    r"\bgit\s+reset\b",
    r"\bgit\s+clean\b",
    r"\bgh\s+repo\s+create\b",
    r"\bnpm\s+publish\b",
    r"\btwine\s+upload\b",
    r"\b(pip|python\s+-m\s+pip)\s+install\b.*\|\s*(sh|bash)\b",
    r"\bcurl\b.*\|\s*(sh|bash)\b",
    r"\biwr\b.*\biex\b",
    r"\bInvoke-WebRequest\b.*\bInvoke-Expression\b",
]

INSTALL_COMMAND_PATTERN = re.compile(
    r"\b(python\s+-m\s+pip|pip|uv|npm|pnpm|yarn|bun|cargo|go)\s+(install|add|get)\b",
    flags=re.IGNORECASE,
)


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    message: str
    path: str
    line: Optional[int] = None
    evidence: str = ""
    suggestion: str = ""


@dataclass(frozen=True)
class CommandBlock:
    language: str
    start_line: int
    commands: Sequence[str]


@dataclass(frozen=True)
class AuditResult:
    project: str
    readme: str
    findings: Sequence[Finding]
    command_count: int
    executed_command_count: int

    @property
    def error_count(self) -> int:
        return sum(1 for finding in self.findings if finding.severity == "error")

    @property
    def warning_count(self) -> int:
        return sum(1 for finding in self.findings if finding.severity == "warning")

    @property
    def info_count(self) -> int:
        return sum(1 for finding in self.findings if finding.severity == "info")


def normalize_heading(value: str) -> str:
    value = re.sub(r"[^\w\s-]", "", value.lower())
    return re.sub(r"\s+", " ", value).strip()


def iter_fenced_blocks(lines: Sequence[str]) -> Iterable[tuple[str, int, List[str]]]:
    in_block = False
    fence = ""
    language = ""
    start_line = 0
    body: List[str] = []

    for index, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        match = re.match(r"^(```+|~~~+)\s*([A-Za-z0-9_+.-]*)", stripped)
        if match and not in_block:
            in_block = True
            fence = match.group(1)[0]
            language = (match.group(2) or "").lower()
            start_line = index
            body = []
            continue

        if in_block and stripped.startswith(fence * 3):
            yield language, start_line, body
            in_block = False
            fence = ""
            language = ""
            start_line = 0
            body = []
            continue

        if in_block:
            body.append(raw_line.rstrip("\n"))


def strip_prompt(line: str) -> str:
    line = line.strip()
    line = re.sub(r"^PS\s+[^>]+>\s*", "", line)
    line = re.sub(r"^[>$]\s+", "", line)
    return line.strip()


def extract_commands(lines: Sequence[str]) -> List[str]:
    commands: List[str] = []
    for line in lines:
        command = strip_prompt(line)
        if not command or command.startswith("#"):
            continue
        if command in {"...", "…"}:
            continue
        if command.lower().startswith(("output:", "expected:", "result:")):
            continue
        commands.append(command)
    return commands


def command_blocks(markdown: str) -> List[CommandBlock]:
    blocks: List[CommandBlock] = []
    for language, start_line, body in iter_fenced_blocks(markdown.splitlines()):
        if language in SHELL_LANGUAGES:
            commands = extract_commands(body)
            if commands:
                blocks.append(CommandBlock(language, start_line, commands))
    return blocks


def remove_fenced_blocks(markdown: str) -> str:
    lines = markdown.splitlines()
    masked = list(lines)
    for _language, start_line, body in iter_fenced_blocks(lines):
        for offset in range(0, len(body) + 2):
            line_index = start_line - 1 + offset
            if 0 <= line_index < len(masked):
                masked[line_index] = ""
    return "\n".join(masked)


def is_external_link(target: str) -> bool:
    lowered = target.lower()
    return lowered.startswith(
        (
            "http://",
            "https://",
            "mailto:",
            "tel:",
            "data:",
            "#",
        )
    )


def clean_markdown_target(target: str) -> str:
    target = target.strip()
    if " " in target and not Path(target).exists():
        target = target.split()[0]
    target = target.split("#", 1)[0]
    return unquote(target.strip("<>"))


def line_for_offset(markdown: str, offset: int) -> int:
    return markdown.count("\n", 0, offset) + 1


def looks_like_path(value: str) -> bool:
    value = value.strip().strip(".,:;")
    if not value or len(value) > 160:
        return False
    if any(token in value for token in (" ", "\t", "$", "|", "&&")):
        return False
    if value.startswith(("-", "--", "http://", "https://", "#")):
        return False
    if "/" in value or "\\" in value:
        return True
    if value in {"README.md", "LICENSE", "CHANGELOG.md", "CONTRIBUTING.md"}:
        return True
    return bool(re.search(r"\.(md|py|js|ts|tsx|json|toml|yaml|yml|txt|csv|png|jpg|svg|gif)$", value))


def local_link_findings(markdown: str, readme_path: Path, project: Path) -> List[Finding]:
    findings: List[Finding] = []
    masked = remove_fenced_blocks(markdown)
    readme_dir = readme_path.parent
    link_pattern = re.compile(r"(!?)\[[^\]]*]\(([^)]+)\)")

    for match in link_pattern.finditer(masked):
        raw_target = match.group(2)
        if is_external_link(raw_target):
            continue
        target = clean_markdown_target(raw_target)
        if not target:
            continue
        candidate = (readme_dir / target).resolve()
        if not candidate.exists():
            findings.append(
                Finding(
                    severity="error",
                    code="RDP001",
                    message="README links to a local file that does not exist.",
                    path=str(readme_path.relative_to(project)),
                    line=line_for_offset(masked, match.start()),
                    evidence=target,
                    suggestion="Create the file or update the README link.",
                )
            )

    return findings


def inline_path_findings(markdown: str, readme_path: Path, project: Path) -> List[Finding]:
    findings: List[Finding] = []
    masked = remove_fenced_blocks(markdown)
    seen: set[str] = set()

    for match in re.finditer(r"`([^`\n]+)`", masked):
        raw_value = match.group(1).strip()
        value = raw_value.strip(".,:;")
        if not looks_like_path(value) or value in seen:
            continue
        seen.add(value)
        candidate = (project / value).resolve()
        if not candidate.exists():
            findings.append(
                Finding(
                    severity="warning",
                    code="RDP002",
                    message="README references a path that is not present in the repo.",
                    path=str(readme_path.relative_to(project)),
                    line=line_for_offset(masked, match.start()),
                    evidence=value,
                    suggestion="Add the referenced file or correct the path.",
                )
            )

    return findings


def section_findings(markdown: str, readme_path: Path, project: Path) -> List[Finding]:
    headings = [
        normalize_heading(match.group(1))
        for match in re.finditer(r"^#{1,6}\s+(.+)$", markdown, flags=re.MULTILINE)
    ]
    findings: List[Finding] = []

    for section_name, aliases in SECTION_GROUPS.items():
        if any(any(alias in heading for alias in aliases) for heading in headings):
            continue
        findings.append(
            Finding(
                severity="warning",
                code="RDP003",
                message=f"README is missing a clear {section_name} section.",
                path=str(readme_path.relative_to(project)),
                evidence=section_name,
                suggestion=f"Add a short {section_name} section or rename an existing section so readers can find it.",
            )
        )

    return findings


def metadata_findings(blocks: Sequence[CommandBlock], readme_path: Path, project: Path) -> List[Finding]:
    findings: List[Finding] = []
    commands = [command for block in blocks for command in block.commands]
    has_python_metadata = any((project / name).exists() for name in ("pyproject.toml", "setup.py", "setup.cfg"))
    has_package_json = (project / "package.json").exists()

    for command in commands:
        lowered = command.lower()
        if re.search(r"\b(python\s+-m\s+pip|pip|uv)\s+install\b", lowered) and "-e ." in lowered:
            if not has_python_metadata:
                findings.append(
                    Finding(
                        severity="error",
                        code="RDP004",
                        message="README documents an editable Python install, but no Python project metadata was found.",
                        path=str(readme_path.relative_to(project)),
                        evidence=command,
                        suggestion="Add pyproject.toml/setup.py/setup.cfg or update the install command.",
                    )
                )
        if re.search(r"\b(npm|pnpm|yarn)\s+(install|test|run)\b", lowered):
            if not has_package_json:
                findings.append(
                    Finding(
                        severity="error",
                        code="RDP005",
                        message="README documents Node package commands, but package.json was not found.",
                        path=str(readme_path.relative_to(project)),
                        evidence=command,
                        suggestion="Add package.json or update the README commands.",
                    )
                )

    return findings


def is_safe_to_execute(command: str) -> bool:
    lowered = command.lower()
    return not any(re.search(pattern, lowered) for pattern in DESTRUCTIVE_PATTERNS)


def run_commands(
    blocks: Sequence[CommandBlock],
    readme_path: Path,
    project: Path,
    timeout: int,
    max_commands: int,
    allow_install: bool = False,
) -> tuple[List[Finding], int]:
    findings: List[Finding] = []
    executed = 0

    for block in blocks:
        for command in block.commands:
            if executed >= max_commands:
                findings.append(
                    Finding(
                        severity="warning",
                        code="RDP006",
                        message="Command execution stopped after reaching the max command limit.",
                        path=str(readme_path.relative_to(project)),
                        line=block.start_line,
                        evidence=str(max_commands),
                        suggestion="Increase --max-commands if the remaining commands should be tested.",
                    )
                )
                return findings, executed

            if not is_safe_to_execute(command):
                findings.append(
                    Finding(
                        severity="warning",
                        code="RDP007",
                        message="README command was not executed because it looks unsafe.",
                        path=str(readme_path.relative_to(project)),
                        line=block.start_line,
                        evidence=command,
                        suggestion="Review the command manually before running it.",
                    )
                )
                continue

            if INSTALL_COMMAND_PATTERN.search(command) and not allow_install:
                findings.append(
                    Finding(
                        severity="warning",
                        code="RDP010",
                        message="README install command was not executed by default.",
                        path=str(readme_path.relative_to(project)),
                        line=block.start_line,
                        evidence=command,
                        suggestion="Pass --allow-install only when dependency installation is intended in this environment.",
                    )
                )
                continue

            executed += 1
            try:
                completed = subprocess.run(
                    command,
                    cwd=project,
                    shell=True,
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=timeout,
                )
            except subprocess.TimeoutExpired:
                findings.append(
                    Finding(
                        severity="error",
                        code="RDP008",
                        message="README command timed out.",
                        path=str(readme_path.relative_to(project)),
                        line=block.start_line,
                        evidence=command,
                        suggestion=f"Make the command finish within {timeout} seconds or document the expected runtime.",
                    )
                )
                continue

            if completed.returncode != 0:
                output = (completed.stderr or completed.stdout).strip()
                if len(output) > 500:
                    output = output[:497] + "..."
                findings.append(
                    Finding(
                        severity="error",
                        code="RDP009",
                        message="README command failed when executed.",
                        path=str(readme_path.relative_to(project)),
                        line=block.start_line,
                        evidence=f"{command}\n{output}".strip(),
                        suggestion="Fix the documented command or the code path it depends on.",
                    )
                )

    return findings, executed


def audit_project(
    project: Path,
    readme: str = "README.md",
    execute: bool = False,
    timeout: int = 20,
    max_commands: int = 12,
    allow_install: bool = False,
) -> AuditResult:
    project = project.resolve()
    readme_path = (project / readme).resolve()

    if not project.exists() or not project.is_dir():
        raise FileNotFoundError(f"Project directory does not exist: {project}")
    if not readme_path.exists():
        raise FileNotFoundError(f"README file does not exist: {readme_path}")
    if project not in readme_path.parents and readme_path != project:
        raise ValueError("README path must be inside the project directory.")

    markdown = readme_path.read_text(encoding="utf-8")
    blocks = command_blocks(markdown)
    findings: List[Finding] = []
    findings.extend(local_link_findings(markdown, readme_path, project))
    findings.extend(inline_path_findings(markdown, readme_path, project))
    findings.extend(section_findings(markdown, readme_path, project))
    findings.extend(metadata_findings(blocks, readme_path, project))

    executed = 0
    if execute:
        command_findings, executed = run_commands(
            blocks,
            readme_path,
            project,
            timeout,
            max_commands,
            allow_install=allow_install,
        )
        findings.extend(command_findings)

    findings.sort(key=lambda item: ({"error": 0, "warning": 1, "info": 2}[item.severity], item.path, item.line or 0, item.code))
    return AuditResult(
        project=str(project),
        readme=str(readme_path),
        findings=findings,
        command_count=sum(len(block.commands) for block in blocks),
        executed_command_count=executed,
    )


def result_status(result: AuditResult, fail_level: str = "error") -> str:
    del fail_level
    if result.error_count:
        return "FAIL"
    if result.warning_count:
        return "WARN"
    return "PASS"


def render_markdown(result: AuditResult, fail_level: str = "error") -> str:
    status = result_status(result, fail_level)
    lines = [
        "# README Proof Report",
        "",
        f"- Project: `{result.project}`",
        f"- README: `{result.readme}`",
        f"- Result: **{status}**",
        f"- Findings: {result.error_count} errors, {result.warning_count} warnings, {result.info_count} info",
        f"- README commands found: {result.command_count}",
        f"- README commands executed: {result.executed_command_count}",
        "",
    ]

    if not result.findings:
        lines.extend(["## Findings", "", "No README drift found by the current checks.", ""])
        return "\n".join(lines)

    lines.extend(["## Findings", ""])
    for finding in result.findings:
        location = finding.path
        if finding.line:
            location += f":{finding.line}"
        lines.extend(
            [
                f"### {finding.severity.upper()} {finding.code}",
                "",
                f"- Location: `{location}`",
                f"- Problem: {finding.message}",
            ]
        )
        if finding.evidence:
            lines.append(f"- Evidence: `{finding.evidence}`")
        if finding.suggestion:
            lines.append(f"- Suggested fix: {finding.suggestion}")
        lines.append("")

    return "\n".join(lines)


def render_text(result: AuditResult, fail_level: str = "error") -> str:
    status = result_status(result, fail_level)
    lines = [
        f"README Proof: {status}",
        f"Project: {result.project}",
        f"README: {result.readme}",
        f"Findings: {result.error_count} errors, {result.warning_count} warnings, {result.info_count} info",
        f"Commands: {result.command_count} found, {result.executed_command_count} executed",
        "",
    ]

    if not result.findings:
        lines.append("No README drift found by the current checks.")
        return "\n".join(lines)

    for finding in result.findings:
        location = finding.path
        if finding.line:
            location += f":{finding.line}"
        lines.append(f"[{finding.severity.upper()}] {finding.code} {location}")
        lines.append(f"  {finding.message}")
        if finding.evidence:
            lines.append(f"  Evidence: {finding.evidence}")
        if finding.suggestion:
            lines.append(f"  Fix: {finding.suggestion}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_json(result: AuditResult, fail_level: str = "error") -> str:
    payload = {
        "status": result_status(result, fail_level),
        "project": result.project,
        "readme": result.readme,
        "summary": {
            "errors": result.error_count,
            "warnings": result.warning_count,
            "info": result.info_count,
            "commands_found": result.command_count,
            "commands_executed": result.executed_command_count,
        },
        "findings": [asdict(finding) for finding in result.findings],
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def write_output(content: str, output: Optional[Path]) -> None:
    if output is None:
        print(content)
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(content + ("\n" if not content.endswith("\n") else ""), encoding="utf-8")


def make_portable(content: str, result: AuditResult, project_arg: str, readme_arg: str) -> str:
    project_label = Path(project_arg).as_posix()
    if project_label in {"", "."}:
        project_label = Path(result.project).name
    readme_label = str(PurePosixPath(project_label) / readme_arg)
    replacements = {
        result.project: project_label,
        result.project.replace("\\", "\\\\"): project_label,
        result.readme: readme_label,
        result.readme.replace("\\", "\\\\"): readme_label,
        str(Path.home()): "~",
        str(Path.home()).replace("\\", "\\\\"): "~",
    }
    portable = content
    for source, replacement in replacements.items():
        portable = portable.replace(source, replacement)
    portable = portable.replace("\\", "/")
    portable = re.sub(r"(?<!:)//+", "/", portable)
    return portable


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="readme-proof",
        description="Audit README links, paths, project metadata, and optional quick-start commands.",
    )
    parser.add_argument("--version", action="version", version=f"readme-proof {VERSION}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser("audit", help="Audit a README against a local project.")
    audit.add_argument("--project", default=".", help="Project directory to audit.")
    audit.add_argument("--readme", default="README.md", help="README path relative to the project directory.")
    audit.add_argument("--format", choices=("text", "markdown", "json"), default="text", help="Output format.")
    audit.add_argument("--output", help="Write the report to a file instead of stdout.")
    audit.add_argument("--portable", action="store_true", help="Scrub local absolute paths from report output.")
    audit.add_argument("--execute", action="store_true", help="Execute README shell commands after safety screening.")
    audit.add_argument(
        "--allow-install",
        action="store_true",
        help="Allow package installation commands during --execute. Disabled by default.",
    )
    audit.add_argument("--timeout", type=int, default=20, help="Timeout in seconds for each executed command.")
    audit.add_argument("--max-commands", type=int, default=12, help="Maximum README commands to execute.")
    audit.add_argument(
        "--fail-level",
        choices=("error", "warning", "none"),
        default="error",
        help="Exit non-zero at this severity threshold.",
    )
    return parser


def exit_code_for(result: AuditResult, fail_level: str) -> int:
    if fail_level == "none":
        return 0
    if result.error_count:
        return 1
    if fail_level == "warning" and result.warning_count:
        return 1
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "audit":
        try:
            result = audit_project(
                project=Path(args.project),
                readme=args.readme,
                execute=args.execute,
                timeout=args.timeout,
                max_commands=args.max_commands,
                allow_install=args.allow_install,
            )
        except Exception as exc:
            print(f"readme-proof: {exc}", file=sys.stderr)
            return 2

        if args.format == "json":
            content = render_json(result, args.fail_level)
        elif args.format == "markdown":
            content = render_markdown(result, args.fail_level)
        else:
            content = render_text(result, args.fail_level)

        if args.portable:
            content = make_portable(content, result, args.project, args.readme)

        write_output(content, Path(args.output) if args.output else None)
        return exit_code_for(result, args.fail_level)

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
