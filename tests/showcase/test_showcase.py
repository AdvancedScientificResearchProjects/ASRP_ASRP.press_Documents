"""Showcase layer tests (port of ASRP_Agents_Hierarchy tests/showcase/test_showcase.py).

    python3 -m unittest discover -s tests/showcase
Needs PyYAML (the facts read YAML). The SVG audit test runs only when ASRP_Agents_Hierarchy is checked out next to
this repository (it is the hierarchy's instrument, used in place, never copied).
"""
import json
import os
import re
import subprocess
import sys
import unittest
import xml.dom.minidom
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "showcase"))
import build_pages as B  # noqa: E402
import showcase_facts as F  # noqa: E402
import verify_no_loss as V  # noqa: E402

HIERARCHY = Path(os.environ.get("ASRP_HIERARCHY", ROOT.parent / "ASRP_Agents_Hierarchy"))


def _has_base():
    return subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", F.base_ref() + "^{commit}"], capture_output=True).returncode == 0


@unittest.skipUnless(_has_base(), "base commit of the showcase layer not present in this clone")
class ShowcaseTests(unittest.TestCase):
    def test_verify_no_loss_passes(self):
        r = subprocess.run([sys.executable, "-I", str(ROOT / "tools/showcase/verify_no_loss.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-3000:])
        self.assertIn("RESULT PASS", r.stdout)

    def test_pages_are_regenerable(self):
        for rel, content in B.outputs().items():
            data = content if isinstance(content, bytes) else content.encode("utf-8")
            self.assertEqual((ROOT / rel).read_bytes(), data, f"{rel} is stale: run python3 tools/showcase/build_pages.py")

    def test_numbers_match_files(self):
        f = F.facts()
        folders = [d for d in (ROOT / "press-mentions").iterdir() if (d / "meta.yaml").exists()]
        self.assertEqual(f["pieces"], len(folders))
        self.assertEqual(f["full_text"], sum((d / "article.ru.md").exists() for d in folders))
        self.assertEqual(sum(f["status"].values()), f["pieces"])
        for name in ("README.md", "README.ru.md"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn(f"| {f['pieces']} |", text)
            self.assertIn(f"| {f['k']['findings']} |", text)

    def test_archive_is_byte_identical(self):
        for name, arch in V.ARCHIVE.items():
            old = subprocess.run(["git", "-C", str(ROOT), "show", f"{F.base_ref()}:{name}"], capture_output=True, check=True).stdout
            self.assertEqual((ROOT / arch).read_bytes(), old)

    def test_new_relative_links_and_anchors_resolve(self):
        tracked = set(F.git("ls-files").splitlines())
        dirs = {p.rsplit("/", i)[0] for p in tracked for i in range(1, p.count("/") + 1)}
        pages = ["README.md", "README.ru.md"] + sorted(p for p in tracked if p.startswith("guide/") and p.endswith(".md"))

        def ids(page):
            text = (ROOT / page).read_text(encoding="utf-8")
            out = set(re.findall(r'<a id="([^"]+)"', text))
            for h in re.findall(r"^#{1,6} (.+)$", text, re.M):
                out.add(re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-"))
            return out

        for page in pages:
            base = Path(page).parent
            text = (ROOT / page).read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^)\s]*)\)", text) + re.findall(r'(?:src|srcset)="([^"]+)"', text):
                if not target or re.match(r"^[a-z]+:", target):
                    continue
                path, _, frag = target.partition("#")
                rel = os.path.normpath(str(base / path)).rstrip("/") if path else page
                self.assertTrue(rel in tracked or rel in dirs, f"{page}: {target}")
                if frag and rel.endswith(".md") and rel in tracked:
                    self.assertIn(frag, ids(rel), f"{page}: anchor {target}")

    def test_split_text_halves(self):
        self.assertEqual(V.split_text("[View / Просмотр](https://x)"), ("[View](https://x)", "[Просмотр](https://x)"))
        self.assertEqual(V.split_text("**Live — metadata only / Живая — только метаданные**"),
                         ("**Live — metadata only**", "**Живая — только метаданные**"))
        self.assertEqual(V.split_text("**Last Updated / Последнее обновление:** July 2026 / Июль 2026"),
                         ("**Last Updated:** July 2026", "**Последнее обновление:** Июль 2026"))

    def test_svgs_are_wellformed_and_follow_the_palette(self):
        svgs = sorted((ROOT / "guide/figures").glob("*.svg"))
        self.assertEqual(len(svgs), 6)
        for p in svgs:
            text = p.read_text(encoding="utf-8")
            xml.dom.minidom.parseString(text)
            self.assertIn("<title", text)
            self.assertNotIn('font-family="Helvetica', text)
            fills = set(re.findall(r'fill="(#[0-9a-fA-F]{6})"', text))
            self.assertGreaterEqual(len(fills), 3, p.name)

    @unittest.skipUnless((HIERARCHY / "src/asrp_hierarchy/actions/design_media.py").exists(), "ASRP_Agents_Hierarchy not checked out next to this repository")
    def test_svgs_pass_the_hierarchy_audit(self):
        code = ("import json,sys; from pathlib import Path; from asrp_hierarchy.actions.design_media import audit_svg; "
                "print(json.dumps([audit_svg(Path(a), display_width=830, min_px=9) for a in sys.argv[1:]]))")
        svgs = [str(p) for p in sorted((ROOT / "guide/figures").glob("*.svg"))]
        r = subprocess.run([sys.executable, "-c", code, *svgs], capture_output=True, text=True, cwd=str(HIERARCHY),
                           env={**os.environ, "PYTHONPATH": str(HIERARCHY / "src")})
        if r.returncode != 0 and "ModuleNotFoundError" in r.stderr:
            self.skipTest(r.stderr.strip().splitlines()[-1])
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        for res in json.loads(r.stdout):
            self.assertEqual(res["verdict"], "PASS", f"{res['file']}: {res['findings']}")

    def test_knowledge_views_up_to_date(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/build_knowledge_views.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_no_pyc_tracked(self):
        self.assertFalse([p for p in F.git("ls-files").splitlines() if p.endswith(".pyc")])

    def test_no_new_email_addresses(self):
        allowed = {"info@asrp.tech"}
        for page in ["README.md", "README.ru.md"] + [p for p in F.git("ls-files").splitlines() if p.startswith("guide/")]:
            text = (ROOT / page).read_text(encoding="utf-8", errors="ignore")
            found = set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text)) - allowed
            self.assertFalse(found, page)


if __name__ == "__main__":
    unittest.main()
