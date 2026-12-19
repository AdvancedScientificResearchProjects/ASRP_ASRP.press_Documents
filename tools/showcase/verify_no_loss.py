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
    AGENTS.md, CLAUDE.md, SECURITY(.ru).md, CONTRIBUTING(.ru).md, CITATION.cff, llms.txt, .asrp/project.yaml,
    .asrp/knowledge-views.yaml, data/press.jsonld, and the licence files LICENSE, LICENSE-code, NOTICE.md.
  * H8 checks the press archive's own computed numbers (tools/showcase/showcase_facts.py).
  * Base: commit showcase_facts.BASE_SHA (main after the knowledge corner and the 61 entries). No tag is needed.
  * metadata.yaml (the passport) is generated as well; it and README.md are archived byte for byte (H5), after the
    documented redactions of tools/showcase/redactions.json: links to private repositories become plain text (applied
    identically to the base blob, so H5-H7 compare against the redacted base); and, in the archived copy only, a
    "superseded" notice on top and each listed block of outdated statements replaced by one line (H5 only).
  * The content folders press-mentions/ and knowledge/ belong to the archive, not to this layer: files there may be
    added or changed (new entries, regenerated index.json, corrected records) without failing H2-H4; a base file
    there may still not be deleted or renamed. So the gate keeps passing as the archive grows.
  * H12 every heading anchor of the old README is still an anchor of both new READMEs.

Hard checks (exit 1 on any failure):
  H1 base tag (or base commit) exists
  H2 every path of the base exists at the ref with the same blob id, except the rewritten files and content folders
  H3 the only modified files are README.md, README.ru.md, metadata.yaml and content files; nothing deleted or renamed
  H4 every added path lies under archive/, guide/, tools/, tests/, a content folder or is a standard repository file
  H5 archive/ README and passport are byte-identical to the base blobs after the redactions and the superseded
     notice (every redaction used); archive files without a base blob (`in_place`) carry their notice and redactions
  H6 every link / image target of the old README is present in the new README.md and README.ru.md
  H7 every segment of the old README is present in the new README of the same language, or waived with a reason
  H8 computed numbers on the pages equal the repository files
  H9 forbidden wording absent from new pages and from waivers.json
  H10 EN and RU READMEs have the same heading structure; no unbalanced bold markers
  H11 no .pyc added
  H12 every heading anchor of the old README is present in README.md and README.ru.md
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
REWRITTEN = ("README.md", "README.ru.md", "metadata.yaml")
READMES = ("README.md", "README.ru.md")
CONTENT = ("press-mentions/", "knowledge/")
# Configuration the layer may change: knowledge-views.yaml sets hub_public: true for publication (ADR-0006 D13).
CONFIG = (".asrp/knowledge-views.yaml",)
ADDED_OK = ("archive/", "guide/", "tools/", "tests/")
STANDARD_FILES = ("README.ru.md", "AGENTS.md", "CLAUDE.md", "SECURITY.md", "SECURITY.ru.md", "CONTRIBUTING.md",
                  "CONTRIBUTING.ru.md", ".asrp/project.yaml", ".asrp/knowledge-views.yaml", ".github/workflows/checks.yml",
                  "CITATION.cff", "llms.txt", "data/press.jsonld",  # data/press.jsonld: tools/build_jsonld.py
                  "LICENSE", "LICENSE-code", "NOTICE.md",  # licence files (CC BY 4.0, MIT, third-party notice)
                  "CHANGELOG.md")  # release notes (keep-a-changelog), added with v1.0.0
ARCHIVE = {"README.md": f"archive/README_pre-showcase_{F.BASE_SHORT}.md",
           "metadata.yaml": f"archive/metadata_pre-showcase_{F.BASE_SHORT}.yaml"}
REDACTIONS = json.loads((HERE / "redactions.json").read_text(encoding="utf-8"))
FORBIDDEN = ["ASRP memory", "memory records", "owner ruling", "решение владельца", "memory-policy"]
CY = re.compile(r"[А-Яа-яЁё]")
failures = []


def git(*a, raw=False):
    r = subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, check=True)
    return r.stdout if raw else r.stdout.decode("utf-8", "surrogateescape")


def _redaction_re(name):
    org = re.escape(REDACTIONS["org"])
    return re.compile(r"\[([^\]]*)\]\(https://github\.com/" + org + "/" + re.escape(name) + r"(?:[/#?][^)\s]*)?\)")


def redact(name, data):
    """Base blob `name` (bytes) with the links of tools/showcase/redactions.json turned into plain text.
    Returns (bytes, names of private repositories that matched). Idempotent."""
    if name not in REDACTIONS["files"]:
        return data, set()
    text, used = data.decode("utf-8"), set()
    for r in REDACTIONS["private_repositories"]:
        text, n = _redaction_re(r["name"]).subn(lambda m: m.group(1) + " (private)", text)
        if n:
            used.add(r["name"])
    return text.encode("utf-8"), used


def _bid(name, b):
    return f"{name}:{b['first'] if 'first' in b else b['old']}"


def supersede(name, data):
    """Archived copy of `name` (bytes, links already redacted): the superseded notice of tools/showcase/redactions.json
    on top; each listed block of outdated statements replaced: a `first`/`last` block (whole lines from `first` through
    `last`, matched by line prefix, `first` exactly once) becomes one line; an `old`/`new` block replaces the phrase
    `old` (exactly once in the file) by `new`, keeping the rest of its line. Returns (bytes, ids of the blocks that
    matched)."""
    sup = REDACTIONS.get("superseded", {})
    spec = sup.get("files", {}).get(name)
    if not spec:
        return data, set()
    lines, used = data.decode("utf-8").split("\n"), set()
    for b in spec["blocks"]:
        if "first" not in b:
            continue
        starts = [i for i, line in enumerate(lines) if line.startswith(b["first"])]
        if len(starts) != 1:
            continue
        i = starts[0]
        ends = [j for j in range(i, len(lines)) if lines[j].startswith(b.get("last", b["first"]))]
        if not ends:
            continue
        lines[i:ends[0] + 1] = [b.get("replacement", sup["placeholder"])]
        used.add(_bid(name, b))
    text = "\n".join(lines)
    for b in spec["blocks"]:
        if "old" in b and text.count(b["old"]) == 1:
            text = text.replace(b["old"], b["new"])
            used.add(_bid(name, b))
    return (spec["notice"] + text).encode("utf-8"), used


def supersede_ids(in_place=False):
    sup = REDACTIONS.get("superseded", {}).get("files", {})
    return {_bid(n, b) for n, spec in sup.items() if bool(spec.get("in_place")) == in_place for b in spec["blocks"]}


def in_place_superseded(read):
    """Archive files with no base blob (`in_place: true`, e.g. the hand-kept registry, copied from a commit that is not
    in this history): the redaction was applied to the file itself once. `read(path)` gives its text (or None). Each must
    start with its notice, hold every `new` phrase and no `old` phrase. Returns (problems, ids satisfied)."""
    sup = REDACTIONS.get("superseded", {}).get("files", {})
    bad, used = [], set()
    for path, spec in sup.items():
        if not spec.get("in_place"):
            continue
        text = read(path)
        if text is None or not text.startswith(spec["notice"]):
            bad.append(f"{path}: notice missing")
            continue
        for b in spec["blocks"]:
            if b["old"] in text or text.count(b["new"]) != 1:
                bad.append(f"{path}: {b['old'][:40]}")
            else:
                used.add(_bid(path, b))
    return bad, used


def archived(name, data):
    """The bytes archive/ must hold for base blob `name`: private links redacted, then superseded. (bytes, used)."""
    red, used = redact(name, data)
    out, more = supersede(name, red)
    return out, used | more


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


def heading_ids(md):
    """GitHub heading ids of a Markdown page (lower case, punctuation dropped, spaces to '-'), outside code blocks."""
    out, code = set(), False
    for line in md.split("\n"):
        if line.strip().startswith("```"):
            code = not code
        m = None if code else re.match(r"^#{1,6} (.+)$", line)
        if m:
            out.add(re.sub(r"[^\w\- ]", "", m.group(1).strip().lower()).replace(" ", "-"))
    return out


def explicit_ids(md):
    return set(re.findall(r'<a id="([^"]+)"', md))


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
        check("H1 base commit exists", True, base)
    except subprocess.CalledProcessError:
        check("H1 base commit exists", False, base + " (clone with full history: fetch-depth 0)")
        print("RESULT FAIL")
        return 1

    t0, t1 = tree(base), tree(ref)
    bad = [p for p, v in t0.items() if p not in REWRITTEN + CONFIG and not p.startswith(CONTENT) and t1.get(p) != v]
    gone = [p for p in t0 if p.startswith(CONTENT) and p not in t1]
    check("H2 all base files unchanged at ref (blob ids; content folders: present)", not bad and not gone,
          f"{len(t0)} files at base; {len(bad)} differ: {bad[:5]}; content files gone: {gone[:5]}")

    ns = [l.split("\t") for l in git("diff", "--name-status", "-M", base, ref).splitlines()]
    mod = sorted(x[1] for x in ns if x[0] == "M" and not x[1].startswith(CONTENT))
    other = [x for x in ns if x[0] not in ("M", "A")]
    check("H3 only README twins / metadata.yaml / config (and content files) modified, nothing deleted or renamed", set(mod) <= set(REWRITTEN + CONFIG) and not other, f"modified={mod} other={other[:3]}")
    added = sorted(x[-1] for x in ns if x[0] == "A")
    stray = [p for p in added if not p.startswith(ADDED_OK + CONTENT) and p not in STANDARD_FILES]
    check("H4 added files only under archive/ guide/ tools/ tests/, content folders (+ standard files)", not stray, f"{len(added)} added; stray: {stray[:5]}")

    ok5, used = True, set()
    for name, arch in ARCHIVE.items():
        a = git("cat-file", "blob", f"{ref}:{arch}", raw=True) if arch in t1 else None
        b, u = archived(name, git("cat-file", "blob", f"{base}:{name}", raw=True))
        used |= u
        ok5 &= a == b
    bad, more = in_place_superseded(lambda p: git("cat-file", "blob", f"{ref}:{p}", raw=True).decode("utf-8") if p in t1 else None)
    used |= more
    unused = sorted(({r["name"] for r in REDACTIONS["private_repositories"]} | supersede_ids() | supersede_ids(True)) - used)
    check("H5 archived README and passport byte-identical to base (after redactions.json); in-place archive redactions applied",
          ok5 and not unused and not bad, "; ".join(([f"unused redactions: {unused}"] if unused else []) + bad))

    waivers = json.loads((HERE / "waivers.json").read_text(encoding="utf-8"))
    new = {n: git("cat-file", "blob", f"{ref}:{n}", raw=True).decode("utf-8") for n in READMES}
    nn = {n: norm(t) for n, t in new.items()}
    o = redact("README.md", git("cat-file", "blob", f"{base}:README.md", raw=True))[0].decode("utf-8")
    lost_links, lost_segs, waived, checked = [], [], 0, 0
    for n in READMES:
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
    miss = [(n, w) for n in READMES for w in common if w not in new[n]]
    check("H8 computed numbers on the pages equal the repository files", not miss, str(miss[:3]))

    pages = {n: new[n] for n in READMES}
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
    old_ids = heading_ids(o)
    lost_ids = [(n, a) for n in READMES for a in sorted(old_ids) if a not in heading_ids(new[n]) | explicit_ids(new[n])]
    check("H12 every old heading anchor present in both READMEs", not lost_ids, f"{len(old_ids)} old anchors; missing: {lost_ids[:6]}")

    figs = ""
    for n in ("guide/FIGURES.md", "guide/FIGURES.ru.md"):
        figs += git("cat-file", "blob", f"{ref}:{n}", raw=True).decode("utf-8") if n in t1 else ""
    prefixes = set()
    for tok in re.findall(r"`([^`]+)`", figs):
        for part in tok.split(" · "):
            prefixes.add(part.strip().split("*")[0])
    figs_all = [p for p in t0 if p.lower().endswith((".svg",) + F.RASTER)]
    unlisted = [p for p in figs_all if not any(p.startswith(x) for x in prefixes if x)]
    check("H13 every SVG/raster of the base is covered by a FIGURES row", not unlisted, f"{len(figs_all)} figures; unlisted {len(unlisted)}: {unlisted[:6]}")

    print("RESULT " + ("FAIL" if failures else "PASS"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
