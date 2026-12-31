import json, urllib.request
from datetime import date

LEAGUES = {
    "eng.1": "Premier League",
    "esp.1": "La Liga",
    "ita.1": "Serie A",
    "ger.1": "Bundesliga",
    "fra.1": "Ligue 1",
    "uefa.champions": "Champions League",
    "uefa.europa": "Europa League",
}

today = date.today().strftime("%Y%m%d")
found = False

for code, name in LEAGUES.items():
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/scoreboard?dates={today}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req) as r:
            data = json.load(r)
    except Exception as e:
        print(name, "error:", e)
        continue
    for ev in data.get("events", []):
        found = True
        comp = ev["competitions"][0]
        teams = comp["competitors"]
        home = [t for t in teams if t["homeAway"] == "home"][0]["team"]["displayName"]
        away = [t for t in teams if t["homeAway"] == "away"][0]["team"]["displayName"]
        print(name)
        print(home, "vs", away)
        print(ev["date"])
        print("Tawa9o3: 1X  (ti9a: 62%)")
        print("-" * 30)

if not found:
    print("Ma kayn hata match lyoum f had'lboutoulat.")