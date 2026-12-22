"""Draw the arcade score card (desktop and phone) from the last year of contributions."""
import re
import datetime as dt
import json
import os
import urllib.request

F={'A':'01110 10001 10001 11111 10001 10001 10001','B':'11110 10001 11110 10001 10001 10001 11110','C':'01111 10000 10000 10000 10000 10000 01111','D':'11110 10001 10001 10001 10001 10001 11110','E':'11111 10000 11110 10000 10000 10000 11111','F':'11111 10000 11110 10000 10000 10000 10000','G':'01111 10000 10000 10111 10001 10001 01111','H':'10001 10001 11111 10001 10001 10001 10001','I':'11111 00100 00100 00100 00100 00100 11111','J':'00111 00010 00010 00010 00010 10010 01100','K':'10001 10010 11100 10010 10001 10001 10001','L':'10000 10000 10000 10000 10000 10000 11111','M':'10001 11011 10101 10101 10001 10001 10001','N':'10001 11001 10101 10011 10001 10001 10001','O':'01110 10001 10001 10001 10001 10001 01110','P':'11110 10001 10001 11110 10000 10000 10000','R':'11110 10001 10001 11110 10100 10010 10001','S':'01111 10000 01110 00001 00001 00001 11110','T':'11111 00100 00100 00100 00100 00100 00100','U':'10001 10001 10001 10001 10001 10001 01110','V':'10001 10001 10001 10001 01010 01010 00100','W':'10001 10001 10001 10101 10101 11011 10001','X':'10001 01010 00100 00100 01010 10001 10001','Y':'10001 01010 00100 00100 00100 00100 00100','0':'01110 10011 10101 10101 11001 10001 01110','1':'00100 01100 00100 00100 00100 00100 01110','2':'01110 10001 00001 00110 01000 10000 11111','3':'11110 00001 00001 01110 00001 00001 11110','4':'00010 00110 01010 10010 11111 00010 00010','5':'11111 10000 11110 00001 00001 10001 01110','6':'01110 10000 11110 10001 10001 10001 01110','7':'11111 00001 00010 00100 01000 01000 01000','8':'01110 10001 01110 10001 10001 10001 01110','9':'01110 10001 10001 01111 00001 00001 01110','-':'00000 00000 00000 11111 00000 00000 00000',' ':'00000 00000 00000 00000 00000 00000 00000',',':'00000 00000 00000 00000 00000 00100 01000'}

Y, C, P, R, G, W, M, O = "#ffd800", "#2ee6e6", "#ff6ec7", "#ff4d4d", "#39d353", "#ffffff", "#8a8fa3", "#ffb852"


def T(s, x, y, px, fill, a="l"):
    """Pixel lettering drawn as squares, so it needs no font."""
    w = len(s) * 6 * px - px
    x -= w / 2 if a == "m" else w if a == "r" else 0
    d = "".join(
        f"M{x + i * 6 * px + k * px:.1f} {y + r * px:.1f}h{px}v{px}h-{px}z"
        for i, ch in enumerate(s) for r, row in enumerate(F[ch].split()) for k, bit in enumerate(row) if bit == "1")
    return f'<path d="{d}" fill="{fill}"/>'


def step(content, pairs, dur):
    """Show content according to [(start_fraction, opacity), ...], looping."""
    values = ";".join(str(v) for _, v in pairs)
    times = ";".join(f"{t:.4f}" for t, _ in pairs)
    return (f'<g opacity="{pairs[0][1]}">{content}<animate attributeName="opacity" calcMode="discrete" '
            f'values="{values}" keyTimes="{times}" dur="{dur}s" repeatCount="indefinite"/></g>')


def blink(content, dur=1):
    return step(content, [(0, 1), (0.6, 0)], dur)


def move(content, xs, times, y, dur):
    values = ";".join(f"{x:.0f} {y}" for x in xs)
    keys = ";".join(f"{t:.4f}" for t in times)
    return (f'<g transform="translate({xs[0]:.0f} {y})">{content}<animateTransform attributeName="transform" '
            f'type="translate" values="{values}" keyTimes="{keys}" dur="{dur}s" repeatCount="indefinite"/></g>')


def odometer(n, x, y, px, fill, dur=12):
    out, steps = "", 18
    for i in range(1, steps + 1):
        value = round(n * (1 - (1 - i / steps) ** 2))
        start, stop = 0.012 * i, 0.012 * (i + 1)
        pairs = [(0, 0), (start, 1)] if i == steps else [(0, 0), (start, 1), (stop, 0)]
        out += step(T(f"{value:,}", x, y, px, fill, "m"), pairs, dur)
    return out


def pac(r, flip=False):
    a = f"M0 0L{r * .82:.1f} {-r * .57:.1f}A{r} {r} 0 1 0 {r * .82:.1f} {r * .57:.1f}Z"
    b = f"M0 0L{r} -0.5A{r} {r} 0 1 0 {r} 0.5Z"
    turn = ' transform="scale(-1 1)"' if flip else ""
    return (f'<path fill="{Y}" shape-rendering="auto"{turn} d="{a}"><animate attributeName="d" '
            f'values="{a};{b};{a}" dur="0.3s" repeatCount="indefinite"/></path>')


def ghost(fill, scared=False):
    body = '<path shape-rendering="auto" d="M-16 17V-1a16 16 0 0 1 32 0V17l-5-5-5 5-6-5-6 5-5-5z" '
    if scared:
        return (body + 'fill="#2121de"><animate attributeName="fill" values="#2121de;#2121de;#ffffff" '
                'calcMode="discrete" dur="0.6s" repeatCount="indefinite"/></path>'
                '<circle cx="-6" cy="-3" r="3" fill="#ffb897"/><circle cx="6" cy="-3" r="3" fill="#ffb897"/>')
    eyes = "".join(f'<circle cx="{cx}" cy="-3" r="5" fill="#fff"/><circle cx="{cx + 2}" cy="-3" r="2.5" fill="#2121de"/>'
                   for cx in (-6, 6))
    return body + f'fill="{fill}"/>' + eyes


def summarise(days):
    """days: [(date, count)] oldest first."""
    total = sum(n for _, n in days)
    best_streak = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best_streak = max(best_streak, run)
    counts = [n for _, n in days]
    if counts and not counts[-1]:
        counts = counts[:-1]  # today is not over yet
    streak = 0
    for n in reversed(counts):
        if not n:
            break
        streak += 1
    months, lively = {}, {}
    for d, n in days:
        months[d[:7]] = months.get(d[:7], 0) + n
        lively[d[:7]] = lively.get(d[:7], 0) + bool(n)
    keys = sorted(months)[-12:]
    names = [(dt.date.fromisoformat(k + "-01").strftime("%b").upper(), months[k], lively[k]) for k in keys]
    best_date, best_day = max(days, key=lambda x: x[1])
    return {"total": total, "active": sum(1 for _, n in days if n), "streak": streak, "best_streak": best_streak, "months": names,
            "best_day": best_day,
            "best_date": dt.date.fromisoformat(best_date).strftime("%d %b").upper(), "year": days[-1][0][:4]}


def flame(x, y, k):
    return (f'<g transform="translate({x} {y}) scale({k})" shape-rendering="auto"><g>'
            '<path fill="#ff7a18" d="M0 0C-24 -8 -18 -38 0 -62C2 -40 26 -38 20 -16C18 -4 10 0 0 0Z"/>'
            '<path fill="#ffd800" d="M1 -3C-10 -7 -8 -20 2 -32C3 -20 14 -18 10 -8C8 -4 5 -3 1 -3Z"/>'
            '<animateTransform attributeName="transform" type="scale" values="1 1;0.9 1.16;1.06 .9;1 1" '
            'dur="0.5s" repeatCount="indefinite"/></g></g>')


BG = "#0a0e1f"  # same navy as the toolbox banner

# GitHub's greens, lifted a step so cells, walls and background stay apart
ARCADE = {"#0d1117": BG, "#161b22": "#1f2740", "#ffffff": "#c9d1e3", "#8b949e": "#c9d1e3",
          "#0e4429": "#146c38", "#006d32": "#1c9a48", "#26a641": "#34c759", "#39d353": "#6dff8a"}


def game(x, y, width, extra):
    """The Pac-Man contribution game; blank weeks carry the maze off both edges."""
    try:
        svg = open("dist/pacman-contribution-graph-dark.svg").read()
    except FileNotFoundError:
        return ""
    svg = re.sub("|".join(ARCADE), lambda m: ARCADE[m.group(0)], svg)
    svg = svg.replace('fill="#c9d1e3"></rect>', 'fill="#c9d1e3" stroke="#c9d1e3" stroke-width="0.8"></rect>')
    w, h = (float(v) for v in re.search(r'<svg width="(\d+)" height="(\d+)"', svg).groups())
    weeks = int(w // 22)
    blank = "".join(
        f'<rect x="{c * 22}" y="{15 + r * 22}" width="20" height="20" rx="5" fill="#1f2740"/>'
        for c in [*range(-extra, 0), *range(weeks, weeks + extra)] for r in range(7))
    scale = width / w
    svg = re.sub(r'<svg width="\d+" height="\d+"',
                 f'<svg x="{x}" y="{y}" width="{width}" height="{h * scale:.0f}" viewBox="0 0 {w:.0f} {h:.0f}"',
                 svg, count=1)
    # the game's own backdrop would cover nothing outside its box, so blanks sit alongside it
    return f'<g transform="translate({x} {y}) scale({scale:.4f})" shape-rendering="auto">{blank}</g>{svg}'


def frame(width, height, body, fade):
    """No border: a flat banner whose sides dim away, like the toolbox."""
    edges = (f'<defs><linearGradient id="fl"><stop stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/>'
             f'</linearGradient><linearGradient id="fr"><stop stop-color="{BG}" stop-opacity="0"/>'
             f'<stop offset="1" stop-color="{BG}"/></linearGradient></defs>'
             f'<rect width="{fade}" height="{height}" fill="url(#fl)"/>'
             f'<rect x="{width - fade}" width="{fade}" height="{height}" fill="url(#fr)"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'shape-rendering="crispEdges"><rect width="{width}" height="{height}" fill="{BG}"/>{body}{edges}</svg>')


def draw(s, phone):
    width, height = (640, 370) if phone else (1200, 322)
    stats = [(f'{s["total"]:,}', "CONTRIBUTIONS", W), (str(s["streak"]), "DAY STREAK", Y),
             (str(s["best_day"]), "BEST DAY", P), (str(s["active"]), "ACTIVE DAYS", G)]
    b = ""
    for i, (value, name, colour) in enumerate(stats):
        if phone:
            x, y = 170 + (i % 2) * 300, 30 + (i // 2) * 112
        else:
            x, y = 195 + i * 270, 34
        b += odometer(s["total"], x, y, 9, colour) if i == 0 else T(value, x, y, 9, colour, "m")
        b += T(name, x, y + 76, 3, M, "m")
        if i == 1:
            b += flame(x - 92, y + 60, 0.8)
    b += game(40, 265, 560, 3) if phone else game(100, 152, 1000, 6)
    return frame(width, height, b, 56 if phone else 100)


def fetch():
    query = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
    weeks{contributionDays{contributionCount date}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": os.environ["GITHUB_USER"]}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req) as res:
        cal = json.load(res)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]


def write(days):
    s = summarise(days)
    os.makedirs("dist", exist_ok=True)
    for name, phone in (("arcade.svg", False), ("arcade-mobile.svg", True)):
        with open(f"dist/{name}", "w", encoding="utf-8") as f:
            f.write(draw(s, phone))
    print({k: v for k, v in s.items() if k != "months"})


if __name__ == "__main__":
    write(fetch())
