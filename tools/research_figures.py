#!/usr/bin/env python3
"""Draw the charts in the Research section of index.html from research_figures.json.

Each drawing sits between <!-- name --> and <!-- /name --> in the page. Positions are percentages, so
the lines stretch with the column while the labels and dots keep their size. The map of retellings is
the exception: distance means something in both directions there, so it is drawn at one fixed size.
"""
import json
import math
import pathlib
import re

here = pathlib.Path(__file__).resolve().parent
page = here.parent / "index.html"
data = json.loads((here / "research_figures.json").read_text(encoding="utf-8"))
PLOT = 88  # share of the figure's height given to the plot; the rest holds the labels along the bottom


def num(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def path(xs, ys, close=False):
    return "M" + "L".join(f"{num(x)} {num(y)}" for x, y in zip(xs, ys)) + ("Z" if close else "")


class Scale:
    def __init__(self, right, low, high, share=PLOT):
        self.right, self.low, self.high, self.share = right, low, high, share

    def x(self, v):
        return v / self.right * 1000

    def y(self, v):
        return (self.high - v) / (self.high - self.low) * 1000

    def at(self, v):  # the same height as a percentage of the whole figure
        return num(self.y(v) / 1000 * self.share) + "%"

    def series(self, xs, mid, lo, hi, cls):
        px = [self.x(v) for v in xs]
        band = path(px + px[::-1], [self.y(v) for v in hi] + [self.y(v) for v in reversed(lo)], True)
        return cls, f'<path d="{band}"/>', f'<path class="line {cls}" d="{path(px, [self.y(v) for v in mid])}"/>'


def stretch(inner, height=PLOT):
    return f'<svg width="100%" height="{height}%" viewBox="0 0 1000 1000" preserveAspectRatio="none">{inner}</svg>'


def curves(parts):
    # intervals of one colour share a group, so where two overlap the tint does not double
    bands = "".join(f'<g class="band {c}">' + "".join(b for k, b, _ in parts if k == c) + "</g>" for c in dict.fromkeys(k for k, *_ in parts))
    return stretch(bands + "".join(line for *_, line in parts))


def recovery():
    d = data["recovery"]
    s = Scale(12, 60, 101)
    # the intervals meet in a sliver less than a point high that reads as a fourth curve, so grey stops where blue starts
    blue = [max(pair) for pair in zip(d["left"]["hi"], d["right"]["hi"])]
    d["first"]["lo"] = [min(top, max(low, b)) for top, low, b in zip(d["first"]["hi"], d["first"]["lo"], blue)]
    parts = [s.series(d["months"], d[k]["fit"], d[k]["lo"], d[k]["hi"], c)
             for k, c in (("first", "teal"), ("left", "orange"), ("right", "ruby"))]
    parts[2] = ("orange", *parts[2][1:])  # the two lower intervals nearly coincide, so they share one tint
    return (f'<line class="cut" x2="100%" y1="{s.at(93.8)}" y2="{s.at(93.8)}"/>' + curves(parts)
            + f'<line class="grid" x2="100%" y1="{PLOT}%" y2="{PLOT}%"/>'
            + '<text y="10">Language score (WAB-R)</text>'
            + f'<text y="{s.at(80)}" dy="5">80</text><text y="{s.at(60)}" dy="-6">60</text>'
            + f'<text x="100%" y="{s.at(93.8)}" dy="-7" text-anchor="end">Aphasia below 93.8</text>'
            + f'<text class="key teal" x="46%" y="{s.at(88.4)}" text-anchor="end">First stroke</text>'
            + f'<text class="key orange bare" x="100%" y="{s.at(77.8)}" dy="-7" text-anchor="end">Previous left-brain stroke</text>'
            + f'<text class="key ruby bare" x="100%" y="{s.at(76.5)}" dy="31" text-anchor="end">Previous right-brain stroke</text>'
            + '<text y="100%" dy="-4">Stroke</text><text x="50%" y="100%" dy="-4" text-anchor="middle">6 months</text>'
            + '<text x="100%" y="100%" dy="-4" text-anchor="end">1 year</text>')


def film():
    d = data["film"]
    n = len(d["aphasia"]["mean"])
    s = Scale(n - 1, -2.35, 2.1)
    parts = [s.series(range(n), d[k]["mean"], d[k]["lo"], d[k]["hi"], c) for k, c in (("healthy", "orange"), ("aphasia", "blue"))]
    return (f'<line class="grid" x2="100%" y1="{s.at(0)}" y2="{s.at(0)}"/>' + curves(parts)
            + f'<line class="grid" x2="100%" y1="{PLOT}%" y2="{PLOT}%"/>'
            + f'<text y="{s.at(2)}" dy="5">+2, felt positive</text><text y="{s.at(-2)}" dy="5">\u22122, felt negative</text>'
            + f'<text class="film" x="100%" y="{s.at(2)}" dy="5" text-anchor="end">{d["clip"]}</text>'
            + f'<text x="100%" y="{s.at(2)}" dy="1.65em" text-anchor="end">one of eight clips</text>'
            + f'<text class="key" x="100%" y="{s.at(0.62)}" text-anchor="end">People with aphasia</text>'
            + f'<text class="key orange" x="61%" y="{s.at(-1.45)}" dy="5" text-anchor="end">Healthy adults</text>'
            + '<text y="100%" dy="-4">0:00</text>'
            + f'<text x="100%" y="100%" dy="-4" text-anchor="end">{d["seconds"] // 60}:{d["seconds"] % 60:02d}</text>')


def retell():
    # turned so the gist sits at the left; only distances carry meaning on this kind of map, not directions
    d, turn, zoom = data["retell"], math.radians(60), 1.2
    gx, gy = d["gist"]

    def spots(k):
        for x, y in d[k]:
            dx, dy = (x - gx) * zoom, (y - gy) * zoom
            yield dx * math.cos(turn) - dy * math.sin(turn), dx * math.sin(turn) + dy * math.cos(turn)
    rays = dots = centers = ""
    for k, cls in (("aphasia", "blue"), ("healthy", "orange")):
        at = list(spots(k))
        mx, my = (sum(c) / len(at) for c in zip(*at))
        rays += f'<path class="ray {cls}" d="' + "".join(f"M{num(mx)} {num(my)}L{num(x)} {num(y)}" for x, y in at) + '"/>'
        dots += f'<g class="dots {cls}">' + "".join(f'<circle cx="{num(x)}" cy="{num(y)}" r="2.5"/>' for x, y in at) + "</g>"
        shape = (f'<circle cx="{num(mx)}" cy="{num(my)}" r="9"/>' if k == "aphasia"
                 else f'<rect x="{num(mx - 8)}" y="{num(my - 8)}" width="16" height="16" rx="2"/>')
        centers += f'<g class="center {cls}">{shape}</g>'
        tx, ty = (80, 101) if k == "aphasia" else (-10, 100)  # where each pointer leaves its label
        centers += f'<line class="lead {cls}" x1="{num(mx + (3 if k == "aphasia" else -2))}" y1="{num(my + 12)}" x2="{tx}" y2="{ty}"/>'
    return ('<text y="10">The same clip, in their own words</text>'
            + '<svg x="50%" overflow="visible"><g transform="translate(-138 0)">'
            + f'<g transform="translate(66 122)">{rays}{dots}{centers}<path class="gist" d="M0-9l9 9-9 9-9-9z"/></g>'
            + '<text class="ref" y="127">The gist</text>'
            + '<text class="key orange" y="237">Healthy average</text>'
            + '<text class="key blue" x="128" y="237">Aphasia average</text>'
            + '</g></svg>')


def words():
    left, mid, right = 90, 500, 910
    spanish, english = ((40, "apio"), (80, "repollo")), ((40, "celery"), (80, "cabbage"))
    shared = ((29, "vegetable"), (51, "green"), (73, "crunchy"), (95, "nutritious"))

    def link(x, y, m):  # flat where it reaches the meaning, so the line stays clear of the label there
        a, b = (num(x + (mid - x) * share) for share in (0.45, 0.35))
        return f"M{x} {y * 10}C{a} {y * 10} {b} {m * 10} {mid} {m * 10}"
    links = ""
    for (es, _), (en, _), pair in reversed(tuple(zip(spanish, english, ("one", "two")))):
        links += f'<path class="orange {pair}" d="{"".join(link(left, es, m) for m, _ in shared)}"/>'
        links += f'<path class="blue {pair} may" d="{"".join(link(right, en, m) for m, _ in shared)}"/>'

    def column(x, words, r, cls, label, dy):
        return "".join(f'<circle class="{cls}" cx="{num(x / 10)}%" cy="{y}%" r="{r}"/><text {label} y="{y}%" dy="{dy}">{w}</text>' for y, w in words)
    return ('<text y="10">Practiced</text><text y="10" dy="1.3em">in Spanish</text>'
            + '<text x="50%" y="10" text-anchor="middle">Shared</text><text x="50%" y="10" dy="1.3em" text-anchor="middle">meaning</text>'
            + '<text x="100%" y="10" text-anchor="end">Can improve</text><text x="100%" y="10" dy="1.3em" text-anchor="end">in English</text>'
            + '<g class="web">' + stretch(links, 100)
            + column(mid, shared, 4, "mean", 'x="50%" text-anchor="middle"', -9)
            + column(left, spanish, 6, "full orange", 'class="key orange"', -12)
            + column(right, english, 6, "ring blue", 'class="key blue" x="100%" text-anchor="end"', -12) + "</g>")


def languages():
    first = data["languages"]["first"]  # one column per person, from mostly the first language to mostly the second
    w = 1000 / len(first)
    bars = {"orange": "", "blue": ""}
    for i, v in enumerate(first):
        x, wide, top = num(i * w), num(w * 0.8), 1000 - v * 10
        bars["orange"] += f"M{x} 1000V{top}h{wide}V1000z"
        bars["blue"] += f"M{x} {top}V0h{wide}V{top}z"
    inner = "".join(f'<path class="bars {c}" d="{d}"/>' for c, d in bars.items())
    return ('<text y="10">Share of life in each language</text><text x="100%" y="10" text-anchor="end">100%</text>'
            + f'<svg y="9%" width="100%" height="{PLOT - 9}%" viewBox="0 0 1000 1000" preserveAspectRatio="none">{inner}</svg>'
            + '<text class="on orange" x="5%" y="77%">First language</text><text class="on blue" x="95%" y="25%" text-anchor="end">Second language</text>'
            + '<text y="100%" dy="-4">Each column is one person</text><text x="100%" y="100%" dy="-4" text-anchor="end">0%</text>')


def city():
    d = data["city"]
    left = 160 - (d["width"] + 104) / 2
    shapes = "".join(f'<path class="tract t{i}" d="{p}"/>' for i, p in enumerate(d["paths"]) if p)
    key = "".join(f'<rect class="t{i}" x="{num(left + d["width"] + 14)}" y="{150 - 18 * i}" width="14" height="18"/>' for i in range(5))
    tx = num(left + d["width"] + 34)
    return ('<svg x="50%" overflow="visible"><g transform="translate(-160 0)">'
            + f'<g transform="translate({num(left)} 2)">{shapes}</g>{key}'
            + f'<text x="{num(left + d["width"] + 14)}" y="42">Adults with a</text><text x="{num(left + d["width"] + 14)}" y="42" dy="1.2em">past stroke</text>'
            + f'<text x="{tx}" y="90">{d["high"]:.0f}%</text><text x="{tx}" y="165">{d["low"]:.0f}%</text>'
            + '</g></svg>')


def hardship():
    s = Scale(1, 0, 74)  # percent; the room above 60 holds the title
    out = ('<text y="10">Trouble communicating after stroke,</text><text y="10" dy="1.3em">by number of hardships</text>'
           + f'<line class="grid" x2="100%" y1="{s.at(0)}" y2="{s.at(0)}"/>')
    for i, (mid, lo, hi) in enumerate(data["hardship"]["percent"]):
        x = f"{num(5 + 18 * i)}%"
        side = 'dx="-11" text-anchor="end"' if i == 5 else 'dx="11"'
        out += (f'<line class="span ruby" x1="{x}" x2="{x}" y1="{s.at(lo)}" y2="{s.at(hi)}"/>'
                + f'<g class="dots ruby solid"><circle cx="{x}" cy="{s.at(mid)}" r="6"/></g>'
                + f'<text class="key ruby" x="{x}" y="{s.at(mid)}" {side} dy="5">{mid:.0f}%</text>'
                + f'<text x="{x}" y="100%" dy="-4" text-anchor="middle">{i}</text>')
    return out


def main():
    html = page.read_text(encoding="utf-8")
    for draw in (recovery, film, retell, words, languages, city, hardship):
        name = draw.__name__
        html, hits = re.subn(rf"(<!-- {name} -->).*?(<!-- /{name} -->)", lambda m: m.group(1) + draw() + m.group(2), html, flags=re.S)
        assert hits == 1, name
    page.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
