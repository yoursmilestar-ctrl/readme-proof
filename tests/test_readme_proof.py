import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "skill" / "readme-proof" / "scripts" / "readme_proof.py"
SPEC = importlib.util.spec_from_file_location("readme_proof", MODULE_PATH)
readme_proof = importlib.util.module_from_spec(SPEC)
sys.modules["readme_proof"] = readme_proof
SPEC.loader.exec_module(readme_proof)


class ReadmeProofTests(unittest.TestCase):
    def test_detects_missing_local_link_and_inline_path(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            (project / "README.md").write_text(
                "# Demo\n\n"
                "See [Guide](docs/guide.md).\n\n"
                "Run `examples/demo.py`.\n\n"
                "## Installation\nInstall text.\n\n"
                "## Usage\nUsage text.\n\n"
                "## Examples\nExample text.\n\n"
                "## License\nMIT\n",
                encoding="utf-8",
            )

            result = readme_proof.audit_project(project)
            codes = {finding.code for finding in result.findings}

            self.assertIn("RDP001", codes)
            self.assertIn("RDP002", codes)
            self.assertEqual(result.error_count, 1)
            self.assertEqual(result.warning_count, 1)

    def test_ignores_links_inside_fenced_code_blocks(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            (project / "README.md").write_text(
                "# Demo\n\n"
                "```markdown\n"
                "[Guide](docs/missing.md)\n"
                "```\n\n"
                "## Installation\nInstall text.\n\n"
                "## Usage\nUsage text.\n\n"
                "## Examples\nExample text.\n\n"
                "## License\nMIT\n",
                encoding="utf-8",
            )

            result = readme_proof.audit_project(project)
            codes = {finding.code for finding in result.findings}

            self.assertNotIn("RDP001", codes)

    def test_detects_missing_python_metadata_for_editable_install(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            (project / "README.md").write_text(
                "# Demo\n\n"
                "## Installation\n\n"
                "```bash\npip install -e .\n```\n\n"
                "## Usage\nUsage.\n\n"
                "## Examples\nExamples.\n\n"
                "## License\nMIT\n",
                encoding="utf-8",
            )

            result = readme_proof.audit_project(project)
            codes = {finding.code for finding in result.findings}

            self.assertIn("RDP004", codes)

    def test_execute_reports_failing_command(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            (project / "README.md").write_text(
                "# Demo\n\n"
                "## Installation\nInstall.\n\n"
                "## Usage\n\n"
                "```bash\npython -c \"import sys; sys.exit(3)\"\n```\n\n"
                "## Examples\nExamples.\n\n"
                "## License\nMIT\n",
                encoding="utf-8",
            )

            result = readme_proof.audit_project(project, execute=True)
            codes = {finding.code for finding in result.findings}

            self.assertIn("RDP009", codes)
            self.assertEqual(result.executed_command_count, 1)

    def test_execute_skips_install_commands_by_default(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            (project / "pyproject.toml").write_text("[project]\nname='demo'\nversion='0.0.0'\n", encoding="utf-8")
            (project / "README.md").write_text(
                "# Demo\n\n"
                "## Installation\n\n"
                "```bash\npip install -e .\n```\n\n"
                "## Usage\nUsage.\n\n"
                "## Examples\nExamples.\n\n"
                "## License\nMIT\n",
                encoding="utf-8",
            )

            result = readme_proof.audit_project(project, execute=True)
            codes = {finding.code for finding in result.findings}

            self.assertIn("RDP010", codes)
            self.assertEqual(result.executed_command_count, 0)

    def test_json_renderer_contains_summary(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            (project / "README.md").write_text(
                "# Demo\n\n"
                "## Installation\nInstall.\n\n"
                "## Usage\nUsage.\n\n"
                "## Examples\nExamples.\n\n"
                "## License\nMIT\n",
                encoding="utf-8",
            )

            result = readme_proof.audit_project(project)
            payload = readme_proof.render_json(result)

            self.assertIn('"status": "PASS"', payload)
            self.assertIn('"commands_found": 0', payload)

    def test_portable_output_scrubs_absolute_project_path(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            project = Path(temp_dir)
            (project / "README.md").write_text(
                "# Demo\n\n"
                "## Installation\nInstall.\n\n"
                "## Usage\nUsage.\n\n"
                "## Examples\nExamples.\n\n"
                "## License\nMIT\n",
                encoding="utf-8",
            )

            result = readme_proof.audit_project(project)
            report = readme_proof.render_markdown(result)
            portable = readme_proof.make_portable(report, result, "examples/demo", "README.md")

            self.assertIn("examples/demo", portable)
            self.assertNotIn(str(project), portable)


if __name__ == "__main__":
    unittest.main()
