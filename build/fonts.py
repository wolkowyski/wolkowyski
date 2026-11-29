"""Subset the variable fonts into static WOFF instances embedded by the SVGs.

Run only when the glyph set or the fonts change:

    py build/fonts.py

Writes, per font key, ``build/cache/<key>.woff.b64`` (base64 WOFF) and
``build/cache/<key>.json`` (advance widths used for text measuring).
Needs fontTools; the daily workflow does not run this script.
"""
from __future__ import annotations

import base64
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# key -> (file, weight)
FONTS = {
    "grotesk-400": ("SchibstedGrotesk[wght].ttf", 400),
    "grotesk-800": ("SchibstedGrotesk[wght].ttf", 800),
    "mono-400": ("JetBrainsMono[wght].ttf", 400),
    "mono-600": ("JetBrainsMono[wght].ttf", 600),
}

EXTRA_GLYPHS = "·•→↗↘§°✓●▸▶⬇⌨—–’“”"


def glyph_set() -> list[int]:
    codepoints = set(range(0x20, 0x7F)) | set(range(0xA0, 0x100))
    codepoints |= {ord(c) for c in EXTRA_GLYPHS}
    return sorted(codepoints)


def build_cache(fonts_dir: Path, cache_dir: Path) -> None:
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer

    cache_dir.mkdir(parents=True, exist_ok=True)
    unicodes = glyph_set()
    for key, (filename, weight) in FONTS.items():
        font = TTFont(fonts_dir / filename)
        font = instancer.instantiateVariableFont(font, {"wght": weight})

        options = subset.Options()
        options.flavor = "woff"
        options.layout_features = ["kern", "liga", "calt"]
        options.name_IDs = []
        options.hinting = False
        options.desubroutinize = True
        subsetter = subset.Subsetter(options)
        subsetter.populate(unicodes=unicodes)
        subsetter.subset(font)

        cmap = font.getBestCmap()
        hmtx = font["hmtx"].metrics
        advances = {str(cp): hmtx[name][0] for cp, name in cmap.items()}
        hhea = font["hhea"]
        metrics = {
            "upm": font["head"].unitsPerEm,
            "ascent": hhea.ascent,
            "descent": hhea.descent,
            "adv": advances,
        }

        buffer = io.BytesIO()
        font.flavor = "woff"
        font.save(buffer)
        (cache_dir / f"{key}.woff.b64").write_text(
            base64.b64encode(buffer.getvalue()).decode("ascii"), encoding="ascii"
        )
        (cache_dir / f"{key}.json").write_text(json.dumps(metrics), encoding="utf-8")
        print(f"{key}: {buffer.tell() / 1024:.1f} KB woff, {len(advances)} glyphs")


if __name__ == "__main__":
    build_cache(ROOT / "fonts", ROOT / "build" / "cache")
