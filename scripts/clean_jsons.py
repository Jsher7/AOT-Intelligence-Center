#!/usr/bin/env python3
"""Re-run the crawler's chrome stripper across already-crawled JSONs.

Use this after editing _FOOTER_MARKERS / _strip_global_chrome in
backend/app/services/crawler_service.py — avoids a full re-crawl.

Run from the repo root:
    PYTHONPATH=backend backend/venv/bin/python scripts/clean_jsons.py
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(
    0,
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend"),
)

from app.services.crawler_service import get_crawler  # noqa: E402
from app.config import get_settings  # noqa: E402


def main() -> None:
    crawler = get_crawler()
    pages_dir = Path(get_settings().crawled_pages_dir)
    files = sorted(pages_dir.glob("*.json"))
    print(f"Cleaning {len(files)} files in {pages_dir}")

    changed = 0
    for fp in files:
        try:
            data = json.loads(fp.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"  skip {fp.name}: {e}")
            continue

        before = data.get("content", "")
        if not before:
            continue
        after = crawler._strip_global_chrome(before)
        if after and after != before:
            data["content"] = after
            fp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            changed += 1
            print(f"  trimmed {fp.name}: {len(before)} -> {len(after)}")

    print(f"Done. {changed} files updated.")


if __name__ == "__main__":
    main()
