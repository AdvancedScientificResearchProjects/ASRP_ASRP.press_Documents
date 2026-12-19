#!/usr/bin/env python3
"""Offer the phone variant of a figure wherever a page shows the desktop one.

Port of the ecosystem hub's tools/mobile_pictures.py (asrp.ecosystem, phone layout accepted by the owner), adapted to
this hub's paths: the figures live in guide/figures/, their portrait twins in guide/figures/phone/ (a sub-folder, so
the six desktop figures stay alone in guide/figures/), the reader-facing pages are README.md, README.ru.md and every
page under guide/ except guide/qa/, and nothing is frozen.

A figure `DIR/NAME.en.svg` may have a portrait twin `DIR/phone/NAME-mobile.en.svg` drawn for a narrow screen
(tools/showcase/build_pages.py draws both). GitHub keeps `<picture>` with `<source media="(max-width: 600px)">`, so a
page can show the twin on a phone and the original everywhere else. This script rewrites

    ![alt](path/NAME.en.svg)            and            <img src="path/NAME.en.svg" ...>

into

    <picture><source media="(max-width: 600px)" srcset="path/phone/NAME-mobile.en.svg"><img src="path/NAME.en.svg" width="100%" alt="alt"></picture>

only where the twin exists. It is idempotent.

Usage:  python3 tools/showcase/mobile_pictures.py            rewrite all reader-facing pages
        python3 tools/showcase/mobile_pictures.py --check    exit 1 if a page would change or a twin is missing on disk
`to_picture(text, md_path)` and `add_descriptions(text, md_path)` are importable for page generators; build_pages.py
applies both to the pages it writes, so a run of this script after a build changes nothing.

Text equivalent of a figure (figures inside table cells, list items, quotes or indented lines are skipped, because a
block-level <details> would break them). GitHub shows an SVG through <img>, so the SVG's own <desc> never reaches a
screen reader. `add_descriptions(text, md_path)` puts the desktop SVG's <desc> (in the language of the figure file)
under each embedded figure in a folded block

    <details><summary>Figure description</summary>        (RU: Описание рисунка)

    text of the <desc>

    </details>

and skips a figure whose <desc> is absent or no longer than its alt. It removes any block it wrote earlier before it
writes again, so a re-run never duplicates; `--check` fails when a block is missing, stale or surplus. Text is escaped
for Markdown (`$`, `*`, `_` ... get a backslash, `<`, `>`, `&` become entities); `unescape_text()` reverses that.
Pictures without a <source> (decorative icons, alt="") have no phone twin and are left as they are.
"""
from pathlib import Path
import html
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
MEDIA = '(max-width: 600px)'
PHONE_DIR = 'phone'
FROZEN = set()  # pages never touched (none in this hub)

MD_IMG = re.compile(r'!\[([^\]]*)\]\(([^)\s]+\.svg)\)')
HTML_IMG = re.compile(r'<img\b[^>]*?\bsrc="([^"]+\.svg)"[^>]*>')
CODE_SPAN = re.compile(r'`[^`]*`')


def twin(src):
    """guide/figures/x.en.svg -> guide/figures/phone/x-mobile.en.svg"""
    m = re.match(r'(?:(.*)/)?([^/]*?)(\.(?:en|ru))?\.svg$', src)
    folder = (m.group(1) + '/') if m.group(1) is not None else ''
    return f"{folder}{PHONE_DIR}/{m.group(2)}-mobile{m.group(3) or ''}.svg"


# Files a page generator is about to write: {resolved path: text}. build_pages.py fills it, so the pages it builds
# already offer twins and descriptions of figures built in the same run (before they reach the disk).
PENDING = {}


def _key(path):
    return Path(path).resolve()


def _exists(path):
    return _key(path) in PENDING or Path(path).is_file()


def _read(path):
    k = _key(path)
    return PENDING[k] if k in PENDING else Path(path).read_text(encoding='utf-8')


def has_twin(src, md_path):
    if src.startswith(('http:', 'https:')) or '-mobile' in src:
        return False
    return _exists(Path(md_path).parent / twin(src))


def to_picture(text, md_path):
    """Return text with eligible images wrapped in <picture>."""
    md_path = Path(md_path)
    out = []
    in_picture = False
    for line in text.split('\n'):
        bare = CODE_SPAN.sub('', line)  # `<picture>` written in prose is not markup
        if '<picture' in bare:
            in_picture = '</picture>' not in bare
            out.append(line)
            continue
        if in_picture:
            if '</picture>' in bare:
                in_picture = False
            out.append(line)
            continue

        def md_sub(m):
            alt, src = m.group(1), m.group(2)
            if not has_twin(src, md_path):
                return m.group(0)
            return (f'<picture><source media="{MEDIA}" srcset="{twin(src)}">'
                    f'<img src="{src}" width="100%" alt="{html.escape(alt, quote=True)}"></picture>')

        def html_sub(m):
            src = m.group(1)
            if not has_twin(src, md_path):
                return m.group(0)
            return f'<picture><source media="{MEDIA}" srcset="{twin(src)}">{m.group(0)}</picture>'

        line = MD_IMG.sub(md_sub, line)
        if '<picture' not in CODE_SPAN.sub('', line):
            line = HTML_IMG.sub(html_sub, line)
        out.append(line)
    return '\n'.join(out)


DESC_SUMMARY = {'en': 'Figure description', 'ru': 'Описание рисунка'}
DESC_BLOCK = re.compile(r'\n\n<details><summary>(?:Figure description|Описание рисунка)</summary>\n\n.*?\n\n</details>', re.S)
FIG_LINE = re.compile(r'(?m)^(?![ \t|>-])(?=.*(?:<img\b[^>]*\bsrc="[^"]+\.svg"|!\[[^\]]*\]\([^)\s]+\.svg\))).*$')
MD_ESCAPE = re.compile(r'([\\`*_\[\]$~|])')


def described(md_path):
    """True for the pages that get figure descriptions: every reader-facing page."""
    rel = Path(md_path).resolve().relative_to(ROOT).as_posix()
    return rel not in FROZEN and not rel.startswith('guide/qa/')


def svg_desc(svg_path):
    """The text of the figure's <desc> (entities decoded, white space collapsed); '' when there is none."""
    m = re.search(r'<desc\b[^>]*>(.*?)</desc>', _read(svg_path), re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', m.group(1)))).strip() if m else ''


def escape_text(s):
    return MD_ESCAPE.sub(r'\\\1', html.escape(s, quote=False))


def unescape_text(s):
    return html.unescape(re.sub(r'\\([\\`*_\[\]$~|])', r'\1', s))


def figure_of(line):
    """(desktop svg src, alt) of the figure on a page line."""
    m = re.search(r'<img\b[^>]*\bsrc="([^"]+\.svg)"', line)
    if m:
        a = re.search(r'\balt="([^"]*)"', line)
        return m.group(1), html.unescape(a.group(1)) if a else ''
    m = MD_IMG.search(line)
    return m.group(2), m.group(1)


def description_block(src, alt, md_path):
    """The folded block for one figure, or '' when its <desc> is missing or not longer than the alt."""
    svg = Path(md_path).parent / src
    desc = svg_desc(svg) if _exists(svg) else ''
    if not desc or len(desc) <= len(alt):
        return ''
    lang = 'ru' if re.search(r'\.ru\.svg$', src) else 'en'
    return f'\n\n<details><summary>{DESC_SUMMARY[lang]}</summary>\n\n{escape_text(desc)}\n\n</details>'


def add_descriptions(text, md_path):
    """Return text with a description block under each figure (idempotent)."""
    if not described(md_path):
        return text
    text = DESC_BLOCK.sub('', text)
    return FIG_LINE.sub(lambda m: m.group(0) + description_block(*figure_of(m.group(0)), md_path), text)


def apply(text, md_path):
    """Both rewrites, in the order this script applies them."""
    return add_descriptions(to_picture(text, md_path), md_path)


def pages():
    out = [ROOT / 'README.md', ROOT / 'README.ru.md'] + sorted((ROOT / 'guide').rglob('*.md'))
    return [p for p in out if '/guide/qa/' not in p.as_posix() and p.relative_to(ROOT).as_posix() not in FROZEN]


def missing_sources(text, md_path):
    return [s for s in re.findall(r'<source\b[^>]*\bsrcset="([^"]+)"', text)
            if not s.startswith('http') and not _exists(Path(md_path).parent / s)]


def shown_without_twin(text, md_path):
    """Desktop figures of guide/figures/ a page shows without a phone twin on disk, or without offering it
    (<picture><source media=...> immediately around the <img>)."""
    out = []
    offered = set(re.findall(r'<source media="[^"]*" srcset="[^"]+"><img src="([^"]+\.svg)"', text))
    for src in re.findall(r'(?:!\[[^\]]*\]\(|<img\b[^>]*\bsrc=")([^)"\s]+\.svg)', text):
        if src.startswith('http') or '-mobile' in src or '/figures/' not in '/' + src:
            continue
        if not has_twin(src, md_path):
            out.append(src)
        elif src not in offered:
            out.append(src + ' (twin exists but the page does not offer it)')
    return out


def main():
    check = '--check' in sys.argv
    changed, missing = [], []
    for p in pages():
        old = p.read_text(encoding='utf-8')
        new = apply(old, p)
        missing += [f'{p.relative_to(ROOT)}: {s}' for s in missing_sources(new, p) + shown_without_twin(new, p)]
        if new != old:
            changed.append(p.relative_to(ROOT).as_posix())
            if not check:
                p.write_text(new, encoding='utf-8')
    for m in missing:
        print('MISSING phone variant file:', m)
    print(f"pages {'needing change' if check else 'changed'}: {len(changed)}; missing files: {len(missing)}")
    if missing or (check and changed):
        for c in changed:
            print('  ', c)
        sys.exit(1)


if __name__ == '__main__':
    main()
