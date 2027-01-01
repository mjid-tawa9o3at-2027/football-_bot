import json
import os
import urllib.parse
import urllib.request
from datetime import date

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def send(text):
    data = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": text
    }).encode()
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    urllib.request.urlopen(url, data=data)

today = date.today().strftime("%Y%m%d")

leagues = {
    "eng.1": "Premier League",
    "esp.1": "La Liga",
    "ita.1": "Serie A",
    "ger.1": "Bundesliga",
    "fra.1": "Ligue 1",
}

lines = ["⚽ ماتشات اليوم\n"]

for code, name in leagues.items():
    url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/scoreboard?dates={today}"
    try:
        with urllib.request.urlopen(url) as r:
            data = json.load(r)
    except Exception:
        continue

    events = data.get("events", [])
    if not events:
        continue

    lines.append(f"\n🏆 {name}")

    for event in events:
        comp = event["competitions"][0]
        teams = comp["competitors"]
        home = next(t for t in teams if t["homeAway"] == "home")
        away = next(t for t in teams if t["homeAway"] == "away")

        home_name = home["team"]["displayName"]
        away_name = away["team"]["displayName"]

        odds_text = ""
        odds = comp.get("odds", [])
        if odds:
            o = odds[0]
            h = o.get("homeTeamOdds", {}).get("summary", "-")
            d = o.get("drawOdds", {}).get("summary", "-")
            a = o.get("awayTeamOdds", {}).get("summary", "-")
            odds_text = f"\n   Odds: {h} | {d} | {a}"

        lines.append(f"• {home_name} vs {away_name}{odds_text}")

if len(lines) == 1:
    lines.append("ما كاين حتى ماتش اليوم فهاد البطولات.")

send("\n".join(lines))
print("Sent to Telegram")