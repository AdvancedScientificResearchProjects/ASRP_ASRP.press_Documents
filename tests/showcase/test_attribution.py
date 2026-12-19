"""Attribution labels: every entry has a valid `attribution:` and the generated labels and NOTICE.md are current."""
import subprocess
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


class AttributionTest(unittest.TestCase):
    def test_every_entry_has_attribution(self):
        for mp in sorted((ROOT / "press-mentions").glob("*/meta.yaml")):
            m = yaml.safe_load(mp.read_text(encoding="utf-8"))
            self.assertIn(m.get("attribution"), ("third-party", "asrp-publication"), mp.parent.name)

    def test_labels_current(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "attribution.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_every_article_labelled(self):
        for f in sorted((ROOT / "press-mentions").glob("*/article.*.md")):
            lines = f.read_text(encoding="utf-8").split("\n")
            self.assertTrue(lines[2].startswith("> **"), f)
            if f.name != "article.ru.md":
                self.assertIn("Machine translation by ASRP", lines[4], f)


if __name__ == "__main__":
    unittest.main()
