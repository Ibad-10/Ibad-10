"""Turn the generated Pac-Man SVGs black and white."""
import glob
import re

def grey(r, g, b):
    return "%02x" % round(0.299 * r + 0.587 * g + 0.114 * b)

def hex_to_grey(m):
    h = m.group(1)
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    v = grey(*(int(h[i:i + 2], 16) for i in (0, 2, 4)))
    return "#" + v * 3 + h[6:]

NAMED = {"yellow": "#e2e2e2", "red": "#4c4c4c", "pink": "#cbcbcb", "cyan": "#b3b3b3", "orange": "#adadad", "blue": "#1d1d1d"}
BW = '<filter id="bw"><feColorMatrix type="saturate" values="0"/></filter>'

for path in glob.glob("dist/*.svg"):
    svg = open(path, encoding="utf-8").read()
    svg = re.sub(r'(?<![\w&(])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})(?![\w)-])', hex_to_grey, svg)
    svg = re.sub(r'(fill|stroke)="(%s)"' % "|".join(NAMED), lambda m: f'{m[1]}="{NAMED[m[2]]}"', svg)
    # The ghosts are embedded pictures, so they need a filter instead.
    svg = re.sub(r"(<svg\b[^>]*>)", lambda m: m[1] + BW, svg, count=1)
    svg = svg.replace("<image ", '<image filter="url(#bw)" ')
    open(path, "w", encoding="utf-8").write(svg)
