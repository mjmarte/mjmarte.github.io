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
    bands = "".join(f'<g class="band {c}">' + "".join(b for k, b, _ in parts if k == c) + "</g>" for c in ("ref", "key"))
    return stretch(bands + "".join(line for *_, line in parts))


def recovery():
    d = data["recovery"]
    s = Scale(12, 60, 101)
    # the intervals meet in a sliver less than a point high that reads as a fourth curve, so grey stops where blue starts
    blue = [max(pair) for pair in zip(d["left"]["hi"], d["right"]["hi"])]
    d["first"]["lo"] = [min(top, max(low, b)) for top, low, b in zip(d["first"]["hi"], d["first"]["lo"], blue)]
    parts = [s.series(d["months"], d[k]["fit"], d[k]["lo"], d[k]["hi"], c)
             for k, c in (("first", "ref"), ("left", "key"), ("right", "key"))]
    return (f'<line class="cut" x2="100%" y1="{s.at(93.8)}" y2="{s.at(93.8)}"/>' + curves(parts)
            + f'<line class="grid" x2="100%" y1="{PLOT}%" y2="{PLOT}%"/>'
            + '<text y="10">Language score (WAB-R)</text>'
            + f'<text y="{s.at(80)}" dy="5">80</text><text y="{s.at(60)}" dy="-6">60</text>'
            + f'<text x="100%" y="{s.at(93.8)}" dy="-7" text-anchor="end">Aphasia below 93.8</text>'
            + f'<text class="ref" x="46%" y="{s.at(88.4)}" text-anchor="end">First stroke</text>'
            + f'<text class="key bare" x="100%" y="{s.at(77.8)}" dy="-7" text-anchor="end">Previous left-brain stroke</text>'
            + f'<text class="key bare" x="100%" y="{s.at(76.5)}" dy="31" text-anchor="end">Previous right-brain stroke</text>'
            + '<text y="100%" dy="-4">Stroke</text><text x="50%" y="100%" dy="-4" text-anchor="middle">6 months</text>'
            + '<text x="100%" y="100%" dy="-4" text-anchor="end">1 year</text>')


def scores():
    s = Scale(100, -3, 117)  # the room above 100 holds the title

    def x(v):
        return num(1 + 0.98 * v) + "%"
    dots = "".join(f'<circle cx="{x(seen)}" cy="{s.at(guess)}" r="4"/>' for seen, guess in data["scores"]["points"])
    return (f'<line class="grid" x2="100%" y1="{PLOT}%" y2="{PLOT}%"/>'
            + f'<line class="cut" x1="{x(0)}" y1="{s.at(0)}" x2="{x(100)}" y2="{s.at(100)}"/>'
            + f'<g class="dots key">{dots}</g>'
            + '<text y="10">Score predicted from first-week data</text>'
            + f'<text y="{s.at(100)}" dy="5">100</text><text y="{s.at(50)}" dy="5">50</text>'
            + f'<text x="{x(56)}" y="{s.at(66)}" text-anchor="end">Perfect prediction</text>'
            + '<text y="100%" dy="-4">0</text><text x="50%" y="100%" dy="-4" text-anchor="middle">Actual score at 1 year</text>'
            + '<text x="100%" y="100%" dy="-4" text-anchor="end">100</text>')


def film():
    d = data["film"]
    n = len(d["aphasia"]["mean"])
    s = Scale(n - 1, -2.35, 2.1)
    parts = [s.series(range(n), d[k]["mean"], d[k]["lo"], d[k]["hi"], c) for k, c in (("healthy", "ref"), ("aphasia", "key"))]
    return (f'<line class="grid" x2="100%" y1="{s.at(0)}" y2="{s.at(0)}"/>' + curves(parts)
            + f'<line class="grid" x2="100%" y1="{PLOT}%" y2="{PLOT}%"/>'
            + f'<text y="{s.at(2)}" dy="5">+2, felt positive</text><text y="{s.at(-2)}" dy="5">\u22122, felt negative</text>'
            + f'<text class="film" x="100%" y="{s.at(2)}" dy="5" text-anchor="end">{d["clip"]}</text>'
            + f'<text x="100%" y="{s.at(2)}" dy="1.65em" text-anchor="end">one of eight clips</text>'
            + f'<text class="key" x="100%" y="{s.at(0.62)}" text-anchor="end">People with aphasia</text>'
            + f'<text class="ref" x="61%" y="{s.at(-1.45)}" dy="5" text-anchor="end">Healthy adults</text>'
            + '<text y="100%" dy="-4">0:00</text>'
            + f'<text x="100%" y="100%" dy="-4" text-anchor="end">{d["seconds"] // 60}:{d["seconds"] % 60:02d}</text>')


def retell():
    # turned so the gist sits at the left; only distances carry meaning on this kind of map, not directions
    d, turn, zoom = data["retell"], math.radians(60), 1.2
    gx, gy = d["gist"]

    def spots(k):
        for x, y in d[k]:
            dx, dy = (x - gx) * zoom, (y - gy) * zoom
            yield num(dx * math.cos(turn) - dy * math.sin(turn)), num(dx * math.sin(turn) + dy * math.cos(turn))
    rays = dots = ""
    for k, cls in (("aphasia", "key"), ("healthy", "ref")):
        at = list(spots(k))
        rays += f'<path class="ray {cls}" d="' + "".join(f"M0 0L{x} {y}" for x, y in at) + '"/>'
        # filled and open, so the groups can be told apart without the colour
        look, r = ("key", 3.5) if k == "aphasia" else ("open", 2.75)
        dots = f'<g class="dots {look}">' + "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y in at) + "</g>" + dots
    return ('<text y="10">The same clip, in their own words</text>'
            + '<svg x="50%" overflow="visible"><g transform="translate(-138 0)">'
            + f'<g transform="translate(66 132)">{rays}{dots}<path class="gist" d="M0-7l7 7-7 7-7-7z"/></g>'
            + '<text y="137">The gist</text>'
            + '<line class="lead ref" x1="84" y1="210" x2="100" y2="199.5"/><text class="ref" y="224">Healthy adults</text>'
            + '<text class="key" x="276" y="44" text-anchor="end">People with aphasia</text>'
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
        links += f'<path class="{pair}" d="{"".join(link(left, es, m) for m, _ in shared)}"/>'
        links += f'<path class="{pair} may" d="{"".join(link(right, en, m) for m, _ in shared)}"/>'

    def column(x, words, r, cls, label, dy):
        return "".join(f'<circle class="{cls}" cx="{num(x / 10)}%" cy="{y}%" r="{r}"/><text {label} y="{y}%" dy="{dy}">{w}</text>' for y, w in words)
    return ('<text y="10">Practiced</text><text y="10" dy="1.3em">in Spanish</text>'
            + '<text x="50%" y="10" text-anchor="middle">Shared</text><text x="50%" y="10" dy="1.3em" text-anchor="middle">meaning</text>'
            + '<text x="100%" y="10" text-anchor="end">Can improve</text><text x="100%" y="10" dy="1.3em" text-anchor="end">in English</text>'
            + '<g class="web">' + stretch(links, 100)
            + column(mid, shared, 4, "mean", 'x="50%" text-anchor="middle"', -9)
            + column(left, spanish, 6, "full", 'class="key"', -12)
            + column(right, english, 6, "ring", 'class="key" x="100%" text-anchor="end"', -12) + "</g>")


def cognates():
    s = Scale(1, 0, 118)  # percent; the room above 100 holds the column heads
    same = '<tspan class="same">tomat</tspan>'  # the letters the two words share
    out = ('<text y="10">Other words</text><text class="film" y="10" dy="1.4em">apio, celery</text>'
           + '<text x="100%" y="10" text-anchor="end">Cognates</text>'
           + f'<text class="film" x="100%" y="10" dy="1.4em" text-anchor="end">{same}e, {same}o</text>'
           + f'<line class="grid" x2="100%" y1="{s.at(0)}" y2="{s.at(0)}"/>'
           + '<text x="50%" y="100%" dy="-4" text-anchor="middle">Words named correctly</text>')
    for k, cls, name, lift in (("healthy", "ref", "Healthy bilinguals", 22), ("aphasia", "key", "Bilinguals with aphasia", 16)):
        lo, hi = (sum(data["cognates"][k][w]) / 2 for w in ("other", "cognate"))  # everyone was tested in both languages
        out += (f'<line class="line {cls} tie" x1="17%" y1="{s.at(lo)}" x2="83%" y2="{s.at(hi)}"/>'
                + f'<g class="dots {cls} solid"><circle cx="17%" cy="{s.at(lo)}" r="5"/><circle cx="83%" cy="{s.at(hi)}" r="5"/></g>'
                + f'<text class="{cls}" x="17%" y="{s.at(lo)}" dx="-12" dy="5" text-anchor="end">{lo:.0f}%</text>'
                + f'<text class="{cls}" x="83%" y="{s.at(hi)}" dx="12" dy="5">{hi:.0f}%</text>'
                + f'<text class="{cls}" x="50%" y="{s.at((lo + hi) / 2)}" dy="-{lift}" text-anchor="middle">{name}</text>')
    return out


def main():
    html = page.read_text(encoding="utf-8")
    for draw in (recovery, scores, film, retell, words, cognates):
        name = draw.__name__
        html, hits = re.subn(rf"(<!-- {name} -->).*?(<!-- /{name} -->)", lambda m: m.group(1) + draw() + m.group(2), html, flags=re.S)
        assert hits == 1, name
    page.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
