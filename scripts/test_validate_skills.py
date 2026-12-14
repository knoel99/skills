import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class PackagingTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        repo = Path(__file__).resolve().parents[1]
        (self.root / "scripts").mkdir()
        self.script = self.root / "scripts/validate_skills.py"
        shutil.copy(repo / "scripts/validate_skills.py", self.script)
        shutil.copy(repo / "plugin.json", self.root)
        self.skill = self.root / "skills/demo"
        self.skill.mkdir(parents=True)
        (self.skill / "SKILL.md").write_text("---\nname: demo\ndescription: Try demo\n---\n# Demo\n")

    def validate(self, *args, status=0):
        result = subprocess.run([sys.executable, self.script, *args], capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stdout + result.stderr)
        return result.stdout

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
        self.assertEqual(json.loads(market.read_text())["plugins"][0]["source"], "./")

    def test_rejects_client_fields_in_portable_manifest(self):
        path = self.root / "plugin.json"
        path.write_text(json.dumps({**json.loads(path.read_text()), "skills": "./skills/"}))
        self.assertIn("unknown fields: skills", self.validate("--sync", status=1))
