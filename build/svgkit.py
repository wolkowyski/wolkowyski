"""Small helpers shared by every theme: escaping, text measuring, fonts, images."""
from __future__ import annotations

import base64
import io
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(__file__).resolve().parent / "cache"

FONT_FAMILY = {
    "grotesk-400": ("BW Grotesk", 400),
    "grotesk-800": ("BW Grotesk", 800),
    "mono-400": ("BW Mono", 400),
    "mono-600": ("BW Mono", 600),
}

GROTESK_STACK = '"BW Grotesk", "Segoe UI", system-ui, sans-serif'
MONO_STACK = '"BW Mono", ui-monospace, Consolas, "Liberation Mono", monospace'

# Shared animation classes. Every SVG gets them, plus a reduced-motion block
# that shows the final state.
ANIM_CSS = """
.draw{stroke-dasharray:1200;stroke-dashoffset:1200;animation:draw 1.3s cubic-bezier(.6,0,.2,1) forwards}
.rise{opacity:0;animation:rise .8s cubic-bezier(.2,.7,.2,1) forwards}
.fade{opacity:0;animation:fade .7s ease forwards}
.grow{transform-box:fill-box;transform-origin:left center;transform:scaleX(0);animation:grow 1.3s cubic-bezier(.6,0,.2,1) forwards}
.pop{transform-box:fill-box;transform-origin:center;transform:scale(0);animation:pop .45s cubic-bezier(.2,.7,.2,1) forwards}
.blink{animation:blink 1.1s steps(1) infinite}
.pulse{animation:pulse 2.2s ease-in-out infinite}
.d1{animation-delay:.1s}.d2{animation-delay:.25s}.d3{animation-delay:.4s}.d4{animation-delay:.55s}
.d5{animation-delay:.7s}.d6{animation-delay:.85s}.d7{animation-delay:1s}.d8{animation-delay:1.2s}
@keyframes draw{to{stroke-dashoffset:0}}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
@keyframes fade{to{opacity:1}}
@keyframes grow{to{transform:scaleX(1)}}
@keyframes pop{to{transform:scale(1)}}
@keyframes blink{0%,55%{opacity:1}56%,100%{opacity:0}}
@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}
@media (prefers-reduced-motion: reduce){
  .draw,.rise,.fade,.grow,.pop,.blink,.pulse{animation:none}
  .draw{stroke-dashoffset:0}.rise,.fade{opacity:1;transform:none}.grow,.pop{transform:none}
}
"""


def esc(s: object) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def card_alt(item: dict, label: str) -> str:
    """Alt text for a project or coursework card: what the image says, in one sentence.

    Projects carry a stack and a description; coursework carries a course, a year and a
    highlight. Missing fields are skipped, so the alt never shows an empty slot.
    """
    if "course" in item:
        context = ", ".join(str(item[k]) for k in ("course", "year") if item.get(k))
        detail = item.get("highlight", "")
    else:
        context = item.get("stack", "")
        detail = item.get("description", "")
    alt = f"{item['title']} ({label})"
    if context:
        alt += f" · {context}"
    if detail:
        alt += f". {detail}"
    return alt


@lru_cache(maxsize=None)
def _metrics(font: str) -> dict:
    data = json.loads((CACHE / f"{font}.json").read_text(encoding="utf-8"))
    data["adv"] = {int(k): v for k, v in data["adv"].items()}
    return data


def text_width(text: str, font: str, size: float, spacing: float = 0.0) -> float:
    """Rendered width in px; unknown glyphs use the width of 'n'."""
    m = _metrics(font)
    fallback = m["adv"][ord("n")]
    units = sum(m["adv"].get(ord(ch), fallback) for ch in text)
    return units * size / m["upm"] + spacing * len(text)


def wrap(text: str, font: str, size: float, max_width: float, spacing: float = 0.0) -> list[str]:
    """Greedy word wrap. A word longer than the line is split by characters."""
    lines: list[str] = []
    current = ""
    for word in text.split():
        if text_width(word, font, size, spacing) > max_width and len(word) > 1:
            # split an over-long word by characters; each piece gets its own line
            if current:
                lines.append(current)
                current = ""
            while text_width(word, font, size, spacing) > max_width and len(word) > 1:
                cut = len(word) - 1
                while cut > 1 and text_width(word[:cut], font, size, spacing) > max_width:
                    cut -= 1
                lines.append(word[:cut])
                word = word[cut:]
            lines.append(word)
            continue
        candidate = f"{current} {word}" if current else word
        if current and text_width(candidate, font, size, spacing) > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


FONT_MARKER = "/*@fonts {}*/"


@lru_cache(maxsize=None)
def _subset_b64(font: str, chars: str) -> str:
    """The cached font reduced to the given characters (base64 WOFF)."""
    from fontTools import subset
    from fontTools.ttLib import TTFont

    raw = base64.b64decode((CACHE / f"{font}.woff.b64").read_text(encoding="ascii"))
    ttf = TTFont(io.BytesIO(raw), recalcTimestamp=False)  # stable bytes -> no daily diff noise
    options = subset.Options()
    options.flavor = None  # plain TTF: zlib/zlib-ng would compress differently on CI vs Windows
    options.layout_features = ["kern", "liga", "calt"]
    options.name_IDs = []
    options.hinting = False
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes={ord(c) for c in chars} | {0x20})
    subsetter.subset(ttf)
    out = io.BytesIO()
    ttf.flavor = None
    ttf.save(out)
    return base64.b64encode(out.getvalue()).decode("ascii")


def _font_face(font: str, chars: str) -> str:
    family, weight = FONT_FAMILY[font]
    return (
        f'@font-face{{font-family:"{family}";font-weight:{weight};font-style:normal;'
        f"src:url(data:font/ttf;base64,{_subset_b64(font, chars)}) format('truetype')}}"
    )


def font_css(*fonts: str) -> str:
    """Placeholder expanded by document() with fonts subset to the text actually drawn."""
    return FONT_MARKER.format(",".join(dict.fromkeys(fonts)))


def _used_chars(body: str) -> str:
    import html
    import re

    found = "".join(html.unescape(t) for t in re.findall(r">([^<>]+)<", body))
    return "".join(sorted(set(found)))


def _expand_fonts(css: str, body: str) -> str:
    import re

    chars = _used_chars(body)

    def repl(match: "re.Match[str]") -> str:
        return "\n".join(_font_face(f, chars) for f in match.group(1).split(",") if f)

    return re.sub(r"/\*@fonts ([^*]*)\*/", repl, css)


def image_uri(path: Path | str | None, max_w: int, max_h: int) -> str | None:
    """Downscaled image as a data URI, or None if there is no file."""
    if not path:
        return None
    path = Path(path)
    if not path.is_absolute():
        path = ROOT / path
    if not path.is_file():
        return None
    from PIL import Image, ImageOps, UnidentifiedImageError

    try:
        img = Image.open(path)
    except (UnidentifiedImageError, OSError):
        print(f"warning: {path.name} is not an image (export the PDF page as PNG/JPG); using placeholder")
        return None
    with img:
        img = ImageOps.exif_transpose(img)
        img.thumbnail((max_w * 2, max_h * 2))  # 2x for sharp rendering on HiDPI
        buffer = io.BytesIO()
        has_alpha = img.mode in ("RGBA", "LA") or "transparency" in img.info
        if has_alpha:
            img.save(buffer, "PNG", optimize=True)
            mime = "image/png"
        else:
            img.convert("RGB").save(buffer, "JPEG", quality=82, optimize=True)
            mime = "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(buffer.getvalue()).decode('ascii')}"


def text(
    x: float,
    y: float,
    s: str,
    font: str,
    size: float,
    fill: str,
    anchor: str = "start",
    spacing: float = 0,
    cls: str = "",
    extra: str = "",
) -> str:
    family, weight = FONT_FAMILY[font]
    stack = GROTESK_STACK if family == "BW Grotesk" else MONO_STACK
    attrs = [
        f'x="{x:g}"', f'y="{y:g}"', f"font-family='{stack}'", f'font-weight="{weight}"',
        f'font-size="{size:g}"', f'fill="{fill}"',
    ]
    if anchor != "start":
        attrs.append(f'text-anchor="{anchor}"')
    if spacing:
        attrs.append(f'letter-spacing="{spacing:g}"')
    if cls:
        attrs.append(f'class="{cls}"')
    if extra:
        attrs.append(extra)
    return f"<text {' '.join(attrs)}>{esc(s)}</text>"


def document(w: int, h: int, body: str, css: str, label: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'fill="none" role="img" aria-label="{esc(label)}">'
        f"<title>{esc(label)}</title>"
        f"<style>{_expand_fonts(css, body)}\n{ANIM_CSS}</style>{body}</svg>"
    )
