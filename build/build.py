"""Build every SVG and README from profile.json (+ data/stats.json when present).

    py build/build.py               # all variants, README.md = main variant
    py build/build.py --main b      # make variant B the one shown on the profile
    py build/build.py --only a      # rebuild a single variant
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import readme  # noqa: E402
import theme_a  # noqa: E402
import theme_b  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
THEMES = {"a": theme_a, "b": theme_b}


def load_stats(root: Path) -> dict | None:
    path = root / "data" / "stats.json"
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    parser = argparse.ArgumentParser(description="Build the GitHub profile README.")
    parser.add_argument("--main", choices=sorted(THEMES), help="variant shown as README.md")
    parser.add_argument("--only", choices=sorted(THEMES), help="build a single variant")
    args = parser.parse_args(argv)

    profile_path = root / "profile.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    if args.main:
        profile["main_variant"] = args.main
        profile_path.write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    main_variant = profile.get("main_variant", "a")
    stats = load_stats(root)

    for variant in [args.only] if args.only else sorted(THEMES):
        out_dir = root / "assets" / variant
        for mode in ("light", "dark"):
            shutil.rmtree(out_dir / mode, ignore_errors=True)
        assets = THEMES[variant].render_all(profile, stats, out_dir)
        side_file = root / "variants" / f"README-{variant.upper()}.md"
        if variant == main_variant:
            side_file.unlink(missing_ok=True)  # it is README.md now
            target, base = root / "README.md", f"assets/{variant}"
        else:
            target, base = side_file, f"../assets/{variant}"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(readme.render(variant, assets, base, profile), encoding="utf-8")
        print(f"built variant {variant}: {len(assets)} assets -> {target.relative_to(root)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
