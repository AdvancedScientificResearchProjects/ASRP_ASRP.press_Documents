"""Showcase layer tests (port of ASRP_Agents_Hierarchy tests/showcase/test_showcase.py).

    python3 -m unittest discover -s tests/showcase
Needs PyYAML (tools/requirements.txt). The SVG audit test runs only when ASRP_HIERARCHY points at a checkout of the
private ASRP agent hierarchy (its instrument is used in place, never copied).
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
import figures as G  # noqa: E402
import showcase_facts as F  # noqa: E402
import verify_no_loss as V  # noqa: E402

# The ASRP agent hierarchy (private) provides audit_svg; set ASRP_HIERARCHY to a checkout of it to run those tests.
HIERARCHY = Path(os.environ.get("ASRP_HIERARCHY") or "/nonexistent")


@unittest.skipUnless(F.has_base(), "base commit of the showcase layer not present in this clone (fetch-depth 0)")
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
        """The archive equals the base blob after the documented redactions (private links, superseded notice and
        blocks), and every redaction is used."""
        used = set()
        for name, arch in V.ARCHIVE.items():
            old = subprocess.run(["git", "-C", str(ROOT), "show", f"{F.base_ref()}:{name}"], capture_output=True, check=True).stdout
            red, u = V.redact(name, old)
            self.assertEqual(V.redact(name, red)[0], red)  # the link redaction is idempotent
            arch_bytes, u = V.archived(name, old)
            used |= u
            self.assertEqual((ROOT / arch).read_bytes(), arch_bytes)
            self.assertTrue(arch_bytes.decode("utf-8").startswith(V.REDACTIONS["superseded"]["files"][name]["notice"]))
        bad, more = V.in_place_superseded(lambda p: (ROOT / p).read_text(encoding="utf-8") if (ROOT / p).exists() else None)
        self.assertEqual(bad, [])
        used |= more
        self.assertEqual(used, {r["name"] for r in V.REDACTIONS["private_repositories"]} | V.supersede_ids() | V.supersede_ids(True))

    def test_new_relative_links_and_anchors_resolve(self):
        tracked = set(F.git("ls-files").splitlines())
        dirs = {p.rsplit("/", i)[0] for p in tracked for i in range(1, p.count("/") + 1)}
        pages = ["README.md", "README.ru.md"] + sorted(p for p in tracked if p.startswith("guide/") and p.endswith(".md"))
        # the registry pair and the entry pages: their crumbs point at the catalog's year anchors
        pages += sorted(p for p in tracked if p.startswith("press-mentions/") and p.endswith("/README.md") or p == "press-mentions/README.ru.md")

        def ids(page):
            text = (ROOT / page).read_text(encoding="utf-8")
            out = set(re.findall(r'<a id="([^"]+)"', text))
            for h in re.findall(r"^#{1,6} (.+)$", text, re.M):
                out.add(re.sub(r"[^\w\- ]", "", h.strip().lower()).replace(" ", "-"))
            return out

        for page in pages:
            base = Path(page).parent
            text = (ROOT / page).read_text(encoding="utf-8")
            for target in (re.findall(r"\]\(([^)\s]*)\)", text) + re.findall(r'(?:src|srcset)="([^"]+)"', text)
                           + re.findall(r'href="([^"]+)"', text)):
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
        """Every drawn SVG uses only the colours and fonts of the vendored hub theme (tools/theme/asrp-dark.json) and of
        the press layer over it (tools/theme/press.json)."""
        theme = json.loads((ROOT / "tools/theme/asrp-dark.json").read_text(encoding="utf-8"))
        press = json.loads((ROOT / "tools/theme/press.json").read_text(encoding="utf-8"))
        palette = {c.upper() for c in theme["colors"].values()} | {c.upper() for c in press["colors"].values()}
        svgs = sorted((ROOT / "guide/figures").rglob("*.svg")) + sorted((ROOT / "guide/icons").glob("*.svg"))
        self.assertEqual(len(list((ROOT / "guide/figures").glob("*.svg"))), 2 * len(G.FIGS))
        for p in svgs:
            text = p.read_text(encoding="utf-8")
            xml.dom.minidom.parseString(text)
            self.assertIn("<title" if "/icons/" not in p.as_posix() else "aria-hidden", text)
            colours = {c.upper() for c in re.findall(r'(?:fill|stroke|stop-color)="(#[0-9a-fA-F]{6})"', text)}
            self.assertLessEqual(colours, palette, f"{p.name}: colours outside asrp-dark + press: {colours - palette}")
            for fam in re.findall(r'font-family="([^"]+)"', text):
                self.assertIn(fam.replace("&#x27;", "'"), (theme["fonts"]["sans"], theme["fonts"]["mono"], press["fonts"]["serif"]), p.name)

    def test_press_layer_only_adds_and_stays_legible(self):
        """tools/theme/press.json adds tokens and never redefines a hub token; each of its colours reads at WCAG AA
        (4.5:1) on every card surface of the hub theme."""
        hub = json.loads((ROOT / "tools/theme/asrp-dark.json").read_text(encoding="utf-8"))
        press = json.loads((ROOT / "tools/theme/press.json").read_text(encoding="utf-8"))
        self.assertFalse(set(press["colors"]) & set(hub["colors"]))
        self.assertFalse(set(press["fonts"]) & set(hub["fonts"]))

        def lum(h):
            c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
            return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        for name, fg in press["colors"].items():
            for surface in ("bg", "bg2", "panel", "panel_hi"):
                a, b = sorted((lum(fg), lum(hub["colors"][surface])), reverse=True)
                self.assertGreaterEqual((a + .05) / (b + .05), 4.5, f"{name} on {surface}")

    def test_venues_keep_their_own_glyph(self):
        """Independent press, ASRP's own channels and ASRP authors on third-party platforms never share a glyph."""
        C = G.THEME["colors"]
        shapes = {v: G.glyph(C, v, 10, 10) for v in G.VENUES}
        self.assertEqual(len(set(shapes.values())), 3)
        self.assertIn(C["accent"], shapes["third-party"])
        for v in ("asrp-channel", "asrp-author-platform"):
            self.assertIn(C["implemented"], shapes[v])
            self.assertNotIn(C["accent"], shapes[v])
        self.assertNotIn(C["implemented"], shapes["third-party"])

    def test_theme_is_the_hubs(self):
        """tools/theme/asrp-dark.json is vendored byte for byte; figures.py reads it and no colour of its own."""
        self.assertEqual(G.HUB_THEME, json.loads((ROOT / "tools/theme/asrp-dark.json").read_text(encoding="utf-8")))
        src = (ROOT / "tools/showcase/figures.py").read_text(encoding="utf-8")
        self.assertFalse(re.findall(r'"#[0-9A-Fa-f]{6}"', src), "figures.py hard-codes a colour")

    def test_figures_encode_attribution_and_one_as_of(self):
        f = F.facts()
        for p in sorted((ROOT / "guide/figures").rglob("*.svg")):
            text = p.read_text(encoding="utf-8")
            self.assertIn(f["as_of"], text, p.name)
        banner = (ROOT / "guide/figures/hero-banner.en.svg").read_text(encoding="utf-8")
        for y, a in f["attribution_by_year"].items():
            if y != "none":
                self.assertIn(f"{y}: {a['third-party']} · {a['asrp-publication']}", banner)
        kept = (ROOT / "guide/figures/what-is-kept.en.svg").read_text(encoding="utf-8")
        self.assertIn(f"on {f['labels_on_pages']['third-party']} of {f['attribution']['third-party']} third-party", kept)

    def test_current_anchors_kept(self):
        """The ids public links may point at (tests/showcase/anchors.json, README twins at main 6c19bd2) stay."""
        snap = json.loads((ROOT / "tests/showcase/anchors.json").read_text(encoding="utf-8"))["anchors"]
        for name, ids in snap.items():
            new = (ROOT / name).read_text(encoding="utf-8")
            self.assertFalse(set(ids) - (V.heading_ids(new) | V.explicit_ids(new)), name)

    def test_generated_pages_open_with_the_hub_head(self):
        """Language switch on line 1 (hub form), then the GEN note, the section bar and the trail from the root."""
        for rel in ("README.md", "guide/CATALOG.md", "guide/FIGURES.md", "guide/README.md", "guide/knowledge/README.md",
                    "press-mentions/README.md", "guide/qa/PHONE_CHECK.md"):
            for name in (rel, rel[:-3] + ".ru.md"):
                first = (ROOT / name).read_text(encoding="utf-8").split("\n", 1)[0]
                self.assertRegex(first, r"^\*\*(English \| \[Русский\]\(\S+\.ru\.md\)|\[English\]\(\S+\.md\) \| Русский)\*\*$", name)
                if name not in ("README.md", "README.ru.md"):
                    self.assertIn(" › ", (ROOT / name).read_text(encoding="utf-8").split("\n# ", 1)[0], name)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("img.shields.io", readme)
        self.assertLess(readme.index("Third-party material, kept for the record"), readme.index("hero-banner"))
        self.assertEqual(len(re.findall(r"\[View\]|\[Просмотр\]", readme + (ROOT / "README.ru.md").read_text(encoding="utf-8"))), 0)

    @unittest.skipUnless((HIERARCHY / "src/asrp_hierarchy/actions/design_media.py").exists(), "ASRP_HIERARCHY not set (private agent hierarchy, audit_svg)")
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


class PublicTextTests(unittest.TestCase):
    """What a public reader sees: no private repository links, no sibling paths, the facts as documented."""
    # ASRP_Research_Hub is public since 2026-12 (gh repo view: visibility PUBLIC) and is linked; its _Sensitive twin is not.
    PRIVATE = ("asrp.memory", "ASRP_All_Memory", "asrp-portfolio-public", "ASRP_Research_Hub_Sensitive", "ASRP_Agents_Hierarchy", "Model_Vault",
               "Models_Vault", "asrp.research-hub", "Banchenko_Dream_Research_Study", "ASRP_Arcanum12th_Documents")

    def public_files(self):
        out = ["README.md", "README.ru.md", "metadata.yaml", "AGENTS.md", "CLAUDE.md", "SECURITY.md", "SECURITY.ru.md",
               "CONTRIBUTING.md", "CONTRIBUTING.ru.md", ".asrp/project.yaml", ".asrp/knowledge-views.yaml",
               "tools/showcase/waivers.json", "tools/showcase/redactions.json", "llms.txt", "press-mentions/README.md",
               "press-mentions/README.ru.md"]
        out += sorted(str(p.relative_to(ROOT)) for p in (ROOT / "archive").glob("*"))
        return out + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "guide").rglob("*") if p.suffix in (".md", ".json", ".svg"))

    def test_no_private_repository_links_or_sibling_paths(self):
        for rel in self.public_files():
            text = (ROOT / rel).read_text(encoding="utf-8")
            for name in self.PRIVATE:
                self.assertNotRegex(text, r"github\.com/[\w.-]+/" + re.escape(name), f"{rel}: link to private {name}")
            if not rel.startswith(("guide/", "press-mentions/")):  # pages in sub-folders link back up the tree (../README.md)
                self.assertNotRegex(text, r"(?<![\w.])\.\./(?!README|press-mentions|knowledge|guide)", f"{rel}: sibling path")

    def test_documented_facts(self):
        for rel in ("README.md", "README.ru.md", "metadata.yaml"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("Advanced Scientific Research Projects LLC", text, rel)
            self.assertNotIn("LLP", text.replace("limited liability partnership", ""), rel)
            self.assertNotIn("+ PCT", text, rel)
            self.assertNotIn("KZ 413554", text, rel)
        for rel in ("README.md", "README.ru.md"):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("KZ 2026/0347.1", text)
            self.assertIn("TXu002116250", text)
            for wrong in ("ПНИР.", "ГСП", "Система питания организма", "grounding patents", "патенты-основания"):
                self.assertNotIn(wrong, text, rel)

    def test_russian_page_has_no_english_sentences(self):
        text = (ROOT / "README.ru.md").read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        text = re.sub(r"`[^`]*`|\([^)]*\)|<[^>]+>|\[[^\]]*\]\([^)]*\)", " ", text)
        for sent in re.split(r"(?<=[.!?])\s+", text):
            words = re.findall(r"[A-Za-z]{3,}", sent)
            cyr = re.findall(r"[А-Яа-яЁё]{3,}", sent)
            self.assertFalse(len(words) >= 6 and not cyr, f"English sentence on the Russian page: {sent[:120]}")

    def test_old_anchors_kept(self):
        old = (ROOT / V.ARCHIVE["README.md"]).read_text(encoding="utf-8")
        for name in ("README.md", "README.ru.md"):
            new = (ROOT / name).read_text(encoding="utf-8")
            have = V.heading_ids(new) | V.explicit_ids(new)
            self.assertFalse(V.heading_ids(old) - have, name)

    def test_knowledge_views_hide_private_research(self):
        cfg = (ROOT / ".asrp/knowledge-views.yaml").read_text(encoding="utf-8")
        self.assertIn("hub_public: true", cfg)
        for p in sorted((ROOT / "guide/knowledge").glob("*")):
            text = p.read_text(encoding="utf-8")
            for m in re.finditer(r"\b(research-hub|banchenko-dream-research|[a-z0-9-]+-study):(\S+)", text):
                self.assertTrue(m.group(2).startswith("(private") or m.group(2).startswith("not"), f"{p.name}: {m.group(0)}")


class DateHandlingTests(unittest.TestCase):
    def test_year_only_and_undated_entries(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import press_data as P
        self.assertEqual(P.date_kind("2024"), "year")
        self.assertEqual(P.date_kind(None), "none")
        self.assertEqual(P.date_kind("2024-03-01"), "day")
        f = F.facts()
        self.assertEqual(sum(f["by_year"].values()) + len(f["undated"]), f["pieces"])
        self.assertNotIn("None", f["by_year"])
        lo, hi = B.axis(f)
        self.assertEqual((str(lo), str(hi)), (f["date_first"][:4], max(f["by_year"])))
        self.assertTrue(all(0 <= B._frac(p["date"], (lo, hi)) <= 1 for p in F.pieces() if p["date"]))


if __name__ == "__main__":
    unittest.main()
