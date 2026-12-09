#!/usr/bin/env python3
"""Probe GitHub repositories for license, activity, and archive status."""
import argparse
import json
import os
import urllib.error
import urllib.request

API = "https://api.github.com/repos/{repo}"


def probe(repo: str) -> dict:
    req = urllib.request.Request(
        API.format(repo=repo),
        headers={
            "User-Agent": "security-awareness-mail-skill",
            "Accept": "application/vnd.github+json",
        },
    )
    token = os.getenv("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")

    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as exc:
        return {"repo": repo, "ok": False, "error": f"HTTP {exc.code}"}
    except Exception as exc:
        return {"repo": repo, "ok": False, "error": str(exc)}

    license_info = data.get("license") or {}
    return {
        "repo": repo,
        "ok": True,
        "license": license_info.get("spdx_id"),
        "stars": data.get("stargazers_count"),
        "pushed_at": data.get("pushed_at"),
        "archived": data.get("archived"),
        "description": data.get("description"),
        "html_url": data.get("html_url"),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("repos", nargs="+", help="owner/name")
    args = parser.parse_args()

    results = [probe(repo) for repo in args.repos]
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0 if any(item["ok"] for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
