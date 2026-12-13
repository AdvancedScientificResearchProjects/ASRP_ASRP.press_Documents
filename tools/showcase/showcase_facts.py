"""Computed facts for the showcase pages of asrp.press. Reads repository files, never writes.

Port of ASRP_Agents_Hierarchy tools/showcase/showcase_facts.py. The numbers come from tools/press_data.py, which reads
press-mentions/*/meta.yaml, the files present in each piece folder and knowledge/**.yaml (PyYAML).
"""
import functools
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import press_data as P  # noqa: E402

TAG = "pre-showcase-2026-12"
# The commit the tag points at (feat/knowledge-corner before the showcase layer). It is an ancestor of every commit of
# the showcase branch, so the checks work in a clone that did not fetch the tag.
BASE_SHA = "a767ced51c107e737914acd56d420e93ecffcec5"
RASTER = (".png", ".jpg", ".jpeg", ".gif", ".webp")


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


@functools.lru_cache(maxsize=1)
def base_ref():
    """The tag when present, else the base commit id."""
    r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "-q", TAG + "^{commit}"], capture_output=True, text=True)
    return TAG if r.returncode == 0 else BASE_SHA


@functools.lru_cache(maxsize=1)
def _tag_files():
    return tuple(git("ls-tree", "-r", "--name-only", base_ref()).splitlines())


def tag_files():
    return list(_tag_files())


@functools.lru_cache(maxsize=1)
def pieces():
    return P.load_pieces()


def registered():
    """Piece ids listed in the registry press-mentions/meta.yaml (entities)."""
    reg = P.read_yaml(ROOT / "press-mentions" / "meta.yaml") or {}
    return {e.get("id") for e in reg.get("entities") or []}


@functools.lru_cache(maxsize=1)
def facts():
    c = P.counts()
    reg = registered()
    files = tag_files()
    k = c["knowledge"]
    return {
        **{key: v for key, v in c.items() if key != "knowledge"},
        "k": k,
        "registered": sum(p["slug"] in reg for p in pieces()),
        "not_registered": sorted(p["slug"] for p in pieces() if p["slug"] not in reg),
        "years": f"{c['date_first'][:4]}–{c['date_last'][:4]}",
        "tracked_files": len(files),
        "piece_folders": len({p.split("/")[1] for p in files if p.startswith("press-mentions/") and p.count("/") >= 2}),
        "raster_files": [p for p in files if p.lower().endswith(RASTER)],
        "svg_files": [p for p in files if p.lower().endswith(".svg")],
        "knowledge_files": len([p for p in files if p.startswith("knowledge/")]),
    }


if __name__ == "__main__":
    print(json.dumps(facts(), indent=1, ensure_ascii=False, default=str)[:4000])
