#!/usr/bin/env python3
"""Check sender / greeting / footer diversity across a batch.

Each email should declare an envelope near the top:

    <!-- ENVELOPE: sender=external-travel | name=青野假期 · 会员中心 | greeting=member | footer=merchant -->

The checker is dependency-free. It catches:
  - a whole batch written from "员工福利中心" / "各位同事"
  - every footer repeating "本邮件由系统自动发出"
  - external sender identities using internal-only wording
  - duplicate sender names

Run:
    python3 scripts/envelope_check.py --batch ./邮件/*.html
    python3 scripts/envelope_check.py --batch 01.html 02.html 03.html
"""

from __future__ import annotations

import argparse
import glob
import re
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple


ENVELOPE_RE = re.compile(r"<!--\s*ENVELOPE:\s*(.*?)\s*-->", re.IGNORECASE | re.DOTALL)

ALLOWED_SENDERS = {
    "internal-finance", "internal-hr", "internal-it", "internal-admin",
    "internal-legal", "internal-procurement", "internal-welfare",
    "external-travel", "external-hotel", "external-ticket",
    "external-retail", "external-course", "partner",
}
ALLOWED_GREETINGS = {
    "colleagues", "all", "everyone", "member", "traveler",
    "customer", "student", "partner", "plain",
}
ALLOWED_FOOTERS = {"system", "department", "merchant", "activity", "human", "minimal"}

INTERNAL_ONLY_PHRASES = (
    "在职员工",
    "公司承担",
    "家属自费",
    "公司门户",
    "各位同事",
    "员工编号",
)
AUTO_RE = re.compile(r"本邮件由系统自动(发出|发送)")

REQUIRED_KEYS = ("sender", "name", "greeting", "footer")


class CheckError(Exception):
    pass


def expand_paths(items: Sequence[str]) -> List[Path]:
    paths: List[Path] = []
    for item in items:
        p = Path(item)
        if p.is_dir():
            paths.extend(sorted(x for x in p.glob("*.html") if x.is_file()))
        elif any(ch in item for ch in "*?["):
            paths.extend(sorted(Path(x) for x in glob.glob(item)))
        else:
            paths.append(p)
    seen = set()
    out = []
    for p in paths:
        key = str(p.resolve())
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def parse_envelope(path: Path) -> Tuple[Dict[str, str], str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    m = ENVELOPE_RE.search(text)
    if not m:
        raise CheckError("missing <!-- ENVELOPE: ... -->")
    raw = " ".join(m.group(1).split())
    env: Dict[str, str] = {}
    for part in raw.split("|"):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise CheckError(f"bad ENVELOPE segment {part!r}; expected key=value")
        key, value = [x.strip() for x in part.split("=", 1)]
        key = key.lower()
        if key in env:
            raise CheckError(f"duplicate ENVELOPE key {key!r}")
        env[key] = value

    errors: List[str] = []
    for key in REQUIRED_KEYS:
        if key not in env or not env[key]:
            errors.append(f"missing ENVELOPE key {key!r}")
    if env.get("sender") not in ALLOWED_SENDERS:
        errors.append(f"unknown sender={env.get('sender')!r}")
    if env.get("greeting") not in ALLOWED_GREETINGS:
        errors.append(f"unknown greeting={env.get('greeting')!r}")
    if env.get("footer") not in ALLOWED_FOOTERS:
        errors.append(f"unknown footer={env.get('footer')!r}")
    if errors:
        raise CheckError("; ".join(errors))
    return env, raw


def main(argv: Iterable[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--batch", nargs="+", required=True,
                    help="HTML files, glob patterns, or directories")
    args = ap.parse_args(list(argv) if argv is not None else None)

    paths = expand_paths(args.batch)
    if not paths:
        print("ERROR: no HTML files found", file=sys.stderr)
        return 2
    if len(paths) < 2:
        print("ERROR: need at least 2 HTML files to compare", file=sys.stderr)
        return 2

    envs: Dict[Path, Dict[str, str]] = {}
    errors: List[str] = []
    auto_counts: List[Tuple[str, int]] = []
    for p in paths:
        if not p.is_file():
            errors.append(f"{p}: file not found")
            continue
        try:
            env, raw = parse_envelope(p)
        except CheckError as exc:
            errors.append(f"{p.name}: {exc}")
            continue
        envs[p] = env
        text = p.read_text(encoding="utf-8", errors="replace")
        auto_counts.append((p.name, len(AUTO_RE.findall(text))))
        print(f"[ENVELOPE] {p.name}: {raw}")

    if errors:
        print("\nERRORS:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    failures: List[str] = []
    n = len(paths)

    senders = [envs[p]["sender"] for p in paths]
    names = [envs[p]["name"] for p in paths]
    greetings = [envs[p]["greeting"] for p in paths]
    footers = [envs[p]["footer"] for p in paths]

    need_senders = 3 if n >= 5 else 2 if n >= 3 else 1
    need_greetings = 2 if n >= 3 else 1
    need_footers = 3 if n >= 5 else 2 if n >= 3 else 1

    if len(set(senders)) < need_senders:
        failures.append(
            f"only {len(set(senders))} unique sender tracks, need >= {need_senders}"
        )
    if len(set(greetings)) < need_greetings:
        failures.append(
            f"only {len(set(greetings))} unique greetings, need >= {need_greetings}"
        )
    if len(set(footers)) < need_footers:
        failures.append(
            f"only {len(set(footers))} unique footer styles, need >= {need_footers}"
        )
    if len(set(names)) < len(names):
        failures.append("duplicate sender display names")

    for name, count in auto_counts:
        if count > 1:
            failures.append(f"{name}: '本邮件由系统自动发出' appears {count} times (max 1)")

    total_auto = sum(count for _, count in auto_counts)
    if n >= 3 and total_auto > 1:
        failures.append(
            f"batch uses '本邮件由系统自动发出' {total_auto} times; keep at most 1"
        )

    for p in paths:
        env = envs[p]
        if not env["sender"].startswith("external-"):
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        hits = [phrase for phrase in INTERNAL_ONLY_PHRASES if phrase in text]
        if hits:
            failures.append(
                f"{p.name}: external sender contains internal wording: {', '.join(hits)}"
            )

    print("\nIdentity matrix:")
    print("  file | sender | name | greeting | footer")
    for p in paths:
        e = envs[p]
        print(f"  {p.name} | {e['sender']} | {e['name']} | {e['greeting']} | {e['footer']}")

    print("\nCoverage:")
    print(f"  senders={len(set(senders))}/{need_senders}  greetings={len(set(greetings))}/{need_greetings}  footers={len(set(footers))}/{need_footers}")
    print(f"  auto-send statements={total_auto}")

    if failures:
        print("\nFAIL:", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 1

    print("\nPASS: sender identity, greeting and footer are varied.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
