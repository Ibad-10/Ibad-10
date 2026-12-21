"""Write a small summary card of the last year of contributions."""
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
with open(os.path.join(os.path.dirname(__file__), "glyphs.json"), encoding="utf-8") as f:
    FONTS = json.load(f)


def text(value, cx, y, size, font, fill):
    face = FONTS[font]
    k = size / face["upm"]
    x = cx - sum(face["g"][c][0] for c in value) * k / 2
    out = ""
    for c in value:
        width, d = face["g"][c]
        if d:
            out += f'<path transform="translate({x:.1f} {y}) scale({k:.5f} {-k:.5f})" d="{d}" fill="{fill}"/>'
        x += width * k
    return out


cards = ""
for i, ((big, small), colour) in enumerate(zip(items, ("#4f9dff", "#3de0d0", "#ffba49"))):
    x = i * 408
    cards += (
        f'<rect x="{x + 2}" y="2" width="380" height="196" rx="28" fill="#0a0e1f" stroke="{colour}" stroke-width="4"/>'
        + text(big, x + 192, 112, 82, "sora800", colour)
        + text(small, x + 192, 162, 34, "manrope700", "#b7c0dc")
    )
os.makedirs("dist", exist_ok=True)
with open("dist/stats.svg", "w", encoding="utf-8") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="200" viewBox="0 0 1200 200">{cards}</svg>')
print(items)
