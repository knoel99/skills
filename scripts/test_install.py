import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


class InstallTest(unittest.TestCase):
    def test_links_and_migration(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            installer = root / "scripts/install.sh"
            installer.parent.mkdir()
            shutil.copy(Path(__file__).with_name("install.sh"), installer)
            skills = root / "skills"
            for name in ("fresh", "moved", "story", "folder", "foreign", "broken"):
                (skills / name).mkdir(parents=True)
                (skills / name / "SKILL.md").touch()

            env = dict(os.environ, HOME=tmp, SKILLS_DIR="", CLAUDE_SKILLS_DIR="")
            subprocess.run([installer], env=env, check=True)
            self.assertTrue((root / ".claude/skills/fresh/SKILL.md").is_file())
            env["CLAUDE_SKILLS_DIR"] = str(root / "custom")
            subprocess.run([installer], env=env, check=True)
            self.assertTrue((root / "custom/fresh/SKILL.md").is_file())

            dest = root / "other skills"
            env["SKILLS_DIR"] = str(dest)
            dest.mkdir()
            (dest / "moved").symlink_to(skills / "grokbot/moved")
            (dest / "story").symlink_to(skills / "general/story")
            (dest / "removed").symlink_to(skills / "removed")
            (dest / "folder").mkdir()
            (dest / "foreign").symlink_to(root / "custom")
            (dest / "broken").symlink_to(root / "missing")
            for _ in range(2):
                subprocess.run([installer], env=env, check=True)
                for name in ("fresh", "moved", "story"):
                    self.assertEqual((dest / name).readlink(), skills / name)
                self.assertFalse((dest / "removed").is_symlink())
                self.assertEqual(list((dest / "folder").iterdir()), [])
                self.assertEqual((dest / "foreign").readlink(), root / "custom")
                self.assertEqual((dest / "broken").readlink(), root / "missing")
