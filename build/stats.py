"""Fetch public GitHub stats and save a compact summary for the SVG builder.

    py build/stats.py --login wolkowyski --out data/stats.json

The token comes from GITHUB_TOKEN or GH_TOKEN. On any failure the previous
file is kept untouched and the script exits 0, so the daily workflow keeps
publishing the last good numbers instead of zeros.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

API = "https://api.github.com/graphql"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def fetch(login: str, token: str) -> dict:
    body = json.dumps({"query": QUERY, "variables": {"login": login}}).encode()
    request = urllib.request.Request(
        API,
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-stats-builder",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def current_streak(days: list[dict], today: date) -> int:
    """Consecutive active days ending today (or yesterday if today has none yet)."""
    counts = {d["date"]: d["count"] for d in days}
    cursor = today
    if counts.get(cursor.isoformat(), 0) == 0:
        cursor -= timedelta(days=1)
    streak = 0
    while counts.get(cursor.isoformat(), 0) > 0:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def longest_streak(days: list[dict]) -> int:
    best = run = 0
    for day in days:
        run = run + 1 if day["count"] > 0 else 0
        best = max(best, run)
    return best


def language_shares(repos: list[dict], top: int = 5, exclude: set[str] = frozenset()) -> list[dict]:
    totals: dict[str, int] = defaultdict(int)
    for repo in repos:
        if repo.get("name") in exclude:
            continue
        for edge in repo["languages"]["edges"]:
            totals[edge["node"]["name"]] += edge["size"]
    grand = sum(totals.values())
    if not grand:
        return []
    ranked = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
    shares = [{"name": name, "pct": round(size * 100 / grand, 1)} for name, size in ranked[:top]]
    if len(ranked) > top:
        shares.append({"name": "Other", "pct": round(100 - sum(s["pct"] for s in shares), 1)})
    else:
        shares[0]["pct"] = round(shares[0]["pct"] + 100 - sum(s["pct"] for s in shares), 1)
    return shares


def summarize(raw: dict, today: date, exclude: set[str] = frozenset()) -> dict:
    user = raw["data"]["user"]
    calendar = user["contributionsCollection"]["contributionCalendar"]
    weeks = [
        [{"date": d["date"], "count": d["contributionCount"]} for d in week["contributionDays"]]
        for week in calendar["weeks"]
    ]
    flat = [day for week in weeks for day in week]
    repos = user["repositories"]
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "contributions_last_year": calendar["totalContributions"],
        "public_repos": repos["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos["nodes"]),
        "current_streak": current_streak(flat, today),
        "longest_streak": longest_streak(flat),
        "languages": language_shares(repos["nodes"], exclude=exclude),
        "calendar": weeks,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--login", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--exclude-languages-of", nargs="*", default=[],
                        help="repos whose code is mostly upstream (left out of language shares)")
    args = parser.parse_args(argv)

    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        print("stats: no GITHUB_TOKEN/GH_TOKEN, keeping previous file", file=sys.stderr)
        return 0
    try:
        raw = fetch(args.login, token)
        if raw.get("errors") or not raw.get("data", {}).get("user"):
            raise ValueError(f"GraphQL error: {raw.get('errors')}")
        summary = summarize(raw, datetime.now(timezone.utc).date(), set(args.exclude_languages_of))
    except Exception as exc:  # keep the last good numbers on any failure
        print(f"stats: {exc}; keeping previous file", file=sys.stderr)
        return 0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(f"stats: wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
