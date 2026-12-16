"""Write a small black and white summary of the last year of contributions."""
import json
import os
import urllib.request

QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount date}}}}}}"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"u": os.environ["GITHUB_USER"]}}).encode(),
    headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]},
)
with urllib.request.urlopen(req) as res:
    cal = json.load(res)["data"]["user"]["contributionsCollection"]["contributionCalendar"]

days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
longest = run = 0
for n in days:
    run = run + 1 if n else 0
    longest = max(longest, run)

items = [
    (f'{cal["totalContributions"]:,}', "contributions"),
    (str(sum(1 for n in days if n)), "active days"),
    (str(longest), "day best streak"),
]
text = "".join(
    f'<text x="{x}" y="42" font-size="30" font-weight="700" fill="#fff">{big}</text>'
    f'<text x="{x}" y="66" font-size="14" fill="#a0a0a0">{small}</text>'
    for x, (big, small) in zip((75, 220, 365), items)
)
os.makedirs("dist", exist_ok=True)
with open("dist/stats.svg", "w", encoding="utf-8") as f:
    f.write(
        '<svg xmlns="http://www.w3.org/2000/svg" width="440" height="86" viewBox="0 0 440 86" '
        'text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">'
        '<rect x=".5" y=".5" width="439" height="85" rx="10" fill="#0a0a0a" stroke="#333"/>'
        f"{text}</svg>"
    )
print(items)
