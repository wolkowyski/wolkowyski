"""Variant A · Datasheet: the profile drawn as the technical sheet of a component.

Palette and type follow the portfolio site (wolkowyski.github.io): paper, ink
and one colour per area (systems red, backend blue, university green).
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

from svgkit import document, esc, font_css, text, text_width, wrap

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
def header(profile: dict, mode: str, today: date | None = None) -> str:
    p = PALETTE[mode]
    person = profile["person"]
    h = 330
    body = [
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="4" fill="{p["paper"]}" stroke="{p["rule"]}"/>',
        _crop_marks(14, 14, W - 28, h - 28, p["graphite"]),
        f'<g class="fade d1">{text(40, 46, f"PART Nº {person["part_no"]} · REV {_rev(today)}", "mono-400", 11, p["graphite"], spacing=3)}'
        f'{text(W - 40, 46, f"{person["location"]} · {person["coords"]}".upper(), "mono-400", 11, p["graphite"], anchor="end", spacing=3)}</g>',
        f'<line class="draw" x1="40" y1="62" x2="{W - 40}" y2="62" stroke="{p["rule"]}" stroke-width="1"/>',
    ]
    # Name: as large as fits next to the pinout chip.
    name = person["name"]
    size = 72
    while text_width(name, "grotesk-800", size) > 640 and size > 40:
        size -= 2
    body.append(f'<g class="rise d2">{text(38, 150, name, "grotesk-800", size, p["ink"], spacing=-1.5)}</g>')
    body.append(f'<g class="rise d3">{text(40, 190, person["role"], "grotesk-400", 18, p["graphite"])}</g>')
    body.append(f'<g class="rise d4">{text(40, 218, person["tagline"], "mono-400", 13, p["graphite"])}</g>')

    # Area tags
    x = 40
    for i, tag in enumerate(person["tags"]):
        color = p[tag["area"]]
        tw = text_width(tag["label"], "mono-600", 11, 1.5) + 22
        body.append(
            f'<g class="rise d{5 + i}"><rect x="{x}" y="240" width="{tw:.0f}" height="26" rx="2" stroke="{color}" fill="none"/>'
            f'{text(x + 11, 257.5, tag["label"], "mono-600", 11, color, spacing=1.5)}</g>'
        )
        x += tw + 10

    body.append(_pinout_chip(p, x0=730, y0=96))

    # Title block (bottom strip of the sheet)
    body.append(f'<line class="draw d4" x1="40" y1="286" x2="{W - 40}" y2="286" stroke="{p["rule"]}"/>')
    status = "STATUS · " + person["status"].upper()
    status_x = W - 40 - text_width(status, "mono-600", 10.5, 2)
    body.append(
        f'<g class="fade d6">{text(40, 308, "DOC · GITHUB PROFILE", "mono-400", 10.5, p["graphite"], spacing=2.5)}'
        f'{text(300, 308, "SHEET 1 OF 1", "mono-400", 10.5, p["graphite"], spacing=2.5)}'
        f'<circle class="pulse" cx="{status_x - 12:.1f}" cy="304.5" r="4" fill="{p["ok"]}"/>'
        f'{text(status_x, 308, status, "mono-600", 10.5, p["ink"], spacing=2)}</g>'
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


# ----------------------------------------------------------------- assembly
SECTIONS = ["whoami", "Featured projects", "Coursework · UTN FRRe", "Certificates & titles", "Stack", "Telemetry"]


def components(profile: dict, stats: dict | None) -> list[tuple[dict, callable]]:
    """(asset metadata, render(mode) -> svg) in README order."""
    items: list[tuple[dict, callable]] = []

    def add(name, alt, fn, group, href=None, width=None, inline=False):
        items.append(({"name": name, "alt": alt, "href": href, "width": width, "group": group, "inline": inline}, fn))

    person = profile["person"]
    add("header", f"{person['name']} — {person['role']}", lambda m: header(profile, m), "header", width="100%")
    for link in person["links"]:
        add(f"link-{link['id']}", link["label"], lambda m, l=link: link_pill(l, m), "links", href=link["url"], inline=True)
    if person.get("cv"):
        cv = {"id": "cv", "label": "CV · PDF", "url": person["cv"], "area": "university"}
        add("link-cv", "CV (PDF)", lambda m: link_pill(cv, m), "links", href=cv["url"], inline=True)

    add("s01", "01 — whoami", lambda m: section(1, SECTIONS[0], m), "s01", width="100%")
    add("whoami", "whoami", lambda m: whoami(profile, m), "whoami", width="100%")
    add("footer", "Open to backend opportunities", lambda m: footer(profile, m), "footer", width="100%")
    return items


def render_all(profile: dict, stats: dict | None, out_dir: Path) -> list[dict]:
    assets = []
    for meta, fn in components(profile, stats):
        for mode in MODES:
            path = out_dir / mode / f"{meta['name']}.svg"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(fn(mode), encoding="utf-8")
        assets.append(meta)
    return assets
