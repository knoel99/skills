import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class PackagingTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "scripts").mkdir()
        self.script = self.root / "scripts/validate_skills.py"
        shutil.copy(REPO / "scripts/validate_skills.py", self.script)
        shutil.copy(REPO / "plugin.json", self.root)
        self.skill = self.root / "skills/demo"
        self.skill.mkdir(parents=True)
        (self.skill / "SKILL.md").write_text("---\nname: demo\ndescription: Try demo\n---\n# Demo\n")

    def validate(self, *args, status=0):
        result = subprocess.run([sys.executable, self.script, *args], capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result.stdout

    def test_readme_lists_the_shipped_skills(self):
        readme = (REPO / "README.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\((skills/[^)]+/SKILL\.md)\)", readme)
        shipped = [p.relative_to(REPO).as_posix() for p in REPO.glob("skills/*/SKILL.md")]
        self.assertCountEqual(links, shipped)

    def test_sync_builds_all_client_manifests(self):
        self.validate("--sync")
        plugin = json.loads((self.root / "plugin.json").read_text())
        for path in (
            "gemini-extension.json",
            ".claude-plugin/plugin.json",
            ".codex-plugin/plugin.json",
            ".cursor-plugin/plugin.json",
        ):
            with self.subTest(path=path):
                manifest = json.loads((self.root / path).read_text())
                self.assertEqual(manifest["name"], plugin["name"])
                self.assertEqual(manifest["version"], plugin["version"])
        sources = {
            ".claude-plugin": "./",
            ".cursor-plugin": "./",
            ".agents/plugins": {"source": "local", "path": "./"},
            ".grok-plugin": {"source": "url", "url": plugin["repository"].removesuffix(".git") + ".git"},
        }
        for directory, source in sources.items():
            with self.subTest(directory=directory):
                market = json.loads((self.root / directory / "marketplace.json").read_text())
                (entry,) = market["plugins"]
                self.assertEqual(entry["name"], plugin["name"])
                self.assertEqual(entry["source"], source)

    def test_invalid_skill_metadata(self):
        self.validate("--sync")
        for name, description in (("other", "Try demo"), ("demo", '""')):
            with self.subTest(name=name, description=description):
                (self.skill / "SKILL.md").write_text(
                    f"---\nname: {name}\ndescription: {description}\n---\n# Demo\n"
                )
                self.assertIn("demo", self.validate(status=1))

    def test_flat_skills_only(self):
        self.validate("--sync")
        group = self.root / "skills/group"
        group.mkdir()
        self.skill.rename(group / "demo")
        self.assertIn("skills/group/demo/SKILL.md", self.validate(status=1))

    def test_sync_repairs_stale_catalog(self):
        self.validate("--sync")
        market = self.root / ".claude-plugin/marketplace.json"
        market.write_text("{}")
        self.assertIn("marketplace.json", self.validate(status=1))
        self.assertEqual(market.read_text(), "{}")
        self.validate("--sync")
        self.validate()

    def test_rejects_client_fields_in_portable_manifest(self):
        path = self.root / "plugin.json"
        path.write_text(json.dumps({**json.loads(path.read_text()), "skills": "./skills/"}))
        self.assertRegex(self.validate("--sync", status=1), r"\bskills\b")
