"""Fetch public GitHub telemetry into ../data/telemetry.json.

Uses only public endpoints: the REST API for profile, repositories and
languages, and the public contribution calendar page. A token is optional
(GITHUB_TOKEN env var) and only raises the API rate limit; private
contributions are never counted. Run: python telemetry.py [username]
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

USER = sys.argv[1] if len(sys.argv) > 1 else "sanjog1000"
OUT = Path(__file__).resolve().parent.parent / "data" / "telemetry.json"
UA = {"User-Agent": "profile-telemetry-script", "Accept": "application/vnd.github+json"}
if os.environ.get("GITHUB_TOKEN"):
    UA["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"


def get(url, raw=False):
    req = urllib.request.Request(url, headers=UA if not raw else {"User-Agent": UA["User-Agent"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read().decode("utf-8")
    return body if raw else json.loads(body)


def calendar():
    html = get(f"https://github.com/users/{USER}/contributions", raw=True)
    days = {}
    for m in re.finditer(r'data-date="(\d{4}-\d{2}-\d{2})" id="(contribution-day-component-\d+-\d+)" data-level="(\d)"', html):
        days[m.group(2)] = {"date": m.group(1), "level": int(m.group(3)), "count": 0}
    for m in re.finditer(r'<tool-tip[^>]*for="(contribution-day-component-\d+-\d+)"[^>]*>([^<]*)</tool-tip>', html):
        cid, label = m.group(1), m.group(2)
        n = re.match(r"(\d+) contribution", label)
        if cid in days and n:
            days[cid]["count"] = int(n.group(1))
    return sorted(days.values(), key=lambda d: d["date"])


def streaks(days):
    today = days[-1]["date"]
    cur = longest = run = 0
    for d in days:
        run = run + 1 if d["count"] > 0 else 0
        longest = max(longest, run)
    # current streak: allow today to be empty (day not finished)
    seq = days[:-1] if days[-1]["count"] == 0 else days
    for d in reversed(seq):
        if d["count"] > 0:
            cur += 1
        else:
            break
    return cur, longest


def main():
    user = get(f"https://api.github.com/users/{USER}")
    repos = [r for r in get(f"https://api.github.com/users/{USER}/repos?per_page=100") if not r["fork"]]
    langs = {}
    for r in repos:
        for k, v in get(r["languages_url"]).items():
            langs[k] = langs.get(k, 0) + v
    days = calendar()
    cur, longest = streaks(days)
    data = {
        "user": USER,
        "snapshot_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
        "public_repos": user["public_repos"],
        "followers": user["followers"],
        "stars": sum(r["stargazers_count"] for r in repos),
        "contributions_year": sum(d["count"] for d in days),
        "active_days": sum(1 for d in days if d["count"] > 0),
        "current_streak": cur,
        "longest_streak": longest,
        "languages": dict(sorted(langs.items(), key=lambda kv: -kv[1])),
        "calendar": days,
        "source": "GitHub REST API (public) + public contribution calendar; private activity excluded",
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1), encoding="utf-8")
    print(f"wrote {OUT}: {data['contributions_year']} contributions, {len(days)} days, streak {cur}/{longest}")


if __name__ == "__main__":
    main()
