import requests
from bs4 import BeautifulSoup
import json
import time
import re
from collections import defaultdict

HEADERS = {"User-Agent": "Mozilla/5.0"}
DELAY = 2
MIN_PERCENT = 80
MAX_PER_LEAGUE = 5

LEAGUES = {
    "Premier League U21": "https://www.tablesleague.com/england/premier_league_u21_division_a/",
    "Premier League U18": "https://www.oddalerts.com/leagues/england/premier-league-u18"
}

GOAL_KEYWORDS = ["goal", "over", "under", "btts", "1st half", "2nd half"]
CORNER_KEYWORDS = ["corner"]

def extract_percent(text):
    found = re.findall(r"(\d+)%", text)
    return [int(x) for x in found]

def is_goal_or_corner(text):
    t = text.lower()
    return any(k in t for k in GOAL_KEYWORDS + CORNER_KEYWORDS)

# Store by league
league_results = defaultdict(list)

for league, url in LEAGUES.items():
    print(f"Fetching {league} ...")
    time.sleep(DELAY)

    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        r.raise_for_status()
    except Exception as e:
        print("Failed:", e)
        continue

    soup = BeautifulSoup(r.text, "html.parser")

    for table in soup.find_all("table"):
        for row in table.find_all("tr"):
            cells = [c.get_text(" ", strip=True) for c in row.find_all(["td","th"])]
            if not cells:
                continue

            row_text = " ".join(cells).lower()
            if not is_goal_or_corner(row_text):
                continue

            percents = extract_percent(row_text)
            if not percents:
                continue

            max_percent = max(percents)
            if max_percent < MIN_PERCENT:
                continue

            league_results[league].append({
                "league": league,
                "stat": " ".join(cells),
                "probability": max_percent
            })

# Keep top 5 per league
final_results = []
for league, stats in league_results.items():
    stats_sorted = sorted(stats, key=lambda x: x["probability"], reverse=True)
    final_results.extend(stats_sorted[:MAX_PER_LEAGUE])

# Save to JSON
with open("data.json", "w") as f:
    json.dump(final_results, f, indent=2)

print("DONE")
print("Leagues:", len(league_results))
print("Rows saved:", len(final_results))
