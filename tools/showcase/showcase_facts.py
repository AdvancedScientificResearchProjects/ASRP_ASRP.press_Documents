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

# The base of the showcase layer: main after the knowledge corner and the 61 entries (PR #3, squash-merged). It is an
# ancestor of every commit of the showcase branch; no tag is needed (a clone with full history has it).
BASE_SHA = "52b5a7aa3897c8a8380a6a3ff903b8b76275a4c8"
BASE_SHORT = BASE_SHA[:7]
RASTER = (".png", ".jpg", ".jpeg", ".gif", ".webp")


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def base_ref():
    """The base commit id."""
    return BASE_SHA


@functools.lru_cache(maxsize=1)
def has_base():
    """True when the base commit is in this clone (CI checks out with fetch-depth 0)."""
    r = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", BASE_SHA + "^{commit}"], capture_output=True)
    return r.returncode == 0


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
    files = tag_files() if has_base() else []
    k = c["knowledge"]
    return {
        **{key: v for key, v in c.items() if key != "knowledge"},
        "k": k,
        "registered": sum(p["slug"] in reg for p in pieces()),
        "not_registered": sorted(p["slug"] for p in pieces() if p["slug"] not in reg),
        "years": f"{c['date_first'][:4]}–{c['date_last'][:4]}",
        # images of the pieces as they are on disk now (not at the base), so a new piece with images is counted
        "raster_files": sorted(str(p.relative_to(ROOT)) for p in (ROOT / "press-mentions").glob("*/images/image-*/*")
                               if p.suffix.lower() in RASTER),
        "svg_files_at_base": [p for p in files if p.lower().endswith(".svg")],
    }


if __name__ == "__main__":
    print(json.dumps(facts(), indent=1, ensure_ascii=False, default=str)[:4000])
