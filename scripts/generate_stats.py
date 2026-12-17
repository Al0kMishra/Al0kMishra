#!/usr/bin/env python3
"""Render the profile's GitHub analytics cards as self-hosted SVGs.

Writes six files to assets/generated/ (dark and light variant of each):
  stats-*.svg       contributions, commits, pull requests, streaks, repositories
  languages-*.svg   language share across owned, non-fork public repositories
  activity-*.svg    contribution heatmap for the last 53 weeks

Data comes from the GitHub GraphQL API (needs GITHUB_TOKEN), or from a JSON
file with the same shape via --from-json. Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import urllib.request
from html import escape
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "Al0kMishra")
OUT = Path(__file__).resolve().parent.parent / "assets" / "generated"
# Generated or vendored code would distort the language share.
EXCLUDED_LANGUAGES = {"Jupyter Notebook", "Batchfile", "PowerShell", "Procfile"}
EXCLUDED_REPOS = set(filter(None, os.environ.get("EXCLUDED_REPOS", "").split(",")))
TOP_LANGUAGES = 6

THEMES = {
    "dark": {
        "bg": "#0b1220", "border": "#1c2840", "text": "#e6edf3", "muted": "#8b9bb4",
        "accent": "#4c8dff", "track": "#16223a",
        "heat": ["#131c2e", "#0f3566", "#1653a3", "#2b76dc", "#6aa8ff"],
    },
    "light": {
        "bg": "#ffffff", "border": "#d0d7de", "text": "#0b1220", "muted": "#57606a",
        "accent": "#1f6feb", "track": "#eef2f7",
        "heat": ["#ebeff5", "#c6dbf7", "#87b5f0", "#3d84e0", "#1a5bb8"],
    },
}
# Muted, related blues for the language bar, so the card stays in palette.
LANG_SHADES = ["#4c8dff", "#7aa9ff", "#2b5fbf", "#a9c6ff", "#1d3f80", "#5f7fa8"]
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


# ---------------------------------------------------------------- data

def graphql(query: str, variables: dict) -> dict:
    token = os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    return payload["data"]


PROFILE_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        name stargazerCount
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}"""

YEAR_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      restrictedContributionsCount
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}"""


def fetch() -> dict:
    profile = graphql(PROFILE_QUERY, {"login": USER})["user"]
    now = dt.datetime.now(dt.timezone.utc)
    start = dt.datetime.fromisoformat(profile["createdAt"].replace("Z", "+00:00"))

    days: dict[str, int] = {}
    cursor = start
    while cursor < now:  # the API returns at most one year per call
        end = min(cursor + dt.timedelta(days=365), now)
        coll = graphql(YEAR_QUERY, {"login": USER, "from": cursor.isoformat(), "to": end.isoformat()})
        for week in coll["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for day in week["contributionDays"]:
                days[day["date"]] = day["contributionCount"]
        cursor = end

    last_year = graphql(YEAR_QUERY, {"login": USER, "from": (now - dt.timedelta(days=365)).isoformat(),
                                     "to": now.isoformat()})["user"]["contributionsCollection"]

    languages: dict[str, int] = {}
    stars = 0
    for repo in profile["repositories"]["nodes"]:
        if repo["name"] in EXCLUDED_REPOS:
            continue
        stars += repo["stargazerCount"]
        for edge in repo["languages"]["edges"]:
            languages[edge["node"]["name"]] = languages.get(edge["node"]["name"], 0) + edge["size"]

    return {
        "generated": now.date().isoformat(),
        "days": days,
        "commits_last_year": last_year["totalCommitContributions"] + last_year["restrictedContributionsCount"],
        "prs_last_year": last_year["totalPullRequestContributions"],
        "public_repos": profile["repositories"]["totalCount"],
        "stars": stars,
        "languages": languages,
    }


# ---------------------------------------------------------------- metrics

def streaks(days: dict[str, int], today: dt.date) -> tuple[int, int]:
    """Current streak (today may still be empty) and longest streak, in days."""
    longest = run = 0
    if days:  # walk every calendar day, so gaps in sparse data break a streak
        day, last = dt.date.fromisoformat(min(days)), today
        while day <= last:
            run = run + 1 if days.get(day.isoformat(), 0) > 0 else 0
            longest = max(longest, run)
            day += dt.timedelta(days=1)
    current = 0
    day = today if days.get(today.isoformat(), 0) > 0 else today - dt.timedelta(days=1)
    while days.get(day.isoformat(), 0) > 0:
        current += 1
        day -= dt.timedelta(days=1)
    return current, longest


def last_year_total(days: dict[str, int], today: dt.date) -> int:
    since = (today - dt.timedelta(days=365)).isoformat()
    return sum(v for k, v in days.items() if since < k <= today.isoformat())


# ---------------------------------------------------------------- rendering

def frame(w: int, h: int, t: dict, title: str, body: str, label: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["bg"]}" stroke="{t["border"]}"/>'
        f'<text x="24" y="36" font-family="{FONT}" font-size="13" font-weight="600" letter-spacing="1.4" '
        f'fill="{t["muted"]}">{escape(title.upper())}</text>{body}</svg>'
    )


def stats_svg(d: dict, t: dict, today: dt.date) -> str:
    current, longest = streaks(d["days"], today)
    cells = [
        ("Contributions · 12 mo", f'{last_year_total(d["days"], today):,}'),
        ("Commits · 12 mo", f'{d["commits_last_year"]:,}'),
        ("Pull requests · 12 mo", f'{d["prs_last_year"]:,}'),
        ("Current streak", f"{current} d"),
        ("Longest streak", f"{longest} d"),
        ("Public repositories", f'{d["public_repos"]}'),
    ]
    body = []
    for i, (name, value) in enumerate(cells):
        x, y = 24 + (i % 3) * 152, 84 + (i // 3) * 76
        body.append(
            f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="26" font-weight="600" '
            f'fill="{t["accent"] if i == 3 else t["text"]}">{escape(value)}</text>'
            f'<text x="{x}" y="{y + 22}" font-family="{FONT}" font-size="12" fill="{t["muted"]}">{escape(name)}</text>'
        )
    label = "GitHub stats: " + ", ".join(f"{n} {v}" for n, v in cells)
    return frame(495, 195, t, "GitHub activity", "".join(body), label)


def languages_svg(d: dict, t: dict) -> str:
    langs = {k: v for k, v in d["languages"].items() if k not in EXCLUDED_LANGUAGES and v > 0}
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: kv[1], reverse=True)[:TOP_LANGUAGES]
    shares = [(name, size / total) for name, size in top]
    bar_w, x = 447, 24.0
    parts = [f'<clipPath id="bar"><rect x="24" y="58" width="{bar_w}" height="10" rx="5"/></clipPath>',
             f'<rect x="24" y="58" width="{bar_w}" height="10" rx="5" fill="{t["track"]}"/><g clip-path="url(#bar)">']
    for i, (_, share) in enumerate(shares):
        w = share * bar_w
        parts.append(f'<rect x="{x:.2f}" y="58" width="{w + 0.6:.2f}" height="10" fill="{LANG_SHADES[i]}"/>')
        x += w
    parts.append("</g>")
    for i, (name, share) in enumerate(shares):
        cx, cy = 24 + (i % 2) * 236, 100 + (i // 2) * 32
        parts.append(
            f'<circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{LANG_SHADES[i]}"/>'
            f'<text x="{cx + 18}" y="{cy}" font-family="{FONT}" font-size="14" fill="{t["text"]}">{escape(name)}</text>'
            f'<text x="{cx + 210}" y="{cy}" text-anchor="end" font-family="{FONT}" font-size="13" '
            f'fill="{t["muted"]}">{share * 100:.1f}%</text>'
        )
    label = "Most-used languages: " + ", ".join(f"{n} {s * 100:.1f}%" for n, s in shares)
    return frame(495, 195, t, "Languages · public repositories", "".join(parts), label)


def activity_svg(d: dict, t: dict, today: dt.date) -> str:
    # 53 columns ending with the current week (weeks start on Sunday, as on GitHub).
    end = today + dt.timedelta(days=(5 - today.weekday()) % 7)  # following Saturday
    start = end - dt.timedelta(days=53 * 7 - 1)
    counts = [d["days"].get((start + dt.timedelta(days=i)).isoformat(), 0) for i in range(53 * 7)]
    nonzero = sorted(c for c in counts if c > 0)

    def level(c: int) -> int:
        if c == 0 or not nonzero:
            return 0
        rank = sum(1 for v in nonzero if v <= c) / len(nonzero)
        return 1 + min(3, int(rank * 4 - 1e-9))

    cell, gap, left, top = 15, 4, 54, 74
    parts = []
    month_seen = None
    for i, c in enumerate(counts):
        day = start + dt.timedelta(days=i)
        if day > today:
            continue
        col, row = divmod(i, 7)
        x, y = left + col * (cell + gap), top + row * (cell + gap)
        parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{t["heat"][level(c)]}">'
                     f'<title>{day.isoformat()}: {c}</title></rect>')
        if row == 0 and day.month != month_seen and day.day <= 7 and col < 52:
            month_seen = day.month
            parts.append(f'<text x="{x}" y="{top - 10}" font-family="{FONT}" font-size="12" '
                         f'fill="{t["muted"]}">{day.strftime("%b")}</text>')
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        parts.append(f'<text x="24" y="{top + row * (cell + gap) + 12}" font-family="{FONT}" font-size="12" '
                     f'fill="{t["muted"]}">{name}</text>')
    total = sum(c for i, c in enumerate(counts) if start + dt.timedelta(days=i) <= today)
    legend_y = top + 7 * (cell + gap) + 18
    parts.append(f'<text x="{left}" y="{legend_y + 11}" font-family="{FONT}" font-size="12" fill="{t["muted"]}">'
                 f'{total:,} contributions in the last year · updated {d["generated"]}</text>')
    lx = left + 53 * (cell + gap) - 5 * 15 - 80
    parts.append(f'<text x="{lx - 8}" y="{legend_y + 11}" text-anchor="end" font-family="{FONT}" font-size="12" '
                 f'fill="{t["muted"]}">Less</text>')
    for k in range(5):
        parts.append(f'<rect x="{lx + k * 15}" y="{legend_y}" width="11" height="11" rx="2" fill="{t["heat"][k]}"/>')
    parts.append(f'<text x="{lx + 5 * 15 + 4}" y="{legend_y + 11}" font-family="{FONT}" font-size="12" '
                 f'fill="{t["muted"]}">More</text>')
    width = left + 53 * (cell + gap) + 20
    return frame(width, legend_y + 34, t, "Contribution activity",
                 "".join(parts), f"Contribution heatmap: {total} contributions in the last year")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--from-json", type=Path, help="render from a saved data file instead of the API")
    ap.add_argument("--save-json", type=Path, help="also save the fetched data")
    args = ap.parse_args()

    data = json.loads(args.from_json.read_text()) if args.from_json else fetch()
    if args.save_json:
        args.save_json.write_text(json.dumps(data, indent=1, sort_keys=True))
    today = dt.date.fromisoformat(data["generated"])
    OUT.mkdir(parents=True, exist_ok=True)
    for name, theme in THEMES.items():
        (OUT / f"stats-{name}.svg").write_text(stats_svg(data, theme, today))
        (OUT / f"languages-{name}.svg").write_text(languages_svg(data, theme))
        (OUT / f"activity-{name}.svg").write_text(activity_svg(data, theme, today))
    print(f"wrote 6 cards to {OUT}")


if __name__ == "__main__":
    main()
