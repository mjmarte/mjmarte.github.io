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
             for k, c in (("first", "ruby"), ("left", "orange"), ("right", "orange"))]
    parts[2] = (*parts[2][:2], parts[2][2].replace("line orange", "line orange dash"))
    return (f'<line class="cut" x2="100%" y1="{s.at(93.8)}" y2="{s.at(93.8)}"/>' + curves(parts)
            + f'<line class="grid" x2="100%" y1="{PLOT}%" y2="{PLOT}%"/>'
            + '<text y="10">Language score (WAB-R)</text>'
            + f'<text y="{s.at(80)}" dy="5">80</text><text y="{s.at(60)}" dy="-6">60</text>'
            + f'<text x="100%" y="{s.at(93.8)}" dy="-7" text-anchor="end">Aphasia below 93.8</text>'
            + f'<text class="key ruby" x="46%" y="{s.at(88.4)}" text-anchor="end">First stroke</text>'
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
        return (f'<text class="ref" y="{y}">{name}</text><text class="key ruby" x="284" y="{y}" text-anchor="end">{right / (right + wrong):.0%} foreseen</text>'
                + f'<g class="mark ruby">{people(right, wrong, y + 17)}</g>')
    return ('<text y="10">Will the aphasia resolve within a year?</text>'
            + '<svg overflow="visible"><g>'
            + row("It resolved", "resolved", 46) + row("It did not", "persisted", 130)
            + '<g class="mark ruby"><circle class="solid" cx="8" cy="203" r="6"/><circle class="ring" cx="166" cy="203" r="6"/></g>'
            + '<text x="21" y="208">Predicted correctly</text><text x="179" y="208">Missed</text>'
            + '<text y="234">Best clues: early severity, lesion size</text></g></svg>')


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
    # turned so the gist sits at the left; only distances carry meaning on this kind of map, not directions
    d, turn, zoom = data["retell"], math.radians(60), 1.2
    gx, gy = d["gist"]

    def spots(k):
        for x, y in d[k]:
            dx, dy = (x - gx) * zoom, (y - gy) * zoom
            yield dx * math.cos(turn) - dy * math.sin(turn), dx * math.sin(turn) + dy * math.cos(turn)
    ovals = dots = centers = ""
    for k, cls in (("aphasia", "ruby"), ("healthy", "blue"), ("concepts", "ink")):
        at = list(spots(k))
        mx, my, ring = oval(at, (0, 0) if k == "concepts" else None)
        ovals += f'<g class="{cls}">{ring}</g>'
        dots += f'<g class="dots {cls}">' + "".join(f'<circle cx="{num(x)}" cy="{num(y)}" r="2.5"/>' for x, y in at) + "</g>"
        shape = {"aphasia": f'<path d="M{num(mx)} {num(my - 11)}l11 19h-22z"/>', "healthy": f'<circle cx="{num(mx)}" cy="{num(my)}" r="9"/>',
                 "concepts": '<path d="M0-10l10 10-10 10-10-10z"/>'}[k]
        centers += f'<g class="center {cls}">{shape}</g>'
    return ('<text y="10">The same clip, in their own words</text>'
            + '<svg x="50%" overflow="visible"><g transform="translate(-138 0)">'
            + f'<g transform="translate(76 128)">{ovals}{dots}{centers}</g>'
            + '<text class="ref" x="-22" y="60">The gist</text>'
            + '<text class="key blue" x="20" y="237">Healthy adults</text>'
            + '<text class="key ruby" x="138" y="237">People with aphasia</text>'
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
    d = data["response"]
    left, zero, wide = 78, 184, 175  # where the dots start, where no effect sits, and pixels per unit of SHAP value
    out = f'<line class="grid" x1="{zero}" x2="{zero}" y1="26" y2="196"/>'
    for i, (k, name) in enumerate((("language", "Language"), ("education", "Education"), ("age", "Age"), ("cognition", "Cognition"))):
        y, placed = 46 + 43 * i, []
        for v, level in d[k]:  # each dot moves up or down just enough to clear its neighbours
            x = zero + v * wide
            dy = next(o for step in range(40) for o in (step, -step) if all((x - a) ** 2 + (o - b) ** 2 >= 30 for a, b in placed))
            placed.append((x, dy))
            out += f'<circle class="level" cx="{num(x)}" cy="{num(y + dy)}" r="3" fill-opacity="{num(level) if level >= 0.05 else 0}"/>'
        out += f'<text class="ref" y="{y + 5}">{name}</text>'
    return ('<text y="10">Who responds to treatment?</text>'
            + '<svg overflow="visible"><g class="ruby">' + out
            + f'<text x="{left}" y="212">Less likely</text><text x="288" y="212" text-anchor="end">More likely</text>'
            + '<circle class="level" cx="84" cy="229" r="4" fill-opacity="0"/><text x="93" y="234">Low</text>'
            + '<circle class="level" cx="247" cy="229" r="4"/><text x="256" y="234">High</text></g></svg>')


def score():
    s = Scale(1, 0, 78, 82)  # percent; the room above 60 holds the title
    out = '<text y="10">Predicted likelihood of</text><text y="10" dy="1.3em">communication difficulties after stroke</text>'
    for v in (0, 20, 40, 60):
        out += f'<line class="grid" x1="44" x2="100%" y1="{s.at(v)}" y2="{s.at(v)}"/><text x="36" y="{s.at(v)}" dy="5" text-anchor="end">{v}%</text>'
    for i, (mid, lo, hi) in enumerate(data["score"]["percent"]):
        x = f"{num(18 + 15 * i)}%"
        side = 'dx="-9" text-anchor="end"' if i == 5 else 'dx="9"'
        out += (f'<line class="span orange" x1="{x}" x2="{x}" y1="{s.at(lo)}" y2="{s.at(hi)}"/>'
                + f'<g class="dots orange solid"><circle cx="{x}" cy="{s.at(mid)}" r="6"/></g>'
                + f'<text class="key orange" x="{x}" y="{s.at(mid)}" {side} dy="5">{mid:.0f}%</text>'
                + f'<text x="{x}" y="{s.at(0)}" dy="19" text-anchor="middle">{i}</text>')
    return out + '<text x="55.5%" y="100%" dy="-4" text-anchor="middle">Cumulative SDOH score</text>'


def main():
    html = page.read_text(encoding="utf-8")
    for draw in (recovery, forecast, film, retell, words, response, score):
        name = draw.__name__
        html, hits = re.subn(rf"(<!-- {name} -->).*?(<!-- /{name} -->)", lambda m: m.group(1) + draw() + m.group(2), html, flags=re.S)
        assert hits == 1, name
    page.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
