"""Fetch GitHub contribution calendar data, including private counts when authorized."""
from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup
from bs4.element import Tag

USERNAME = "HarshitB6"
CONTRIBUTIONS_URL = f"https://github.com/users/{USERNAME}/contributions"
GRAPHQL_URL = "https://api.github.com/graphql"
ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = ROOT_DIR / "data" / "contributions.json"
TOOLTIP_COUNT_PATTERN = re.compile(r"(?P<count>\d+)\s+contribution")
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

@dataclass(frozen=True)
class ContributionDay:
    date: str
    count: int
    level: int

@dataclass(frozen=True)
class ContributionSnapshot:
    username: str
    source: str
    generated_at: str
    total_contributions: int
    start_date: str
    end_date: str
    days: list[ContributionDay]

    def to_json(self) -> dict[str, Any]:
        return asdict(self)

def timestamp() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")

def make_snapshot(source: str, total: int, days: list[ContributionDay]) -> ContributionSnapshot:
    if not days:
        raise RuntimeError("GitHub returned an empty contribution calendar.")
    days.sort(key=lambda item: item.date)
    return ContributionSnapshot(USERNAME, source, timestamp(), total, days[0].date, days[-1].date, days)

def fetch_authenticated(session: requests.Session, token: str) -> ContributionSnapshot:
    # Use the profile owner's local calendar date; the Actions runner uses UTC.
    end = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    start = end - timedelta(days=364)
    query = """query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar { totalContributions
            weeks { contributionDays { date contributionCount contributionLevel } }
          }
        }
      }
    }"""
    response = session.post(
        GRAPHQL_URL,
        headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
        json={"query": query, "variables": {"login": USERNAME, "from": f"{start.isoformat()}T00:00:00Z", "to": f"{end.isoformat()}T23:59:59Z"}},
        timeout=30,
    )
    response.raise_for_status()
    payload = response.json()
    if payload.get("errors"):
        raise RuntimeError(f"GitHub GraphQL contribution query failed: {payload['errors']}")
    collection = (payload.get("data", {}).get("user") or {}).get("contributionsCollection")
    if not collection:
        raise RuntimeError("GitHub GraphQL returned no contribution calendar for this account.")
    days = []
    for week in collection["contributionCalendar"]["weeks"]:
        for item in week["contributionDays"]:
            day = item["date"]
            if start.isoformat() <= day <= end.isoformat():
                days.append(ContributionDay(day, int(item["contributionCount"]), LEVELS[item["contributionLevel"]]))
    return make_snapshot("GitHub GraphQL contributionsCollection (public and private totals)", int(collection["contributionCalendar"]["totalContributions"]), days)

def fetch_public(session: requests.Session) -> ContributionSnapshot:
    response = session.get(CONTRIBUTIONS_URL, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    cells = soup.select("table.ContributionCalendar-grid td.ContributionCalendar-day")
    if not cells:
        cells = soup.select("rect.ContributionCalendar-day")
    tooltip_by_target = {tip.get("for"): tip.get_text(" ", strip=True) for tip in soup.select("tool-tip[for]") if tip.get("for")}
    days = []
    for cell in cells:
        day = cell.get("data-date")
        level = cell.get("data-level")
        if not day or level is None:
            continue
        raw = cell.get("data-count")
        if raw is None:
            tooltip = tooltip_by_target.get(cell.get("id", ""), "")
            match = TOOLTIP_COUNT_PATTERN.search(tooltip)
            raw = "0" if tooltip.startswith("No contributions") else (match.group("count") if match else None)
        if raw is None:
            raise RuntimeError(f"Could not determine contribution count for {day}.")
        days.append(ContributionDay(day, int(raw), int(level)))
    return make_snapshot(CONTRIBUTIONS_URL, sum(item.count for item in days), days)

def write_snapshot(snapshot: ContributionSnapshot) -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(json.dumps(snapshot.to_json(), indent=2) + "\n", encoding="utf-8")

def main() -> None:
    session = requests.Session()
    token = os.getenv("PROFILE_READ_TOKEN")
    snapshot = fetch_authenticated(session, token) if token else fetch_public(session)
    write_snapshot(snapshot)
    print(f"Saved {snapshot.total_contributions} contributions for {snapshot.username} from {snapshot.start_date} to {snapshot.end_date} (source: {snapshot.source}).")

if __name__ == "__main__":
    main()
