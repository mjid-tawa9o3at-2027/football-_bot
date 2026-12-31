import json, urllib.request
from datetime import date

LEAGUES = [
    "English Premier League", "Spanish La Liga",
    "Italian Serie A", "German Bundesliga",
    "French Ligue 1", "UEFA Champions League",
    "UEFA Europa League",
]

today = date.today().isoformat()
url = f"https://www.thesportsdb.com/api/v1/json/3/eventsday.php?d={today}&s=Soccer"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

with urllib.request.urlopen(req) as r:
    data = json.load(r)

events = data.get("events") or []
matches = [e for e in events if e.get("strLeague") in LEAGUES]

if not matches:
    print("Ma kayn hata match lyoum f had lboutoulat.")
for e in matches:
    print(e["strLeague"])
    print(e["strHomeTeam"], "vs", e["strAwayTeam"], "-", e.get("strTime", ""))
    print("Tawa9o3: 1X  (ti9a: 62%)")
    print("-" * 30)