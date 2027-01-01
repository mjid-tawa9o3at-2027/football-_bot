import json, os, math, urllib.parse, urllib.request
from datetime import date

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
MIN = 0.80

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "curl/8.0"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

def send(text):
    for i in range(0, len(text), 3500):
        data = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text[i:i+3500]}).encode()
        urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data=data)

def poisson(k, lam):
    return math.exp(-lam) * lam**k / math.factorial(k)

today = date.today().strftime("%Y%m%d")
leagues = {"eng.1":"Premier League","esp.1":"La Liga","ita.1":"Serie A","ger.1":"Bundesliga","fra.1":"Ligue 1"}
lines = ["🔥 توقعات قوية +80% - اليوم\n"]
found = 0

for code, name in leagues.items():
    try:
        data = get(f"https://site.api.espn.com/apis/site/v2/sports/soccer/{code}/scoreboard?dates={today}")
        table = get(f"https://site.api.espn.com/apis/v2/sports/soccer/{code}/standings")
    except Exception:
        continue

    stats = {}
    for child in table.get("children", []):
        for e in child.get("standings", {}).get("entries", []):
            s = {x.get("name"): x.get("value", 0) for x in e.get("stats", [])}
            played = s.get("gamesPlayed") or 1
            stats[e["team"]["id"]] = (s.get("pointsFor",0)/played, s.get("pointsAgainst",0)/played)

    for event in data.get("events", []):
        comp = event["competitions"][0]
        home = next(t for t in comp["competitors"] if t["homeAway"]=="home")
        away = next(t for t in comp["competitors"] if t["homeAway"]=="away")
        hn, an = home["team"]["displayName"], away["team"]["displayName"]
        h_gf, h_ga = stats.get(home["team"]["id"], (1.35,1.35))
        a_gf, a_ga = stats.get(away["team"]["id"], (1.35,1.35))

        hxg = max(0.2, h_gf * a_ga / 1.35 * 1.15)
        axg = max(0.2, a_gf * h_ga / 1.35)

        p1=px=p2=btts=0
        scores=[]
        for h in range(7):
            for a in range(7):
                p = poisson(h,hxg)*poisson(a,axg)
                scores.append((p,f"{h}-{a}"))
                if h>a: p1+=p
                elif h==a: px+=p
                else: p2+=p
                if h>0 and a>0: btts+=p
        scores.sort(reverse=True)
        txg = hxg+axg
        plus15 = 1-sum(poisson(i,txg) for i in range(2))
        plus25 = 1-sum(poisson(i,txg) for i in range(3))
        plus35 = 1-sum(poisson(i,txg) for i in range(4))

        options = {
            "1":p1,"X":px,"2":p2,"1X":p1+px,"X2":px+p2,"12":p1+p2,
            "Plus 1.5":plus15,"Moins 1.5":1-plus15,
            "Plus 2.5":plus25,"Moins 2.5":1-plus25,
            "Plus 3.5":plus35,"Moins 3.5":1-plus35,
            "BTTS Oui":btts,"BTTS Non":1-btts,
        }
        strong = {k:v for k,v in options.items() if v >= MIN}
        if not strong:
            continue

        found += 1
        strong_text = " | ".join(f"{k} {v:.0%}" for k,v in sorted(strong.items(), key=lambda x:-x[1]))

        lines.append(
            f"\n🏆 {name}"
            f"\n⚽ {hn} vs {an}"
            f"\n1: {p1:.0%} | X: {px:.0%} | 2: {p2:.0%}"
            f"\nP/M 2.5: {plus25:.0%} / {1-plus25:.0%} | B/sB: {btts:.0%} / {1-btts:.0%}"
            f"\nScore: {scores[0][1]}"
            f"\n🔥 +80%: {strong_text}"
        )

if found == 0:
    lines.append("\nما كاين حتى توقع فايت 80% اليوم.")

send("\n".join(lines))
print("Sent", found)