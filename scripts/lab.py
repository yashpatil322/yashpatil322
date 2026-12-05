"""Shared helpers and original, simplified character art for the Big Hero 6 lab profile.

Everything here is hand-built SVG (SMIL animation only: no JavaScript, no external
references) so it runs when embedded through <img> on GitHub. Characters are drawn in
local coordinates with the origin at the feet, so scale/translate animations pivot
naturally. Requires Python 3.12+ (nested quotes inside f-strings).
"""
import math
import random

WHITE = "#F5F5F5"
BLACK = "#0D1117"
CYAN = "#00E5FF"
RED = "#E63946"
PURPLE = "#8B5CF6"
GREEN = "#39FF14"
GRID = "#17323d"
FONT = "'Segoe UI','Helvetica Neue',Arial,sans-serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


COMMON_DEFS = f'''
<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="softglow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="8"/></filter>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0D1117"/><stop offset="1" stop-color="#0b2430"/></linearGradient>
<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".55"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<linearGradient id="vbeam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".5" stop-color="{CYAN}" stop-opacity=".5"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<radialGradient id="bayShade" cx=".38" cy=".3" r=".85"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".65" stop-color="#F0F0F0"/><stop offset="1" stop-color="#C9D3D8"/></radialGradient>
<radialGradient id="redShade" cx=".38" cy=".3" r=".9"><stop offset="0" stop-color="#FF6B76"/><stop offset=".7" stop-color="{RED}"/><stop offset="1" stop-color="#9B1D2A"/></radialGradient>
<pattern id="gridp" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="{GRID}" stroke-width="1"/></pattern>
'''


def svg(w, h, body, title, desc, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t d"><title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
            f'<defs>{COMMON_DEFS}{defs}</defs>{body}</svg>')


def animate(attr, values, dur, extra=""):
    return f'<animate attributeName="{attr}" values="{values}" dur="{dur}s" repeatCount="indefinite" {extra}/>'


def anim_t(kind, values, dur, extra=""):
    return (f'<animateTransform attributeName="transform" type="{kind}" values="{values}" dur="{dur}s" '
            f'repeatCount="indefinite" {extra}/>')


def spline(n):
    return 'calcMode="spline" keySplines="' + ";".join(["0.45 0 0.55 1"] * n) + '"'


def blink(rest, dur=4.6):
    """<animate> for an eye ry value: stays open, then blinks once per cycle."""
    return animate("ry", f"{rest};{rest};.5;{rest};{rest}", dur, 'keyTimes="0;.88;.92;.96;1"')


def stage(w, h, accent=CYAN, grid=True):
    """Lab background: dark gradient, grid and a softly pulsing border."""
    g = f'<rect width="{w}" height="{h}" rx="18" fill="url(#bg)"/>'
    if grid:
        g += f'<rect width="{w}" height="{h}" rx="18" fill="url(#gridp)" opacity=".55"/>'
    g += (f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="17" fill="none" stroke="{accent}" '
          f'stroke-opacity=".45" stroke-width="2">{animate("stroke-opacity", ".25;.8;.25", 4)}</rect>')
    return g


def corner_brackets(w, h, accent=CYAN, m=14, s=22):
    p = (f'M{m} {m+s}V{m}H{m+s} M{w-m-s} {m}H{w-m}V{m+s} M{w-m} {h-m-s}V{h-m}H{w-m-s} M{m+s} {h-m}H{m}V{h-m-s}')
    return f'<path d="{p}" fill="none" stroke="{accent}" stroke-width="2.5" stroke-linecap="round" opacity=".9"/>'


def particles(w, h, n, color=CYAN, seed=1, rmin=1, rmax=3, dur=(6, 14)):
    rnd = random.Random(seed)
    out = []
    for _ in range(n):
        x = rnd.uniform(10, w - 10)
        y = rnd.uniform(h * .2, h - 10)
        r = rnd.uniform(rmin, rmax)
        d = rnd.uniform(*dur)
        dy = rnd.uniform(40, 120)
        dx = rnd.uniform(-20, 20)
        b = rnd.uniform(0, d)
        out.append(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{color}" opacity="0">'
            f'<animate attributeName="cy" values="{y:.0f};{max(y-dy,0):.0f}" dur="{d:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="cx" values="{x:.0f};{x+dx:.0f};{x:.0f}" dur="{d:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;.85;0" dur="{d:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


def ring(cx, cy, r, color=CYAN, dash="6 10", dur=14, sw=2, rev=False, op=.7):
    a, b = (360, 0) if rev else (0, 360)
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-dasharray="{dash}" opacity="{op}">{anim_t("rotate", f"{a} {cx} {cy};{b} {cx} {cy}", dur)}</circle>')


def pulse_ring(cx, cy, r0, r1, color=CYAN, dur=3, delay=0):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r0}" fill="none" stroke="{color}" stroke-width="2" opacity="0">'
            f'<animate attributeName="r" values="{r0};{r1}" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".8;0" dur="{dur}s" begin="{delay}s" repeatCount="indefinite"/></circle>')


def scan_line_h(x, y, w, h, dur=3.6, fill="url(#beam)"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="6" fill="{fill}" opacity=".9">'
            f'<animate attributeName="y" values="{y};{y+h-6};{y}" dur="{dur}s" repeatCount="indefinite" {spline(2)}/></rect>')


def label(x, y, text, size=13, color=CYAN, anchor="start", weight=600, mono=True, op=1, ls=1.5):
    fam = MONO if mono else FONT
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}" opacity="{op}" letter-spacing="{ls}">{esc(text)}</text>')


def bubble(x, y, w, h, lines, tail="left", color=CYAN, size=15, dur=12):
    """Speech bubble: fades in, holds, fades out, looping. Visible by default (static fallback)."""
    if tail == "side":      # tail on the left edge, pointing left toward the speaker
        pts = f"{x+1},{y+26} {x-24},{y+50} {x+1},{y+56}"
    elif tail == "left":
        pts = f"{x+26},{y+h-1} {x+12},{y+h+20} {x+52},{y+h-1}"
    else:
        pts = f"{x+w-52},{y+h-1} {x+w-12},{y+h+20} {x+w-26},{y+h-1}"
    t = "".join(
        f'<text x="{x+w/2}" y="{y+34+i*(size+9)}" text-anchor="middle" font-family="{FONT}" font-size="{size}" '
        f'font-weight="600" fill="{BLACK}">{esc(l)}</text>' for i, l in enumerate(lines))
    fade = animate("opacity", "0;0;1;1;0;0", dur, 'keyTimes="0;.05;.1;.85;.92;1"')
    return (f'<g>{fade}'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{WHITE}" stroke="{color}" stroke-width="2.5" filter="url(#glow)"/>'
            f'<polygon points="{pts}" fill="{WHITE}" stroke="{color}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<rect x="{x+2}" y="{y+27}" width="5" height="28" fill="{WHITE}"/>{t}</g>')


def lab_floor(w, y, accent=CYAN):
    return (f'<rect x="0" y="{y}" width="{w}" height="2" fill="{accent}" opacity=".35"/>'
            f'<ellipse cx="170" cy="{y+2}" rx="110" ry="9" fill="{accent}" opacity=".16"/>')


# --------------------------------------------------------------------------- Baymax

def baymax(x, y, s=1.0, wave=False, point=None, armor=False, glow=True, blink_off=0.0):
    """Baymax, origin at feet. wave=True waves his viewer-right arm.
    point=(dx,dy) extends that arm toward a direction (with a gentle nudge)."""
    fill = "url(#redShade)" if armor else "url(#bayShade)"
    edge = "#8c1824" if armor else "#B7C4CB"
    eye = "#111"
    halo = (f'<ellipse cx="0" cy="-95" rx="82" ry="108" fill="{CYAN}" opacity=".16" filter="url(#softglow)">'
            f'{animate("opacity", ".08;.24;.08", 4)}</ellipse>') if glow else ""
    legs = (f'<ellipse cx="-24" cy="-14" rx="21" ry="16" fill="{fill}" stroke="{edge}" stroke-width="2"/>'
            f'<ellipse cx="24" cy="-14" rx="21" ry="16" fill="{fill}" stroke="{edge}" stroke-width="2"/>')
    body = (f'<path d="M-30 -150 C-62 -140 -70 -100 -66 -62 C-62 -26 -40 -10 0 -10 C40 -10 62 -26 66 -62 '
            f'C70 -100 62 -140 30 -150 Z" fill="{fill}" stroke="{edge}" stroke-width="2.2"/>')
    head = f'<ellipse cx="0" cy="-166" rx="38" ry="31" fill="{fill}" stroke="{edge}" stroke-width="2.2"/>'
    chest = (f'<circle cx="0" cy="-104" r="7" fill="none" stroke="{WHITE if armor else CYAN}" stroke-width="2" opacity=".75">'
             f'{animate("opacity", ".3;.95;.3", 2.4)}</circle>')
    b = blink(5.4, 5)
    face = (f'<ellipse cx="-17" cy="-167" rx="4.6" ry="5.4" fill="{eye}">{b}</ellipse>'
            f'<ellipse cx="17" cy="-167" rx="4.6" ry="5.4" fill="{eye}">{b}</ellipse>'
            f'<path d="M-13 -167H13" stroke="{eye}" stroke-width="2.4" stroke-linecap="round"/>')
    larm = (f'<g transform="translate(-52,-122)"><g>{anim_t("rotate", "4 0 0;-4 0 0;4 0 0", 4)}'
            f'<path d="M0 -6 C-18 -2 -32 20 -34 48 C-34 62 -18 64 -14 52 C-8 30 4 14 12 4 Z" fill="{fill}" stroke="{edge}" stroke-width="2"/></g></g>')
    if wave:
        rarm = (f'<g transform="translate(52,-126)"><g>{anim_t("rotate", "-12 0 0;22 0 0;-12 0 0;22 0 0;-12 0 0", 2.2, spline(4))}'
                f'<path d="M0 -4 C20 -14 40 -36 46 -66 C48 -80 32 -84 28 -72 C22 -48 8 -28 -8 -12 Z" fill="{fill}" stroke="{edge}" stroke-width="2"/></g></g>')
    elif point:
        ang = math.degrees(math.atan2(point[1], point[0]))
        rarm = (f'<g transform="translate(52,-126) rotate({ang:.0f})"><g>{anim_t("translate", "0 0;6 0;0 0", 2.4)}'
                f'<path d="M0 -9 C26 -10 54 -8 74 -5 C84 -3 84 9 74 10 C54 13 26 12 0 9 Z" fill="{fill}" stroke="{edge}" stroke-width="2"/></g></g>')
    else:
        rarm = (f'<g transform="translate(52,-122)"><g>{anim_t("rotate", "-4 0 0;4 0 0;-4 0 0", 4)}'
                f'<path d="M0 -6 C18 -2 32 20 34 48 C34 62 18 64 14 52 C8 30 -4 14 -12 4 Z" fill="{fill}" stroke="{edge}" stroke-width="2"/></g></g>')
    armor_bits = ""
    if armor:
        armor_bits = (f'<path d="M-44 -132 L0 -146 L44 -132" fill="none" stroke="{PURPLE}" stroke-width="5" stroke-linecap="round" opacity=".9"/>'
                      f'<circle cx="0" cy="-104" r="11" fill="{PURPLE}" opacity=".85"/>')
    inner = (f'<g>{anim_t("scale", "1 1;1.018 1.026;1 1", 4.5, spline(2))}'
             f'{legs}{larm}{body}{armor_bits}{head}{face}{chest}{rarm}</g>')
    floating = f'<g>{anim_t("translate", "0 0;0 -4;0 0", 4.5, spline(2))}{inner}</g>'
    return f'<g transform="translate({x},{y}) scale({s})">{halo}{floating}</g>'


# --------------------------------------------------------------------------- Hiro

def hiro(x, y, s=1.0, microbots=True):
    skin, hair, hood = "#E8B07F", "#14161c", "#2a3b55"
    spikes = "M-34 -140 L-44 -164 L-26 -152 L-24 -174 L-8 -156 L0 -180 L10 -156 L26 -174 L26 -150 L44 -162 L36 -138 Z"
    mb = ""
    if microbots:
        for i in range(9):
            ox = 56 + i * 11
            ph = i * .18
            mb += (f'<rect x="{ox}" y="-120" width="6" height="14" rx="1.5" fill="#222a36" stroke="{CYAN}" stroke-width=".8">'
                   f'<animate attributeName="y" values="-120;-150;-120" dur="1.8s" begin="{ph}s" repeatCount="indefinite"/></rect>')
    b = blink(4.2)
    return (f'<g transform="translate({x},{y}) scale({s})"><g>{anim_t("translate", "0 0;0 -3;0 0", 3.8, spline(2))}'
            f'<ellipse cx="-14" cy="-6" rx="14" ry="9" fill="#1d2433"/><ellipse cx="14" cy="-6" rx="14" ry="9" fill="#1d2433"/>'
            f'<rect x="-20" y="-70" width="14" height="62" rx="6" fill="#26304a"/><rect x="6" y="-70" width="14" height="62" rx="6" fill="#26304a"/>'
            f'<path d="M-34 -96 C-34 -118 -22 -122 0 -122 C22 -122 34 -118 34 -96 L30 -66 L-30 -66 Z" fill="{hood}"/>'
            f'<path d="M-12 -118 L0 -92 L12 -118 Z" fill="{RED}"/>'
            f'<path d="M-34 -104 C-48 -90 -50 -74 -44 -64" stroke="{hood}" stroke-width="12" stroke-linecap="round" fill="none"/>'
            f'<path d="M34 -104 C48 -92 50 -78 46 -66" stroke="{hood}" stroke-width="12" stroke-linecap="round" fill="none"/>'
            f'<rect x="-6" y="-128" width="12" height="10" fill="{skin}"/>'
            f'<ellipse cx="0" cy="-146" rx="30" ry="29" fill="{skin}"/>'
            f'<path d="{spikes}" fill="{hair}"/>'
            f'<path d="M-30 -150 Q0 -158 30 -150" stroke="#c6ced6" stroke-width="4" fill="none"/>'
            f'<circle cx="20" cy="-152" r="4.5" fill="{CYAN}" filter="url(#glow)">{animate("opacity", ".4;1;.4", 1.8)}</circle>'
            f'<ellipse cx="-10" cy="-142" rx="3.4" ry="4.2" fill="#111">{b}</ellipse>'
            f'<ellipse cx="10" cy="-142" rx="3.4" ry="4.2" fill="#111">{b}</ellipse>'
            f'<path d="M-8 -131 Q0 -125 8 -131" stroke="#7a3b2a" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
            f'{mb}</g></g>')


# --------------------------------------------------------------------------- Go Go

def gogo(x, y, s=1.0):
    skin, hair, suit = "#C98F66", "#101015", "#FFC400"

    def wheel(cx, cy, r):
        return (f'<g transform="translate({cx},{cy})"><circle r="{r}" fill="none" stroke="{CYAN}" stroke-width="3" '
                f'stroke-dasharray="7 5" filter="url(#glow)">{anim_t("rotate", "0;360", 1.1)}</circle></g>')
    b = blink(4, 4.1)
    return (f'<g transform="translate({x},{y}) scale({s})"><g>{anim_t("translate", "0 0;0 -3;0 0", 2.2, spline(2))}'
            f'<ellipse cx="-14" cy="-6" rx="13" ry="8" fill="#222"/><ellipse cx="14" cy="-6" rx="13" ry="8" fill="#222"/>'
            f'<rect x="-19" y="-66" width="13" height="58" rx="6" fill="#1b1b1f"/><rect x="6" y="-66" width="13" height="58" rx="6" fill="#1b1b1f"/>'
            f'{wheel(-14,-12,16)}{wheel(14,-12,16)}'
            f'<path d="M-30 -98 C-30 -114 -20 -118 0 -118 C20 -118 30 -114 30 -98 L26 -62 L-26 -62 Z" fill="{suit}"/>'
            f'<path d="M-30 -98 L-26 -62 L-12 -62 L-14 -100 Z M30 -98 L26 -62 L12 -62 L14 -100 Z" fill="#1b1b1f" opacity=".9"/>'
            f'<path d="M-30 -102 C-46 -92 -48 -78 -42 -66" stroke="{suit}" stroke-width="11" stroke-linecap="round" fill="none"/>'
            f'<path d="M30 -102 C46 -92 48 -78 42 -66" stroke="{suit}" stroke-width="11" stroke-linecap="round" fill="none"/>'
            f'{wheel(-42,-62,11)}{wheel(42,-62,11)}'
            f'<rect x="-6" y="-124" width="12" height="9" fill="{skin}"/>'
            f'<ellipse cx="0" cy="-142" rx="26" ry="25" fill="{skin}"/>'
            f'<path d="M-30 -140 C-32 -172 32 -172 30 -140 L26 -122 L22 -144 C10 -158 -10 -158 -22 -144 L-26 -122 Z" fill="{hair}"/>'
            f'<path d="M-24 -150 L-8 -158" stroke="#FF3DA8" stroke-width="5" stroke-linecap="round"/>'
            f'<ellipse cx="-9" cy="-140" rx="3" ry="4" fill="#111">{b}</ellipse>'
            f'<ellipse cx="9" cy="-140" rx="3" ry="4" fill="#111">{b}</ellipse>'
            f'<path d="M-6 -129 Q-2 -126 6 -129" stroke="#6b2d2d" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<circle cx="12" cy="-127" r="5" fill="#FF7BC5" opacity=".9"><animate attributeName="r" values="3;12;3" dur="2.6s" repeatCount="indefinite"/></circle>'
            f'</g></g>')


# --------------------------------------------------------------------------- Wasabi

def wasabi(x, y, s=1.0):
    skin, suit, dark = "#7a4a33", "#2faa3a", "#14301a"

    def blade(bx, by, ang):
        return (f'<g transform="translate({bx},{by}) rotate({ang})"><rect x="-3" y="-72" width="6" height="72" rx="3" fill="{GREEN}" filter="url(#glow)">'
                f'{animate("opacity", ".65;1;.65", .5)}</rect><rect x="-1" y="-72" width="2" height="72" fill="#eaffe6"/></g>')
    b = blink(3.8, 5.2)
    return (f'<g transform="translate({x},{y}) scale({s})"><g>{anim_t("translate", "0 0;0 -2;0 0", 4, spline(2))}'
            f'<ellipse cx="-18" cy="-7" rx="16" ry="9" fill="#1c1c1c"/><ellipse cx="18" cy="-7" rx="16" ry="9" fill="#1c1c1c"/>'
            f'<rect x="-26" y="-72" width="18" height="64" rx="7" fill="{dark}"/><rect x="8" y="-72" width="18" height="64" rx="7" fill="{dark}"/>'
            f'<path d="M-42 -104 C-42 -126 -26 -130 0 -130 C26 -130 42 -126 42 -104 L36 -66 L-36 -66 Z" fill="{suit}"/>'
            f'<path d="M-8 -126 L0 -70 L8 -126 Z" fill="{dark}" opacity=".55"/>'
            f'<path d="M-42 -108 C-60 -96 -62 -78 -54 -64" stroke="{suit}" stroke-width="15" stroke-linecap="round" fill="none"/>'
            f'<path d="M42 -108 C60 -96 62 -78 54 -64" stroke="{suit}" stroke-width="15" stroke-linecap="round" fill="none"/>'
            f'{blade(-56,-62,-14)}{blade(56,-62,14)}'
            f'<rect x="-8" y="-136" width="16" height="10" fill="{skin}"/>'
            f'<ellipse cx="0" cy="-154" rx="26" ry="26" fill="{skin}"/>'
            f'<path d="M-26 -160 C-24 -182 24 -182 26 -160 C14 -170 -14 -170 -26 -160 Z" fill="#161616"/>'
            f'<circle cx="0" cy="-186" r="11" fill="#161616"/>'
            f'<ellipse cx="-9" cy="-152" rx="3" ry="3.8" fill="#111">{b}</ellipse>'
            f'<ellipse cx="9" cy="-152" rx="3" ry="3.8" fill="#111">{b}</ellipse>'
            f'<path d="M-8 -141 Q0 -136 8 -141" stroke="#2b140d" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
            f'</g></g>')


# --------------------------------------------------------------------------- Honey Lemon

def honey(x, y, s=1.0):
    skin, hair, suit, dark = "#F0C29A", "#F2C94C", "#B57BFF", "#5b2fa6"
    orbit = [(7, "#FF5FA2", 6, "M60 -90 C80 -130 120 -130 130 -90 C120 -60 80 -60 60 -90"),
             (5, CYAN, 5, "M70 -70 C100 -110 140 -100 140 -70 C130 -40 90 -40 70 -70"),
             (6, GREEN, 7, "M50 -110 C70 -150 110 -150 120 -112 C112 -84 72 -84 50 -110")]
    chems = "".join(f'<circle r="{r}" fill="{c}" opacity=".9" filter="url(#glow)"><animateMotion dur="{d}s" repeatCount="indefinite" path="{p}"/></circle>'
                    for r, c, d, p in orbit)
    b = blink(3.6, 4.4)
    return (f'<g transform="translate({x},{y}) scale({s})"><g>{anim_t("translate", "0 0;0 -3;0 0", 3.4, spline(2))}'
            f'<ellipse cx="-14" cy="-6" rx="13" ry="8" fill="#43256f"/><ellipse cx="14" cy="-6" rx="13" ry="8" fill="#43256f"/>'
            f'<rect x="-19" y="-76" width="13" height="68" rx="6" fill="{dark}"/><rect x="6" y="-76" width="13" height="68" rx="6" fill="{dark}"/>'
            f'<path d="M-30 -106 C-30 -122 -20 -126 0 -126 C20 -126 30 -122 30 -106 L36 -70 L-36 -70 Z" fill="{suit}"/>'
            f'<path d="M-30 -108 C-44 -96 -46 -82 -40 -70" stroke="{suit}" stroke-width="10" stroke-linecap="round" fill="none"/>'
            f'<path d="M30 -108 C44 -98 50 -88 52 -80" stroke="{suit}" stroke-width="10" stroke-linecap="round" fill="none"/>'
            f'<rect x="44" y="-86" width="30" height="24" rx="6" fill="#FF5FA2" stroke="{dark}" stroke-width="2"/>'
            f'<rect x="-6" y="-132" width="12" height="9" fill="{skin}"/>'
            f'<path d="M-30 -146 C-40 -126 -34 -112 -28 -106 L-22 -142 Z" fill="{hair}"/><path d="M30 -146 C40 -126 34 -112 28 -106 L22 -142 Z" fill="{hair}"/>'
            f'<ellipse cx="0" cy="-148" rx="25" ry="25" fill="{skin}"/>'
            f'<path d="M-28 -150 C-30 -176 30 -176 28 -150 C20 -166 -6 -166 -28 -150 Z" fill="{hair}"/>'
            f'<circle cx="-10" cy="-146" r="8" fill="none" stroke="#FF5FA2" stroke-width="2"/><circle cx="10" cy="-146" r="8" fill="none" stroke="#FF5FA2" stroke-width="2"/><path d="M-2 -146H2" stroke="#FF5FA2" stroke-width="2"/>'
            f'<ellipse cx="-10" cy="-146" rx="2.8" ry="3.6" fill="#111">{b}</ellipse>'
            f'<ellipse cx="10" cy="-146" rx="2.8" ry="3.6" fill="#111">{b}</ellipse>'
            f'<path d="M-6 -135 Q0 -130 6 -135" stroke="#c2406c" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
            f'{chems}</g></g>')


# --------------------------------------------------------------------------- Fred

def fred(x, y, s=1.0):
    green, belly, dark = "#4fb84a", "#d9f26b", "#1f5a24"
    spikes = "".join(f'<path d="M{sx-7} {sy} L{sx} {sy-16} L{sx+7} {sy} Z" fill="{GREEN}" opacity=".95"/>'
                     for sx, sy in [(-22, -168), (-8, -176), (8, -176), (22, -168)])
    return (f'<g transform="translate({x},{y}) scale({s})"><g>{anim_t("translate", "0 0;0 -6;0 0", 1.6, spline(2))}'
            f'<ellipse cx="-14" cy="-6" rx="14" ry="8" fill="#222"/><ellipse cx="14" cy="-6" rx="14" ry="8" fill="#222"/>'
            f'<rect x="-19" y="-76" width="13" height="68" rx="6" fill="{dark}"/><rect x="6" y="-76" width="13" height="68" rx="6" fill="{dark}"/>'
            f'<path d="M-32 -108 C-32 -124 -20 -128 0 -128 C20 -128 32 -124 32 -108 L36 -70 L-36 -70 Z" fill="{green}"/>'
            f'<path d="M-18 -110 C-18 -126 18 -126 18 -110 L18 -74 L-18 -74 Z" fill="{belly}" opacity=".95"/>'
            f'<g>{anim_t("rotate", "-18 -32 -108;22 -32 -108;-18 -32 -108", 1.6, spline(2))}<path d="M-32 -108 C-48 -118 -56 -136 -52 -152" stroke="{green}" stroke-width="12" stroke-linecap="round" fill="none"/></g>'
            f'<path d="M32 -108 C48 -96 50 -82 44 -70" stroke="{green}" stroke-width="12" stroke-linecap="round" fill="none"/>'
            f'<ellipse cx="0" cy="-152" rx="30" ry="28" fill="{green}"/>{spikes}'
            f'<circle cx="-12" cy="-158" r="9" fill="{WHITE}"/><circle cx="12" cy="-158" r="9" fill="{WHITE}"/>'
            f'<circle cx="-12" cy="-157" r="3.6" fill="#111"/><circle cx="12" cy="-157" r="3.6" fill="#111"/>'
            f'<path d="M-16 -140 Q0 -126 16 -140 Z" fill="#7a1d1d"/><path d="M-12 -140 L-8 -135 L-4 -140 M4 -140 L8 -135 L12 -140" fill="{WHITE}" stroke="{WHITE}" stroke-width="1"/>'
            f'<path d="M-24 -174 L-6 -168 M24 -174 L6 -168" stroke="#2b5d2f" stroke-width="3" stroke-linecap="round"/>'
            f'</g></g>')


def confetti(w, h, n=26, seed=7):
    rnd = random.Random(seed)
    cols = [CYAN, RED, PURPLE, GREEN, "#FFC400", WHITE]
    out = []
    for _ in range(n):
        x = rnd.uniform(10, w - 10)
        d = rnd.uniform(4, 9)
        b = rnd.uniform(0, d)
        c = rnd.choice(cols)
        sz = rnd.uniform(4, 8)
        out.append(f'<rect x="{x:.0f}" y="-10" width="{sz:.0f}" height="{sz*.6:.0f}" fill="{c}" opacity="0">'
                   f'<animate attributeName="y" values="-10;{h+10}" dur="{d:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/>'
                   f'<animate attributeName="opacity" values="0;.9;.9;0" dur="{d:.1f}s" begin="-{b:.1f}s" repeatCount="indefinite"/>'
                   f'{anim_t("rotate", f"0 {x:.0f} 0;360 {x:.0f} 0", d/2)}</rect>')
    return "".join(out)
