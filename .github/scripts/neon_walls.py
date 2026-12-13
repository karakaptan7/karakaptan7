"""Redraw the Pac-Man maze walls as neon double lines.

The action draws each wall as a thin rect (id wh-* or wv-*). All of them are
merged into one path and stroked in layers: glow, blue tube, then a background
colored core that splits the tube into two lines.
"""
import re
import sys

WALL = re.compile(r'<rect id="w[hv]-[^"]*"[^>]*?(?:/>|>\s*</rect>)')

def attr(tag, name):
    return float(re.search(rf' {name}="(-?[\d.]+)"', tag).group(1))

for path in sys.argv[1:]:
    svg = open(path, encoding="utf-8").read()
    walls = list(WALL.finditer(svg))
    if not walls:
        sys.exit(f"{path}: no wall rects found")

    segments = []
    for wall in walls:
        tag = wall.group(0)
        x, y, w, h = (attr(tag, n) for n in ("x", "y", "width", "height"))
        if w >= h:
            segments.append(f"M{x + 1:g} {y + h / 2:g}H{x + w - 1:g}")
        else:
            segments.append(f"M{x + w / 2:g} {y + 1:g}V{y + h - 1:g}")

    background = re.search(r'<rect width="100%" height="100%" fill="(#[0-9a-fA-F]{6})"', svg).group(1)
    d = "".join(segments)
    layers = [("#1f5bff", 12, 0.22), ("#1f5bff", 9, 0.35), ("#3d7bff", 7, 1), (background, 3, 1)]
    maze = '<g id="neon-walls" fill="none" stroke-linecap="round" stroke-linejoin="round">' + "".join(
        f'<path d="{d}" stroke="{color}" stroke-width="{width}" stroke-opacity="{opacity}"/>'
        for color, width, opacity in layers
    ) + "</g>"

    # put the maze where the first wall was, so Pac-Man and the ghosts stay on top
    start = walls[0].start()
    head, tail = svg[:start], WALL.sub("", svg[start:])
    open(path, "w", encoding="utf-8").write(head + maze + tail)
    print(f"{path}: redrew {len(walls)} walls")
