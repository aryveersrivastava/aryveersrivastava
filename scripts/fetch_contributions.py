import json
import os
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

USERNAME = os.getenv("GH_USERNAME", "aryveersrivastava")
TOKEN = os.environ["GITHUB_TOKEN"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def main():
    payload = json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "readme-card-builder",
        },
    )
    with urllib.request.urlopen(req) as resp:
        raw = json.loads(resp.read().decode())

    if "errors" in raw:
        raise RuntimeError(f"GitHub GraphQL error: {raw['errors']}")
    user = raw.get("data", {}).get("user")
    if not user:
        raise RuntimeError(f"GitHub user '{USERNAME}' not found.")

    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]

    monthly = defaultdict(int)
    active_days = 0
    longest_streak = 0
    running = 0
    busiest = {"date": "", "count": 0}

    for d in days:
        c = d["contributionCount"]
        dt = datetime.strptime(d["date"], "%Y-%m-%d")
        monthly[dt.strftime("%Y-%m")] += c
        if c > 0:
            active_days += 1
            running += 1
            longest_streak = max(longest_streak, running)
            if c > busiest["count"]:
                busiest = {"date": dt.strftime("%b %d"), "count": c}
        else:
            running = 0

    # Current streak (ignores today if 0 so streak doesn't reset mid-day)
    current_streak = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx]["contributionCount"] == 0:
        idx -= 1
    while idx >= 0 and days[idx]["contributionCount"] > 0:
        current_streak += 1
        idx -= 1

    month_keys = sorted(monthly.keys())[-12:]
    months_list = [
        {
            "key": k,
            "label": datetime.strptime(k, "%Y-%m").strftime("%b"),
            "count": monthly[k],
        }
        for k in month_keys
    ]

    grid = [
        [
            {
                "date": d["date"],
                "count": d["contributionCount"],
                "level": LEVEL_MAP[d["contributionLevel"]],
            }
            for d in w["contributionDays"]
        ]
        for w in weeks
    ]

    out = {
        "username": USERNAME,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "total": cal["totalContributions"],
        "active_days": active_days,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "busiest_day": busiest,
        "months": months_list,
        "weeks": grid,
    }

    Path("data").mkdir(exist_ok=True)
    Path("data/contributions.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Saved data/contributions.json ({out['total']} total contributions)")


if __name__ == "__main__":
    main()
