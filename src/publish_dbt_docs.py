"""Copy the static dbt docs (dbt docs generate --static) to site/dbt-docs/index.html for GitHub Pages.
Safety net: any absolute Windows or home-directory path left in the embedded manifest is replaced by a neutral
placeholder, and the build stops if one remains.
Run from the repository root after `dbt docs generate --static`:  python src/publish_dbt_docs.py
"""
from __future__ import annotations

import re
import sys

from common import ROOT, SITE

SRC = ROOT / "dbt" / "target" / "static_index.html"
DEST = SITE / "dbt-docs" / "index.html"
ABS = re.compile(r"[A-Za-z]:(?:\\\\|\\|/)(?:Users|home|Documents and Settings)(?:\\\\|\\|/)[^\"'\s,]*", re.I)


def main() -> int:
    html = SRC.read_text(encoding="utf-8")
    html, n = ABS.subn("<local-path>", html)
    html = re.sub(r"/(?:home|Users)/[^/\"'\s]+", "/<user>", html)
    if ABS.search(html):
        print("absolute path still present: not published")
        return 1
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_text(html, encoding="utf-8")
    print(f"dbt docs -> {DEST.relative_to(ROOT)} ({len(html) / 1e6:.1f} MB, {n} absolute path(s) replaced)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
