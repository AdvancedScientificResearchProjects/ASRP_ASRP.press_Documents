"""Phone layout of the showcase (port of the ecosystem hub's tests/test_mobile.py, adapted to guide/figures/phone/):
every figure a page shows has a portrait twin, pages offer it, the twin is drawn for a narrow screen, each figure has a
folded text description equal to its SVG <desc>, and the generated tables fit a 390 px screen.

    python3 -m unittest discover -s tests/showcase
"""
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "showcase"))
import mobile_pictures as M  # noqa: E402

# The ASRP agent hierarchy (private) provides audit_svg; set ASRP_HIERARCHY to a checkout of it to run those tests.
HIERARCHY = Path(os.environ.get("ASRP_HIERARCHY") or "/nonexistent")
FIG = ROOT / "guide" / "figures"
PHONE = FIG / M.PHONE_DIR


def shown_figures():
    out = set()
    for page in M.pages():
        for src in re.findall(r'(?:!\[[^\]]*\]\(|<img\b[^>]*\bsrc=")([\w./-]+\.svg)', page.read_text(encoding="utf-8")):
            if "-mobile" not in src and "/figures/" in "/" + src:  # guide/icons/ are decorative, alt="", no twin
                out.add((page.parent / src).resolve())
    return out


class MobileTest(unittest.TestCase):
    def test_every_shown_figure_has_a_twin_and_every_twin_a_figure(self):
        shown = shown_figures()
        self.assertGreater(len(shown), 0)
        for svg in shown:
            self.assertTrue((svg.parent / M.twin(svg.name)).is_file(), f"no phone variant for {svg}")
        for tw in PHONE.glob("*.svg"):
            self.assertIn("-mobile", tw.name)
            self.assertTrue((FIG / tw.name.replace("-mobile", "")).is_file(), f"phone variant without desktop figure: {tw.name}")

    def test_twins_are_portrait_380_wide_with_readable_text(self):
        twins = sorted(PHONE.glob("*-mobile.*.svg"))
        self.assertEqual(len(twins), len(list(FIG.glob("*.svg"))))
        for svg in twins:
            raw = svg.read_text(encoding="utf-8")
            m = re.search(r'viewBox="\s*[-0-9.]+[ ,]+[-0-9.]+[ ,]+([0-9.]+)[ ,]+([0-9.]+)', raw)
            self.assertTrue(m, "no viewBox: " + svg.name)
            w, h = float(m.group(1)), float(m.group(2))
            self.assertLessEqual(w, 380.5, svg.name)
            self.assertGreater(h, w, svg.name + " is not portrait")
            sizes = [float(x) for x in re.findall(r'font-size\s*[=:]\s*["\']?([0-9.]+)', raw)]
            # the hub's phone rule: 12 units at 380 wide = 11.3 px in the 358 px column of a 390 px phone
            self.assertGreaterEqual(min(sizes), 12, svg.name + " has text below 12 units")

    def test_twin_carries_the_desktop_title_and_desc(self):
        for svg in FIG.glob("*.svg"):
            tw = svg.parent / M.twin(svg.name)
            a, b = svg.read_text(encoding="utf-8"), tw.read_text(encoding="utf-8")
            self.assertEqual(re.search(r"<title[^>]*>(.*?)</title>", a).group(1), re.search(r"<title[^>]*>(.*?)</title>", b).group(1))
            self.assertEqual(M.svg_desc(svg), M.svg_desc(tw), svg.name)

    def test_pages_offer_the_phone_variant_and_sources_exist(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/showcase/mobile_pictures.py"), "--check"], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout[-3000:])

    def test_twin_names(self):
        self.assertEqual(M.twin("guide/figures/x.en.svg"), "guide/figures/phone/x-mobile.en.svg")
        self.assertEqual(M.twin("figures/x.ru.svg"), "figures/phone/x-mobile.ru.svg")
        self.assertEqual(M.twin("x.svg"), "phone/x-mobile.svg")

    def test_markup_is_idempotent_and_keeps_alt(self):
        page = ROOT / "README.md"
        line = '![a "b" & c](guide/figures/what-is-kept.en.svg)'
        once = M.to_picture(line, page)
        self.assertIn('srcset="guide/figures/phone/what-is-kept-mobile.en.svg"', once)
        self.assertIn('alt="a &quot;b&quot; &amp; c"', once)
        self.assertEqual(M.to_picture(once, page), once)
        self.assertEqual(M.to_picture("![x](guide/figures/none.en.svg)", page), "![x](guide/figures/none.en.svg)")
        # `<picture>` written in prose is not markup: the figure on the next line is still wrapped
        prose = "Pages use `<picture>` here.\n" + line
        self.assertIn("<source", M.to_picture(prose, page).split("\n")[1])

    def test_figure_descriptions_equal_the_svg_desc(self):
        blocks = 0
        for page in [p for p in M.pages() if M.described(p)]:
            text = page.read_text(encoding="utf-8")
            for line in text.split("\n"):
                if not M.FIG_LINE.fullmatch(line):
                    continue
                src, alt = M.figure_of(line)
                desc = M.svg_desc(page.parent / src)
                tail = text.split(line, 1)[1]
                m = re.match(r"\n\n<details><summary>(Figure description|Описание рисунка)</summary>\n\n(.*?)\n\n</details>", tail, re.S)
                if desc and len(desc) > len(alt):
                    self.assertTrue(m, f"no description under {src} in {page}")
                    self.assertEqual(M.unescape_text(m.group(2)), desc, f"{src} in {page}")
                    self.assertEqual(m.group(1), "Описание рисунка" if src.endswith(".ru.svg") else "Figure description")
                    blocks += 1
                else:
                    self.assertFalse(m, f"description under {src} although the desc is no longer than the alt")
        self.assertGreaterEqual(blocks, 16)  # 4 figures on each of README, README.ru, FIGURES, FIGURES.ru

    def test_descriptions_are_idempotent_and_replace(self):
        page = ROOT / "README.md"
        line = ('<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/what-is-kept-mobile.en.svg">'
                '<img src="guide/figures/what-is-kept.en.svg" alt="x"></picture>')
        once = M.add_descriptions(line + "\n\nnext", page)
        self.assertIn("<summary>Figure description</summary>", once)
        self.assertEqual(M.add_descriptions(once, page), once)
        stale = once.replace("<details><summary>Figure description</summary>\n\n", "<details><summary>Figure description</summary>\n\nOLD ")
        self.assertEqual(M.add_descriptions(stale, page), once)

    def test_generated_tables_have_at_most_three_columns(self):
        """Tables written by the generators (not the ones carried over from the previous README) stay narrow."""
        pages = ["guide/CATALOG.md", "guide/CATALOG.ru.md", "guide/FIGURES.md", "guide/FIGURES.ru.md",
                 "guide/knowledge/README.md", "guide/knowledge/README.ru.md", "guide/README.md", "guide/README.ru.md",
                 "press-mentions/README.md", "press-mentions/README.ru.md"]
        for rel in pages:
            for line in (ROOT / rel).read_text(encoding="utf-8").split("\n"):
                if re.match(r"^\|[-: |]+\|$", line.strip()):
                    self.assertLessEqual(line.count("|") - 1, 3, f"{rel}: {line}")

    def test_phone_audit_report_lists_only_carried_over_readme_parts(self):
        """guide/qa/mobile_audit.json (tools/showcase/mobile_audit.py): no generated page has a finding; the README
        findings are the previous README's own tables and folder tree, kept as they were."""
        data = json.loads((ROOT / "guide/qa/mobile_audit.json").read_text(encoding="utf-8"))
        carried = {"Data Classification", "Классификация данных", "Экосистема ASRP", "ASRP Ecosystem", "Навигационный индекс", "Navigation index"}
        for page in data["pages"]:
            for issue in page["issues"]:
                # the folder tree moved from the README to the site map (guide/README*.md) and scrolls there
                self.assertIn(page["page"], ("README.md", "README.ru.md", "guide/README.md", "guide/README.ru.md"), f"{page['page']}: {issue}")
                if issue["kind"] == "table_scroll":
                    self.assertIn(issue["under"], carried, issue)
                else:
                    self.assertEqual(issue["kind"], "code_scroll", issue)

    @unittest.skipUnless((HIERARCHY / "src/asrp_hierarchy/actions/design_media.py").exists(), "ASRP_HIERARCHY not set (private agent hierarchy, audit_svg)")
    def test_twins_pass_the_hierarchy_audit_at_390(self):
        code = ("import json,sys; from pathlib import Path; from asrp_hierarchy.actions.design_media import audit_svg; "
                "print(json.dumps([audit_svg(Path(a), display_width=390, min_px=9) for a in sys.argv[1:]]))")
        svgs = [str(p) for p in sorted(PHONE.glob("*.svg"))]
        r = subprocess.run([sys.executable, "-c", code, *svgs], capture_output=True, text=True, cwd=str(HIERARCHY),
                           env={**os.environ, "PYTHONPATH": str(HIERARCHY / "src")})
        if r.returncode != 0 and "ModuleNotFoundError" in r.stderr:
            self.skipTest(r.stderr.strip().splitlines()[-1])
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        for res in json.loads(r.stdout):
            self.assertEqual(res["verdict"], "PASS", f"{res['file']}: {res['findings']}")
            self.assertGreaterEqual(res["min_display_px"], 12, res["file"])


if __name__ == "__main__":
    unittest.main()
