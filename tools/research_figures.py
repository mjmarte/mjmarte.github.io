#!/usr/bin/env python3
"""Redraw the two charts in the Research section of index.html from research_figures.json.

Each chart sits between <!-- name --> and <!-- /name --> in the page. Positions are percentages, so
the curves stretch with the column while the labels keep their size.
"""
import json
import pathlib
import re

here = pathlib.Path(__file__).resolve().parent
page = here.parent / "index.html"
data = json.loads((here / "research_figures.json").read_text(encoding="utf-8"))
PLOT = 88  # share of the figure's height given to the curves; the rest holds the time labels


def num(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def path(xs, ys, close=False):
    return "M" + "L".join(f"{num(x)} {num(y)}" for x, y in zip(xs, ys)) + ("Z" if close else "")


class Scale:
    def __init__(self, right, low, high):
        self.right, self.low, self.high = right, low, high

    def x(self, v):
        return v / self.right * 1000

    def y(self, v):
        return (self.high - v) / (self.high - self.low) * 1000

    def at(self, v):  # the same height as a percentage of the whole figure
        return num(self.y(v) / 1000 * PLOT) + "%"

    def series(self, xs, mid, lo, hi, cls):
        px = [self.x(v) for v in xs]
        band = path(px + px[::-1], [self.y(v) for v in hi] + [self.y(v) for v in reversed(lo)], True)
        return cls, f'<path d="{band}"/>', f'<path class="line {cls}" d="{path(px, [self.y(v) for v in mid])}"/>'


def curves(parts):
    # intervals of one colour share a group, so where two overlap the tint does not double
    bands = "".join(f'<g class="band {c}">' + "".join(b for k, b, _ in parts if k == c) + "</g>" for c in ("ref", "key"))
    return (f'<svg width="100%" height="{PLOT}%" viewBox="0 0 1000 1000" preserveAspectRatio="none">'
            + bands + "".join(line for *_, line in parts) + "</svg>")


def recovery():
    d = data["recovery"]
    s = Scale(12, 60, 101)
    parts = [s.series(d["months"], d[k]["fit"], d[k]["lo"], d[k]["hi"], c)
             for k, c in (("first", "ref"), ("left", "key"), ("right", "key"))]
    return (f'<line class="cut" x2="100%" y1="{s.at(93.8)}" y2="{s.at(93.8)}"/>' + curves(parts)
            + f'<line class="grid" x2="100%" y1="{PLOT}%" y2="{PLOT}%"/>'
            + '<text y="10">Language score (WAB-R)</text>'
            + f'<text y="{s.at(80)}" dy="5">80</text><text y="{s.at(60)}" dy="-6">60</text>'
            + f'<text x="100%" y="{s.at(93.8)}" dy="-7" text-anchor="end">Aphasia below 93.8</text>'
            + f'<text class="ref" x="46%" y="{s.at(88.4)}" text-anchor="end">First stroke</text>'
            + f'<text class="key bare" x="100%" y="{s.at(77.8)}" dy="-9" text-anchor="end">Previous left-brain stroke</text>'
            + f'<text class="key bare" x="100%" y="{s.at(76.5)}" dy="31" text-anchor="end">Previous right-brain stroke</text>'
            + '<text y="100%" dy="-4">Stroke</text><text x="50%" y="100%" dy="-4" text-anchor="middle">6 months</text>'
            + '<text x="100%" y="100%" dy="-4" text-anchor="end">1 year</text>')


def film():
    d = data["film"]
    n = len(d["aphasia"]["mean"])
    s = Scale(n - 1, -2.2, 2.1)
    parts = [s.series(range(n), d[k]["mean"], d[k]["lo"], d[k]["hi"], c) for k, c in (("healthy", "ref"), ("aphasia", "key"))]
    return (f'<line class="grid" x2="100%" y1="{s.at(0)}" y2="{s.at(0)}"/>' + curves(parts)
            + f'<text y="{s.at(2)}" dy="5">+2, felt positive</text><text y="{s.at(-2)}" dy="5">\u22122, felt negative</text>'
            + f'<text class="film" x="100%" y="{s.at(2)}" dy="5" text-anchor="end">{d["clip"]}</text>'
            + f'<text x="100%" y="{s.at(2)}" dy="23" text-anchor="end">one of eight clips</text>'
            + f'<text class="key" x="100%" y="{s.at(0.62)}" text-anchor="end">People with aphasia</text>'
            + f'<text class="ref" x="61%" y="{s.at(-1.45)}" dy="5" text-anchor="end">Healthy adults</text>'
            + '<text y="100%" dy="-4">0:00</text>'
            + f'<text x="100%" y="100%" dy="-4" text-anchor="end">{d["seconds"] // 60}:{d["seconds"] % 60:02d}</text>')


def main():
    html = page.read_text(encoding="utf-8")
    for name, inner in (("recovery", recovery()), ("film", film())):
        html, hits = re.subn(rf"(<!-- {name} -->).*?(<!-- /{name} -->)", lambda m: m.group(1) + inner + m.group(2), html, flags=re.S)
        assert hits == 1, name
    page.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
