#!/usr/bin/env python3
"""Generate the static animated SVG assets in ./assets (hero, section banners, divider, footer).

    python scripts/build_assets.py

The committed SVGs are already built; run this only if you edit the art. Dynamic,
data-driven assets (stats dashboard, languages, activity, mission cards) are produced by
scripts/generate_stats.py instead. Needs Python 3.12+.
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lab import *  # noqa: F401,F403

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
ICONS = json.load(open(os.path.join(ROOT, "data", "icons.json"), encoding="utf8"))
TEXT = "#E6EDF3"


def write(name, content):
    path = os.path.join(ASSETS, name)
    with open(path, "w", encoding="utf8") as f:
        f.write(content)
    print(f"wrote {name} ({len(content)/1024:.1f} KB)")


# ------------------------------------------------------------------ tech icons

def lum(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (0, 2, 4))
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255


def brand(slug):
    ic = ICONS[slug]
    c = "#" + ic["hex"]
    if lum(ic["hex"]) < 0.28:        # near-black brand colours vanish on a dark panel
        c = "#F5F5F5"
    return f'<path d="{ic["d"]}" fill="{c}"/>', c


def glyph(kind, c):
    s = f'fill="none" stroke="{c}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"'
    g = {
        "sql": f'<text x="12" y="16" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="800" fill="{c}">SQL</text><ellipse cx="12" cy="5" rx="8" ry="2.6" {s}/>',
        "chroma": f'<path d="M12 2.5L20 7.2V16.8L12 21.5L4 16.8V7.2Z" {s}/><circle cx="12" cy="9" r="1.7" fill="{PURPLE}"/><circle cx="9" cy="14.5" r="1.7" fill="{CYAN}"/><circle cx="15" cy="14.5" r="1.7" fill="{GREEN}"/>',
        "genai": f'<path d="M12 2.5L14 10L21.5 12L14 14L12 21.5L10 14L2.5 12L10 10Z" {s}/><path d="M19 3.5V7M17.3 5.2H20.7" {s}/>',
        "rag": f'<path d="M5 3H14L18 7V12" {s}/><path d="M5 3V21H11" {s}/><path d="M8 9H13M8 13H11" {s}/><circle cx="16" cy="17" r="3.6" {s}/><path d="M18.7 19.7L21.5 22.5" {s}/>',
        "agent": f'<rect x="4" y="8" width="16" height="12" rx="3.5" {s}/><path d="M12 8V4M9.5 4H14.5" {s}/><circle cx="9" cy="14" r="1.3" fill="{c}"/><circle cx="15" cy="14" r="1.3" fill="{c}"/><path d="M2.5 13V16M21.5 13V16" {s}/>',
        "vector": f'<path d="M4 20L20 5" {s}/><path d="M20 5H14.5M20 5V10.5" {s}/><circle cx="4" cy="20" r="1.8" fill="{c}"/><circle cx="14" cy="17" r="1.5" fill="{c}"/><circle cx="7" cy="9" r="1.5" fill="{c}"/>',
        "search": f'<circle cx="10.5" cy="10.5" r="6.5" {s}/><path d="M15.5 15.5L21 21" {s}/><path d="M10.5 7.5V13.5M7.5 10.5H13.5" {s} opacity=".7"/>',
        "tree": f'<path d="M12 21V12M12 12L6 7M12 12L18 7M6 7V3M18 7V3" {s}/><circle cx="6" cy="3.5" r="1.6" fill="{c}"/><circle cx="18" cy="3.5" r="1.6" fill="{c}"/><circle cx="12" cy="21" r="1.6" fill="{c}"/>',
        "bolt": f'<path d="M13 2.5L5 13.5H11L10 21.5L19 10H12.8Z" {s}/>',
    }
    return g[kind]


def chip(x, y, w, h, text, icon, color, delay, sub=None):
    """One animated technology chip. icon = svg markup drawn in a 24x24 box."""
    ty = h / 2 + 5 if not sub else h / 2 + 1
    lab = f'<text x="44" y="{ty}" font-family="{FONT}" font-size="13.5" font-weight="650" fill="{TEXT}">{esc(text)}</text>'
    if sub:
        lab += f'<text x="44" y="{h/2+14}" font-family="{FONT}" font-size="9.5" fill="#8fa3b0">{esc(sub)}</text>'
    return (f'<g transform="translate({x},{y})">'
            f'<rect width="{w}" height="{h}" rx="11" fill="#0f1b26" stroke="{color}" stroke-width="1.6" stroke-opacity=".5">'
            f'{animate("stroke-opacity", ".3;.95;.3", 3.6, f"begin=\"{delay:.2f}s\"")}</rect>'
            f'<g transform="translate(23,{h/2})"><g>{anim_t("scale", "1 1;1.16 1.16;1 1", 3.6, f"begin=\"{delay:.2f}s\" " + spline(2))}'
            f'<g transform="scale(.95) translate(-12,-12)">{icon}</g></g></g>{lab}</g>')


def tech_item(label, key, sub=None, accent=None):
    if key in ICONS:
        icon, c = brand(key)
    else:
        c = accent or CYAN
        icon = glyph(key, c)
    return dict(label=label, icon=icon, color=c, sub=sub)


def panel(x0, y0, groups, cols=4, w=196, h=50, gap=14):
    """groups: [(TITLE, accent, [items])]. Returns (svg, height)."""
    out, y, n = [], y0, 0
    for title, accent, items in groups:
        if len(groups) > 1:
            out.append(label(x0, y + 4, title, 13, accent, ls=2.5))
            out.append(f'<path d="M{x0+len(title)*10+20} {y}H{x0+cols*(w+gap)-gap}" stroke="{accent}" stroke-opacity=".35" stroke-width="1.5" stroke-dasharray="4 6"/>')
            y += 20
        for i, it in enumerate(items):
            cx, cy = x0 + (i % cols) * (w + gap), y + (i // cols) * (h + gap)
            out.append(chip(cx, cy, w, h, it["label"], it["icon"], it["color"], (n % 9) * .35, it["sub"]))
            n += 1
        rows = (len(items) + cols - 1) // cols
        y += rows * (h + gap) + 14
    return "".join(out), y - y0


def title_block(x, y, kicker, title, accent):
    return (label(x, y, kicker, 13, accent, ls=3) +
            f'<text x="{x}" y="{y+40}" font-family="{FONT}" font-size="34" font-weight="800" fill="{WHITE}">{esc(title)}</text>'
            f'<rect x="{x}" y="{y+52}" width="0" height="4" rx="2" fill="{accent}">{animate("width", "0;120;120", 6, "keyTimes=\"0;.2;1\"")}</rect>')


# ------------------------------------------------------------------ hero

def rotator(x, y, items, size, color, each=2.6):
    n, f, out = len(items), .03, []
    for i, t in enumerate(items):
        t0, t1 = i / n, (i + 1) / n
        if i == 0:
            vals, kt = "1;1;0;0", f"0;{t1-f:.3f};{t1:.3f};1"
        elif i == n - 1:
            vals, kt = "0;0;1;1", f"0;{t0:.3f};{t0+f:.3f};1"
        else:
            vals, kt = "0;0;1;1;0;0", f"0;{t0:.3f};{t0+f:.3f};{t1-f:.3f};{t1:.3f};1"
        op = 1 if i == 0 else 0
        out.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="600" fill="{color}" opacity="{op}">{esc(t)}'
                   f'{animate("opacity", vals, each*n, f"keyTimes=\"{kt}\"")}</text>')
    return "".join(out)


def radar(cx, cy, r):
    sweep = (f'<g>{anim_t("rotate", f"0 {cx} {cy};360 {cx} {cy}", 5)}'
             f'<path d="M{cx} {cy}L{cx+r} {cy}A{r} {r} 0 0 0 {cx+r*0.866:.1f} {cy-r*0.5:.1f}Z" fill="{CYAN}" opacity=".22"/>'
             f'<line x1="{cx}" y1="{cy}" x2="{cx+r}" y2="{cy}" stroke="{CYAN}" stroke-width="2"/></g>')
    blips = "".join(
        f'<circle cx="{cx+dx}" cy="{cy+dy}" r="3.5" fill="{c}"><animate attributeName="opacity" values="1;.1;1" dur="5s" begin="{b}s" repeatCount="indefinite"/></circle>'
        for dx, dy, c, b in [(r*.45, -r*.3, GREEN, 0.4), (-r*.5, r*.2, RED, 2.1), (r*.1, r*.55, PURPLE, 3.4)])
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#06141c" stroke="{CYAN}" stroke-opacity=".5" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r*.66:.0f}" fill="none" stroke="{CYAN}" stroke-opacity=".3"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r*.33:.0f}" fill="none" stroke="{CYAN}" stroke-opacity=".3"/>'
            f'<path d="M{cx-r} {cy}H{cx+r}M{cx} {cy-r}V{cy+r}" stroke="{CYAN}" stroke-opacity=".25"/>{sweep}{blips}'
            + ring(cx, cy, r + 14, CYAN, "3 9", 20, 2, True, .6))


def hero():
    w, h = 1200, 460
    titles = ["Full-Stack Developer", "AI & Agentic AI Builder", "FinTech Enthusiast", "Software Engineer", "Industrial Automation Explorer"]
    name_in = ('<animate attributeName="opacity" from="0" to="1" dur="1.2s" begin="0s" fill="freeze"/>'
               '<animateTransform attributeName="transform" type="translate" from="-36 0" to="0 0" dur="1.2s" begin="0s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.2 0.8 0.2 1"/>')
    body = (stage(w, h) + particles(w, h, 46, CYAN, 3) + particles(w, h, 14, WHITE, 9, 1, 2)
            + ring(190, 250, 190, CYAN, "4 14", 40, 1.5, False, .35) + ring(190, 250, 168, PURPLE, "2 12", 28, 1.5, True, .35)
            + lab_floor(w, 424)
            + baymax(190, 424, 1.62, wave=True)
            + bubble(372, 38, 410, 112, ["Hello, I am Baymax, your", "personal developer assistant.", "Welcome to Yash’s laboratory."], tail="side", dur=14)
            + label(836, 62, "// HIRO’S LAB  ·  ACCESS GRANTED", 12, CYAN, ls=3, op=.9)
            + f'<g><text x="408" y="262" font-family="{FONT}" font-size="76" font-weight="800" fill="{WHITE}" letter-spacing="3" filter="url(#glow)">YASH PATIL{name_in}</text></g>'
            + f'<rect x="410" y="282" width="0" height="4" rx="2" fill="{RED}">{animate("width", "0;230;230", 8, "keyTimes=\"0;.12;1\"")}</rect>'
            + f'<rect x="650" y="282" width="0" height="4" rx="2" fill="{CYAN}">{animate("width", "0;90;90", 8, "keyTimes=\"0;.18;1\"")}</rect>'
            + label(410, 318, "COMPUTER ENGINEERING STUDENT  ·  MMIT, PUNE", 15, "#9fb3bf", ls=2.5)
            + f'<text x="410" y="372" font-family="{MONO}" font-size="30" font-weight="700" fill="{CYAN}">&gt;{animate("opacity", "1;0;1", 1.1)}</text>'
            + rotator(446, 372, titles, 30, WHITE)
            + radar(1052, 250, 100)
            + label(1052, 398, "SCANNING FOR BUGS…", 11, CYAN, "middle", ls=3, op=.8)
            + label(40, 438, "SYSTEM STATUS: ONLINE   ·   BAYMAX CARE MODULE v6   ·   PUNE, INDIA", 11, "#5d7684", ls=2.5)
            + corner_brackets(w, h))
    return svg(w, h, body, "Yash Patil — animated Big Hero 6 laboratory banner",
               "Baymax waves hello and says: Hello, I am Baymax, your personal developer assistant. Welcome to Yash’s laboratory. "
               "The name Yash Patil is shown with rotating titles: Full-Stack Developer, AI and Agentic AI Builder, FinTech Enthusiast, Software Engineer, Industrial Automation Explorer.")


def baymax_wave():
    w, h = 400, 440
    body = (stage(w, h) + particles(w, h, 22, CYAN, 5) + ring(200, 250, 150, CYAN, "4 12", 30, 1.5, False, .4)
            + lab_floor(w, 404) + baymax(190, 404, 1.45, wave=True)
            + bubble(236, 22, 150, 64, ["Hello!"], tail="left", size=22, dur=8)
            + corner_brackets(w, h))
    return svg(w, h, body, "Baymax waving", "Animated Baymax waves, blinks and breathes, with a Hello speech bubble.")


def baymax_scanner():
    w, h = 1200, 230
    scan = (f'<g>{animate("opacity", ".0;.9;.0", 4)}<rect x="235" y="0" width="220" height="{h}" fill="url(#vbeam)"/></g>'
            f'<rect x="150" y="0" width="6" height="{h}" fill="{CYAN}" opacity=".7" filter="url(#glow)">{animate("x", "150;470;150", 5, spline(2))}</rect>')
    body = (stage(w, h) + particles(w, h, 26, CYAN, 11) + scan + lab_floor(w, 204)
            + baymax(130, 204, .95, point=(1, -.1), glow=True)
            + pulse_ring(470, 120, 12, 70, CYAN, 3, 0) + pulse_ring(470, 120, 12, 70, CYAN, 3, 1.5)
            + title_block(540, 70, "BAYMAX HEALTHCARE SCANNER", "GitHub Diagnostics", CYAN)
            + label(540, 168, "Scanning repositories, commits, stars and streaks…", 14, "#9fb3bf", mono=False, ls=.5)
            + f'<rect x="540" y="182" width="320" height="6" rx="3" fill="#0b2430"/><rect x="540" y="182" width="0" height="6" rx="3" fill="{CYAN}">{animate("width", "0;320;320", 4, "keyTimes=\"0;.8;1\"")}</rect>'
            + radar(1060, 118, 70) + corner_brackets(w, h))
    return svg(w, h, body, "Baymax healthcare scanner header", "Baymax extends an arm while a cyan scanning beam sweeps, introducing the GitHub diagnostics dashboard.")


def hiro_innovation():
    w = 1200
    ai = [tech_item("Google Gemini", "googlegemini"), tech_item("Generative AI", "genai", accent=PURPLE),
          tech_item("RAG", "rag", "Retrieval-Augmented Generation", CYAN), tech_item("Agentic AI", "agent", accent=GREEN),
          tech_item("Vector Embeddings", "vector", accent=CYAN), tech_item("Semantic Search", "search", accent=PURPLE),
          tech_item("Tree-sitter", "tree", accent=GREEN), tech_item("FastEmbed", "bolt", accent="#FFC400"),
          tech_item("TensorFlow", "tensorflow"), tech_item("OpenCV", "opencv")]
    pn, ph = panel(330, 176, [("ARTIFICIAL INTELLIGENCE", PURPLE, ai)])
    h = 176 + ph + 70
    wave = "".join(
        f'<rect x="{40+i*14}" y="{h-34}" width="8" height="14" rx="2" fill="#222a36" stroke="{CYAN}" stroke-width=".8">'
        f'<animate attributeName="y" values="{h-30};{h-62};{h-30}" dur="2.4s" begin="{i*0.09:.2f}s" repeatCount="indefinite"/></rect>'
        for i in range(80))
    body = (stage(w, h) + particles(w, h, 30, CYAN, 21) + lab_floor(w, h - 52)
            + hiro(150, h - 54, 1.45) + title_block(330, 52, "HIRO HAMADA  //  INNOVATION LAB", "About & AI Workstation", CYAN)
            + label(330, 148, "Neurotransmitter online. Microbots standing by.", 13, "#9fb3bf", mono=False, ls=.5)
            + pn + wave + corner_brackets(w, h))
    return svg(w, h, body, "Hiro Hamada innovation lab — AI skills",
               "Hiro with a swarm of animated microbots presents AI skills: Google Gemini, Generative AI, Retrieval-Augmented Generation, Agentic AI, Vector Embeddings, Semantic Search, Tree-sitter, FastEmbed, TensorFlow and OpenCV.")


def gogo_skills():
    w, h = 1200, 300
    langs = [tech_item("Python", "python"), tech_item("Java", "openjdk"), tech_item("JavaScript", "javascript"),
             tech_item("TypeScript", "typescript"), tech_item("PHP", "php"), tech_item("C++", "cplusplus"),
             tech_item("SQL", "sql", accent=CYAN)]
    pn, ph = panel(330, 130, [("PROGRAMMING LANGUAGES", "#FFC400", langs)])
    rnd = random.Random(4)
    streaks = "".join(
        f'<rect x="-300" y="{rnd.randint(20, h-30)}" width="{rnd.randint(90, 240)}" height="2" rx="1" fill="{rnd.choice([CYAN, "#FFC400", WHITE])}" opacity=".5">'
        f'<animate attributeName="x" values="-300;{w+40}" dur="{rnd.uniform(.9, 2.2):.1f}s" begin="-{rnd.uniform(0, 2):.1f}s" repeatCount="indefinite"/></rect>' for _ in range(16))
    body = (stage(w, h, "#FFC400") + streaks + lab_floor(w, 264, "#FFC400") + gogo(150, 264, 1.25)
            + title_block(330, 48, "GO GO TOMAGO  //  SPEED MODULE", "Programming Languages", "#FFC400")
            + pn + corner_brackets(w, h, "#FFC400"))
    return svg(w, h, body, "Go Go Tomago speed module — programming languages",
               "Go Go with spinning magnetic wheels and speed streaks presents Python, Java, JavaScript, TypeScript, PHP, C++ and SQL.")


def wasabi_backend():
    w = 1200
    back = [tech_item("Django", "django"), tech_item("Django REST Framework", "django"), tech_item("FastAPI", "fastapi"),
            tech_item("Node.js", "nodedotjs"), tech_item("Express.js", "express")]
    db = [tech_item("PostgreSQL", "postgresql"), tech_item("MySQL", "mysql"), tech_item("SQLite", "sqlite"),
          tech_item("Supabase", "supabase"), tech_item("ChromaDB", "chroma", accent=PURPLE), tech_item("Firebase", "firebase")]
    dev = [tech_item("Git", "git"), tech_item("GitHub", "github"), tech_item("Postman", "postman"), tech_item("Linux", "linux"),
           tech_item("Maven", "apachemaven"), tech_item("Vercel", "vercel"), tech_item("Netlify", "netlify"), tech_item("Render", "render")]
    pn, ph = panel(330, 124, [("BACKEND & APIs", GREEN, back), ("DATABASES", GREEN, db), ("DEVELOPMENT & DEPLOYMENT", GREEN, dev)])
    h = 124 + ph + 40
    lasers = "".join(f'<line x1="0" y1="{y}" x2="300" y2="{y}" stroke="{GREEN}" stroke-opacity=".25" stroke-dasharray="2 8"><animate attributeName="stroke-dashoffset" values="0;-20" dur="1s" repeatCount="indefinite"/></line>'
                     for y in range(90, h - 80, 36))
    sweep = (f'<rect x="330" y="0" width="3" height="{h}" fill="{GREEN}" opacity=".8" filter="url(#glow)">'
             f'{animate("x", "330;1170;330", 9, spline(2))}</rect>')
    body = (stage(w, h, GREEN) + particles(w, h, 18, GREEN, 31) + lasers + sweep + lab_floor(w, h - 40, GREEN)
            + wasabi(150, h - 42, 1.3) + title_block(330, 48, "WASABI  //  PRECISION ENGINEERING", "Backend, Data & Deployment", GREEN)
            + pn + corner_brackets(w, h, GREEN))
    return svg(w, h, body, "Wasabi precision engineering — backend, databases and deployment",
               "Wasabi with green laser blades presents backend technologies (Django, Django REST Framework, FastAPI, Node.js, Express.js), databases (PostgreSQL, MySQL, SQLite, Supabase, ChromaDB, Firebase) and development and deployment tools (Git, GitHub, Postman, Linux, Maven, Vercel, Netlify, Render).")


def honey_frontend():
    w, h = 1200, 300
    fe = [tech_item("React", "react"), tech_item("Next.js", "nextdotjs"), tech_item("Vite", "vite"), tech_item("Tailwind CSS", "tailwindcss"),
          tech_item("HTML5", "html5"), tech_item("CSS3", "css"), tech_item("Three.js", "threedotjs"), tech_item("Framer Motion", "framer")]
    pn, ph = panel(330, 130, [("FRONTEND & CREATIVE DEVELOPMENT", "#FF5FA2", fe)])
    rnd = random.Random(12)
    cols = ["#FF5FA2", CYAN, PURPLE, GREEN, "#FFC400"]
    orbs = ""
    for i in range(14):
        c = rnd.choice(cols)
        x = rnd.randint(20, 300) if i < 10 else rnd.randint(1130, 1180)
        y, r = rnd.randint(120, h - 20), rnd.randint(8, 24)
        d, b = rnd.uniform(7, 14), rnd.uniform(0, 10)
        orbs += (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" fill-opacity=".14" stroke="{c}" stroke-opacity=".7" stroke-width="1.5">'
                 f'<animate attributeName="cy" values="{y};{y-70};{y}" dur="{d:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="cx" values="{x};{x+16};{x}" dur="{d*.8:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/></circle>'
                 f'<circle cx="{x-r*.3:.0f}" cy="{y-r*.3:.0f}" r="{max(r*.22,2):.1f}" fill="#fff" opacity=".7">'
                 f'<animate attributeName="cy" values="{y-r*.3:.0f};{y-70-r*.3:.0f};{y-r*.3:.0f}" dur="{d:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="cx" values="{x-r*.3:.0f};{x+16-r*.3:.0f};{x-r*.3:.0f}" dur="{d*.8:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/></circle>')
    body = (stage(w, h, "#FF5FA2") + orbs + lab_floor(w, 264, "#FF5FA2") + honey(130, 264, 1.25)
            + title_block(330, 48, "HONEY LEMON  //  CREATIVE CHEMISTRY", "Frontend & Creative Development", "#FF5FA2")
            + pn + corner_brackets(w, h, "#FF5FA2"))
    return svg(w, h, body, "Honey Lemon creative chemistry — frontend development",
               "Honey Lemon with floating chemical spheres presents React, Next.js, Vite, Tailwind CSS, HTML5, CSS3, Three.js and Framer Motion.")


def fred_achievements():
    w, h = 1200, 400
    events = [("MUMBAI HACKS", "FinRight AI", "Agentic Financial Analyst", CYAN),
              ("SMART INDIA HACKATHON", "Oceanography Data Platform", "Data-driven ocean insights", GREEN),
              ("ETHMUMBAI", "Decentralized Data Marketplace", "Web3 · data exchange", PURPLE),
              ("ODOO × LDCE HACKATHON", "GlobeTrotter", "AI-powered travel planning", RED)]
    cards = ""
    for i, (ev, pr, sub, c) in enumerate(events):
        x, y = 330 + (i % 2) * 440, 138 + (i // 2) * 120
        cards += (f'<g transform="translate({x},{y})"><g>{anim_t("translate", "0 0;0 -4;0 0", 3.2, f"begin=\"{i*.5}s\" " + spline(2))}'
                  f'<rect width="420" height="100" rx="14" fill="#0f1b26" stroke="{c}" stroke-opacity=".65" stroke-width="2"/>'
                  f'<rect width="6" height="100" rx="3" fill="{c}"/>'
                  f'<rect x="14" y="14" width="22" height="22" rx="6" fill="none" stroke="{c}" stroke-width="2"/><path d="M20 25L24 29L31 20" stroke="{c}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                  f'{label(46, 31, ev, 12, c, ls=2)}'
                  f'<text x="20" y="64" font-family="{FONT}" font-size="21" font-weight="800" fill="{WHITE}">{esc(pr)}</text>'
                  f'<text x="20" y="86" font-family="{FONT}" font-size="13" fill="#9fb3bf">{esc(sub)}</text></g></g>')
    fw = ""
    for i, (fx, fy, c) in enumerate([(1120, 60, GREEN), (990, 90, RED), (1150, 120, CYAN)]):
        for a in range(0, 360, 45):
            fw += (f'<line x1="{fx}" y1="{fy}" x2="{fx}" y2="{fy}" stroke="{c}" stroke-width="2.5" stroke-linecap="round" opacity="0">'
                   f'{anim_t("rotate", f"{a} {fx} {fy};{a} {fx} {fy}", 3.5, f"begin=\"{i*1.1}s\"")}'
                   f'<animate attributeName="x2" values="{fx};{fx+34}" dur="3.5s" begin="{i*1.1}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="0;1;0" dur="3.5s" begin="{i*1.1}s" repeatCount="indefinite"/></line>')
    body = (stage(w, h, "#7CFC3C") + confetti(w, h) + fw + lab_floor(w, 364, GREEN) + fred(150, 364, 1.45)
            + title_block(330, 48, "FRED  //  HACKATHON HEADQUARTERS", "Hackathons & Experiments", GREEN)
            + corner_brackets(w, h, GREEN) + cards)
    return svg(w, h, body, "Fred’s hackathon headquarters",
               "Fred, dancing in his kaiju costume, presents four hackathon experiences: Mumbai Hacks (FinRight AI), Smart India Hackathon (Oceanography Data Platform), ETHMumbai (Decentralized Data Marketplace) and Odoo × LDCE Hackathon (GlobeTrotter).")


def mission_header():
    w, h = 1200, 200
    ticks = " ·  ".join(["MISSION BRIEFING", "RepoScan", "Bubbles AI", "VariOps", "GlobeTrotter", "Sony 3D Experience", "FinRight AI", "Industrial ERP", "Aimers Path", "Prep Master"]) + " ·  "
    body = (stage(w, h) + particles(w, h, 20, CYAN, 41)
            + baymax(110, 184, .78, armor=True) + hiro(1090, 184, .86, microbots=False)
            + title_block(230, 62, "HERO MISSIONS", "Featured Project Briefings", CYAN)
            + f'<g clip-path="url(#tick)"><text y="170" font-family="{MONO}" font-size="14" fill="{CYAN}" opacity=".85" letter-spacing="3">{esc(ticks*3)}'
              f'<animateTransform attributeName="transform" type="translate" values="230 0;-1100 0" dur="40s" repeatCount="indefinite"/></text></g>'
            + corner_brackets(w, h))
    defs = '<clipPath id="tick"><rect x="230" y="150" width="740" height="30"/></clipPath>'
    return svg(w, h, body, "Hero missions header", "Armored Baymax and Hiro flank a scrolling ticker of project names.", defs)


def divider():
    w, h = 1200, 28
    body = (f'<path d="M20 14H1180" stroke="{CYAN}" stroke-opacity=".28" stroke-width="2"/>'
            f'<rect x="-200" y="12" width="200" height="4" rx="2" fill="url(#beam)">{animate("x", "-200;1200", 4)}</rect>'
            f'<g transform="translate(600,14)"><path d="M0 -9L9 0L0 9L-9 0Z" fill="none" stroke="{CYAN}" stroke-width="2">{anim_t("rotate", "0;360", 8)}</path>'
            f'<circle r="3" fill="{RED}">{animate("r", "2;4;2", 2)}</circle></g>')
    return svg(w, h, body, "Section divider", "Animated cyan scan line with a rotating diamond.")


def footer():
    w, h = 1200, 330
    team = [(hiro, 200, 1.0), (gogo, 380, 1.0), (None, 600, 1.0), (wasabi, 820, .95), (honey, 960, 1.0), (fred, 1100, .95)]
    chars = ""
    for fn, x, s in team:
        chars += baymax(x, 252, 1.12, wave=True, armor=True) if fn is None else fn(x, 252, s * 1.0)
    body = (stage(w, h) + particles(w, h, 40, CYAN, 51) + lab_floor(w, 252)
            + chars
            + f'<text x="600" y="296" text-anchor="middle" font-family="{FONT}" font-size="22" font-weight="700" fill="{WHITE}">Thanks for visiting the lab.</text>'
            + label(600, 318, "ARE YOU SATISFIED WITH YOUR CARE?", 12, CYAN, "middle", ls=4, op=.85)
            + corner_brackets(w, h))
    return svg(w, h, body, "Big Hero 6 team footer", "Hiro, Go Go, armored Baymax, Wasabi, Honey Lemon and Fred stand together in the lab and thank visitors.")


def placeholder(name, title, msg):
    """Shipped so the README has no broken images before the workflows have run once.
    Never overwrites a file that a workflow has already generated."""
    path = os.path.join(ASSETS, "generated", name)
    if os.path.exists(path):
        return
    w, h = 1200, 190
    body = (stage(w, h) + baymax(110, 176, .6, point=(1, -.1))
            + label(220, 82, title, 13, CYAN, ls=3)
            + f'<text x="220" y="118" font-family="{FONT}" font-size="22" font-weight="700" fill="{WHITE}">{esc(msg)}</text>'
            + label(220, 146, "Run it once from the Actions tab — it then refreshes itself daily.", 12, "#9fb3bf", ls=1) + corner_brackets(w, h))
    with open(path, "w", encoding="utf8") as f:
        f.write(svg(w, h, body, title, msg))
    print("wrote generated/" + name, "(placeholder)")


if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    write("hero-banner.svg", hero())
    write("baymax-wave.svg", baymax_wave())
    write("baymax-scanner.svg", baymax_scanner())
    write("hiro-innovation.svg", hiro_innovation())
    write("gogo-skills.svg", gogo_skills())
    write("wasabi-backend.svg", wasabi_backend())
    write("honey-lemon-frontend.svg", honey_frontend())
    write("fred-achievements.svg", fred_achievements())
    write("mission-header.svg", mission_header())
    write("divider.svg", divider())
    write("footer-animation.svg", footer())
    os.makedirs(os.path.join(ASSETS, "generated"), exist_ok=True)
    for n in ("snake.svg", "snake-dark.svg"):
        placeholder(n, "CONTRIBUTION SNAKE", "Snake is warming up — first workflow run pending")
    for n in ("calendar.svg", "calendar-dark.svg"):
        placeholder(n, "3D CONTRIBUTION CALENDAR", "Calendar is warming up — first workflow run pending")
