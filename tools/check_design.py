#!/usr/bin/env python3
"""Fail if assets/site.css or a page breaks a (checked) rule in DESIGN.md."""
import hashlib
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
css = (root / "assets/site.css").read_text(encoding="utf-8")
version = hashlib.sha256(css.encode()).hexdigest()[:8]
css = re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group()), css, flags=re.S)
tokens_end = css.index("}", css.index(":root"))
errors = []


def flag(pos, message):
    errors.append(f"assets/site.css:{css.count(chr(10), 0, pos) + 1}: {message}")


def values(prop):
    for m in re.finditer(rf"(?<![\w-]){prop}\s*:\s*([^;}}]+)", css):
        if m.start() > tokens_end:
            yield m.start(), m.group(1).strip()


for pos, v in values("font-size"):
    if not re.fullmatch(r"var\(--t-(micro|small|body|lede|name)\)", v):
        flag(pos, f"font-size {v}: use a --t token")
for pos, v in values("font-weight"):
    if v not in {"400", "500", "600"}:
        flag(pos, f"font-weight {v}: use 400, 500 or 600")
for pos, v in values("line-height"):
    if v not in {"var(--lead)", "var(--lead-tight)", "0"}:
        flag(pos, f"line-height {v}: use --lead or --lead-tight")
for pos, v in values(r"(?:margin|padding|gap|row-gap|column-gap)(?:-[a-z-]+)?"):
    if re.search(r"\d(?:rem|em)\b", re.sub(r"var\([^)]*\)", "", v)):
        flag(pos, f"spacing {v}: use a --space token")
for pos, v in values("transition"):
    if v != "none" and re.search(r"\d+m?s", v):
        flag(pos, f"transition {v}: use --move")
for pos, v in values("outline"):
    if "accent" in v and v != "2px solid var(--accent)":
        flag(pos, f"focus outline {v}: use 2px solid var(--accent)")
for m in re.finditer(r"\((?:min|max)-width:\s*([\d.]+)rem\)", css):
    if m.group(1) not in {"35.99", "36", "48", "59.99", "60", "68"}:
        flag(m.start(), f"breakpoint {m.group(1)}rem: use 36, 48, 60 or 68")
for m in re.finditer(r"#[0-9a-fA-F]{3,8}\b(?=\s*[;,)])|\b(?:rgba?|hsla?|oklch)\(", css):
    if m.start() > tokens_end:
        flag(m.start(), "raw colour: add a token")

for page in ("index.html", "404.html"):
    html = (root / page).read_text(encoding="utf-8")
    if re.search(r"<style|\sstyle=", html):
        errors.append(f"{page}: styles belong in assets/site.css")
    # the version makes a returning browser fetch new styles along with a new page
    if f'href="/assets/site.css?v={version}"' not in html:
        errors.append(f"{page}: link the styles as /assets/site.css?v={version}")

print("\n".join(errors) or "Design check passed.")
sys.exit(bool(errors))
