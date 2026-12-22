"""Cut the wide Pac-Man graph into two half-year rows, so it shows twice as large."""
import re

for suffix in ("-dark", ""):
    with open(f"dist/pacman-contribution-graph{suffix}.svg", encoding="utf-8") as f:
        svg = f.read()
    m = re.search(r'<svg width="(\d+)" height="(\d+)"', svg)
    width, height = int(m[1]), int(m[2])
    cell = width // 53
    half = cell * 27
    # the background is sized as a percentage of the view, so pin it to the whole graph
    body = svg.replace('<rect width="100%" height="100%"', f'<rect width="{width}" height="{height}"', 1)
    for name, x in (("a", 0), ("b", width - half)):
        out = body.replace(m[0], f'<svg width="{half}" height="{height}" viewBox="{x} 0 {half} {height}"', 1)
        with open(f"dist/pacman-{name}{suffix}.svg", "w", encoding="utf-8") as f:
            f.write(out)
