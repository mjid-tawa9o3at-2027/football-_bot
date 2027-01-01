import json, os, math, urllib.parse, urllib.request
from datetime import date

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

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
leagues = {
    "eng.1":"Premier League","eng.2":"Championship",
    "esp.1":"La Liga","esp.2":"La Liga 2",
    "ita.1":"Serie A","ita.2":"Serie B",
    "ger.1":"Bundesliga","ger.2":"Bundesliga 2",
    "fra.1":"Ligue 1","fra.2":"Ligue 2",
    "ned.1":"Eredivisie","por.1":"Portugal","bel.1":"Belgique",
    "tur.1":"Turquie","sco.1":"Ecosse","aut.1":"Autriche",
    "sui.1":"Suisse","gre.1":"Grece","den.1":"Danemark",
    "uefa.champions":"Champions League","uefa.europa":"Europa League",
}
lines = ["🎯 كاع ماتشات اليوم + التوقعات\n"]
total = 0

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

    if not data.get("events"):
        continue
    lines.append(f"\n🏆 {name}")

    for event in data["events"]:
        total += 1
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
        best = max(options, key=options.get)
        strong = {k:v for k,v in options.items() if v >= 0.80}
        fire = ""
        if strong:
            fire = "\n🔥 +80%: " + " | ".join(f"{k} {v:.0%}" for k,v in sorted(strong.items(), key=lambda x:-x[1]))

        lines.append(
            f"\n⚽ {hn} vs {an}"
            f"\n1: {p1:.0%} | X: {px:.0%} | 2: {p2:.0%}"
            f"\n1X: {p1+px:.0%} | X2: {px+p2:.0%} | 12: {p1+p2:.0%}"
            f"\nP/M 1.5: {plus15:.0%} / {1-plus15:.0%}"
            f"\nP/M 2.5: {plus25:.0%} / {1-plus25:.0%}"
            f"\nP/M 3.5: {plus35:.0%} / {1-plus35:.0%}"
            f"\nB/sB: {btts:.0%} / {1-btts:.0%}"
            f"\nScore: {scores[0][1]} ({scores[0][0]:.0%})"
            f"\n🎯 أحسن توقع: {best} ({options[best]:.0%}){fire}"
        )

if total == 0:
    lines.append("\nما كاين حتى ماتش اليوم في هاد الدوريات.")

send("\n".join(lines))
print("Sent", total)