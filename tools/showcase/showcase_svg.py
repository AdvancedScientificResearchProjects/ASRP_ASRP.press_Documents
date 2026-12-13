"""Tiny SVG helpers for the showcase figures (stdlib only).

Port of ASRP_Agents_Hierarchy tools/showcase/showcase_svg.py: same PALETTE, same frame (light paper, 30 px bold title,
16 px muted subtitle, 14 px rounded boxes with a #a3b0c4 stroke, #4f6482 lines), same 1200 px canvas.
Two changes, both forced by the hierarchy's own instrument (asrp_hierarchy.actions.design_media.audit_svg):
  * FONT starts with 'Segoe UI' instead of Helvetica: audit_svg flags Helvetica/Arial as a banal default font;
  * three chart helpers (wall, stacked bars, ranked bars) next to `flow`, for the press archive's data figures.
Every label is measured with a conservative width estimate and the build aborts if a label leaves its slot.
Status is never colour alone: each mark has a shape and the legend names it in words.
"""
from html import escape

PALETTE = {
    "bg": "#f7f9fc", "ink": "#1b2638", "muted": "#4a5a73", "line": "#4f6482",
    "navy": "#dce9fb", "green": "#dff3e7", "amber": "#fff0d6", "teal": "#e1f1f6",
    "rose": "#f8e3e4", "grey": "#e9edf2", "violet": "#e7e2f8",
}
STROKE = "#a3b0c4"
FONT = "'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
W = 1200
X0 = 55
MIN_SIZE = 14  # 14 px at 1200 -> 9.7 px in the 830 px GitHub column (audit_svg min_px = 9)


def width(s, size, bold=False):
    """Conservative width estimate in px (wider than Noto Sans, the instrument's metric font)."""
    w = 0.0
    for ch in s:
        if ch in " il.,:;'|!·()[]/":
            w += 0.32
        elif ch in "mwMW@ШЩЖМЫЮшщжмыю—":
            w += 0.92
        elif ch.isupper() or ch.isdigit():
            w += 0.68
        else:
            w += 0.58
    return w * size * (1.08 if bold else 1.0)


def text(x, y, s, size=16, fill=None, anchor="start", bold=False, room=None):
    if size < MIN_SIZE:
        raise SystemExit(f"font below {MIN_SIZE} px: {s!r}")
    if room is not None and width(s, size, bold) > room:
        raise SystemExit(f"label does not fit ({width(s, size, bold):.0f} > {room:.0f} px): {s!r}")
    fw = ' font-weight="700"' if bold else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" fill="{fill or PALETTE["ink"]}"'
            f' text-anchor="{anchor}"{fw}>{escape(s)}</text>')


def rect(x, y, w, h, fill, rx=0, stroke=None):
    st = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{st}/>'


def open_svg(title, subtitle, height):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-labelledby="t d">',
            f'<title id="t">{escape(title)}</title><desc id="d">{escape(subtitle)}</desc>',
            rect(0, 0, W, height, PALETTE["bg"]),
            text(X0, 52, title, 30, bold=True, room=W - 2 * X0),
            text(X0, 82, subtitle, 16, PALETTE["muted"], room=W - 2 * X0)]


def notes(out, y, lines):
    for k, line in enumerate(lines):
        out.append(text(X0, y + k * 22, line, 15, PALETTE["muted"], room=W - 2 * X0))
    return y + len(lines) * 22


# ------------------------------------------------------------------ marks (shape = status)
def mark(kind, cx, cy, r=8):
    ink, line = PALETTE["ink"], PALETTE["line"]
    if kind == "live":  # filled circle
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{ink}"/>'
    if kind == "not-found":  # ring with a cross
        d = r * 0.6
        return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="#ffffff" stroke="{ink}" stroke-width="2"/>'
                f'<path d="M{cx-d:.1f} {cy-d:.1f}L{cx+d:.1f} {cy+d:.1f}M{cx-d:.1f} {cy+d:.1f}L{cx+d:.1f} {cy-d:.1f}" stroke="{ink}" stroke-width="2"/>')
    # unverified: hollow diamond
    return (f'<path d="M{cx:.1f} {cy-r-1:.1f}L{cx+r+1:.1f} {cy:.1f}L{cx:.1f} {cy+r+1:.1f}L{cx-r-1:.1f} {cy:.1f}z" '
            f'fill="#ffffff" stroke="{line}" stroke-width="2.5"/>')


def wall(title, subtitle, rows, marks, years, year_counts, legend, footer):
    """Clippings wall. rows: [(label, count)]; marks: [(row_index, x_fraction 0..1, status)];
    years: [(label, x_fraction)]; year_counts: [(label, x_fraction_of_centre)]; legend: [(status, words)]."""
    row_h, top = 34, 150
    label_w = 250
    px0, px1 = X0 + label_w + 20, W - X0 - 10
    height = top + len(rows) * row_h + 150 + len(footer) * 22
    out = open_svg(title, subtitle, height)
    # legend line
    lx = X0
    for status, words in legend:
        out.append(mark(status, lx + 9, 118))
        out.append(text(lx + 24, 124, words, 15, PALETTE["ink"], room=330))
        lx += 24 + width(words, 15) + 34
    for i, (label, n) in enumerate(rows):
        y = top + i * row_h
        out.append(rect(X0, y, W - 2 * X0, row_h - 4, PALETTE["navy"] if i % 2 == 0 else PALETTE["grey"], rx=6))
        out.append(text(X0 + 12, y + 21, label, 15, PALETTE["ink"], room=label_w - 50))
        out.append(text(X0 + label_w, y + 21, str(n), 15, PALETTE["muted"], anchor="end", bold=True, room=40))
    bottom = top + len(rows) * row_h
    for label, fx in years:
        x = px0 + fx * (px1 - px0)
        out.append(f'<line x1="{x:.1f}" y1="{top - 6}" x2="{x:.1f}" y2="{bottom + 4}" stroke="{STROKE}" stroke-width="1.5" stroke-dasharray="4 4"/>')
        out.append(text(x, bottom + 26, label, 15, PALETTE["muted"], anchor="middle", room=80))
    for label, fx in year_counts:
        x = px0 + fx * (px1 - px0)
        out.append(text(x, bottom + 50, label, 15, PALETTE["ink"], anchor="middle", bold=True, room=150))
    for ri, fx, status in marks:
        out.append(mark(status, px0 + fx * (px1 - px0), top + ri * row_h + (row_h - 4) / 2))
    notes(out, bottom + 90, footer)
    out.append("</svg>\n")
    return "\n".join(out)


def stacked(title, subtitle, bars, footer):
    """bars: [(heading, [(value, colour, label_in_segment)], caption)] — every bar is the same total."""
    bh, gap, top = 46, 96, 120
    height = top + len(bars) * (bh + gap) + 40 + len(footer) * 22
    out = open_svg(title, subtitle, height)
    x1 = W - X0
    y = top
    for heading, segs, caption in bars:
        out.append(text(X0, y + 22, heading, 19, bold=True, room=W - 2 * X0))
        total = sum(v for v, _, _ in segs)
        x = X0
        by = y + 36
        for v, col, lab in segs:
            w = (x1 - X0) * v / total
            if w <= 0:
                continue
            out.append(rect(x, by, w, bh, PALETTE[col], rx=8, stroke=STROKE))
            out.append(text(x + w / 2, by + 30, lab, 17, PALETTE["ink"], anchor="middle", bold=True, room=w - 8))
            x += w
        out.append(text(X0, by + bh + 26, caption, 15, PALETTE["muted"], room=W - 2 * X0))
        y += bh + gap
    notes(out, y + 10, footer)
    out.append("</svg>\n")
    return "\n".join(out)


def ranked(title, subtitle, heading, rows, colour, blocks, footer):
    """Ranked horizontal bars, then stacked blocks. rows: [(label, value)]; blocks: as in `stacked`."""
    rh, top = 40, 150
    label_w = 520
    bx0, bx1 = X0 + label_w, W - X0 - 70
    bh, gap = 46, 96
    height = top + len(rows) * rh + 40 + len(blocks) * (bh + gap) + 20 + len(footer) * 22
    out = open_svg(title, subtitle, height)
    out.append(text(X0, top - 22, heading, 19, bold=True, room=W - 2 * X0))
    vmax = max(v for _, v in rows) or 1
    for i, (label, v) in enumerate(rows):
        y = top + i * rh
        out.append(text(X0, y + 22, label, 16, PALETTE["ink"], room=label_w - 14))
        w = max(3, (bx1 - bx0) * v / vmax)
        out.append(rect(bx0, y + 4, w, rh - 12, PALETTE[colour], rx=6, stroke=STROKE))
        out.append(text(bx0 + w + 10, y + 22, str(v), 16, PALETTE["ink"], bold=True, room=70))
    y = top + len(rows) * rh + 40
    x1 = W - X0
    for heading2, segs, caption in blocks:
        out.append(text(X0, y + 22, heading2, 19, bold=True, room=W - 2 * X0))
        total = sum(v for v, _, _ in segs)
        x = X0
        by = y + 36
        for v, col, lab in segs:
            w = (x1 - X0) * v / total
            if w <= 0:
                continue
            out.append(rect(x, by, w, bh, PALETTE[col], rx=8, stroke=STROKE))
            out.append(text(x + w / 2, by + 30, lab, 17, PALETTE["ink"], anchor="middle", bold=True, room=w - 8))
            x += w
        out.append(text(X0, by + bh + 26, caption, 15, PALETTE["muted"], room=W - 2 * X0))
        y += bh + gap
    notes(out, y + 10, footer)
    out.append("</svg>\n")
    return "\n".join(out)
