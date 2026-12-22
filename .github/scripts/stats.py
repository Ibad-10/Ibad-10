"""Draw the arcade score card (desktop and phone) from the last year of contributions."""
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


def chase(width, y, months, dur=12):
    """Pac-Man eats one dot per month, grabs the power pellet, then turns on the ghosts."""
    end = width - 45
    start = -40
    out = f'<path d="M24 {y - 34}H{width - 24}M24 {y + 34}H{width - 24}" stroke="#2121de" stroke-width="4"/>'
    top = max(v for _, v in months) or 1
    first, last = 55, end - 55
    for i, (name, value) in enumerate(months):
        x = first + i * (last - first) / (len(months) - 1)
        radius = 3 + 9 * (value / top) ** 0.5
        eaten = 0.5 * (x - start) / (end - start)
        out += step(f'<circle cx="{x:.0f}" cy="{y}" r="{radius:.1f}" fill="#ffb897" shape-rendering="auto"/>',
                    [(0, 1), (eaten, 0)], dur)
        # phones get initials, so the months stay readable
        out += T(name[0] if width < 700 else name, x, y + 46, 4 if width < 700 else 3, Y if value == top else M, "m")
    out += step(blink(f'<circle cx="{end}" cy="{y}" r="13" fill="#ffb897" shape-rendering="auto"/>', 0.4),
                [(0, 1), (0.5, 0)], dur)
    # first half: ghosts chase Pac-Man to the right
    out += step(move(pac(20), [start, end, end], [0, 0.5, 1], y, dur), [(0, 1), (0.5, 0)], dur)
    span = end - start
    for i, colour in enumerate((R, P, C, O)):
        gap = 62 + 42 * i
        out += step(move(ghost(colour), [start - gap, end - gap, end - gap], [0, 0.5, 1], y, dur),
                    [(0, 1), (0.5, 0)], dur)
    # second half: Pac-Man chases them back
    back = span + 220
    out += step(move(pac(20, True), [end, end, end - back], [0, 0.5, 1], y, dur), [(0, 0), (0.5, 1)], dur)
    for i, points in enumerate(("200", "400", "800", "1600")):
        gap = 62 + 42 * i
        u = gap / (0.45 * back)
        caught = 0.5 + 0.5 * u
        x0 = end - gap
        out += step(move(ghost("", True), [x0, x0, x0 - 0.55 * back], [0, 0.5, 1], y, dur),
                    [(0, 0), (0.5, 1), (caught, 0)], dur)
        out += step(T(points, x0 - 0.55 * back * u, y - 8, 3, C, "m"),
                    [(0, 0), (caught, 1), (min(caught + 0.07, 0.999), 0)], dur)
    return out


def flame(x, y, k):
    return (f'<g transform="translate({x} {y}) scale({k})" shape-rendering="auto"><g>'
            '<path fill="#ff7a18" d="M0 0C-24 -8 -18 -38 0 -62C2 -40 26 -38 20 -16C18 -4 10 0 0 0Z"/>'
            '<path fill="#ffd800" d="M1 -3C-10 -7 -8 -20 2 -32C3 -20 14 -18 10 -8C8 -4 5 -3 1 -3Z"/>'
            '<animateTransform attributeName="transform" type="scale" values="1 1;0.9 1.16;1.06 .9;1 1" '
            'dur="0.5s" repeatCount="indefinite"/></g></g>')


def frame(width, height, body):
    stars = "".join(
        f'<rect x="{(i * 137) % (width - 60) + 30}" y="{(i * 71) % int(height * .6) + 20}" width="3" height="3" fill="#fff" opacity=".1">'
        f'<animate attributeName="opacity" values=".1;.8;.1" dur="{2 + i % 4}s" begin="{(i % 7) * .4}s" repeatCount="indefinite"/></rect>'
        for i in range(34))
    border = (f'<rect x="8" y="8" width="{width - 16}" height="{height - 16}" rx="14" fill="none" stroke="#2121de" stroke-width="6"/>'
              f'<rect x="8" y="8" width="{width - 16}" height="{height - 16}" rx="14" fill="none" stroke="{Y}" stroke-width="6" '
              'stroke-dasharray="4 28" stroke-linecap="round" shape-rendering="auto">'
              '<animate attributeName="stroke-dashoffset" from="64" to="0" dur="1.2s" repeatCount="indefinite"/></rect>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
            f'shape-rendering="crispEdges"><rect width="{width}" height="{height}" rx="16" fill="#05060a"/>{stars}{border}{body}</svg>')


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
    months = {}
    for d, n in days:
        months[d[:7]] = months.get(d[:7], 0) + n
    keys = sorted(months)[-12:]
    names = [(dt.date.fromisoformat(k + "-01").strftime("%b").upper(), months[k]) for k in keys]
    best_date, best_day = max(days, key=lambda x: x[1])
    return {"total": total, "active": sum(1 for _, n in days if n), "streak": streak, "best_streak": best_streak, "months": names,
            "month": names[-1][1], "month_name": names[-1][0], "best_day": best_day,
            "best_date": dt.date.fromisoformat(best_date).strftime("%d %b").upper(), "year": days[-1][0][:4]}


def draw(s, phone):
    width, height = (600, 1000) if phone else (1000, 690)
    mid = width / 2
    level, xp = s["total"] // 100, s["total"] % 100
    record = s["streak"] > 1 and s["streak"] >= s["best_streak"]
    note = "NEW RECORD" if record else f'BEST {s["best_streak"]}'
    small, label = (4, 3) if phone else (4, 3)
    b = T("1UP", 40, 36, small, R) + blink(T("HI-SCORE", mid, 36, small, R, "m")) + T(s["year"], width - 40, 36, small, R, "r")
    b += odometer(s["total"], mid, 90, 17 if phone else 15, W)
    b += T("CONTRIBUTIONS", mid, 225 if phone else 210, 4, M, "m")
    # level bar
    top = 275 if phone else 258
    left, size = (40, 520) if phone else (240, 520)
    b += T(f"LEVEL {level}", mid, top, 4, Y, "m")
    cell = size / 20
    for i in range(20):
        x = left + i * cell
        b += f'<rect x="{x:.0f}" y="{top + 40}" width="{cell - 5:.0f}" height="18" fill="#1b1f33"/>'
        if i < round(xp / 5):
            b += step(f'<rect x="{x:.0f}" y="{top + 40}" width="{cell - 5:.0f}" height="18" fill="{Y}"/>',
                      [(0, 0), (0.22 + i * 0.012, 1)], 12)
    b += T(f"{100 - xp} TO LEVEL {level + 1}", mid, top + 72, 3, M, "m")
    stats = [(str(s["streak"]), "DAY STREAK", note, Y), (str(s["month"]), f'IN {s["month_name"]}', "THIS MONTH", C),
             (str(s["best_day"]), "BEST DAY", s["best_date"], P),
             (str(s["active"]), "ACTIVE DAYS", "IN A YEAR", G)]
    for i, (value, name, extra, colour) in enumerate(stats):
        if phone:
            y = 405 + i * 100
            b += T(value, 250, y, 9, colour, "r") + T(name, 290, y + 6, 4, W)
            extra_svg = T(extra, 290, y + 42, 3, colour)
            if i == 0:
                b += flame(62, y + 60, 1)
        else:
            x = 140 + i * 240
            y = 378
            b += T(value, x, y, 9, colour, "m") + T(name, x, y + 86, 3, W, "m")
            extra_svg = T(extra, x, y + 118, 3, colour, "m")
            if i == 0:
                b += flame(x - 88, y + 62, .85)
        b += blink(extra_svg) if (i == 0 and record) else extra_svg
    b += chase(width, 890 if phone else 590, s["months"])
    return frame(width, height, b)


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
