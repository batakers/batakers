"""Draw the animated SVG cards on this profile. Standard library only.

  python scripts/buat_kartu.py            redraw from scripts/statistik.json
  python scripts/buat_kartu.py --ambil    refresh the GitHub numbers first (needs GITHUB_TOKEN)

Layout, type sizes, colours, and glow motion follow the PurpleGlow template of readme-aura,
Copyright (c) 2026 Yehor Kharchenko, MIT License (see LISENSI-readme-aura.txt).
Text is set in Inter (SIL Open Font License 1.1).
"""
import base64
import json
import os
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
GLYPHS = json.loads((HERE / "huruf.json").read_text(encoding="utf-8"))
USER = "batakers"

# ---------- what the cards say ----------

NAME = "Achmad Faiz Siregar"
LINE, EMOJI = "Building useful things with data, design & code", "\U0001F4BB"
TAGS = ["Python", "SQL", "TypeScript", "Next.js"]
STACK = [("LANGUAGES", "#a78bfa", ["Python", "TypeScript", "JavaScript", "SQL"]),
         ("FRAMEWORKS", "#60a5fa", ["Next.js", "FastAPI", "Streamlit", "pandas"])]


# ---------- text ----------

def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".") if abs(v) >= 0.005 else "0"


def width(s, size, w, ls=0):
    return sum(GLYPHS[w][c][0] for c in s) * size / 1000 + ls * len(s)


def text(s, x, base, size, fill, w, ls=0, opacity=1):
    g, k = GLYPHS[w], size / 1000
    pen, parts = 0, []
    for c in s:
        if g[c][1]:
            parts.append(f'<path transform="translate({f(pen)})" d="{g[c][1]}"/>')
        pen += g[c][0] + ls / k
    return f'<g fill="{fill}" fill-opacity="{opacity}" transform="translate({f(x)} {f(base)}) scale({k:.4f})">{"".join(parts)}</g>'


# ---------- glowing card ----------

MOVES = """@keyframes slow{0%,100%{transform:translateX(0);opacity:.8}50%{transform:translateX(350px);opacity:1}}
@keyframes medium{0%,100%{transform:translateX(0);opacity:.7}50%{transform:translateX(-250px);opacity:1}}
@keyframes fast{0%,100%{transform:translateX(0);opacity:.9}50%{transform:translateX(200px);opacity:.6}}
@keyframes across{0%,100%{transform:translateX(0);opacity:.75}50%{transform:translateX(300px);opacity:1}}
@keyframes diagonal{0%,100%{transform:translate(0,0);opacity:.75}50%{transform:translate(120px,30px);opacity:1}}
@keyframes wave{0%,100%{transform:translateX(0);opacity:.65}33%{transform:translateX(-160px);opacity:.9}66%{transform:translateX(80px);opacity:1}}
@keyframes pulse{0%,100%{transform:scale(1);opacity:.8}50%{transform:scale(1.3);opacity:.4}}
ellipse{transform-box:fill-box;transform-origin:center}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}"""


def card(name, h, label, body, glows):
    defs, lights = [], []
    for i, (cx, cy, rx, ry, stops, move) in enumerate(glows):
        *solid, last = stops
        s = "".join(f'<stop offset="{o}" stop-color="rgb({c})" stop-opacity="{a}"/>' for o, c, a in solid)
        defs.append(f'<radialGradient id="g{i}">{s}<stop offset=".7" stop-color="rgb({last})" stop-opacity="0"/></radialGradient>')
        lights.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#g{i})" style="animation:{move} infinite"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {h}" width="860" height="{h}" role="img" aria-label="{label}"><title>{label}</title>'
           f'<style>{MOVES}</style><defs>{"".join(defs)}<clipPath id="c"><rect width="860" height="{h}" rx="16"/></clipPath></defs>'
           f'<g clip-path="url(#c)"><rect width="860" height="{h}" fill="#08080c"/>{"".join(lights)}{body}</g>'
           f'<rect x=".5" y=".5" width="859" height="{h - 1}" rx="15.5" fill="none" stroke="rgb(110,80,220)" stroke-opacity=".18"/></svg>')
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


def header():
    x = 169
    photo = base64.b64encode((HERE / "foto.jpg").read_bytes()).decode()
    body = ('<defs><linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6622ee"/><stop offset="1" stop-color="#0088ff"/></linearGradient><clipPath id="face"><circle cx="97" cy="101" r="44"/></clipPath></defs>'
            '<circle cx="97" cy="101" r="48" fill="url(#ring)"/>'
            f'<image href="data:image/jpeg;base64,{photo}" x="53" y="57" width="88" height="88" clip-path="url(#face)"/>'
            + text(NAME, x, 82, 38, "#fff", "700", -1)
            + text(LINE, x, 109.6, 15, "rgb(180,165,255)", "400", .3, .8)
            + f'<text x="{f(x + width(LINE, 15, "400", .3) + 5)}" y="109.6" font-size="14" font-family="Apple Color Emoji,Segoe UI Emoji,Noto Color Emoji,sans-serif">{EMOJI}</text>')
    for tag in TAGS:
        w = width(tag, 12, "700") + 26
        body += (f'<rect x="{f(x + .5)}" y="127.7" width="{f(w - 1)}" height="24" rx="12" fill="rgb(80,40,220)" fill-opacity=".18" stroke="rgb(100,70,240)" stroke-opacity=".32"/>'
                 + text(tag, x + 13, 144, 12, "rgb(205,195,255)", "700", 0, .85))
        x += w + 8
    card("header", 200, f"{NAME}. {LINE.replace('&', '&amp;')}. {', '.join(TAGS)}.", body, [
        (180, 230, 260, 190, ((0, "110,20,210", .72), (.4, "90,15,180", .35), "90,15,180"), "slow 8s ease-in-out"),
        (300, 240, 220, 160, ((0, "40,60,255", .6), (.45, "30,50,200", .25), "30,50,200"), "medium 12s ease-in-out"),
        (420, 240, 180, 140, ((0, "0,130,255", .45), (.5, "0,100,220", .18), "0,100,220"), "fast 9s ease-in-out"),
        (550, 250, 150, 120, ((0, "0,190,230", .32), "0,190,230"), "slow 11s ease-in-out reverse"),
        (750, 250, 130, 110, ((0, "90,30,200", .38), "90,30,200"), "medium 14s ease-in-out reverse"),
        (300, 240, 180, 140, ((0, "160,30,255", .55), (.45, "130,20,220", .22), "130,20,220"), "across 10s ease-in-out"),
        (490, 230, 220, 170, ((0, "20,60,255", .42), (.5, "10,40,200", .16), "10,40,200"), "wave 13s ease-in-out"),
        (590, 250, 150, 130, ((0, "0,170,255", .4), (.5, "0,130,220", .15), "0,130,220"), "pulse 7s ease-in-out")])


def numbers(s):
    items = [("REPOS", str(s["repos"]), "#a78bfa"), ("PULL REQUESTS", str(s["prs"]), "#60a5fa"), ("COMMITS", str(s["commits"]), "#f59e0b")]
    need = [max(width(v, 30, "700"), width(n, 11, "700", 1.5)) + 16 + (i < 2) for i, (n, v, _) in enumerate(items)]
    spare, x, body = (858 - sum(need)) / 3, 1, ""
    for i, (n, v, col) in enumerate(items):
        w = need[i] + spare
        cx = x + (w - (i < 2)) / 2
        body += text(v, cx - width(v, 30, "700") / 2, 72, 30, col, "700") + text(n, cx - width(n, 11, "700", 1.5) / 2, 92, 11, "rgb(200,195,225)", "700", 1.5, .45)
        x += w
        if i < 2:
            body += f'<path d="M{f(x - .5)} 30.8V109.2" stroke="#fff" stroke-opacity=".06"/>'
    card("angka", 140, ", ".join(f"{v} {n.lower()}" for n, v, _ in items), body, [
        (710, 150, 210, 150, ((0, "110,20,210", .65), (.45, "80,15,170", .28), "80,15,170"), "slow 8s ease-in-out"),
        (550, 140, 190, 140, ((0, "40,70,255", .55), (.45, "20,50,200", .22), "20,50,200"), "medium 12s ease-in-out"),
        (400, 130, 170, 130, ((0, "0,140,255", .42), "0,140,255"), "fast 9s ease-in-out"),
        (250, 140, 150, 120, ((0, "0,195,235", .3), "0,195,235"), "diagonal 10s ease-in-out"),
        (100, 150, 130, 110, ((0, "100,30,210", .4), "100,30,210"), "wave 14s ease-in-out")])


def stack():
    body = text("TECH STACK", 33, 29.2, 10, "rgb(155,140,210)", "700", 3, .5)
    for i, (title, col, items) in enumerate(STACK):
        y, x = 45.4 + i * 39, 33 + 96
        body += text(title, 33, y + 16.2, 10, col, "700", 1)
        for item in items:
            w = width(item, 12, "700") + 28
            body += (f'<rect x="{f(x + .5)}" y="{f(y + .5)}" width="{f(w - 1)}" height="24" rx="5.5" fill="{col}" fill-opacity=".082" stroke="{col}" stroke-opacity=".208"/>'
                     + text(item, x + 14, y + 16.8, 12, "rgb(225,220,255)", "700", 0, .85))
            x += w + 7
    card("stack", 168, "Tech stack. " + " ".join(f"{t.capitalize()}: {', '.join(i)}." for t, _, i in STACK), body, [
        (170, 168, 260, 170, ((0, "115,20,215", .68), (.42, "85,15,175", .3), "85,15,175"), "slow 9s ease-in-out"),
        (320, 178, 220, 140, ((0, "55,55,255", .55), (.45, "35,45,210", .22), "35,45,210"), "medium 12s ease-in-out"),
        (460, 178, 190, 130, ((0, "0,130,255", .42), (.5, "0,100,220", .16), "0,100,220"), "fast 8s ease-in-out"),
        (590, 188, 160, 110, ((0, "0,185,240", .32), "0,185,240"), "diagonal 11s ease-in-out reverse"),
        (750, 188, 140, 100, ((0, "100,25,205", .42), "100,25,205"), "wave 14s ease-in-out reverse"),
        (420, 138, 100, 80, ((0, "60,80,255", .35), "60,80,255"), "pulse 6s ease-in-out")])


# ---------- contact buttons ----------

def button(name, title, w, icon, cols):
    tw = width(title, 13, "700")
    x = (w - 18 - 5 - tw) / 2
    a, b, c = cols
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 44" width="{w}" height="44" role="img" aria-label="{title}"><title>{title}</title>'
           f'<defs><linearGradient id="b" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset=".3" stop-color="#000"/><stop offset=".6" stop-color="{b}"/>'
           f'<stop offset=".8" stop-color="#000"/><stop offset="1" stop-color="{c}"/><animateTransform attributeName="gradientTransform" type="rotate" from="0 .5 .5" to="360 .5 .5" dur="8s" repeatCount="indefinite"/></linearGradient></defs>'
           f'<rect width="{w}" height="44" rx="22" fill="#000"/><rect x="1.25" y="1.25" width="{w - 2.5}" height="41.5" rx="20.75" fill="none" stroke="url(#b)" stroke-width="2"/>'
           f'<rect x=".25" y=".25" width="{w - .5}" height="43.5" rx="21.75" fill="none" stroke="#aaa" stroke-width=".5"/>'
           f'<g transform="translate({f(x)} 13)">{icon}</g>{text(title, x + 23, 26.7, 13, "#f5f5f5", "700")}</svg>')
    (OUT / f"tombol-{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


def buttons():
    linked = ('<rect width="18" height="18" rx="2.5" fill="#0a66c2"/><g fill="#fff"><circle cx="4.9" cy="4.9" r="1.55"/><rect x="3.6" y="7.2" width="2.6" height="7.7"/>'
              '<path d="M7.9 7.2h2.5v1.1c.5-.8 1.4-1.3 2.5-1.3 2 0 2.7 1.3 2.7 3.4v4.5H13v-4c0-1-.3-1.7-1.2-1.7-1 0-1.3.7-1.3 1.7v4H7.9z"/></g>')
    insta = ('<defs><linearGradient id="i" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#fdc468"/><stop offset=".45" stop-color="#e1306c"/><stop offset="1" stop-color="#833ab4"/></linearGradient></defs>'
             '<rect width="18" height="18" rx="5" fill="url(#i)"/><g fill="none" stroke="#fff" stroke-width="1.5"><rect x="3.4" y="3.4" width="11.2" height="11.2" rx="3.4"/><circle cx="9" cy="9" r="2.7"/></g><circle cx="12.3" cy="5.7" r=".85" fill="#fff"/>')
    button("linkedin", "LinkedIn", 120, linked, ("#b57af9", "#9d6bf0", "#c89dfb"))
    button("instagram", "Instagram", 130, insta, ("#f472b6", "#fb7eb8", "#f06aae"))


# ---------- live numbers ----------

def fetch_numbers():
    """All-time totals, added up year by year because GitHub only answers for one year at a time."""
    from datetime import date
    years = " ".join(f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z"){{totalCommitContributions totalPullRequestContributions}}'
                     for y in range(2023, date.today().year + 1))
    q = f'{{user(login:"{USER}"){{repositories(privacy:PUBLIC,ownerAffiliations:OWNER){{totalCount}} {years}}}}}'
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(),
                                 {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-cards"})
    with urllib.request.urlopen(req, timeout=30) as r:
        u = json.load(r)["data"]["user"]
    per_year = [v for k, v in u.items() if k.startswith("y")]
    return dict(repos=u["repositories"]["totalCount"], prs=sum(y["totalPullRequestContributions"] for y in per_year),
                commits=sum(y["totalCommitContributions"] for y in per_year))


if __name__ == "__main__":
    store = HERE / "statistik.json"
    if "--ambil" in sys.argv:
        store.write_text(json.dumps(fetch_numbers()) + "\n", encoding="utf-8", newline="\n")
    OUT.mkdir(exist_ok=True)
    header()
    numbers(json.loads(store.read_text(encoding="utf-8")))
    stack()
    buttons()
    for p in sorted(OUT.glob("*.svg")):
        print(f"{p.stat().st_size // 1024:4d} KB  {p.name}")
