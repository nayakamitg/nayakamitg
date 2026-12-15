"""Colour theme and the hire-me section for the whole profile.

Rebuilds README + panels with the github-profile-alive builder, recolours the panels and
scripts/city.py + scripts/fish.py so the daily city and fish match, and adds the recruiter
panel + contact buttons from "hire" in profile.json. The theme name is "theme" in profile.json.

Usage (from the repo root): python scripts/theme.py [path/to/github-profile-alive]
"""
import importlib.util
import json
import os
import pathlib
import sys
import tempfile

THEMES = {
    # deep indigo night, cyan + lilac highlights, pink and amber sparks
    "aurora": dict(bg=("#24175a", "#120d33", "#08061a"), accent="#5ef1ff", accent2="#c08bff",
                   c1="#ff6fb5", c2="#a07bff", c3="#ffc857", glow="#3456ff",
                   text="#dcd9f7", muted="#a6a1d6", dim="#706aa3", ink="#0a0720",
                   sky=("#2b1b66", "#110d33", "#05040f"), hue=(180, 150),
                   tank=("#211a5e", "#110e36", "#070a1f"), food="#a9f3ff"),
    # synthwave: plum night, hot pink + orange
    "synthwave": dict(bg=("#36104f", "#1a0733", "#0b0318"), accent="#ff5fa8", accent2="#ffb35c",
                      c1="#ffb35c", c2="#8f6bff", c3="#45e3ff", glow="#c2185b",
                      text="#f3dcef", muted="#c29fcf", dim="#82648f", ink="#1a0520",
                      sky=("#43125c", "#1a0733", "#070210"), hue=(290, 120),
                      tank=("#3a1157", "#1b0836", "#0b0318"), food="#ffd6ef"),
    # ocean: deep sea blue, mint + sky blue, coral sparks
    "ocean": dict(bg=("#0d3157", "#081d3a", "#030c1b"), accent="#3dfcc4", accent2="#4cc9f0",
                  c1="#4cc9f0", c2="#7b8cff", c3="#ff8f6b", glow="#0077b6",
                  text="#d3e6f5", muted="#8fb2cf", dim="#5d7b96", ink="#04161c",
                  sky=("#103a63", "#081d3a", "#020a14"), hue=(150, 100),
                  tank=("#0f355e", "#081e3b", "#04101f"), food="#c8fff0"),
}

SKILL = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path.home() / ".claude/skills/github-profile-alive"


def edge(p, s, gid="edge"):
    """Border that glows in two colours and slowly travels round the panel."""
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{p}"/>'
            f'<stop offset=".3" stop-color="#ffffff" stop-opacity=".07"/><stop offset=".7" stop-color="#ffffff" stop-opacity=".07"/>'
            f'<stop offset="1" stop-color="{s}"/><animateTransform attributeName="gradientTransform" type="rotate" '
            f'values="0 .5 .5;360 .5 .5" dur="10s" repeatCount="indefinite"/></linearGradient>')


def stars(n, w, h, seed=0):
    return "".join(
        f'<circle cx="{(i * 173 + 41 + seed) % w}" cy="{(i * 89 + 23 + seed) % h}" r="{.8 + (i % 3) * .5}" fill="#ffffff" opacity=".1">'
        f'<animate attributeName="opacity" values=".08;.85;.08" dur="{2.2 + i % 5 * .6:.1f}s" begin="{i % 6 * .5:.1f}s" repeatCount="indefinite"/></circle>'
        for i in range(n))


def swap(text, pairs, where):
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"theme: '{old}' not found in {where}; the builder changed, update scripts/theme.py")
        text = text.replace(old, new)
    return text


def decorate(name, svg, p, s, A):
    """Glowing border (p -> s) and the accent gradient used by chips and buttons."""
    defs = edge(p, s) + f'<linearGradient id="chip" x1="0" x2="1"><stop offset="0" stop-color="{A}"/><stop offset="1" stop-color="{s}"/></linearGradient>'
    svg = svg.replace("<defs>", "<defs>" + defs, 1)
    return swap(svg, [('stroke="#ffffff" stroke-opacity=".12" stroke-width="1.5"/></svg>', 'stroke="url(#edge)" stroke-width="2"/></svg>')], name)


def recolour_panel(name, svg, t, A):
    p, s = A, t["accent2"]
    if name.startswith("project-"):
        p = svg.split('r="120" fill="')[1].split('"')[0]
    svg = decorate(name, svg, p, s, A)
    for old, new in [("#1aa6c4", t["glow"]), ("#9aa0c4", t["muted"]), ("#c9cde6", t["text"]), ("#c9c9d3", t["text"]),
                     ("#b4b4c0", t["text"]), ("#d0d0da", t["text"]), ("#e8e8ef", t["text"]), ('fill="#111"', f'fill="{t["ink"]}"')]:
        svg = svg.replace(old, new)
    if name == "hero.svg":
        svg = swap(svg, [(f'rx="22" fill="{A}"/>', 'rx="22" fill="url(#chip)"/>'), (f'<circle r="26" fill="{A}"/>', '<circle r="26" fill="url(#chip)"/>'),
                         ('fill="url(#dots)"/>', 'fill="url(#dots)"/>' + stars(26, 1200, 400))], name)
    if name == "about.svg":
        svg = swap(svg, [(f'rx="2" fill="{A}"><animate attributeName="width"', 'rx="2" fill="url(#chip)"><animate attributeName="width"')], name)
    if name == "header-work.svg":
        svg = swap(svg, [(f'height="3" fill="{A}" opacity=".7"', 'height="3" fill="url(#chip)"')], name)
    return svg


def appear(inner, begin):
    return (f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{begin:.2f}s" dur=".5s" fill="freeze"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 10" to="0 0" begin="{begin:.2f}s" dur=".5s" fill="freeze"/>{inner}</g>')


def hire_panel(h, t, b):
    """Recruiter panel: open-to-work status, target roles, quick facts, why hire me."""
    W, H = 1200, 452
    A, A2, G, esc = t["accent"], t["accent2"], "#3ddc84", b.esc
    status = h.get("status", "Open to work").upper()
    pw = len(status) * 9.6 + 58
    px = W - 34 - pw
    body = [b.blob(1090, 30, 170, t["c2"], -40, 30, 12), b.blob(140, H, 150, t["glow"], 40, -30, 11),
            f'<defs><linearGradient id="hl" x1="0" x2="1"><stop offset="0" stop-color="#ffffff"/><stop offset=".4" stop-color="#ffffff"/>'
            f'<stop offset=".5" stop-color="{A}"><animate attributeName="offset" values="-.2;1.2" dur="5s" repeatCount="indefinite"/></stop>'
            f'<stop offset=".6" stop-color="#ffffff"><animate attributeName="offset" values="-.1;1.3" dur="5s" repeatCount="indefinite"/></stop>'
            f'<stop offset="1" stop-color="#ffffff"/></linearGradient></defs>',
            f'<rect x="{px}" y="20" width="{pw}" height="36" rx="18" fill="{G}" fill-opacity=".12" stroke="{G}" stroke-opacity=".6"/>'
            f'<circle cx="{px + 22}" cy="38" r="5" fill="{G}"><animate attributeName="r" values="5;8;5" dur="1.6s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="1;.5;1" dur="1.6s" repeatCount="indefinite"/></circle>'
            f'<text x="{px + 38}" y="43" {b.MONO} font-size="14" letter-spacing="1" fill="{G}">{esc(status)}</text>',
            f'<text x="34" y="108" class="sg" font-size="{b.fit(h["headline"], 46, 1000, .55)}" letter-spacing="-1" fill="url(#hl)">{esc(h["headline"])}</text>']
    roles = f' <tspan fill="{t["muted"]}">/</tspan> '.join(
        f'<tspan class="sg5" fill="{c}">{esc(r)}</tspan>' for r, c in zip(h["roles"], [A, A2, t["c1"]]))
    body.append(f'<text x="34" y="148" class="in" font-size="21" fill="{t["text"]}">{esc(h.get("sub", ""))} {roles}</text>')
    tw, y0, th = (W - 68 - 48) / 4, 176, 88
    for i, (label, val) in enumerate(h["facts"][:4]):
        x = 34 + i * (tw + 16)
        body.append(appear(
            f'<rect x="{x:.1f}" y="{y0}" width="{tw:.1f}" height="{th}" rx="14" fill="#ffffff" fill-opacity=".05" stroke="#ffffff" stroke-opacity=".12"/>'
            f'<rect x="{x:.1f}" y="{y0 + 20}" width="4" height="{th - 40}" rx="2" fill="{[A, t["c1"], t["c2"], t["c3"]][i]}"/>'
            f'<text x="{x + 20:.1f}" y="{y0 + 32}" {b.MONO} font-size="14" fill="{t["muted"]}">{esc(label)}</text>'
            f'<text x="{x + 20:.1f}" y="{y0 + 66}" class="sg" font-size="{b.fit(val, 25, tw - 36, .56)}" fill="#ffffff">{esc(val)}</text>', .3 + i * .12))
    body.append(f'<text x="34" y="310" {b.MONO} font-size="14" fill="{A}">// why hire me</text>')
    for i, line in enumerate(h["why"][:3]):
        y = 348 + i * 38
        body.append(appear(
            f'<circle cx="46" cy="{y - 6}" r="11" fill="url(#chip)"/>'
            f'<path d="M40.5 {y - 6} l4 4 l7.5 -8" fill="none" stroke="{t["ink"]}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<text x="68" y="{y}" class="in" font-size="{b.fit(line, 19, 1090, .5)}" fill="{t["text"]}">{esc(line)}</text>', 1.0 + i * .2))
    label = f'{h.get("status", "")}. {h["headline"]} {h.get("sub", "")} {" / ".join(h["roles"])}. ' + \
            ". ".join(f"{k}: {v}" for k, v in h["facts"]) + ". " + " ".join(h["why"])
    svg = b.panel(W, H, "~/hire-me", "".join(body), label, A)
    return decorate("hire.svg", svg, A, A2, A), label


def contact_button(c, primary, t, b):
    """Big click target for recruiters. The first one is filled with the accent gradient."""
    W, H = 590, 100
    A, ink, esc = t["accent"], t["ink"], b.esc
    col = ink if primary else {"email": A, "resume": t["c1"], "linkedin": "#4ea3ff", "website": A}.get(c["kind"], A)
    if c["kind"] == "email":
        ic = (f'<rect x="-14" y="-10" width="28" height="20" rx="4" fill="none" stroke="{col}" stroke-width="2.4"/>'
              f'<path d="M-13 -8 L0 2 L13 -8" fill="none" stroke="{col}" stroke-width="2.4" stroke-linejoin="round"/>')
    elif c["kind"] == "resume":
        ic = (f'<path d="M-10 -14 H5 L11 -8 V14 H-10 Z" fill="none" stroke="{col}" stroke-width="2.4" stroke-linejoin="round"/>'
              f'<path d="M5 -14 V-8 H11" fill="none" stroke="{col}" stroke-width="2"/>'
              f'<path d="M-5 -1 H6 M-5 5 H6 M-5 11 H2" stroke="{col}" stroke-width="2" stroke-linecap="round"/>')
    else:
        ic = b.icon(c["kind"], col)
    fg, sub = (ink, ink) if primary else ("#ffffff", t["muted"])
    body = ""
    if primary:
        body += (f'<rect width="{W}" height="{H}" fill="url(#chip)"/>'
                 f'<rect x="-160" y="0" width="90" height="{H}" fill="#ffffff" opacity=".28" transform="skewX(-20)">'
                 f'<animate attributeName="x" values="-160;{W + 160}" dur="3.5s" repeatCount="indefinite"/></rect>')
    body += (f'<circle cx="58" cy="{H / 2}" r="30" fill="{col}" fill-opacity="{.12 if primary else .14}">'
             f'<animate attributeName="r" values="27;32;27" dur="2.4s" repeatCount="indefinite"/></circle>'
             f'<g transform="translate(58 {H / 2})">{ic}</g>'
             f'<text x="106" y="40" class="in" font-size="15" fill="{sub}" opacity="{.75 if primary else 1}">{esc(c["label"])}</text>'
             f'<text x="106" y="72" class="sg" font-size="{b.fit(c["handle"], 25, 400, .56)}" fill="{fg}">{esc(c["handle"])}</text>'
             f'<text x="{W - 30}" y="{H / 2 + 8}" {b.MONO} font-size="22" fill="{col}" text-anchor="end">-&gt;'
             f'<animateTransform attributeName="transform" type="translate" values="0 0;6 0;0 0" dur="1.4s" repeatCount="indefinite"/></text>')
    svg = b.panel(W, H, "", body, f'{c["label"]}: {c["handle"]}', A)
    return decorate("contact", svg, col if not primary else A, t["accent2"], A)


def add_hire(out, p, t, b):
    h = p.get("hire")
    if not h:
        return
    svg, label = hire_panel(h, t, b)
    (out / "assets/hire.svg").write_text(svg, encoding="utf-8")
    links = []
    for i, c in enumerate(h.get("contacts", [])[:4]):
        (out / f"assets/contact-{i + 1}.svg").write_text(contact_button(c, i == 0, t, b), encoding="utf-8")
        links.append(f'  <a href="{b.esc(c["url"])}"><img src="assets/contact-{i + 1}.svg" width="49%" alt="{b.esc(c["label"])}: {b.esc(c["handle"])}"></a>')
    block = f'<p align="center">\n  <img src="assets/hire.svg" width="100%" alt="{b.esc(label)}">\n</p>'
    if links:
        block += '\n\n<p align="center">\n' + "\n".join(links) + "\n</p>"
    readme = out / "README.md"
    md = readme.read_text(encoding="utf-8")
    at = md.index("</p>", md.index("assets/about.svg")) + 4
    readme.write_text(md[:at] + "\n\n" + block + md[at:], encoding="utf-8")


def hexrgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def recolour_scripts(out, t):
    city = out / "scripts/city.py"
    src = city.read_text(encoding="utf-8")
    src = swap(src, [
        ('stop-color="#1a1f48"', f'stop-color="{t["sky"][0]}"'), ('stop-color="#0a0b1f"', f'stop-color="{t["sky"][1]}"'),
        ('stop-color="#03030a"', f'stop-color="{t["sky"][2]}"'),
        ("hue = (110 - c / max(n - 1, 1) * 260) % 360", f"hue = ({t['hue'][0]} + c / max(n - 1, 1) * {t['hue'][1]}) % 360"),
        ("        ly = py - 62\n", "        ly = py - 62\n        if ly < 150 and lx < 540:  # keep the best-day label clear of the headline\n            lx, left = 540, False\n"),
        ('fill="#0f0f16"', f'fill="{t["bg"][2]}"'), ("#a9adc6", t["muted"]), ("#6d7190", t["dim"]), ("#e8e8ef", t["text"]),
        ("'<defs><radialGradient id=\"sky\"", f"'<defs>{edge(t['accent'], t['accent2'])}<radialGradient id=\"sky\""),
        ('o.append("</svg>")', "o.append('<rect x=\".75\" y=\".75\" width=\"1198.5\" height=\"718.5\" rx=\"18\" fill=\"none\" stroke=\"url(#edge)\" stroke-width=\"2\"/></svg>')"),
    ], "scripts/city.py")
    city.write_text(src, encoding="utf-8")

    fish = out / "scripts/fish.py"
    src = fish.read_text(encoding="utf-8")
    src = swap(src, [
        ('stop-color="#121a46"', f'stop-color="{t["tank"][0]}"'), ('stop-color="#0a1230"', f'stop-color="{t["tank"][1]}"'),
        ('stop-color="#05141c"', f'stop-color="{t["tank"][2]}"'), ("base = (11, 18, 48)", f"base = {hexrgb(t['tank'][1])}"),
        ("#9fe8ff", t["food"]), ("#8f9bc4", t["muted"]), ("#5d6890", t["dim"]),
        ("'<defs><linearGradient id=\"tank\"", f"'<defs>{edge(t['accent'], t['accent2'])}<linearGradient id=\"tank\""),
        ('stroke="#ffffff" stroke-opacity=".12" stroke-width="1.5"/></svg>', 'stroke="url(#edge)" stroke-width="2"/></svg>'),
    ], "scripts/fish.py")
    fish.write_text(src, encoding="utf-8")


def main():
    out = pathlib.Path.cwd()
    p = json.loads((out / "profile.json").read_text(encoding="utf-8"))
    t = THEMES[p.get("theme", "aurora")]
    p["accent"] = A = t["accent"]

    spec = importlib.util.spec_from_file_location("profile_build", SKILL / "build.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    b.BG = (f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg"][0]}"/>'
            f'<stop offset=".55" stop-color="{t["bg"][1]}"/><stop offset="1" stop-color="{t["bg"][2]}"/></linearGradient>')
    b.CYAN, b.VIOLET, b.ORANGE = t["c1"], t["c2"], t["c3"]
    b.LINK_COLORS.update(website=A, guides=t["c1"])

    for old in (out / "assets").glob("*.svg"):  # every panel is rebuilt below
        old.unlink()
    with tempfile.TemporaryDirectory() as tmp:
        cfg = pathlib.Path(tmp) / "profile.json"
        cfg.write_text(json.dumps(p), encoding="utf-8")
        sys.argv = ["build.py", str(cfg), str(out)]
        b.main()

    for f in sorted((out / "assets").glob("*.svg")):
        f.write_text(recolour_panel(f.name, f.read_text(encoding="utf-8"), t, A), encoding="utf-8")
    add_hire(out, p, t, b)
    recolour_scripts(out, t)
    print(f"theme '{p.get('theme', 'aurora')}' applied")


if __name__ == "__main__":
    os.environ.setdefault("PYTHONUTF8", "1")
    main()
