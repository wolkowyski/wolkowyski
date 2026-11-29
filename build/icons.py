"""Download the Simple Icons (CC0) used by the stack section.

    py build/icons.py --version 16.37.0

Icons are saved to assets/src/icons/<slug>.svg and committed, so builds and
the daily workflow never hit the network for them. A slug that does not
exist is reported and that technology is drawn as text only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICON_DIR = ROOT / "assets" / "src" / "icons"
URL = "https://cdn.jsdelivr.net/npm/simple-icons@{version}/icons/{slug}.svg"


def icon_path(slug: str | None, icon_dir: Path = ICON_DIR) -> str | None:
    """The <path d> of a downloaded icon (24×24 viewBox), or None."""
    if not slug:
        return None
    file = icon_dir / f"{slug}.svg"
    if not file.is_file():
        return None
    match = re.search(r'<path d="([^"]+)"', file.read_text(encoding="utf-8"))
    return match.group(1) if match else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", required=True)
    args = parser.parse_args(argv)
    profile = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    slugs = sorted({i["slug"] for g in profile["stack"] for i in g["items"] if i["slug"]})
    ICON_DIR.mkdir(parents=True, exist_ok=True)
    for slug in slugs:
        try:
            with urllib.request.urlopen(URL.format(version=args.version, slug=slug), timeout=20) as r:
                (ICON_DIR / f"{slug}.svg").write_bytes(r.read())
            print(f"ok   {slug}")
        except urllib.error.HTTPError as exc:
            print(f"miss {slug} ({exc.code}) — shown as text only", file=sys.stderr)
    (ICON_DIR / "SOURCE.txt").write_text(
        f"Simple Icons {args.version} (CC0-1.0) — https://simpleicons.org\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
