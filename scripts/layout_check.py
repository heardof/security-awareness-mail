#!/usr/bin/env python3
"""Check layout diversity across a batch of drill emails.

Each email must declare its layout DNA near the top:

    <!-- LAYOUT-DNA: header=rule; title=kicker-above; opening=context;
         detail=qa; cta=text-link; footer=legal-block;
         palette=navy-amber; density=normal -->

The checker compares:
  1. declared DNA values (pairwise shared dimensions)
  2. a crude tag-sequence skeleton (catch "same template, new text")

It is intentionally dependency-free. Run:

    python3 scripts/layout_check.py --batch ./邮件/*.html
    python3 scripts/layout_check.py --batch 01.html 02.html 03.html
"""

from __future__ import annotations

import argparse
import difflib
import glob
import re
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

DNA_RE = re.compile(r"<!--\s*LAYOUT-DNA:\s*(.*?)\s*-->", re.IGNORECASE | re.DOTALL)
BODY_RE = re.compile(r"<body[^>]*>(.*?)</body>", re.IGNORECASE | re.DOTALL)
TAG_RE = re.compile(r"<([a-zA-Z][a-zA-Z0-9]*)\b[^>]*>")

ALLOWED: Dict[str, set[str]] = {
    "header": {
        "rule", "rule-thick", "monogram", "issue-label", "hero",
        "no-header", "split", "seal",
    },
    "title": {"left", "centered", "kicker-above", "numeral-led", "two-line", "no-title"},
    "opening": {"direct", "context", "bullet", "timeline", "question", "notice"},
    "detail": {
        "paragraph", "table", "checklist", "receipt", "stat-strip",
        "two-col", "timeline", "qa", "inline-list", "coupon",
    },
    "cta": {"center-button", "left-button", "bottom-bar", "inline-link", "text-link"},
    "footer": {"one-line", "two-line", "legal-block", "signature", "minimal"},
    "palette": {
        "navy-amber", "ink-red", "cream-forest", "teal-sand",
        "slate-copper", "burgundy-gold", "white-blue", "olive-clay",
    },
    "density": {"compact", "normal", "airy"},
}

REQUIRED_KEYS = tuple(ALLOWED.keys())
TAG_CLEAN = {"html", "head", "body", "meta", "title", "style", "script", "link"}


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
    # de-duplicate while preserving order
    seen = set()
    out = []
    for p in paths:
        key = str(p.resolve())
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


def parse_dna(path: Path) -> Tuple[Dict[str, str], List[str]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    m = DNA_RE.search(text)
    if not m:
        raise CheckError("missing <!-- LAYOUT-DNA: ... -->")

    raw = " ".join(m.group(1).split())
    dna: Dict[str, str] = {}
    for part in raw.split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise CheckError(f"bad DNA segment {part!r}; expected key=value")
        key, value = [x.strip().lower() for x in part.split("=", 1)]
        if key in dna:
            raise CheckError(f"duplicate DNA key {key!r}")
        dna[key] = value

    errors: List[str] = []
    for key in REQUIRED_KEYS:
        if key not in dna:
            errors.append(f"missing DNA key {key!r}")
    for key, value in dna.items():
        if key not in ALLOWED:
            errors.append(f"unknown DNA key {key!r}")
        elif value not in ALLOWED[key]:
            errors.append(f"unknown value {key}={value!r}")
    if errors:
        raise CheckError("; ".join(errors))
    return dna, raw


def skeleton(path: Path) -> List[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    m = BODY_RE.search(text)
    body = m.group(1) if m else text
    body = re.sub(r"<style\b.*?</style>", " ", body, flags=re.IGNORECASE | re.DOTALL)
    body = re.sub(r"<script\b.*?</script>", " ", body, flags=re.IGNORECASE | re.DOTALL)
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.DOTALL)
    tags = [t.lower() for t in TAG_RE.findall(body)]
    tags = [t for t in tags if t not in TAG_CLEAN]
    # compress runs of identical structural wrappers so table nesting does not
    # dominate the comparison; keep one token per run.
    out: List[str] = []
    for t in tags:
        if not out or out[-1] != t:
            out.append(t)
    return out


def shared_count(a: Dict[str, str], b: Dict[str, str]) -> int:
    return sum(1 for k in REQUIRED_KEYS if a.get(k) == b.get(k))


def main(argv: Iterable[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--batch", nargs="+", required=True,
                    help="HTML files, glob patterns, or directories")
    ap.add_argument("--max-shared", type=int, default=2,
                    help="max shared DNA dimensions allowed between any pair (default: 2)")
    ap.add_argument("--skeleton-threshold", type=float, default=0.96,
                    help="fail when tag-sequence similarity >= this value (default: 0.96)")
    args = ap.parse_args(list(argv) if argv is not None else None)

    paths = expand_paths(args.batch)
    if not paths:
        print("ERROR: no HTML files found", file=sys.stderr)
        return 2
    if len(paths) < 2:
        print("ERROR: need at least 2 HTML files to compare", file=sys.stderr)
        return 2

    dnas: Dict[Path, Dict[str, str]] = {}
    skeletons: Dict[Path, List[str]] = {}
    errors: List[str] = []
    for p in paths:
        if not p.is_file():
            errors.append(f"{p}: file not found")
            continue
        try:
            dna, raw = parse_dna(p)
        except CheckError as exc:
            errors.append(f"{p.name}: {exc}")
            continue
        dnas[p] = dna
        skeletons[p] = skeleton(p)
        print(f"[DNA] {p.name}: {raw}")

    if errors:
        print("\nERRORS:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("\nPairwise:")
    failures: List[str] = []
    for i, a in enumerate(paths):
        for b in paths[i + 1:]:
            shared = shared_count(dnas[a], dnas[b])
            ratio = difflib.SequenceMatcher(None, skeletons[a], skeletons[b]).ratio()
            flag = ""
            if shared > args.max_shared:
                flag += " DNA-TOO-SIMILAR"
                failures.append(
                    f"{a.name} vs {b.name}: shared DNA={shared} > {args.max_shared}"
                )
            if ratio >= args.skeleton_threshold:
                flag += " SKELETON-TOO-SIMILAR"
                failures.append(
                    f"{a.name} vs {b.name}: skeleton similarity={ratio:.3f} >= {args.skeleton_threshold}"
                )
            print(f"  {a.name} vs {b.name}: shared={shared}/8  skeleton={ratio:.3f}{flag}")

    # coverage: only meaningful for 3+ emails
    if len(paths) >= 3:
        for key, required in (
            ("detail", min(4, len(paths))),
            ("cta", min(4, len(paths))),
            ("header", min(3, len(paths))),
            ("footer", min(3, len(paths))),
            ("palette", min(5, len(paths))),
        ):
            values = {dnas[p].get(key) for p in paths}
            if len(values) < required:
                failures.append(
                    f"coverage: only {len(values)} unique {key} values, need >= {required}"
                )

    # exact four-tuple reuse
    quartets: Dict[Tuple[str, str, str, str], Path] = {}
    for p in paths:
        d = dnas[p]
        q = (d["header"], d["title"], d["detail"], d["cta"])
        if q in quartets:
            failures.append(
                f"{quartets[q].name} and {p.name} share header+title+detail+cta: {q}"
            )
        else:
            quartets[q] = p

    if failures:
        print("\nFAIL:")
        for f in failures:
            print(f"  - {f}")
        print(f"\n{len(paths)} files checked; layout diversity failed.")
        return 1

    print(f"\nPASS: {len(paths)} files; DNA and skeleton diversity OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
