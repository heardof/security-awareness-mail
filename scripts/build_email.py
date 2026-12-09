#!/usr/bin/env python3
"""Rewrite relative landing-page links to absolute URLs for a send-ready email."""
import argparse
import json
import re
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", required=True, help="local preview email HTML")
    parser.add_argument("--base-url", required=True, help="campaign base URL, e.g. https://drill.example.com/c202612")
    parser.add_argument("--out", required=True, help="output send-ready HTML")
    args = parser.parse_args()

    src = Path(args.email)
    html = src.read_text(encoding="utf-8")
    base = args.base_url.rstrip("/") + "/"

    pattern = re.compile(r'href=(["\'])([^"\']+\.html)\1', re.I)
    count = 0

    def repl(match: re.Match) -> str:
        nonlocal count
        quote, target = match.group(1), match.group(2)
        if re.match(r"(https?:)?//|mailto:|tel:", target, re.I):
            return match.group(0)
        count += 1
        return f"href={quote}{base}{target.lstrip('./')}{quote}"

    out_html = pattern.sub(repl, html)
    if count == 0:
        print(json.dumps({"ok": False, "error": "no relative .html link found"}, ensure_ascii=False))
        return 1

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_html, encoding="utf-8")

    print(json.dumps({
        "ok": True,
        "source": str(src),
        "out": str(out),
        "base_url": base,
        "rewritten_links": count,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
