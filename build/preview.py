"""Local preview through GitHub's own Markdown renderer (same sanitizer as the site).

    py build/preview.py README.md variants/README-B.md

Writes .preview/<name>.html; serve the repo root (py -m http.server 8765) and
open http://localhost:8765/.preview/README.html. Light/dark follows the
browser's prefers-color-scheme, like github.com.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Preview · {name}</title><base href="{base}">
<style>
:root{{color-scheme:light dark}}
body{{margin:0;background:#fff;color:#1f2328;font:16px/1.5 -apple-system,"Segoe UI",Helvetica,Arial,sans-serif}}
@media (prefers-color-scheme: dark){{body{{background:#0d1117;color:#e6edf3}} .box{{border-color:#30363d!important}} .bar{{background:#161b22!important;border-color:#30363d!important;color:#8b949e!important}}}}
.wrap{{max-width:896px;margin:24px auto;padding:0 16px}}
.box{{border:1px solid #d0d7de;border-radius:6px;overflow:hidden}}
.bar{{background:#f6f8fa;border-bottom:1px solid #d0d7de;padding:8px 16px;font:12px ui-monospace,Consolas,monospace;color:#57606a}}
.md{{padding:32px}} .md p{{margin:0 0 16px}} .md img{{max-width:100%;box-sizing:content-box}}
.md details{{margin:0 0 16px}}
</style></head><body><div class="wrap"><div class="box"><div class="bar">wolkowyski / {name}</div>
<article class="md">{html}</article></div></div></body></html>"""


def render(md_path: Path) -> Path:
    html = subprocess.run(
        ["gh", "api", "-X", "POST", "markdown", "-f", "mode=gfm",
         "-f", "context=wolkowyski/wolkowyski", "-F", f"text=@{md_path}"],
        check=True, capture_output=True, text=True, encoding="utf-8",
    ).stdout
    out_dir = ROOT / ".preview"
    out_dir.mkdir(exist_ok=True)
    rel_dir = md_path.resolve().parent.relative_to(ROOT)
    base = "../" + (f"{rel_dir.as_posix()}/" if str(rel_dir) != "." else "")
    out = out_dir / f"{md_path.stem}.html"
    out.write_text(PAGE.format(name=md_path.name, base=base, html=html), encoding="utf-8")
    return out


if __name__ == "__main__":
    for arg in sys.argv[1:] or ["README.md"]:
        print(render(ROOT / arg))
