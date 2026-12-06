"""Variant A · Datasheet: the profile drawn as the technical sheet of a component.

Palette and type follow the portfolio site (wolkowyski.github.io): paper, ink
and one colour per area (systems red, backend blue, university green).
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

from svgkit import card_alt, document, esc, font_css, text, text_width, wrap

VARIANT = "a"
W = 1000

PALETTE = {
    "light": {
        "paper": "#e9edea", "deep": "#dce3de", "ink": "#18201d", "graphite": "#4f5954",
        "rule": "#bcc6c0", "systems": "#7e2d27", "backend": "#2747a8", "university": "#4c6026",
        "ok": "#3d7a2e",
    },
    "dark": {
        "paper": "#141a17", "deep": "#1b231f", "ink": "#e3e8e4", "graphite": "#98a39d",
        "rule": "#33403a", "systems": "#e07a6e", "backend": "#8aa3f0", "university": "#a7c46f",
        "ok": "#7fd36b",
    },
}

MODES = ("light", "dark")
FONTS_ALL = ("grotesk-400", "grotesk-800", "mono-400", "mono-600")
FONTS_MONO = ("mono-400", "mono-600")


def _rev(today: date | None = None) -> str:
    today = today or date.today()
    return f"{today.year}.{today.month:02d}"


def _crop_marks(x: float, y: float, w: float, h: float, color: str, size: float = 10) -> str:
    """Registration marks at the four corners, like a printed sheet."""
    out = []
    for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)):
        out.append(
            f'<path d="M{cx} {cy + dy * size}V{cy}H{cx + dx * size}" stroke="{color}" stroke-width="1.5"/>'
        )
    return "".join(out)


# ----------------------------------------------------------------- header
HEADER_TEXT_MAX = 690  # text column ends before the pinout chip's left labels


def header(profile: dict, mode: str, today: date | None = None) -> str:
    p = PALETTE[mode]
    person = profile["person"]
    # Name: as large as fits next to the pinout chip, then wrapped if still too long.
    name = person["name"]
    size = 72
    while text_width(name, "grotesk-800", size, -1.5) > HEADER_TEXT_MAX - 40 and size > 40:
        size -= 2
    name_lines = wrap(name, "grotesk-800", size, HEADER_TEXT_MAX - 40, -1.5)
    role_lines = wrap(person["role"], "grotesk-400", 18, HEADER_TEXT_MAX - 40)
    tag_lines = wrap(person["tagline"], "mono-400", 13, HEADER_TEXT_MAX - 40)

    rows = []
    y = 150
    for line in name_lines:
        rows.append(f'<g class="rise d2">{text(38, y, line, "grotesk-800", size, p["ink"], spacing=-1.5)}</g>')
        y += size * 1.05
    y += 40 - size * 1.05
    for line in role_lines:
        rows.append(f'<g class="rise d3">{text(40, y, line, "grotesk-400", 18, p["graphite"])}</g>')
        y += 24
    y += 4
    for line in tag_lines:
        rows.append(f'<g class="rise d4">{text(40, y, line, "mono-400", 13, p["graphite"])}</g>')
        y += 18
    tags_y = max(y + 4, 240)

    # Area tags (start a new row when they would reach the chip)
    x, row_y = 40, tags_y
    for i, tag in enumerate(person["tags"]):
        color = p[tag["area"]]
        tw = text_width(tag["label"], "mono-600", 11, 1.5) + 22
        if x + tw > HEADER_TEXT_MAX and x > 40:
            x, row_y = 40, row_y + 34
        rows.append(
            f'<g class="rise d{min(5 + i, 8)}"><rect x="{x}" y="{row_y}" width="{tw:.0f}" height="26" rx="2" stroke="{color}" fill="none"/>'
            f'{text(x + 11, row_y + 17.5, tag["label"], "mono-600", 11, color, spacing=1.5)}</g>'
        )
        x += tw + 10

    rule_y = max(row_y + 46, 286)
    h = int(rule_y + 44)
    part = f"PART Nº {person['part_no']} · REV {_rev(today)}"
    place = f"{person['location']} · {person['coords']}".upper()
    body = [
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="4" fill="{p["paper"]}" stroke="{p["rule"]}"/>',
        _crop_marks(14, 14, W - 28, h - 28, p["graphite"]),
        f'<g class="fade d1">{text(40, 46, part, "mono-400", 11, p["graphite"], spacing=3)}'
        f'{text(W - 40, 46, place, "mono-400", 11, p["graphite"], anchor="end", spacing=3)}</g>',
        f'<line class="draw" x1="40" y1="62" x2="{W - 40}" y2="62" stroke="{p["rule"]}" stroke-width="1"/>',
        *rows,
        _pinout_chip(p, x0=730, y0=96),
        f'<line class="draw d4" x1="40" y1="{rule_y}" x2="{W - 40}" y2="{rule_y}" stroke="{p["rule"]}"/>',
    ]
    status = "STATUS · " + person["status"].upper()
    status_x = W - 40 - text_width(status, "mono-600", 10.5, 2)
    sy = rule_y + 22
    body.append(
        f'<g class="fade d6">{text(40, sy, "DOC · GITHUB PROFILE", "mono-400", 10.5, p["graphite"], spacing=2.5)}'
        f'{text(300, sy, "SHEET 1 OF 1", "mono-400", 10.5, p["graphite"], spacing=2.5)}'
        f'<circle class="pulse" cx="{status_x - 12:.1f}" cy="{sy - 3.5}" r="4" fill="{p["ok"]}"/>'
        f'{text(status_x, sy, status, "mono-600", 10.5, p["ink"], spacing=2)}</g>'
    )
    return document(W, h, "".join(body), font_css(*FONTS_ALL), f"{name} — {person['role']}")


def _pinout_chip(p: dict, x0: float, y0: float) -> str:
    """A small IC with labelled pins: the 'component' this sheet describes."""
    left = ["API", "SQL", "LLM", "CI"]
    right = ["NUMA", "BLE", "OS", "CPU"]
    cw, ch = 110, 150
    cx = x0 + 60
    out = [f'<g class="fade d3">']
    out.append(
        f'<rect x="{cx}" y="{y0}" width="{cw}" height="{ch}" rx="4" fill="{p["deep"]}" stroke="{p["ink"]}" stroke-width="1.5"/>'
        f'<circle cx="{cx + 14}" cy="{y0 + 14}" r="4" fill="none" stroke="{p["graphite"]}"/>'
        + text(cx + cw / 2, y0 + ch / 2 - 4, "BW", "grotesk-800", 30, p["ink"], anchor="middle")
        + text(cx + cw / 2, y0 + ch / 2 + 16, "2005", "mono-400", 10, p["graphite"], anchor="middle", spacing=3)
    )
    out.append("</g>")
    for i, label in enumerate(left):
        y = y0 + 26 + i * 33
        color = p["backend"] if i < 3 else p["university"]
        out.append(
            f'<line class="draw d{4 + i}" x1="{cx}" y1="{y}" x2="{cx - 26}" y2="{y}" stroke="{color}" stroke-width="2"/>'
            f'<g class="fade d{5 + i}">{text(cx - 32, y + 4, label, "mono-600", 10.5, color, anchor="end", spacing=1)}'
            + text(cx + 8, y + 4, str(i + 1), "mono-400", 8, p["graphite"])
            + "</g>"
        )
    for i, label in enumerate(right):
        y = y0 + 26 + i * 33
        color = p["systems"]
        out.append(
            f'<line class="draw d{4 + i}" x1="{cx + cw}" y1="{y}" x2="{cx + cw + 26}" y2="{y}" stroke="{color}" stroke-width="2"/>'
            f'<g class="fade d{5 + i}">{text(cx + cw + 32, y + 4, label, "mono-600", 10.5, color, spacing=1)}'
            + text(cx + cw - 8, y + 4, str(8 - i), "mono-400", 8, p["graphite"], anchor="end")
            + "</g>"
        )
    return "".join(out)


# ----------------------------------------------------------------- links
def link_pill(link: dict, mode: str) -> str:
    p = PALETTE[mode]
    label = link["label"].upper()
    lw = text_width(label, "mono-600", 12, 1.5)
    w = int(lw + 64)
    h = 40
    color = p[link.get("area", "backend")]
    body = (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="2" fill="{p["paper"]}" stroke="{p["rule"]}"/>'
        f'<circle class="pulse" cx="20" cy="20" r="4.5" fill="{color}"/>'
        + text(34, 24.5, label, "mono-600", 12, p["ink"], spacing=1.5)
        + text(w - 14, 25, "↗", "mono-400", 13, p["graphite"], anchor="end")
    )
    return document(w, h, body, font_css(*FONTS_MONO), link["label"])


# ----------------------------------------------------------------- section titles
def section(num: int, title: str, mode: str, total: int = 6) -> str:
    p = PALETTE[mode]
    h = 64
    tw = text_width(title, "grotesk-800", 26, -0.3)
    x_line = 78 + tw + 18
    body = (
        text(2, 44, f"§{num:02d}", "mono-400", 12, p["graphite"], spacing=2, cls="fade")
        + f'<g class="rise d1">{text(76, 44, title, "grotesk-800", 26, p["ink"], spacing=-0.3)}</g>'
        + f'<line class="draw d2" x1="{x_line:.0f}" y1="39" x2="{W - 92}" y2="39" stroke="{p["rule"]}"/>'
        + text(W - 2, 44, f"SEC {num:02d} / {total:02d}", "mono-400", 10.5, p["graphite"], anchor="end", spacing=2, cls="fade d3")
    )
    return document(W, h, body, font_css("mono-400", "grotesk-800"), f"{num:02d} — {title}")


# ----------------------------------------------------------------- whoami
def whoami(profile: dict, mode: str) -> str:
    p = PALETTE[mode]
    pairs = profile["whoami"]["pairs"]
    plate = profile["whoami"].get("media") is None
    x_key = 250 if plate else 30
    x_val = x_key + 140
    max_w = W - x_val - 30
    rows = []
    y = 50
    for i, (key, value) in enumerate(pairs):
        lines = wrap(value, "mono-400", 15, max_w)
        cls = f"rise d{min(i + 1, 8)}"
        rows.append(f'<g class="{cls}">' + text(x_key, y, key, "mono-600", 10.5, p["graphite"], spacing=2.5))
        for j, line in enumerate(lines):
            rows.append(text(x_val, y + j * 22, line, "mono-400", 15, p["ink"]))
        rows.append("</g>")
        y += 22 * len(lines) + 16
    # status row
    status = profile["person"]["status"]
    rows.append(
        f'<g class="rise d{min(len(pairs) + 1, 8)}">'
        + text(x_key, y, "STATUS", "mono-600", 10.5, p["graphite"], spacing=2.5)
        + f'<circle class="pulse" cx="{x_val + 6}" cy="{y - 5}" r="5" fill="{p["ok"]}"/>'
        + text(x_val + 20, y, status, "mono-600", 15, p["ok"])
        + "</g>"
    )
    h = max(y + 34, 250)
    body = [f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="4" fill="{p["paper"]}" stroke="{p["rule"]}"/>']
    if plate:
        body.append(_id_plate(p, 24, 24, 196, h - 48))
        body.append(f'<line x1="232" y1="24" x2="232" y2="{h - 24}" stroke="{p["rule"]}"/>')
    body.extend(rows)
    return document(W, h, "".join(body), font_css(*FONTS_ALL), "whoami — " + "; ".join(v for _, v in pairs))


def _id_plate(p: dict, x: float, y: float, w: float, h: float) -> str:
    """Monogram badge with a barcode; stands in until a photo/GIF is provided."""
    bars = []
    bx = x + 22
    pattern = [2, 1, 3, 1, 1, 2, 1, 3, 2, 1, 1, 2, 3, 1, 2, 1, 1, 3, 1, 2, 2, 1, 3, 1]
    for i, bw in enumerate(pattern):
        if i % 2 == 0:
            bars.append(f'<rect x="{bx}" y="{y + h - 58}" width="{bw * 2}" height="30" fill="{p["ink"]}"/>')
        bx += bw * 2 + 1.2
        if bx > x + w - 22:
            break
    return (
        f'<g class="fade d1"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{p["deep"]}" stroke="{p["rule"]}"/>'
        + text(x + 18, y + 26, "ID · 2005", "mono-400", 10, p["graphite"], spacing=2.5)
        + text(x + w / 2, y + h / 2 + 8, "BW", "grotesk-800", 64, p["ink"], anchor="middle", spacing=-2)
        + "".join(bars)
        + text(x + 22, y + h - 14, "RESISTENCIA · CHACO", "mono-400", 8.5, p["graphite"], spacing=1.5)
        + "</g>"
    )


# ----------------------------------------------------------------- footer
def footer(profile: dict, mode: str, today: date | None = None) -> str:
    p = PALETTE[mode]
    h = 110
    body = (
        f'<line class="draw" x1="0" y1="20" x2="{W}" y2="20" stroke="{p["rule"]}"/>'
        + text(W / 2, 62, "Open to backend opportunities — feel free to reach out.", "grotesk-400", 19, p["ink"], anchor="middle", cls="rise d2")
        + text(0, 98, "END OF DOCUMENT", "mono-400", 10, p["graphite"], spacing=2.5, cls="fade d3")
        + text(W, 98, f"REV {_rev(today)} · GENERATED FROM profile.json", "mono-400", 10, p["graphite"], anchor="end", spacing=2.5, cls="fade d3")
        + f'<circle class="blink" cx="{W / 2}" cy="94" r="3" fill="{p["ok"]}"/>'
    )
    return document(W, h, body, font_css("grotesk-400", "mono-400"), "Open to backend opportunities")


# ----------------------------------------------------------------- cards
CARD_W = 318          # drawn card width
CARD_VB = 330         # viewBox width: the extra 12 px is a transparent gutter
CARD_PAD = 20
THUMB_H = 150
AREA_CODE = {"systems": "SYS", "backend": "BE", "university": "UNI"}


def _check(x: float, y: float, color: str, size: float = 10) -> str:
    return (
        f'<path d="M{x} {y + size * .55}l{size * .35} {size * .35}l{size * .65} -{size * .8}" '
        f'stroke="{color}" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def _figure(area: str, p: dict, x: float, y: float, w: float, h: float, title: str,
            labels: list[str] | None = None) -> str:
    """Schematic drawn instead of a screenshot (datasheet 'FIG.')."""
    import zlib

    c = p[area]
    cy = y + h / 2 - 8
    seed = zlib.crc32(title.encode("utf-8")) % 7
    if area == "backend":
        # client -> API -> DB
        names = labels or ["CLIENT", "API", "DB"]
        boxes = [(names[0], x + 28), (names[1], x + w / 2 - 34), (names[2], x + w - 96)]
        out = []
        for i, (label, bx) in enumerate(boxes):
            out.append(
                f'<g class="fade d{2 + i}"><rect x="{bx}" y="{cy - 20}" width="68" height="40" rx="3" fill="{p["paper"]}" stroke="{c}"/>'
                + text(bx + 34, cy + 4, label, "mono-600", 10, c, anchor="middle", spacing=1) + "</g>"
            )
        for i in range(2):
            x1 = boxes[i][1] + 68
            x2 = boxes[i + 1][1]
            out.append(
                f'<line class="draw d{3 + i}" x1="{x1}" y1="{cy - 6}" x2="{x2 - 4}" y2="{cy - 6}" stroke="{c}" stroke-width="1.5"/>'
                f'<line class="draw d{4 + i}" x1="{x2}" y1="{cy + 6}" x2="{x1 + 4}" y2="{cy + 6}" stroke="{p["graphite"]}" stroke-dasharray="3 3"/>'
                f'<path class="fade d{4 + i}" d="M{x2 - 8} {cy - 10}l6 4l-6 4" stroke="{c}" fill="none"/>'
            )
        art = "".join(out)
    elif area == "systems":
        # memory banks / cores grid with one active cell blinking
        out = []
        cols, rows, cw, ch = 8, 3, 26, 22
        gx = x + (w - cols * (cw + 4)) / 2
        gy = cy - rows * (ch + 4) / 2
        for r in range(rows):
            for k in range(cols):
                active = (r * cols + k + seed) % 5 == seed % 3
                fill = c if active else p["paper"]
                cls = "pulse" if (r, k) == (1, 5) else f"pop d{(k % 8) + 1}"
                out.append(
                    f'<rect class="{cls}" x="{gx + k * (cw + 4):.1f}" y="{gy + r * (ch + 4):.1f}" width="{cw}" height="{ch}" rx="2" '
                    f'fill="{fill}" stroke="{c}" stroke-width="1" opacity="{1 if active else .9}"/>'
                )
        art = "".join(out)
    else:
        # tree of nodes (parsers, lists, courses)
        nodes = [(x + w / 2, cy - 30), (x + w / 2 - 70, cy + 8), (x + w / 2 + 70, cy + 8),
                 (x + w / 2 - 105, cy + 40), (x + w / 2 - 35, cy + 40), (x + w / 2 + 70, cy + 40)]
        edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5)]
        out = [f'<line class="draw d{2 + i}" x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}" stroke="{c}" stroke-width="1.5"/>'
               for i, (a, b) in enumerate(edges)]
        out += [f'<circle class="pop d{3 + i}" cx="{nx}" cy="{ny}" r="9" fill="{p["paper"]}" stroke="{c}" stroke-width="1.5"/>'
                for i, (nx, ny) in enumerate(nodes)]
        art = "".join(out)
    caption = f"FIG. — {title}".upper()
    while text_width(caption, "mono-400", 9, 1.5) > w - 24 and len(caption) > 10:
        caption = caption[:-2].rstrip() + "…"
    return art + text(x + 12, y + h - 12, caption, "mono-400", 9, p["graphite"], spacing=1.5)


def _thumb(item: dict, p: dict, area: str) -> str:
    from svgkit import image_uri

    uri = image_uri(item.get("image"), CARD_W, THUMB_H)
    base = f'<rect x="1" y="5" width="{CARD_W - 2}" height="{THUMB_H - 5}" fill="{p["deep"]}"/>'
    if uri:
        return (
            base + f'<clipPath id="t"><rect x="1" y="5" width="{CARD_W - 2}" height="{THUMB_H - 5}"/></clipPath>'
            f'<image class="fade d1" href="{uri}" x="1" y="5" width="{CARD_W - 2}" height="{THUMB_H - 5}" '
            f'preserveAspectRatio="xMidYMid slice" clip-path="url(#t)"/>'
        )
    return base + _figure(area, p, 1, 5, CARD_W - 2, THUMB_H - 5, item["title"], item.get("figure"))


def _project_lines(item: dict) -> dict:
    inner = CARD_W - 2 * CARD_PAD
    return {
        "title": wrap(item["title"], "grotesk-800", 20, inner),
        "desc": wrap(item["description"], "grotesk-400", 13.5, inner),
        "stack": wrap(item["stack"], "mono-400", 10.5, inner, 0.5),
    }


def project_card_height(item: dict) -> int:
    lines = _project_lines(item)
    y = THUMB_H + 36 + 26 * len(lines["title"]) + 19.5 * len(lines["desc"]) + 14 + 16 * len(lines["stack"])
    return int(y + 54)


def project_card(item: dict, mode: str, code: str, height: int | None = None) -> str:
    p = PALETTE[mode]
    area = item["area"]
    c = p[area]
    lines = _project_lines(item)
    h = max(height or 0, project_card_height(item))
    body = [
        f'<rect x="0.5" y="0.5" width="{CARD_W - 1}" height="{h - 1}" rx="3" fill="{p["paper"]}" stroke="{p["rule"]}"/>',
        f'<rect class="grow" x="0" y="0" width="{CARD_W}" height="4" fill="{c}"/>',
        _thumb(item, p, area),
        f'<line x1="0" y1="{THUMB_H}" x2="{CARD_W}" y2="{THUMB_H}" stroke="{p["rule"]}"/>',
    ]
    y = THUMB_H + 30
    body.append(text(CARD_PAD, y, f"{code} · {item['stack'].split(' · ')[0].upper()}", "mono-600", 10.5, c, spacing=2, cls="fade d2"))
    y += 30
    for line in lines["title"]:
        body.append(text(CARD_PAD, y, line, "grotesk-800", 20, p["ink"], cls="rise d2"))
        y += 26
    y -= 4
    for line in lines["desc"]:
        body.append(text(CARD_PAD, y, line, "grotesk-400", 13.5, p["graphite"], cls="rise d3"))
        y += 19.5
    y += 10
    for line in lines["stack"]:
        body.append(text(CARD_PAD, y, line, "mono-400", 10.5, p["ink"], spacing=0.5, cls="fade d4"))
        y += 16
    body.append(f'<line x1="{CARD_PAD}" y1="{h - 38}" x2="{CARD_W - CARD_PAD}" y2="{h - 38}" stroke="{p["rule"]}"/>')
    body.append(text(CARD_PAD, h - 16, "VIEW REPOSITORY", "mono-600", 10, c, spacing=2))
    body.append(text(CARD_W - CARD_PAD, h - 15, "↗", "mono-600", 13, c, anchor="end"))
    return document(CARD_VB, h, "".join(body), font_css(*FONTS_ALL), f"{item['title']} — {item['description']}")


def _course_lines(item: dict) -> dict:
    inner = CARD_W - 2 * CARD_PAD
    return {
        "course": wrap(item["course"].upper(), "mono-600", 10, inner, 1.5),
        "title": wrap(item["title"], "grotesk-800", 18, inner),
        "desc": wrap(item["highlight"], "grotesk-400", 13, inner),
    }


def course_card_height(item: dict) -> int:
    l = _course_lines(item)
    return int(78 + 15 * len(l["course"]) + 12 + 23 * len(l["title"]) + 18.5 * len(l["desc"]) + 58)


def course_card(item: dict, mode: str, code: str, height: int | None = None) -> str:
    p = PALETTE[mode]
    c = p["university"]
    l = _course_lines(item)
    h = max(height or 0, course_card_height(item))
    body = [
        f'<rect x="0.5" y="0.5" width="{CARD_W - 1}" height="{h - 1}" rx="3" fill="{p["paper"]}" stroke="{p["rule"]}"/>',
        f'<rect class="grow" x="0" y="0" width="{CARD_W}" height="4" fill="{c}"/>',
        text(CARD_PAD, 32, code, "mono-600", 10.5, c, spacing=2, cls="fade d1"),
        text(CARD_W - CARD_PAD, 40, item["year"], "grotesk-800", 26, c, anchor="end", cls="rise d2"),
    ]
    y = 78
    for line in l["course"]:
        body.append(text(CARD_PAD, y, line, "mono-600", 10, p["graphite"], spacing=1.5, cls="fade d2"))
        y += 15
    y += 14
    for line in l["title"]:
        body.append(text(CARD_PAD, y, line, "grotesk-800", 18, p["ink"], cls="rise d3"))
        y += 23
    for line in l["desc"]:
        body.append(text(CARD_PAD, y, line, "grotesk-400", 13, p["graphite"], cls="rise d4"))
        y += 18.5
    body.append(f'<line x1="{CARD_PAD}" y1="{h - 38}" x2="{CARD_W - CARD_PAD}" y2="{h - 38}" stroke="{p["rule"]}"/>')
    body.append(text(CARD_PAD, h - 16, "VIEW REPOSITORY", "mono-600", 10, c, spacing=2))
    body.append(text(CARD_W - CARD_PAD, h - 15, "↗", "mono-600", 13, c, anchor="end"))
    return document(CARD_VB, h, "".join(body), font_css(*FONTS_ALL), f"{item['course']} — {item['title']}")


# ----------------------------------------------------------------- certificates
PLATE_W = 186
PLATE_VB = 198
PLATE_IMG_H = 118


def _plate_lines(cert: dict) -> dict:
    inner = PLATE_W - 28
    meta = " · ".join(str(x) for x in [cert["year"], f"{cert['hours']} H" if cert.get("hours") else None] if x)
    return {
        "title": wrap(cert["title"], "grotesk-800", 14.5, inner),
        "issuer": wrap(cert["issuer"].upper(), "mono-400", 9, inner, 1),
        "meta": meta,
    }


def cert_plate_height(cert: dict) -> int:
    l = _plate_lines(cert)
    return int(PLATE_IMG_H + 30 + 18 * len(l["title"]) + 13 * len(l["issuer"]) + 34)


def cert_plate(cert: dict, mode: str, height: int | None = None) -> str:
    from svgkit import image_uri

    p = PALETTE[mode]
    l = _plate_lines(cert)
    h = max(height or 0, cert_plate_height(cert))
    uri = image_uri(cert.get("image"), PLATE_W, PLATE_IMG_H)
    body = [
        f'<rect x="0.5" y="0.5" width="{PLATE_W - 1}" height="{h - 1}" rx="3" fill="{p["paper"]}" stroke="{p["rule"]}"/>',
        f'<rect x="8" y="8" width="{PLATE_W - 16}" height="{PLATE_IMG_H - 8}" fill="{p["deep"]}" stroke="{p["rule"]}"/>',
    ]
    if uri:
        body.append(
            f'<clipPath id="c"><rect x="8" y="8" width="{PLATE_W - 16}" height="{PLATE_IMG_H - 8}"/></clipPath>'
            f'<image class="fade d1" href="{uri}" x="8" y="8" width="{PLATE_W - 16}" height="{PLATE_IMG_H - 8}" '
            f'preserveAspectRatio="xMidYMid slice" clip-path="url(#c)"/>'
        )
    else:
        # a drawn certificate: frame, text lines and a seal
        fx, fy, fw = 26, 22, PLATE_W - 52
        body.append(f'<rect class="fade d1" x="{fx}" y="{fy}" width="{fw}" height="{PLATE_IMG_H - 36}" fill="{p["paper"]}" stroke="{p["graphite"]}" stroke-width=".8"/>')
        for i, lw in enumerate((0.7, 0.5, 0.6, 0.35)):
            body.append(f'<rect class="grow d{2 + i}" x="{fx + 12}" y="{fy + 14 + i * 12}" width="{fw * lw:.0f}" height="{4 if i == 0 else 2.5}" fill="{p["rule"] if i else p["graphite"]}"/>')
        sx, sy = fx + fw - 24, fy + PLATE_IMG_H - 60
        body.append(f'<circle class="pop d5" cx="{sx}" cy="{sy}" r="15" fill="{p["university"]}" opacity=".18"/>')
        body.append(f'<circle class="pop d5" cx="{sx}" cy="{sy}" r="15" fill="none" stroke="{p["university"]}" stroke-width="1.5"/>')
        body.append(f'<g class="fade d6">{_check(sx - 6, sy - 6, p["university"], 12)}</g>')
    y = PLATE_IMG_H + 26
    for line in l["title"]:
        body.append(text(14, y, line, "grotesk-800", 14.5, p["ink"], cls="rise d2"))
        y += 18
    y += 2
    for line in l["issuer"]:
        body.append(text(14, y, line, "mono-400", 9, p["graphite"], spacing=1, cls="fade d3"))
        y += 13
    body.append(_check(14, h - 24, p["university"], 10))
    body.append(text(30, h - 15, l["meta"], "mono-600", 10, p["university"], spacing=1.5))
    return document(PLATE_VB, h, "".join(body), font_css(*FONTS_ALL), f"{cert['title']} — {cert['issuer']} ({cert['year']})")


# ----------------------------------------------------------------- stack
def stack(profile: dict, mode: str) -> str:
    from icons import icon_path

    p = PALETTE[mode]
    box_w, box_h, gap = 112, 76, 7
    per_row = 8
    body = []
    y = 4
    for gi, group in enumerate(profile["stack"]):
        c = p[group["area"]]
        label = group["group"].upper()
        body.append(text(2, y + 14, label, "mono-600", 10.5, c, spacing=2.5, cls=f"fade d{min(gi + 1, 8)}"))
        lx = 2 + text_width(label, "mono-600", 10.5, 2.5) + 14
        body.append(f'<line class="draw d{min(gi + 1, 8)}" x1="{lx:.0f}" y1="{y + 10}" x2="{W - 2}" y2="{y + 10}" stroke="{p["rule"]}"/>')
        y += 26
        for i, item in enumerate(group["items"]):
            col, row = i % per_row, i // per_row
            bx = 2 + col * (box_w + gap)
            by = y + row * (box_h + gap)
            d = icon_path(item.get("slug"))
            cls = f"pop d{min(col + 1, 8)}"
            cell = [f'<rect x="{bx}" y="{by}" width="{box_w}" height="{box_h}" rx="3" fill="{p["paper"]}" stroke="{p["rule"]}"/>']
            if d:
                cell.append(f'<path transform="translate({bx + box_w / 2 - 13} {by + 13}) scale(1.0833)" d="{d}" fill="{c}"/>')
                cell.append(text(bx + box_w / 2, by + box_h - 13, item["name"], "mono-400", 10.5, p["ink"], anchor="middle"))
            else:
                cell.append(text(bx + box_w / 2, by + box_h / 2 + 6, item["name"], "grotesk-800", 16, c, anchor="middle"))
            body.append(f'<g class="{cls}">' + "".join(cell) + "</g>")
        rows = (len(group["items"]) + per_row - 1) // per_row
        y += rows * (box_h + gap) + 18
    return document(W, int(y), "".join(body), font_css(*FONTS_ALL), "Tech stack: " + ", ".join(
        i["name"] for g in profile["stack"] for i in g["items"]))


# ----------------------------------------------------------------- telemetry
def telemetry(stats: dict | None, mode: str) -> str:
    p = PALETTE[mode]
    if not stats:
        h = 150
        body = (
            f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="4" fill="{p["paper"]}" stroke="{p["rule"]}" stroke-dasharray="6 5"/>'
            + f'<circle class="blink" cx="40" cy="70" r="6" fill="{p["systems"]}"/>'
            + text(60, 76, "STATS PENDING — first run of the daily workflow", "mono-600", 15, p["ink"], spacing=1)
            + text(60, 102, "Numbers appear here once the GitHub API has been read. Nothing is made up.", "mono-400", 12, p["graphite"])
        )
        return document(W, h, body, font_css(*FONTS_MONO), "Telemetry pending")

    body = []
    # readouts: only figures that describe the work itself (no stars, no streaks)
    readouts = [
        (stats["contributions_last_year"], "CONTRIBUTIONS · 12 MO", p["backend"]),
        (stats["public_repos"], "PUBLIC REPOSITORIES", p["university"]),
    ]
    gap = 12
    rw = (W - (len(readouts) - 1) * gap) / len(readouts)
    for i, (value, label, c) in enumerate(readouts):
        x = i * (rw + gap)
        body.append(
            f'<g class="rise d{i + 1}"><rect x="{x + .5:.1f}" y=".5" width="{rw - 1:.1f}" height="104" rx="3" fill="{p["paper"]}" stroke="{p["rule"]}"/>'
            f'<rect x="{x:.1f}" y="0" width="4" height="105" fill="{c}"/>'
            + text(x + 22, 60, str(value), "grotesk-800", 42, p["ink"], spacing=-1)
            + text(x + 22, 86, label, "mono-400", 9.5, p["graphite"], spacing=1.5)
            + "</g>"
        )
    # language bar
    y = 136
    body.append(text(0, y, "LANGUAGES · BYTES IN OWN PUBLIC REPOS", "mono-600", 10.5, p["graphite"], spacing=2.5, cls="fade d3"))
    y += 14
    colors = [p["backend"], p["systems"], p["university"], p["ink"], p["graphite"], p["rule"]]
    x = 0
    for i, lang in enumerate(stats["languages"]):
        w = W * lang["pct"] / 100
        body.append(f'<rect class="grow d{min(i + 3, 8)}" x="{x:.1f}" y="{y}" width="{max(w - 2, 1):.1f}" height="14" fill="{colors[i % len(colors)]}"/>')
        x += w
    y += 36
    lx = 0
    for i, lang in enumerate(stats["languages"]):
        label = f"{lang['name']} {lang['pct']:g}%"
        body.append(f'<rect x="{lx}" y="{y - 9}" width="10" height="10" fill="{colors[i % len(colors)]}"/>')
        body.append(text(lx + 16, y, label, "mono-400", 11.5, p["ink"]))
        lx += 16 + text_width(label, "mono-400", 11.5) + 26
    # contribution heatmap
    y += 34
    body.append(text(0, y, "CONTRIBUTIONS · LAST 12 MONTHS", "mono-600", 10.5, p["graphite"], spacing=2.5, cls="fade d4"))
    y += 12
    weeks = stats["calendar"]
    counts = sorted(d["count"] for wk in weeks for d in wk if d["count"] > 0)
    q = [counts[int(len(counts) * f)] if counts else 1 for f in (0.25, 0.5, 0.75)]
    cell = (W - 2) / max(len(weeks), 1)
    size = cell - 3
    for wi, week in enumerate(weeks):
        for day in week:
            dow = _weekday(day["date"])
            n = day["count"]
            if n == 0:
                fill, op = p["deep"], 1
            else:
                level = sum(n > t for t in q)
                fill, op = p["backend"], (0.35, 0.55, 0.78, 1)[level]
            delay = f"animation-delay:{wi * 0.012:.3f}s"
            body.append(
                f'<rect class="pop" style="{delay}" x="{wi * cell:.1f}" y="{y + dow * cell:.1f}" width="{size:.1f}" height="{size:.1f}" rx="2" fill="{fill}" opacity="{op}"/>'
            )
    y += 7 * cell + 22
    updated = stats["generated_at"][:10]
    body.append(text(0, y, f"UPDATED {updated} · GITHUB GRAPHQL API · PUBLIC ACTIVITY", "mono-400", 10, p["graphite"], spacing=2))
    body.append(f'<circle class="pulse" cx="{W - 8}" cy="{y - 4}" r="4" fill="{p["ok"]}"/>')
    body.append(text(W - 20, y, "LIVE · REFRESHED DAILY", "mono-600", 10, p["ok"], anchor="end", spacing=2))
    return document(W, int(y + 8), "".join(body), font_css(*FONTS_ALL),
                    f"{stats['contributions_last_year']} contributions in the last year, {stats['public_repos']} public repositories")


def _weekday(iso: str) -> int:
    """GitHub calendar rows start on Sunday."""
    return (date.fromisoformat(iso).weekday() + 1) % 7


# ----------------------------------------------------------------- assembly
SECTIONS = ["whoami", "Featured projects", "Coursework · UTN FRRe", "Certificates & titles", "Stack", "Telemetry"]


def components(profile: dict, stats: dict | None) -> list[tuple[dict, callable]]:
    """(asset metadata, render(mode) -> svg) in README order."""
    items: list[tuple[dict, callable]] = []

    def add(name, alt, fn, group, href=None, width=None, inline=False, details=None):
        items.append(({"name": name, "alt": alt, "href": href, "width": width, "group": group,
                       "inline": inline, "details": details}, fn))

    person = profile["person"]
    add("header", f"{person['name']} — {person['role']}", lambda m: header(profile, m), "header", width="100%")
    for link in person["links"]:
        add(f"link-{link['id']}", link["label"], lambda m, l=link: link_pill(l, m), "links", href=link["url"], inline=True)
    if person.get("cv"):
        cv = {"id": "cv", "label": "CV · PDF", "url": person["cv"], "area": "university"}
        add("link-cv", "CV (PDF)", lambda m: link_pill(cv, m), "links", href=cv["url"], inline=True)

    add("s01", "01 — whoami", lambda m: section(1, SECTIONS[0], m), "s01", width="100%")
    add("whoami", "whoami", lambda m: whoami(profile, m), "whoami", width="100%")

    # §02 projects, rows of 3 with equal heights; extra links as pills under each row
    add("s02", "02 — Featured projects", lambda m: section(2, SECTIONS[1], m), "s02", width="100%")
    counters: dict[str, int] = {}
    coded = []
    for item in profile["projects"]:
        prefix = AREA_CODE[item["area"]]
        counters[prefix] = counters.get(prefix, 0) + 1
        coded.append((item, f"{prefix}-{counters[prefix]:02d}"))
    # each area starts on its own row, so backend and systems never share one
    areas = list(dict.fromkeys(item["area"] for item, _ in coded))
    for area in areas:
        _card_rows(add, [(it, cd) for it, cd in coded if it["area"] == area],
                   "project", project_card, project_card_height, tag=f"{area}-")

    # §03 coursework
    add("s03", "03 — Coursework", lambda m: section(3, SECTIONS[2], m), "s03", width="100%")
    coded = [(item, f"UNI-{i + 1:02d}") for i, item in enumerate(profile["coursework"])]
    _card_rows(add, coded, "course", course_card, course_card_height)

    # §04 certificates: featured on display, the rest in a <details>
    add("s04", "04 — Certificates & titles", lambda m: section(4, SECTIONS[3], m), "s04", width="100%")
    certs = profile["certificates"]
    featured = [c for c in certs if c.get("featured")]
    others = [c for c in certs if not c.get("featured")]
    height = max((cert_plate_height(c) for c in certs), default=0)
    for group, subset, details in (("certs", featured, None), ("certs-more", others, f"More certificates ({len(others)})")):
        for i in range(0, len(subset), 5):
            for cert in subset[i:i + 5]:
                idx = certs.index(cert) + 1
                add(f"cert-{idx:02d}", f"{cert['title']} — {cert['issuer']}",
                    lambda m, c=cert: cert_plate(c, m, height), f"{group}-{i}",
                    href=cert.get("url"), width="19.8%", inline=True, details=details)

    # §05 stack, §06 telemetry
    add("s05", "05 — Stack", lambda m: section(5, SECTIONS[4], m), "s05", width="100%")
    add("stack", "Tech stack", lambda m: stack(profile, m), "stack", width="100%")
    add("s06", "06 — Telemetry", lambda m: section(6, SECTIONS[5], m), "s06", width="100%")
    add("telemetry", "GitHub activity", lambda m: telemetry(stats, m), "telemetry", width="100%")

    add("footer", "Open to backend opportunities", lambda m: footer(profile, m), "footer", width="100%")
    return items


def _card_rows(add, coded: list, kind: str, render, measure, tag: str = "") -> None:
    for start in range(0, len(coded), 3):
        row = coded[start:start + 3]
        height = max(measure(item) for item, _ in row)
        for item, code in row:
            add(f"{kind}-{code.lower()}", card_alt(item, code),
                lambda m, it=item, cd=code, h=height: render(it, m, cd, h),
                f"{kind}-row-{tag}{start}", href=item["url"], width="33%", inline=True)
        extras = [(code, link) for item, code in row for link in item.get("extra_links", [])]
        for n, (code, link) in enumerate(extras):
            pill = {"id": f"{code}-{n}", "label": f"{code} · {link['label']}", "url": link["url"],
                    "area": next(it for it, cd in row if cd == code).get("area", "university")}
            add(f"{kind}-{code.lower()}-link-{n}", f"{code}: {link['label']}",
                lambda m, pl=pill: link_pill(pl, m), f"{kind}-links-{tag}{start}", href=link["url"], inline=True)


def render_all(profile: dict, stats: dict | None, out_dir: Path) -> list[dict]:
    assets = []
    for meta, fn in components(profile, stats):
        for mode in MODES:
            path = out_dir / mode / f"{meta['name']}.svg"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(fn(mode), encoding="utf-8")
        assets.append(meta)
    return assets
