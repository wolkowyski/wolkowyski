"""Variant B · Monochrome index: greys, monospace and a single amber accent.

Projects read like the index of a printed catalogue: number, thumbnail,
title, one line of context, stack.
"""
from __future__ import annotations

import zlib
from datetime import date
from pathlib import Path

from svgkit import document, font_css, image_uri, text, text_width, wrap

VARIANT = "b"
W = 1000
MODES = ("light", "dark")
FONTS = ("mono-400", "mono-600")

PALETTE = {
    "light": {"bone": "#2a2a2a", "rule": "#c8c8c8", "muted": "#7a7a7a", "dim": "#a5a5a5",
              "acc": "#b4532a", "card": "#f6f6f6"},
    "dark": {"bone": "#dedede", "rule": "#3a3a3a", "muted": "#7c7c7c", "dim": "#5e5e5e",
             "acc": "#f0a35e", "card": "#121212"},
}

ROTATE_CSS = (
    ".rot{opacity:0;animation:rot 12s linear infinite}"
    ".r1{animation-delay:1.2s}.r2{animation-delay:4.2s}.r3{animation-delay:7.2s}.r4{animation-delay:10.2s}"
    "@keyframes rot{0%{opacity:0}2%{opacity:1}23%{opacity:1}25%{opacity:0}100%{opacity:0}}"
    "@media (prefers-reduced-motion: reduce){.rot{animation:none;opacity:0}.rot.r1{opacity:1}}"
)


def _css(extra: str = "") -> str:
    return font_css(*FONTS) + extra


def _fit(s: str, font: str, size: float, max_w: float, spacing: float = 0) -> str:
    """Single-line text shortened with an ellipsis when it would not fit."""
    if text_width(s, font, size, spacing) <= max_w:
        return s
    while len(s) > 1 and text_width(s + "…", font, size, spacing) > max_w:
        s = s[:-1]
    return s.rstrip() + "…"


def _rule(y: float, p: dict, x1: float = 0, x2: float = W, cls: str = "draw") -> str:
    return f'<line class="{cls}" x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{p["rule"]}"/>'


# ----------------------------------------------------------------- header
def header(profile: dict, mode: str, today: date | None = None) -> str:
    p = PALETTE[mode]
    person = profile["person"]
    today = today or date.today()
    h = 400
    body = [
        f'<g class="fade d1">{text(0, 30, "PORTFOLIO — INDEX Nº 001", "mono-400", 11, p["muted"], spacing=3.5)}'
        f'{text(W, 30, (person["location"] + " — " + person["coords"]).upper(), "mono-400", 11, p["muted"], anchor="end", spacing=3.5)}</g>',
        _rule(46, p),
    ]
    size = 64
    while text_width(person["name"], "mono-400", size, -2) > W - 10 and size > 36:
        size -= 2
    body.append(f'<g class="rise d2">{text(0, 150, person["name"], "mono-400", size, p["bone"], spacing=-2)}</g>')
    role = _fit(person["role"] + ".", "mono-400", 17, W)
    body.append(f'<g class="fade d3">{text(0, 190, role, "mono-400", 17, p["muted"])}</g>')

    # FOCUS ▸ rotating phrases with a blinking block cursor after each one
    label = "FOCUS  ▸  "
    lx = text_width(label, "mono-400", 13, 1)
    body.append(f'<g class="fade d4">{text(0, 250, label, "mono-400", 13, p["dim"], spacing=1)}</g>')
    for i, phrase in enumerate(profile.get("focus", [])[:4]):
        phrase = _fit(phrase, "mono-600", 13, W - lx - 24, 1)
        pw = text_width(phrase, "mono-600", 13, 1)
        body.append(
            f'<g class="rot r{i + 1}">{text(lx, 250, phrase, "mono-600", 13, p["acc"], spacing=1)}'
            f'<rect class="blink" x="{lx + pw + 6:.1f}" y="238" width="9" height="15" fill="{p["acc"]}"/></g>'
        )
    body.append(f'<g class="fade d5">{text(0, 280, "OPEN TO  ▸  backend internships · junior roles · collaboration", "mono-400", 13, p["dim"], spacing=1)}</g>')
    body.append(_rule(332, p, cls="draw d5"))
    tags = "  ·  ".join(t["label"] for t in person["tags"][:2])
    body.append(
        f'<g class="fade d6">{text(0, 366, tags, "mono-400", 11.5, p["muted"], spacing=3)}'
        f'{text(W, 366, f"UTN FRRe — REV {today.year}.{today.month:02d}", "mono-400", 11.5, p["muted"], anchor="end", spacing=3)}</g>'
    )
    return document(W, h, "".join(body), _css(ROTATE_CSS), f"{person['name']} — {person['role']}")


# ----------------------------------------------------------------- small pieces
def badge(label: str, mode: str) -> str:
    p = PALETTE[mode]
    label = label.upper()
    w = int(text_width(label, "mono-600", 11, 2) + 30)
    h = 32
    body = (
        f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="{p["card"]}" stroke="{p["rule"]}"/>'
        + text(15, 20.5, label, "mono-600", 11, p["bone"], spacing=2)
    )
    return document(w, h, body, _css(), label)


def section(num: int, title: str, mode: str) -> str:
    p = PALETTE[mode]
    h = 60
    head = f"{num:02d}"
    rest = f" — {title.upper()}"
    hw = text_width(head, "mono-600", 12, 3.5)
    rw = text_width(rest, "mono-400", 12, 3.5)
    body = (
        text(0, 38, head, "mono-600", 12, p["acc"], spacing=3.5, cls="fade")
        + text(hw, 38, rest, "mono-400", 12, p["muted"], spacing=3.5, cls="fade d1")
        + _rule(34, p, x1=hw + rw + 16, cls="draw d2")
    )
    return document(W, h, body, _css(), f"{head} — {title}")


# ----------------------------------------------------------------- whoami
def whoami(profile: dict, mode: str) -> str:
    p = PALETTE[mode]
    box = 170
    max_w = W - box - 40
    out = []
    y = 26
    for i, (key, value) in enumerate(profile["whoami"]["pairs"]):
        k = f"{key} ▸ "
        kw = text_width(k, "mono-400", 11, 2.5)
        lines = wrap(value, "mono-400", 14.5, max_w - kw - 10)
        out.append(f'<g class="rise d{min(i + 1, 8)}">' + text(0, y, k, "mono-400", 11, p["muted"], spacing=2.5))
        for j, line in enumerate(lines):
            out.append(text(kw + 10, y + j * 22, line, "mono-400", 14.5, p["bone"]))
        out.append("</g>")
        y += 22 * len(lines) + 14
    out.append(
        f'<g class="rise d7">{text(0, y, "STATUS ▸ ", "mono-400", 11, p["muted"], spacing=2.5)}'
        f'{text(text_width("STATUS ▸ ", "mono-400", 11, 2.5) + 10, y, profile["person"]["status"] + ".", "mono-600", 14.5, p["acc"])}</g>'
    )
    h = max(int(y + 22), box + 10)
    # monogram block on the right (stands in for a photo/GIF)
    bx = W - box
    out.append(
        f'<g class="fade d2"><rect x="{bx + .5}" y=".5" width="{box - 1}" height="{box - 1}" fill="{p["card"]}" stroke="{p["dim"]}" stroke-dasharray="3 3"/>'
        + text(bx + box / 2, box / 2 + 18, "BW", "mono-600", 54, p["bone"], anchor="middle", spacing=-3)
        + text(bx + 12, box - 12, "Nº 2005", "mono-400", 9.5, p["muted"], spacing=2)
        + f'<rect class="blink" x="{bx + box - 22}" y="{box - 22}" width="8" height="12" fill="{p["acc"]}"/></g>'
    )
    return document(W, h, "".join(out), _css(), "whoami")


# ----------------------------------------------------------------- index rows
THUMB_W, THUMB_H = 150, 84


def _mini_figure(seed: str, p: dict, x: float, y: float) -> str:
    """Monochrome pattern unique per project (stands in for a screenshot)."""
    n = zlib.crc32(seed.encode("utf-8"))
    cells = []
    cols, rows, s = 10, 4, 11
    ox = x + (THUMB_W - cols * (s + 3)) / 2 + 1
    oy = y + (THUMB_H - rows * (s + 3)) / 2 + 1
    for r in range(rows):
        for c in range(cols):
            bit = (n >> ((r * cols + c) % 31)) & 1
            fill = p["acc"] if (r * cols + c) == n % (rows * cols) else (p["bone"] if bit else p["rule"])
            cells.append(f'<rect class="pop d{c % 8 + 1}" x="{ox + c * (s + 3):.1f}" y="{oy + r * (s + 3):.1f}" width="{s}" height="{s}" fill="{fill}"/>')
    return "".join(cells)


STACK_COL_W = 190
X_TEXT = 64 + THUMB_W + 24
TEXT_W = W - STACK_COL_W - 20 - X_TEXT


def _row_lines(item: dict) -> dict:
    return {
        "title": wrap(item["title"], "mono-600", 17, TEXT_W),
        "desc": wrap(item["description"], "mono-400", 12.5, TEXT_W),
        "stack": wrap(item["stack"].upper() + " ↗", "mono-400", 10.5, STACK_COL_W, 1),
    }


def index_row_height(item: dict) -> int:
    l = _row_lines(item)
    text_h = 40 + 24 * (len(l["title"]) - 1) + 26 + 19 * len(l["desc"]) + 8
    stack_h = 40 + 16 * len(l["stack"]) + 8
    return int(max(THUMB_H + 32, text_h, stack_h))


def index_row(item: dict, n: int, mode: str) -> str:
    p = PALETTE[mode]
    l = _row_lines(item)
    h = index_row_height(item)
    uri = image_uri(item.get("image"), THUMB_W, THUMB_H)
    body = [text(0, 40, f"{n:03d}", "mono-600", 13, p["acc"], cls="fade d1")]
    body.append(f'<rect x="64.5" y="16.5" width="{THUMB_W - 1}" height="{THUMB_H - 1}" fill="{p["card"]}" stroke="{p["rule"]}"/>')
    if uri:
        body.append(f'<image class="fade d2" href="{uri}" x="65" y="17" width="{THUMB_W - 2}" height="{THUMB_H - 2}" preserveAspectRatio="xMidYMid slice"/>')
    else:
        body.append(_mini_figure(item["title"], p, 64, 16))
    y = 40
    for line in l["title"]:
        body.append(text(X_TEXT, y, line, "mono-600", 17, p["bone"], cls="rise d2"))
        y += 24
    y += 2
    for line in l["desc"]:
        body.append(text(X_TEXT, y, line, "mono-400", 12.5, p["muted"], cls="rise d3"))
        y += 19
    for j, line in enumerate(l["stack"]):
        body.append(text(W, 40 + j * 16, line, "mono-400", 10.5, p["muted"], anchor="end", spacing=1, cls="fade d4"))
    body.append(_rule(h - 1, p, cls="draw d3"))
    return document(W, h, "".join(body), _css(), f"{n:03d} {item['title']} — {item['description']}")


def _course_lines(item: dict) -> dict:
    label = _fit(item["course"].upper() + " ↗", "mono-400", 10, 300, 1)
    label_w = text_width(label, "mono-400", 10, 1)
    return {
        "label": label,
        "title": wrap(item["title"], "mono-600", 15.5, W - label_w - 30 - 160),
        "desc": wrap(item["highlight"], "mono-400", 12.5, W - 160 - 20),
    }


def course_row_height(item: dict) -> int:
    l = _course_lines(item)
    return int(34 + 22 * (len(l["title"]) - 1) + 24 + 19 * len(l["desc"]) + 14)


def course_row(item: dict, n: int, mode: str) -> str:
    p = PALETTE[mode]
    l = _course_lines(item)
    h = course_row_height(item)
    body = [
        text(0, 34, f"{n:03d}", "mono-600", 13, p["acc"], cls="fade d1"),
        text(64, 34, str(item["year"]), "mono-600", 13, p["bone"], cls="fade d1"),
        text(W, 34, l["label"], "mono-400", 10, p["muted"], anchor="end", spacing=1, cls="fade d3"),
    ]
    y = 34
    for line in l["title"]:
        body.append(text(160, y, line, "mono-600", 15.5, p["bone"], cls="rise d2"))
        y += 22
    y += 2
    for line in l["desc"]:
        body.append(text(160, y, line, "mono-400", 12.5, p["muted"], cls="rise d3"))
        y += 19
    body.append(_rule(h - 1, p, cls="draw d3"))
    return document(W, h, "".join(body), _css(), f"{item['course']} — {item['title']}")


# ----------------------------------------------------------------- credentials
LEDGER_W, LEDGER_VB = 316, 330


def ledger_height(cert: dict) -> int:
    return 98 + 18 * len(wrap(cert["title"], "mono-600", 13, LEDGER_W - 28)) + 40


def ledger_card(cert: dict, mode: str, height: int | None = None) -> str:
    p = PALETTE[mode]
    h = max(height or 0, ledger_height(cert))
    uri = image_uri(cert.get("image"), LEDGER_W - 20, 78)
    body = [f'<rect x=".5" y=".5" width="{LEDGER_W - 1}" height="{h - 1}" fill="{p["card"]}" stroke="{p["rule"]}"/>',
            f'<rect x="10.5" y="10.5" width="{LEDGER_W - 21}" height="77" fill="none" stroke="{p["rule"]}"/>']
    if uri:
        body.append(f'<image class="fade d1" href="{uri}" x="11" y="11" width="{LEDGER_W - 22}" height="76" preserveAspectRatio="xMidYMid slice"/>')
    else:
        hatch = "".join(
            f'<line x1="{11 + i * 9}" y1="87" x2="{11 + i * 9 + 76}" y2="11" stroke="{p["rule"]}" stroke-width=".7"/>'
            for i in range(-8, 34)
        )
        body.append(f'<clipPath id="h"><rect x="11" y="11" width="{LEDGER_W - 22}" height="76"/></clipPath><g clip-path="url(#h)" class="fade d1">{hatch}</g>')
        body.append(text(LEDGER_W / 2, 55, "CERTIFIED", "mono-600", 12, p["acc"], anchor="middle", spacing=4, cls="fade d3"))
    y = 116
    for line in wrap(cert["title"], "mono-600", 13, LEDGER_W - 28):
        body.append(text(14, y, line, "mono-600", 13, p["bone"], cls="rise d2"))
        y += 18
    meta = " · ".join(str(x) for x in [cert["issuer"].upper(), cert["year"], f"{cert['hours']} H" if cert.get("hours") else None] if x)
    for line in wrap(meta, "mono-400", 9.5, LEDGER_W - 28, 1.5)[:2]:
        body.append(text(14, y + 2, line, "mono-400", 9.5, p["muted"], spacing=1.5, cls="fade d3"))
        y += 14
    return document(LEDGER_VB, h, "".join(body), _css(), f"{cert['title']} — {cert['issuer']}")


# ----------------------------------------------------------------- stack
def stack(profile: dict, mode: str) -> str:
    from icons import icon_path

    p = PALETTE[mode]
    out = []
    y = 4
    for gi, group in enumerate(profile["stack"]):
        out.append(text(0, y + 16, group["group"].upper() + " ▸", "mono-400", 10.5, p["muted"], spacing=2.5, cls=f"fade d{min(gi + 1, 8)}"))
        x = 230
        row_y = y
        for item in group["items"]:
            d = icon_path(item.get("slug"))
            label = item["name"]
            iw = (22 if d else 0) + text_width(label, "mono-400", 12.5) + 26
            if x + iw > W:
                x, row_y = 230, row_y + 34
            cell = [f'<rect x="{x + .5:.1f}" y="{row_y + .5}" width="{iw - 1:.1f}" height="27" fill="{p["card"]}" stroke="{p["rule"]}"/>']
            tx = x + 11
            if d:
                cell.append(f'<path transform="translate({x + 9:.1f} {row_y + 6}) scale(.667)" d="{d}" fill="{p["bone"]}"/>')
                tx += 22
            cell.append(text(tx, row_y + 18.5, label, "mono-400", 12.5, p["bone"]))
            out.append(f'<g class="fade d{min(gi + 2, 8)}">' + "".join(cell) + "</g>")
            x += iw + 8
        y = row_y + 44
    return document(W, int(y), "".join(out), _css(), "Tech stack")


# ----------------------------------------------------------------- telemetry
def telemetry(stats: dict | None, mode: str) -> str:
    p = PALETTE[mode]
    if not stats:
        h = 90
        body = (text(0, 40, "STATS PENDING — first run of the daily workflow", "mono-600", 14, p["bone"], spacing=1)
                + f'<rect class="blink" x="{text_width("STATS PENDING — first run of the daily workflow", "mono-600", 14, 1) + 8:.0f}" y="28" width="9" height="15" fill="{p["acc"]}"/>'
                + text(0, 66, "Numbers appear once the GitHub API has been read.", "mono-400", 12, p["muted"]))
        return document(W, h, body, _css(), "Telemetry pending")

    body = []
    # language bars (left)
    y = 18
    for i, lang in enumerate(stats["languages"][:6]):
        body.append(text(0, y, f"{lang['name']} · {lang['pct']:g}%", "mono-400", 12, p["bone"], cls=f"fade d{i + 1}"))
        body.append(f'<rect x="0" y="{y + 8}" width="520" height="5" fill="{p["rule"]}"/>')
        body.append(f'<rect class="grow d{i + 2}" x="0" y="{y + 8}" width="{max(520 * lang["pct"] / 100, 2):.1f}" height="5" fill="{p["acc"] if i == 0 else p["bone"]}"/>')
        y += 36
    left_h = y
    # contribution calendar (right), last 26 weeks
    weeks = stats["calendar"][-26:]
    cx0, cell = 580, 16
    counts = sorted(d["count"] for wk in weeks for d in wk if d["count"] > 0)
    q = [counts[int(len(counts) * f)] if counts else 1 for f in (0.25, 0.5, 0.75)]
    for wi, week in enumerate(weeks):
        for day in week:
            dow = (date.fromisoformat(day["date"]).weekday() + 1) % 7
            n = day["count"]
            op = 0.12 if n == 0 else (0.35, 0.55, 0.78, 1)[sum(n > t for t in q)]
            body.append(f'<rect class="pop" style="animation-delay:{wi * 0.02:.2f}s" x="{cx0 + wi * cell}" y="{6 + dow * cell}" width="{cell - 3}" height="{cell - 3}" fill="{p["bone"]}" opacity="{op}"/>')
    cy = 6 + 7 * cell + 30
    counters = [(stats["contributions_last_year"], "CONTRIB."), (stats["public_repos"], "REPOS"),
                (stats["stars"], "STARS"), (stats["current_streak"], "STREAK")]
    span = (W - cx0) / len(counters)
    for i, (value, label) in enumerate(counters):
        x = cx0 + i * span
        body.append(text(x, cy, str(value), "mono-400", 24, p["bone"], spacing=-0.5, cls=f"rise d{i + 2}"))
        body.append(text(x, cy + 18, label, "mono-400", 10, p["muted"], spacing=1.5, cls=f"fade d{i + 3}"))
    h = int(max(left_h, cy + 30) + 24)
    body.append(text(0, h - 6, f"UPDATED {stats['generated_at'][:10]} · GITHUB GRAPHQL API", "mono-400", 10, p["muted"], spacing=2))
    return document(W, h, "".join(body), _css(),
                    f"{stats['contributions_last_year']} contributions, {stats['public_repos']} repos, {stats['stars']} stars")


def footer(profile: dict, mode: str, today: date | None = None) -> str:
    p = PALETTE[mode]
    today = today or date.today()
    h = 80
    body = (
        _rule(16, p)
        + text(0, 52, "END — INDEX Nº 001", "mono-400", 11, p["muted"], spacing=3.5, cls="fade d1")
        + text(W / 2, 52, profile["person"]["status"] + ".", "mono-600", 12, p["acc"], anchor="middle", cls="fade d2")
        + text(W, 52, f"REV {today.year}.{today.month:02d}", "mono-400", 11, p["muted"], anchor="end", spacing=3.5, cls="fade d3")
    )
    return document(W, h, body, _css(), "End of index")


# ----------------------------------------------------------------- assembly
SECTIONS = ["Whoami", "Projects", "Coursework", "Credentials", "Stack", "Telemetry"]


def components(profile: dict, stats: dict | None) -> list[tuple[dict, callable]]:
    items: list[tuple[dict, callable]] = []

    def add(name, alt, fn, group, href=None, width=None, inline=False, details=None, align="left"):
        items.append(({"name": name, "alt": alt, "href": href, "width": width, "group": group,
                       "inline": inline, "details": details, "align": align}, fn))

    person = profile["person"]
    add("header", f"{person['name']} — {person['role']}", lambda m: header(profile, m), "header", width="100%")
    links = list(person["links"]) + ([{"id": "cv", "label": "Resume", "url": person["cv"]}] if person.get("cv") else [])
    for link in links:
        add(f"badge-{link['id']}", link["label"], lambda m, l=link: badge(l["label"], m), "badges",
            href=link["url"], inline=True, align="center")

    add("s01", "01 — whoami", lambda m: section(1, SECTIONS[0], m), "s01", width="100%")
    add("whoami", "whoami", lambda m: whoami(profile, m), "whoami", width="100%")

    add("s02", "02 — projects", lambda m: section(2, SECTIONS[1], m), "s02", width="100%")
    for n, item in enumerate(profile["projects"], start=1):
        add(f"row-{n:03d}", f"{n:03d} {item['title']}", lambda m, it=item, k=n: index_row(it, k, m),
            f"row-{n}", href=item["url"], width="100%")
        for j, link in enumerate(item.get("extra_links", [])):
            add(f"row-{n:03d}-link-{j}", f"{n:03d}: {link['label']}",
                lambda m, l=link, k=n: badge(f"{k:03d} · {l['label']} ↗", m), f"row-{n}-links",
                href=link["url"], inline=True)

    add("s03", "03 — coursework", lambda m: section(3, SECTIONS[2], m), "s03", width="100%")
    for n, item in enumerate(profile["coursework"], start=1):
        add(f"course-{n:03d}", f"{item['course']} — {item['title']}", lambda m, it=item, k=n: course_row(it, k, m),
            f"course-{n}", href=item["url"], width="100%")
        for j, link in enumerate(item.get("extra_links", [])):
            add(f"course-{n:03d}-link-{j}", f"{n:03d}: {link['label']}",
                lambda m, l=link, k=n: badge(f"{k:03d} · {l['label']} ↗", m), f"course-{n}-links",
                href=link["url"], inline=True)

    add("s04", "04 — credentials", lambda m: section(4, SECTIONS[3], m), "s04", width="100%")
    certs = profile["certificates"]
    height = max((ledger_height(c) for c in certs), default=0)
    featured = [c for c in certs if c.get("featured")]
    others = [c for c in certs if not c.get("featured")]
    for group, subset, details in (("certs", featured, None), ("certs-more", others, f"More credentials ({len(others)})")):
        for i in range(0, len(subset), 3):
            for cert in subset[i:i + 3]:
                idx = certs.index(cert) + 1
                add(f"cert-{idx:02d}", f"{cert['title']} — {cert['issuer']}", lambda m, c=cert: ledger_card(c, m, height),
                    f"{group}-{i}", href=cert.get("url"), width="33%", inline=True, details=details)

    add("s05", "05 — stack", lambda m: section(5, SECTIONS[4], m), "s05", width="100%")
    add("stack", "Tech stack", lambda m: stack(profile, m), "stack", width="100%")
    add("s06", "06 — telemetry", lambda m: section(6, SECTIONS[5], m), "s06", width="100%")
    add("telemetry", "GitHub activity", lambda m: telemetry(stats, m), "telemetry", width="100%")
    add("footer", "End of index", lambda m: footer(profile, m), "footer", width="100%")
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
