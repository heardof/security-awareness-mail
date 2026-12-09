#!/usr/bin/env python3
"""Static compliance checks for security-awareness-mail HTML pages."""
import argparse
import re
import sys
from pathlib import Path

PLACEHOLDERS = [r"{{", r"}}", r"\${", r"\[姓名\]", r"\[链接\]"]
FORBIDDEN = ["训练", "演练", "钓鱼", "测试", "安全意识", "内部授权", "红队", "模拟攻击", "示例", "演示"]
BRANDS = ["微软", "Microsoft", "谷歌", "Google", "苹果", "Apple", "华为", "腾讯", "阿里", "字节", "抖音", "微信"]
NETWORK = ["fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "localStorage", "sessionStorage", "document.cookie", "indexedDB"]


def kind_for(path: Path) -> str:
    if path.name.startswith("email"):
        return "email"
    if "password" in path.name:
        return "password"
    return "landing"


def check(path: Path, kind: str, allow_external: bool) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    errors = []

    for pat in PLACEHOLDERS:
        if re.search(pat, text):
            errors.append(f"placeholder: {pat}")

    for word in FORBIDDEN:
        if word in text:
            errors.append(f"forbidden word: {word}")

    scan_text = re.sub(r"font-family\s*:[^;]*", "", text, flags=re.I)
    for word in BRANDS:
        if word.lower() in scan_text.lower():
            errors.append(f"real brand: {word}")

    if not allow_external and re.search(r"https?://", text):
        errors.append("external URL (use --allow-external for send-ready version)")

    if re.search(r"<form\b", text, re.I):
        errors.append("<form>")
    if re.search(r"\baction\s*=", text, re.I):
        errors.append("action attribute")
    if re.search(r"<input[^>]*\bname\s*=", text, re.I):
        errors.append("input name attribute")

    for token in NETWORK:
        if token.lower() in text.lower():
            errors.append(f"network/storage: {token}")

    if re.search(r"<(iframe|object|embed)\b", text, re.I):
        errors.append("embedded frame/object")
    if re.search(r"<script[^>]*\bsrc\s*=", text, re.I):
        errors.append("external script src")
    if re.search(r"@import|url\(\s*['\"]?https?://", text, re.I):
        errors.append("external CSS resource")

    if re.search(r'href\s*=\s*["\'](#|javascript:)', text, re.I):
        errors.append("dead link (# or javascript:)")

    if kind == "email":
        if 'width="600"' not in text and "max-width:600px" not in text:
            errors.append("not 600px wide")
        if 'role="presentation"' not in text:
            errors.append("missing table role=presentation")
        if "max-height:0" not in text and "max-height: 0" not in text:
            errors.append("missing hidden preheader")
        links = re.findall(r'href=["\']([^"\']+\.html)["\']', text, re.I)
        if not links:
            errors.append("no landing-page link")
        if len(links) > 2:
            errors.append(f"too many CTA links: {len(links)}")
    elif kind == "password":
        if text.count('type="password"') != 3:
            errors.append("password page must have exactly 3 password inputs")
        if "value = ''" not in text and 'value=""' not in text:
            errors.append("password page does not clear values")
    else:
        if re.search(r"<input\b", text, re.I):
            errors.append("landing page contains input")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kind", choices=["auto", "email", "landing", "password"], default="auto")
    parser.add_argument("--allow-external", action="store_true")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()

    failed = False
    for arg in args.files:
        path = Path(arg)
        if not path.exists():
            print(f"FAIL {path} (not found)")
            failed = True
            continue
        kind = kind_for(path) if args.kind == "auto" else args.kind
        errors = check(path, kind, args.allow_external)
        if errors:
            failed = True
            print(f"FAIL {path} [{kind}]")
            for item in errors:
                print(f"  - {item}")
        else:
            print(f"PASS {path} [{kind}]")

    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
