"""Render eight calendar weeks of public, default-branch commits by 5heepYang."""

from collections import Counter
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

OWNER = "5heepYang"
ZONE = timezone(timedelta(hours=8))
ROOT = Path(__file__).resolve().parents[1]


def pages(endpoint, **params):
    params["per_page"] = 100
    url = f"https://api.github.com/{endpoint}?{urlencode(params)}"
    while url:
        request = Request(url, headers={"User-Agent": "Sheep-profile"})
        with urlopen(request, timeout=30) as response:
            yield from json.load(response)
            links = response.headers.get("Link", "").split(",")
        url = next((link.split("<")[1].split(">")[0]
                    for link in links if 'rel="next"' in link), None)


def public_dates(start):
    since = datetime.combine(start, datetime.min.time(), ZONE).isoformat()
    seen = set()
    for repo in pages(f"users/{OWNER}/repos", type="owner"):
        if repo["private"] or repo["fork"] or not repo["size"]:
            continue
        for commit in pages(f"repos/{repo['full_name']}/commits", author=OWNER, since=since):
            if commit["sha"] not in seen:
                seen.add(commit["sha"])
                timestamp = commit["commit"]["author"]["date"]
                yield datetime.fromisoformat(timestamp).astimezone(ZONE).date()


def first_sunday(today):
    return today - timedelta(days=(today.weekday() + 1) % 7 + 49)


def render(dates, today):
    start = first_sunday(today)
    counts = Counter(day for day in dates if start <= day <= today)
    total = sum(counts.values())
    peak = max(counts.values(), default=0)
    label = f"{total} commits · {start:%b %d} – {today:%b %d, %Y}"
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 242" role="img">',
        f'<title>{label}</title>',
        """<style>
    text { font-family: Arial, Helvetica, sans-serif; fill: #526178; font-size: 16px; }
    .strong { fill: #172033; font-size: 21px; font-weight: bold; }
    .base { fill: #e2e8f0; }
    .mark { fill: #215dd5; }
    .peak { fill: #008977; }
    @media (prefers-color-scheme: dark) {
      text { fill: #a3b5cb; }
      .strong { fill: #eff4ff; }
      .base { fill: #2d3a4c; }
      .mark { fill: #79b8ff; }
      .peak { fill: #48dbc4; }
    }
    @media (prefers-reduced-motion: no-preference) {
      .week { animation: reveal .45s ease-out backwards; }
      @keyframes reveal { from { opacity: .2; } to { opacity: 1; } }
    }
  </style>""",
        f'<text x="3" y="24" class="strong">{total} commits</text>',
        f'<text x="897" y="24" text-anchor="end">{start:%b %d} – {today:%b %d, %Y}</text>',
    ]
    for week in range(8):
        left = 10 + 112 * week
        sunday = start + timedelta(weeks=week)
        weekly = 0
        lines.append(f'<g class="week" style="animation-delay:{week * 65}ms">')
        for offset in range(7):
            day = sunday + timedelta(days=offset)
            if day > today:
                break
            x = left + 6 + offset * 13
            count = counts[day]
            weekly += count
            lines.append(f'<g><title>{day}: {count} commits</title>')
            lines.append(f'<circle cx="{x}" cy="170" r="3" class="base"/>')
            color = "peak" if count == peak else "mark"
            if peak <= 11:
                for n in range(count):
                    lines.append(f'<circle cx="{x}" cy="{158 - 11 * n}" r="4.5" class="{color}"/>')
            elif count:
                height = round(118 * count / peak, 2)
                lines.append(f'<rect x="{x-4}" y="{162-height}" width="8" height="{height}" rx="2" class="{color}"/>')
            lines.append('</g>')
        lines.append(f'<text x="{left+45}" y="202" class="strong" text-anchor="middle">{weekly}</text>')
        lines.append(f'<text x="{left+45}" y="227" text-anchor="middle">{sunday:%b %d}</text>')
        lines.append('</g>')
    return "\n".join(lines + ["</svg>", ""])


if __name__ == "__main__":
    today = datetime.now(ZONE).date()
    svg = render(public_dates(first_sunday(today)), today)
    (ROOT / "assets" / "commits.svg").write_text(svg, encoding="utf-8")
