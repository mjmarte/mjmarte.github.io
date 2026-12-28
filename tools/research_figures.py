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
    # the intervals meet in a sliver less than a point high that reads as a fourth curve, so the upper band stops where the lower ones start
    below = [max(pair) for pair in zip(d["left"]["hi"], d["right"]["hi"])]
    d["first"]["lo"] = [min(top, max(low, b)) for top, low, b in zip(d["first"]["hi"], d["first"]["lo"], below)]
    parts = [s.series(d["months"], d[k]["fit"], d[k]["lo"], d[k]["hi"], c)
             for k, c in (("first", "ink"), ("left", "orange"), ("right", "orange"))]
    parts[2] = (*parts[2][:2], parts[2][2].replace("line orange", "line orange dash"))
    return (f'<line class="cut" x2="100%" y1="{s.at(93.8)}" y2="{s.at(93.8)}"/>' + curves(parts)
            + f'<line class="grid" x2="100%" y1="{PLOT}%" y2="{PLOT}%"/>'
            + '<text y="10">Language score (WAB-R)</text>'
            + f'<text y="{s.at(80)}" dy="5">80</text><text y="{s.at(60)}" dy="-6">60</text>'
            + f'<text x="100%" y="{s.at(93.8)}" dy="-7" text-anchor="end">Aphasia below 93.8</text>'
            + f'<text class="key ink" x="46%" y="{s.at(88.4)}" text-anchor="end">First stroke</text>'
            + f'<text class="key orange bare" x="100%" y="{s.at(77.8)}" dy="-7" text-anchor="end">Previous left-hemisphere stroke</text>'
            + f'<text class="key orange bare" x="100%" y="{s.at(76.5)}" dy="31" text-anchor="end">Previous right-hemisphere stroke</text>'
            + '<text y="100%" dy="-4">Stroke</text><text x="50%" y="100%" dy="-4" text-anchor="middle">6 months</text>'
            + '<text x="100%" y="100%" dy="-4" text-anchor="end">1 year</text>')


def forecast():
    d = data["forecast"]

    def people(right, wrong, top):
        return "".join(f'<circle class="{"solid" if i < right else "ring"}" cx="{7 + i % 16 * 18}" cy="{top + i // 16 * 18}" r="6"/>'
                       for i in range(right + wrong))

    def row(name, k, y):
        right, wrong = d[k]
        return (f'<text class="ref" y="{y}">{name}</text><text class="key ruby" x="284" y="{y}" text-anchor="end">{right / (right + wrong):.0%} predicted</text>'
                + f'<g class="mark ruby">{people(right, wrong, y + 17)}</g>')
    return ('<text y="10">Will the aphasia resolve within a year?</text>'
            + '<svg overflow="visible"><g>'
            + row("It resolved", "resolved", 46) + row("It did not", "persisted", 130)
            + '<g class="mark ruby"><circle class="solid" cx="8" cy="203" r="6"/><circle class="ring" cx="166" cy="203" r="6"/></g>'
            + '<text x="21" y="208">Predicted correctly</text><text x="179" y="208">Missed</text>'
            + '<text y="234">Best predictors: early severity, lesion size</text></g></svg>')


def film():
    d = data["film"]
    n = len(d["aphasia"]["mean"])
    s = Scale(n - 1, -2.35, 2.1)
    parts = [s.series(range(n), d[k]["mean"], d[k]["lo"], d[k]["hi"], c) for k, c in (("healthy", "blue"), ("aphasia", "ruby"))]
    return (f'<line class="grid" x2="100%" y1="{s.at(0)}" y2="{s.at(0)}"/>' + curves(parts)
            + f'<line class="grid" x2="100%" y1="{PLOT}%" y2="{PLOT}%"/>'
            + f'<text y="{s.at(2)}" dy="5">+2, positive</text><text y="{s.at(-2)}" dy="5">\u22122, negative</text>'
            + f'<text class="film" x="100%" y="{s.at(2)}" dy="5" text-anchor="end">{d["clip"]}</text>'
            + f'<text x="100%" y="{s.at(2)}" dy="1.65em" text-anchor="end">one of eight clips</text>'
            + f'<text class="key ruby" x="100%" y="{s.at(0.62)}" text-anchor="end">People with aphasia</text>'
            + f'<text class="key blue" x="61%" y="{s.at(-1.45)}" dy="5" text-anchor="end">Healthy adults</text>'
            + '<text y="100%" dy="-4">0:00</text>'
            + f'<text x="100%" y="100%" dy="-4" text-anchor="end">{d["seconds"] // 60}:{d["seconds"] % 60:02d}</text>')


def oval(points, middle=None):  # the 68% oval of a two-way normal distribution with these points' spread around their middle
    n = len(points)
    mx, my = middle or (sum(c) / n for c in zip(*points))
    xx, yy, xy = (sum(f(x - mx, y - my) for x, y in points) / (n if middle else n - 1) for f in (lambda a, b: a * a, lambda a, b: b * b, lambda a, b: a * b))
    mid, gap = (xx + yy) / 2, math.hypot((xx - yy) / 2, xy)
    size = math.sqrt(-2 * math.log(1 - 0.68))
    rx, ry = (num(size * math.sqrt(v)) for v in (mid + gap, mid - gap))
    angle = num(math.degrees(math.atan2(2 * xy, xx - yy) / 2))
    return mx, my, f'<ellipse class="oval" rx="{rx}" ry="{ry}" transform="translate({num(mx)} {num(my)}) rotate({angle})"/>'


def retell():
    # Both groups on one map around the same gist, turned so they sit to the right of it.
    # Only distances carry meaning on this kind of map, not directions.
    d, turn, zoom = data["retell"], math.radians(60), 1.15
    gx, gy = d["gist"]

    def spots(k):
        return [(zoom * ((x - gx) * math.cos(turn) - (y - gy) * math.sin(turn)), zoom * ((x - gx) * math.sin(turn) + (y - gy) * math.cos(turn))) for x, y in d[k]]

    def arrow(x0, y0, bx, by, x, y):  # a curve that bends through (bx, by) and stops at (x, y)
        angle = num(math.degrees(math.atan2(y - by, x - bx)))
        return f'<path d="M{num(x0)} {num(y0)}Q{num(bx)} {num(by)} {num(x)} {num(y)}"/><path class="head" transform="translate({num(x)} {num(y)}) rotate({angle})" d="M3 0l-9-5v10z"/>'
    healthy, aphasia = spots("healthy"), spots("aphasia")
    hx, hy, hring = oval(healthy)
    ax, ay, aring = oval(aphasia)
    *_, core = oval(spots("concepts"), (0, 0))
    return ('<text y="10">How close retellings come to the gist</text>'
            + '<svg x="50%" overflow="visible"><g transform="translate(-50 141)">'
            + f'<g class="ink">{core}</g><g class="ruby">{aring}</g><g class="blue">{hring}</g>'
            + '<g class="dots ruby">' + "".join(f'<path d="M{num(x)} {num(y - 3.2)}l3.2 5.5h-6.4z"/>' for x, y in aphasia) + "</g>"
            + '<g class="dots blue">' + "".join(f'<circle cx="{num(x)}" cy="{num(y)}" r="2.4"/>' for x, y in healthy) + "</g>"
            + f'<g class="reach ruby">{arrow(3, -8, ax * 0.5, ay - 52, ax - 4, ay - 13)}</g>'
            + f'<g class="reach blue">{arrow(8, 0.5, hx / 2, hy / 2, hx - 11, hy - 0.6)}</g>'
            + f'<g class="center blue"><circle cx="{num(hx)}" cy="{num(hy)}" r="7"/></g>'
            + f'<g class="center ruby"><path d="M{num(ax)} {num(ay - 9)}l9 15.5h-18z"/></g><path class="center ink" d="M0-8l8 8-8 8-8-8z"/>'
            + '<text class="ref" x="-26" y="76" text-anchor="middle">The gist</text>'
            + f'<line class="lead blue" x1="-14" x2="{num(hx - 8)}" y1="-72" y2="{num(hy - 47)}"/>'
            + '<text class="key blue" x="-82" y="-78">Healthy adults</text>'
            + f'<text class="key ruby" x="{num(ax + 10)}" y="-108" text-anchor="middle">People with aphasia</text>'
            + "</g></svg>")


def words():
    left, mid, right = 90, 500, 910
    spanish, english = ((40, "apio"), (80, "repollo")), ((40, "celery"), (80, "cabbage"))
    shared = ((29, "vegetable"), (51, "green"), (73, "crunchy"), (95, "nutritious"))

    def link(x, y, m):  # flat where it reaches the meaning, so the line stays clear of the label there
        a, b = (num(x + (mid - x) * share) for share in (0.45, 0.35))
        return f"M{x} {y * 10}C{a} {y * 10} {b} {m * 10} {mid} {m * 10}"
    links = ""
    for (es, _), (en, _), pair in reversed(tuple(zip(spanish, english, ("one", "two")))):
        links += f'<path class="purple {pair}" d="{"".join(link(left, es, m) for m, _ in shared)}"/>'
        links += f'<path class="gold {pair} may" d="{"".join(link(right, en, m) for m, _ in shared)}"/>'

    def column(x, words, r, cls, label, dy):
        return "".join(f'<circle class="{cls}" cx="{num(x / 10)}%" cy="{y}%" r="{r}"/><text {label} y="{y}%" dy="{dy}">{w}</text>' for y, w in words)
    return ('<text y="10">Practiced</text><text y="10" dy="1.3em">in Spanish</text>'
            + '<text x="50%" y="10" text-anchor="middle">Shared</text><text x="50%" y="10" dy="1.3em" text-anchor="middle">meaning</text>'
            + '<text x="100%" y="10" text-anchor="end">Can improve</text><text x="100%" y="10" dy="1.3em" text-anchor="end">in English</text>'
            + '<g class="web">' + stretch(links, 100)
            + column(mid, shared, 4, "mean", 'x="50%" text-anchor="middle"', -9)
            + column(left, spanish, 6, "full purple", 'class="key purple"', -12)
            + column(right, english, 6, "ring gold", 'class="key gold" x="100%" text-anchor="end"', -12) + "</g>")


def response():
    # Each person's score in the untreated language, how far it moved the prediction, and their cognition as the fill.
    d = data["response"]["people"]
    low, high = min(c for *_, c in d), max(c for *_, c in d)
    s = Scale(1, -0.62, 1.02, 82)
    dots = "".join(f'<circle class="level" cx="{num(3 + 94 * x)}%" cy="{s.at(y)}" r="4.5" fill-opacity="{num((c - low) / (high - low))}"/>'
                   for x, y, c in d)
    return ('<text y="10">Who improves in the other language too?</text>'
            + f'<line class="grid" x2="100%" y1="{s.at(-0.62)}" y2="{s.at(-0.62)}"/><line class="cut" x2="100%" y1="{s.at(0)}" y2="{s.at(0)}"/>'
            + f'<text class="ref" y="{s.at(0)}" dy="-9">More likely</text><text class="ref" y="{s.at(-0.62)}" dy="-7">Less likely</text>'
            + '<g class="ruby">' + dots
            + '<circle class="level" cx="5" cy="35" r="4.5"/><circle class="level" cx="5" cy="55" r="4.5" fill-opacity="0"/></g>'
            + '<text x="16" y="40">Better cognition</text><text x="16" y="60">Poorer cognition</text>'
            + f'<text y="{s.at(-0.62)}" dy="19">Severe</text><text x="100%" y="{s.at(-0.62)}" dy="19" text-anchor="end">Mild</text>'
            + '<text x="50%" y="100%" dy="-4" text-anchor="middle">Aphasia in the other language</text>')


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


def score():
    s = Scale(1, 0, 78, 82)  # percent; the room above 60 holds the title
    out = '<text y="10">Predicted likelihood of</text><text y="10" dy="1.3em">communication difficulties after stroke</text>'
    for v in (0, 20, 40, 60):
        out += f'<line class="grid" x1="44" x2="100%" y1="{s.at(v)}" y2="{s.at(v)}"/><text x="36" y="{s.at(v)}" dy="5" text-anchor="end">{v}%</text>'
    for i, (mid, lo, hi) in enumerate(data["score"]["percent"]):
        x = f"{num(18 + 15 * i)}%"
        side = 'dx="-9" text-anchor="end"' if i == 5 else 'dx="9"'
        out += (f'<line class="span orange" x1="{x}" x2="{x}" y1="{s.at(lo)}" y2="{s.at(hi)}"/>'
                + f'<g class="dots orange solid"><circle cx="{x}" cy="{s.at(mid)}" r="5"/></g>'
                + f'<text class="key orange" x="{x}" y="{s.at(mid)}" {side} dy="5">{mid:.0f}%</text>'
                + f'<text x="{x}" y="{s.at(0)}" dy="19" text-anchor="middle">{i}</text>')
    return out + '<text x="55.5%" y="100%" dy="-4" text-anchor="middle">Cumulative SDOH score</text>'


def main():
    html = page.read_text(encoding="utf-8")
    for draw in (recovery, forecast, film, retell, words, response, city, score):
        name = draw.__name__
        html, hits = re.subn(rf"(<!-- {name} -->).*?(<!-- /{name} -->)", lambda m: m.group(1) + draw() + m.group(2), html, flags=re.S)
        assert hits == 1, name
    page.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
