"""Checks for asrp.press. Run: python3 -m unittest discover -s tests"""
import json
import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_knowledge_views as bkv  # noqa: E402
import build_press as bp  # noqa: E402
import press_data as pdata  # noqa: E402

PAGES = ["README.md", "SECURITY.md", "CONTRIBUTING.md", "press-mentions/README.md", "docs/knowledge/README.md"]
CYR = re.compile(r"[А-Яа-яЁё]")


def run(*args):
    return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)


class Generated(unittest.TestCase):
    def test_press_outputs_up_to_date_and_visuals_fit(self):
        r = run("tools/build_press.py", "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_knowledge_views_up_to_date(self):
        r = run("tools/build_knowledge_views.py", "--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_svgs_parse_and_keep_the_font_floor(self):
        svgs = sorted((ROOT / "docs" / "visuals").glob("*.svg"))
        self.assertEqual(len(svgs), 6)
        for p in svgs:
            root = ET.parse(p).getroot()
            sizes = [float(t.get("font-size")) for t in root.iter("{http://www.w3.org/2000/svg}text")]
            # 900-wide viewBox shown at about 830 px on GitHub: 13 px stays at 12 px or more
            self.assertGreaterEqual(min(sizes), 13, p.name)
            self.assertIn("prefers-color-scheme: dark", p.read_text(encoding="utf-8"), p.name)


class Registry(unittest.TestCase):
    def test_every_piece_is_listed(self):
        slugs = [p["slug"] for p in pdata.load_pieces()]
        reg_en = (ROOT / "press-mentions/README.md").read_text(encoding="utf-8")
        reg_ru = (ROOT / "press-mentions/README.ru.md").read_text(encoding="utf-8")
        meta = (ROOT / "press-mentions/meta.yaml").read_text(encoding="utf-8")
        index = {e["slug"] for e in json.loads((ROOT / "press-mentions/index.json").read_text(encoding="utf-8"))}
        for s in slugs:
            self.assertIn(f"]({s}/)", reg_en, s)
            self.assertIn(f"]({s}/)", reg_ru, s)
            self.assertIn(f"id: {s}\n", meta, s)
            self.assertIn(s, index, f"{s} missing from index.json — run node scripts/build-index.mjs")

    def test_counts_match_the_files(self):
        c = json.loads((ROOT / "docs/counts.json").read_text(encoding="utf-8"))
        folders = [d for d in (ROOT / "press-mentions").iterdir() if (d / "meta.yaml").exists()]
        self.assertEqual(c["pieces"], len(folders))
        self.assertEqual(c["full_text"], sum((d / "article.ru.md").exists() for d in folders))
        self.assertEqual(sum(c["status"].values()), len(folders))


class Pages(unittest.TestCase):
    def md_files(self):
        for p in ROOT.rglob("*.md"):
            rel = p.relative_to(ROOT).as_posix()
            if rel.startswith(("node_modules/", ".git/")) or re.search(r"/article\.\w\w\.md$", rel):
                continue
            yield p

    def test_relative_links_resolve(self):
        bad = []
        for p in self.md_files():
            for target in re.findall(r"\]\(([^)\s]+)\)", p.read_text(encoding="utf-8")):
                if re.match(r"^(https?:|mailto:|#)", target):
                    continue
                path = target.split("#")[0]
                if path and not (p.parent / path).exists():
                    bad.append(f"{p.relative_to(ROOT)} → {target}")
        self.assertEqual(bad, [])

    def test_every_page_has_a_russian_twin_and_a_way_back(self):
        for en in PAGES:
            ru = en[:-3] + ".ru.md"
            self.assertTrue((ROOT / ru).exists(), ru)
            for page in (en, ru):
                first = (ROOT / page).read_text(encoding="utf-8").split("\n")
                if page not in ("README.md", "README.ru.md"):
                    self.assertTrue(first[0].startswith("[← "), f"{page}: no breadcrumb on line 1")
                self.assertTrue(any("[Русский](" in l or "[English](" in l for l in first[:8]), f"{page}: no language switch")

    def test_language_isolation_in_headings(self):
        for en in PAGES:
            ru = en[:-3] + ".ru.md"
            for line in (ROOT / en).read_text(encoding="utf-8").splitlines():
                if line.startswith("#"):
                    self.assertIsNone(CYR.search(line), f"{en}: Cyrillic in heading {line!r}")
            heads = [l for l in (ROOT / ru).read_text(encoding="utf-8").splitlines() if l.startswith("## ")]
            for line in heads:
                if not re.match(r"^## \d{4}$", line):
                    self.assertIsNotNone(CYR.search(line), f"{ru}: English heading {line!r}")

    def test_no_new_email_addresses(self):
        allowed = {"info@asrp.tech"}
        found = set()
        for p in list(self.md_files()) + list(ROOT.glob("*.yaml")) + list((ROOT / ".asrp").glob("*.yaml")):
            found |= {e.rstrip(".") for e in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", p.read_text(encoding="utf-8"))}
        self.assertEqual(found - allowed, set())

    def test_patent_wording(self):
        for page in ("README.md", "README.ru.md", "metadata.yaml"):
            text = (ROOT / page).read_text(encoding="utf-8").lower()
            for bad in ("patent portfolio", "патентный портфель", "company's patent", "патент компании", "grounding patents"):
                self.assertNotIn(bad, text, page)


class Visibility(unittest.TestCase):
    def test_public_hub_hides_private_research_ids(self):
        corner, pieces = pdata.load_corner(), pdata.load_pieces()
        private = bkv.Hub(corner, pieces, {"hub_public": False})
        public = bkv.Hub(corner, pieces, {"hub_public": True, "public_corners": []})
        some = next(lr["target"] for lr in bkv.links_research(private))
        self.assertIn(some, bkv.render(private, "en"))
        self.assertNotIn(some, bkv.render(public, "en"))
        self.assertNotIn(some, json.dumps(bkv.views_data(public), ensure_ascii=False))
        opened = bkv.Hub(corner, pieces, {"hub_public": True, "public_corners": [some.split(":")[0]]})
        self.assertIn(some, bkv.render(opened, "en"))


if __name__ == "__main__":
    unittest.main()
