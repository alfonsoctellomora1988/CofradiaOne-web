#!/usr/bin/env python3
"""Regenerate page CSS from the canonical stylesheet, preserving cascade."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[1]
PAGES = dict(index="", solucion="solution-page", funcionalidades="functionality-page", planes="planes-page", nosotros="nosotros-page", recursos="recursos-page", contacto="contacto-page", legal="")
KNOWN = set(PAGES.values()) - {""}
def rules(src):
    start = depth = 0
    quote = ""
    escaped = False
    for i, c in enumerate(src):
        if escaped:
            escaped = False
            continue
        if c == "\\":
            escaped = True
            continue
        if quote:
            if c == quote:
                quote = ""
            continue
        if c in ("'", '"'):
            quote = c
        elif c == "{":
            if depth == 0:
                opening = i
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                yield src[start:opening].strip(), src[opening+1:i]
                start = i+1
    if depth or src[start:].strip():
        raise ValueError("Unsupported CSS structure")
def filtered(src, active):
    output = []
    for selector, body in rules(src):
        if re.match(r"^@(media|supports)\b", selector):
            body = filtered(body, active)
            if not body:
                continue
        elif not selector.startswith("@"):
            if all(any(k != active and p.strip().startswith("." + k + " ") for k in KNOWN) for p in selector.split(",")):
                continue
        output.append(selector + "{" + body + "}")
    return "\n".join(output)
def main():
    assets = ROOT / "assets"
    source = (assets / "site.css").read_text(encoding="utf-8")
    compact = "\n".join(line.strip() for line in re.sub(r"/\*[\s\S]*?\*/", "", source).splitlines() if line.strip())
    (assets / "site.min.css").write_text(compact, encoding="utf-8")
    for page, active in PAGES.items():
        css = filtered(compact, active)
        (assets / f"site-{page}.min.css").write_text(css, encoding="utf-8")
        print(page, len(css.encode("utf-8")), "bytes")
if __name__ == "__main__":
    main()
