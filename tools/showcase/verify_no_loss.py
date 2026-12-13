#!/usr/bin/env python3
"""Prove the showcase layer of asrp.press lost nothing. Stdlib only; compares git blob ids.

Port of ASRP_Agents_Hierarchy tools/showcase/verify_no_loss.py (same checks, same output format). Differences, all
because of this repository's base, none loosens a check:
  * the base README.md is one bilingual page (EN and RU interleaved in headings, cells and lines). The rule "every
    segment of the old README is present in the new README of the same language" (H7) is applied to the language
    projections of each old segment: `split_text` cuts "English / Русский" pairs, "**Label / Метка:** text / текст"
    lines and "[Text / Текст](url)" links into their English and Russian halves; the English half must be in
    README.md, the Russian half in README.ru.md. A segment carried over verbatim always counts as present.
    Every old link / image target (H6) must be in both new READMEs.
  * H4 also accepts the standard repository files added next to the READMEs (STANDARD_FILES): README.ru.md,
    AGENTS.md, CLAUDE.md, SECURITY(.ru).md, CONTRIBUTING(.ru).md, .asrp/project.yaml, .asrp/knowledge-views.yaml.
  * H8 checks the press archive's own computed numbers (tools/showcase/showcase_facts.py).
  * Base: tag pre-showcase-2026-12, or its commit id when the tag is not in the clone.

Hard checks (exit 1 on any failure):
  H1 base tag (or base commit) exists
  H2 every path of the base exists at the ref with the same blob id, except README.md / README.ru.md
  H3 the only modified files are README.md and README.ru.md; nothing deleted or renamed
  H4 every added path lies under archive/, guide/, tools/, tests/ or is a standard repository file
  H5 archive/ README is byte-identical to the base blob
  H6 every link / image target of the old README is present in the new README.md and README.ru.md
  H7 every segment of the old README is present in the new README of the same language, or waived with a reason
  H8 computed numbers on the pages equal the repository files
  H9 forbidden wording absent from new pages and from waivers.json
  H10 EN and RU READMEs have the same heading structure; no unbalanced bold markers
  H11 no .pyc added
  H13 every SVG/raster of the base is covered by a guide/FIGURES row
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import showcase_facts as F  # noqa: E402

ROOT = F.ROOT
REWRITTEN = ("README.md", "README.ru.md")
ADDED_OK = ("archive/", "guide/", "tools/", "tests/")
STANDARD_FILES = ("README.ru.md", "AGENTS.md", "CLAUDE.md", "SECURITY.md", "SECURITY.ru.md", "CONTRIBUTING.md",
                  "CONTRIBUTING.ru.md", ".asrp/project.yaml", ".asrp/knowledge-views.yaml")
ARCHIVE = {"README.md": "archive/README_2026-12-12_pre-showcase.md"}
FORBIDDEN = ["ASRP memory", "memory records", "owner ruling", "решение владельца", "memory-policy"]
CY = re.compile(r"[А-Яа-яЁё]")
failures = []


def git(*a, raw=False):
    r = subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, check=True)
    return r.stdout if raw else r.stdout.decode("utf-8", "surrogateescape")


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  -- {detail}" if detail else ""))
    if not ok:
        failures.append(name)


def tree(ref):
    out = {}
    for line in git("ls-tree", "-r", "-z", ref).split("\0"):
        if not line:
            continue
        meta, path = line.split("\t", 1)
        mode, typ, oid = meta.split()
        out[path] = (mode, oid)
    return out


def norm(s):
    """Whitespace collapsed; emphasis markers (**) are not content and are dropped on both sides."""
    return re.sub(r"\s+", " ", s.replace("**", "")).strip()


def segments(md):
    segs = []
    in_code = False
    for line in md.split("\n"):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            segs.append(line.strip())
            continue
        if not line.strip() or re.match(r"^\|[-: |]+\|$", line.strip()):
            continue
        if line.startswith("|"):
            parts = [c.strip() for c in line.strip().strip("|").split("|")]
        else:
            parts = [re.sub(r"^(#+\s+|[-*]\s+|>\s*)", "", line.strip())]
        for part in parts:
            for sent in re.split(r"(?<=[.!?])\s+(?=[A-ZА-Я*\[`(])", part):
                sent = re.sub(r"\s+", " ", sent).strip()
                if len(sent) >= 12:
                    segs.append(sent)
    return segs


def links(md):
    return set(re.findall(r"\]\(([^)\s]+)\)", md)) | set(re.findall(r'(?:src|srcset)="([^"]+)"', md))


# ------------------------------------------------------------------ language projection of the bilingual base README
def has_cy(s):
    return bool(CY.search(s))


def split_text(s):
    """(english, russian) halves of a piece of the bilingual base README; "" where a half has no text of its own.
    Used by the gate (H7) and by tools/showcase/build_pages.py, which writes the halves into README.md / README.ru.md."""
    s = s.strip()
    if " / " not in s:
        return ("", s) if has_cy(s) else (s, "")
    # [English / Русский](target): pick a half of the link text, keep the target
    pair_link = re.compile(r"\[([^\]]*?) / ([^\]]*?)\]\(")
    if pair_link.search(s):
        en = pair_link.sub(lambda m: "[" + m.group(1) + "](", s)
        ru = pair_link.sub(lambda m: "[" + m.group(2) + "](", s)
        if " / " not in pair_link.sub("](", s):
            return en, ru
    # **Label / Метка:** english text / русский текст
    m = re.match(r"^(.*?)\*\*([^*]+?) / ([^*]+?):\*\* (.+?) / (.+)$", s)
    if m and not has_cy(m.group(2)) and has_cy(m.group(3)) and not has_cy(m.group(4)) and has_cy(m.group(5)):
        pre = m.group(1)
        return f"{pre}**{m.group(2)}:** {m.group(4)}", f"{pre}**{m.group(3)}:** {m.group(5)}"
    # **Label / Метка:** text (one language, or a proper name shared by both)
    m = re.match(r"^(.*?)\*\*([^*]+?) / ([^*]+?):\*\* (.+)$", s)
    if m and not has_cy(m.group(2)) and has_cy(m.group(3)):
        pre, body = m.group(1), m.group(4)
        if has_cy(body):
            return "", f"{pre}**{m.group(3)}:** {body}"
        return f"{pre}**{m.group(2)}:** {body}", f"{pre}**{m.group(3)}:** {body}"
    # **English / Русский** or _english / русский_
    m = re.match(r"^(\*\*|_)(.+)\1$", s)
    if m and m.group(2).count(m.group(1)) == 0:
        en, ru = split_text(m.group(2))
        w = m.group(1)
        return (w + en + w if en else ""), (w + ru + w if ru else "")
    en = [p for p in s.split(" / ") if not has_cy(p)]
    ru = [p for p in s.split(" / ") if has_cy(p)]
    return " / ".join(en), " / ".join(ru)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", default="HEAD")
    args = ap.parse_args()
    ref = args.ref
    base = F.base_ref()

    try:
        git("rev-parse", "--verify", base + "^{commit}")
        check("H1 base tag exists", True, base)
    except subprocess.CalledProcessError:
        check("H1 base tag exists", False, base)
        print("RESULT FAIL")
        return 1

    t0, t1 = tree(base), tree(ref)
    bad = [p for p, v in t0.items() if p not in REWRITTEN and t1.get(p) != v]
    check("H2 all base-tag files unchanged at ref (blob ids)", not bad, f"{len(t0)} files at tag; {len(bad)} differ: {bad[:5]}")

    ns = [l.split("\t") for l in git("diff", "--name-status", "-M", base, ref).splitlines()]
    mod = sorted(x[1] for x in ns if x[0] == "M")
    other = [x for x in ns if x[0] not in ("M", "A")]
    check("H3 only README.md / README.ru.md modified, nothing deleted or renamed", set(mod) <= set(REWRITTEN) and not other, f"modified={mod} other={other[:3]}")
    added = sorted(x[1] for x in ns if x[0] == "A")
    stray = [p for p in added if not p.startswith(ADDED_OK) and p not in STANDARD_FILES]
    check("H4 added files only under archive/ guide/ tools/ tests/ (+ standard files)", not stray, f"{len(added)} added; stray: {stray[:5]}")

    ok5 = True
    for name, arch in ARCHIVE.items():
        a = git("cat-file", "blob", f"{ref}:{arch}", raw=True) if arch in t1 else None
        b = git("cat-file", "blob", f"{base}:{name}", raw=True)
        ok5 &= a == b
    check("H5 archive READMEs byte-identical to tag", ok5)

    waivers = json.loads((HERE / "waivers.json").read_text(encoding="utf-8"))
    new = {n: git("cat-file", "blob", f"{ref}:{n}", raw=True).decode("utf-8") for n in REWRITTEN}
    nn = {n: norm(t) for n, t in new.items()}
    o = git("cat-file", "blob", f"{base}:README.md", raw=True).decode("utf-8")
    lost_links, lost_segs, waived, checked = [], [], 0, 0
    for n in REWRITTEN:
        lw = {w["text"] for w in waivers["links"] if w["file"] == n}
        for l in sorted(links(o)):
            if l not in links(new[n]) and l not in lw:
                lost_links.append((n, l))
    for s in segments(o):
        en, ru = split_text(s)
        for n, half in (("README.md", en), ("README.ru.md", ru)):
            half = norm(half)
            if len(half) < 12:
                continue
            checked += 1
            if half in nn[n] or norm(s) in nn[n]:
                continue
            sw = [w for w in waivers["segments"] if w["file"] == n]
            if any(half.startswith(w["text"]) or w["text"] in half for w in sw):
                waived += 1
                continue
            lost_segs.append((n, half[:110]))
    check("H6 every old link/image target present in new README", not lost_links, f"missing: {lost_links[:5]}")
    check("H7 every old segment present or waived", not lost_segs, f"{checked} language halves checked; {waived} waived; missing {len(lost_segs)}: {lost_segs[:40]}")

    f = F.facts()
    st, k = f["status"], f["k"]
    common = [f"| {f['pieces']} |", f"| {st['live']} / {st['not-found']} / {st['unverified']} |", f"| {f['full_text']} |",
              f"| {f['metadata_only']} |", f"| {f['translated_en_es_de']} |", f"| {f['pieces_with_images']} ({f['images']}",
              f"| {f['registered']} |", f"| {k['documents']} |", f"| {k['findings']} |", f"| {k['claims']} ({k['claims_hold']}",
              f"{f['date_first']} – {f['date_last']}"]
    miss = [(n, w) for n in REWRITTEN for w in common if w not in new[n]]
    check("H8 computed numbers on the pages equal the repository files", not miss, str(miss[:3]))

    pages = {n: new[n] for n in REWRITTEN}
    for p in t1:
        if p.startswith("guide/") and p.endswith(".md"):
            pages[p] = git("cat-file", "blob", f"{ref}:{p}", raw=True).decode("utf-8")
    wtxt = (HERE / "waivers.json").read_text(encoding="utf-8")
    hits = [(p, w) for p, t in pages.items() for w in FORBIDDEN if w.lower() in t.lower()] + [("waivers.json", w) for w in FORBIDDEN if w.lower() in wtxt.lower()]
    check("H9 forbidden wording absent", not hits, str(hits[:3]))

    def shape(md):
        return [(len(m.group(1)), ) for m in re.finditer(r"^(#{1,6}) ", md, re.M)]
    bold = [n for n, t in new.items() if t.count("**") % 2]
    check("H10 EN/RU heading structure equal; bold balanced", shape(new["README.md"]) == shape(new["README.ru.md"]) and not bold,
          f"EN headings {len(shape(new['README.md']))} RU {len(shape(new['README.ru.md']))} unbalanced {bold}")
    check("H11 no .pyc added", not [p for p in added if p.endswith(".pyc")])

    figs = ""
    for n in ("guide/FIGURES.md", "guide/FIGURES.ru.md"):
        figs += git("cat-file", "blob", f"{ref}:{n}", raw=True).decode("utf-8") if n in t1 else ""
    prefixes = set()
    for tok in re.findall(r"`([^`]+)`", figs):
        for part in tok.split(" · "):
            prefixes.add(part.strip().split("*")[0])
    figs_all = [p for p in t0 if p.lower().endswith((".svg",) + F.RASTER)]
    unlisted = [p for p in figs_all if not any(p.startswith(x) for x in prefixes if x)]
    check("H13 every SVG/raster of the tag is covered by a FIGURES row", not unlisted, f"{len(figs_all)} figures; unlisted {len(unlisted)}: {unlisted[:6]}")

    print("RESULT " + ("FAIL" if failures else "PASS"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
