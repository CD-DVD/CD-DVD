#!/usr/bin/env python3
"""Generates every vector asset of the CD-DVD GitHub profile (pure Python, no network)."""
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa: F401,F403

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.abspath(os.path.join(HERE, "..", "assets"))
os.makedirs(ASSETS, exist_ok=True)

W, H = 1280, 420
ACCENT = "#8E2A39"          # brightened crimson for thin accents only
SPLINE = ";".join(["0.3 0 0.7 1"] * 4)
KT = ";".join(("%g" % k) for k in FLAP_KEYTIMES)
T_STATIC = 2.6              # moment of the animation frozen into the static SVG

# ------------------------------------------------------------------ emblem
EMBLEM_RAVEN = {
    "all": "M410 266L332 226L300 200L262 186L222 200L192 232L172 262L190 268L160 300L184 304"
           "L156 340L204 332L232 352L262 318L292 300L318 286L404 271Z",
    "crown": "M300 200L262 186L222 200L236 230L292 232Z",
    "beak": "M410 266L332 226L320 250L358 262Z",
    "neck": "M192 232L172 262L190 268L160 300L184 304L156 340L204 332L214 300L230 262Z",
    "chest": "M204 332L232 352L262 318L250 300L214 300Z",
}


def emblem_inner():
    arcs = []

    def arc(r, a0, a1, col, w):
        x0, y0 = 256 + r * math.cos(math.radians(a0)), 256 + r * math.sin(math.radians(a0))
        x1, y1 = 256 + r * math.cos(math.radians(a1)), 256 + r * math.sin(math.radians(a1))
        arcs.append(f'<path d="M{f(x0)} {f(y0)}A{r} {r} 0 0 1 {f(x1)} {f(y1)}" fill="none" '
                    f'stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')
    arc(198, 196, 252, CRIMSON, 5)
    arc(198, 16, 58, CRIMSON, 5)
    arc(182, 112, 150, BURGUNDY, 5)
    arc(182, 292, 330, BURGUNDY, 5)
    r = EMBLEM_RAVEN
    return (
        f'<circle cx="256" cy="256" r="240" fill="{CHARCOAL}"/>'
        f'<circle cx="256" cy="256" r="236" fill="none" stroke="{ASH}" stroke-width="5"/>'
        f'<circle cx="256" cy="256" r="221" fill="none" stroke="{GRAVE}" stroke-width="3"/>'
        + "".join(arcs) +
        '<g transform="translate(256 262) scale(1.2) translate(-278 -269)">'
        f'<path d="{r["all"]}" fill="#2B2C32" stroke="{ASH}" stroke-width="3" stroke-linejoin="round"/>'
        f'<path d="{r["crown"]}" fill="#5A595E"/>'
        f'<path d="{r["beak"]}" fill="{ASH}" opacity=".85"/>'
        f'<path d="{r["neck"]}" fill="#1B1C21"/>'
        f'<path d="{r["chest"]}" fill="#3A3B41"/>'
        f'<circle cx="278" cy="233" r="11" fill="{OBSIDIAN}" stroke="{ASH}" stroke-width="1.5"/>'
        f'<circle cx="278" cy="233" r="6.5" fill="{EYE}"/>'
        f'<circle cx="276" cy="231" r="2" fill="{BONE}" opacity=".85"/>'
        '</g>'
    )


def emblem_svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" '
            f'role="img" aria-label="CD-DVD emblem"><title>CD-DVD emblem</title>{emblem_inner()}</svg>\n')


def avatar_svg():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">'
            f'<rect width="512" height="512" fill="{OBSIDIAN}"/>'
            f'<g transform="translate(26 26) scale(.898)">{emblem_inner()}</g></svg>\n')


# ------------------------------------------------------------------ ravens
FAR, MID, NEAR = "#1c1e25", "#0d0e12", "#040507"
RAVENS = [
    # far layer (small, dim, slow)
    dict(layer="far", s=.42, d=1, y0=70, amp=10, f=2, ph=0, D=12, flap=.8, b=-1),
    dict(layer="far", s=.36, d=-1, y0=120, amp=8, f=1.5, ph=1, D=12, flap=.75, b=-7),
    dict(layer="far", s=.50, d=1, y0=44, amp=12, f=2.5, ph=2, D=12, flap=.8, b=-4, dive=(.62, 60, .07)),
    dict(layer="far", s=.40, d=-1, y0=170, amp=9, f=2, ph=.5, D=12, flap=1.0, b=-10),
    dict(layer="far", s=.34, d=1, y0=150, amp=6, f=3, ph=3, D=12, flap=.75, b=-9),
    dict(layer="far", s=.45, d=-1, y0=96, amp=10, f=1, ph=4, D=12, flap=.8, b=-2),
    # mid layer
    dict(layer="mid", s=.80, d=1, y0=112, amp=18, f=2, ph=0, D=6, flap=.6, b=-2, dive=(.45, 90, .06)),
    dict(layer="mid", s=.95, d=-1, y0=62, amp=14, f=1.5, ph=2, D=6, flap=.5, b=-5),
    dict(layer="mid", s=.85, d=1, y0=190, amp=16, f=2, ph=1, D=12, flap=.6, b=-6, dive=(.3, 70, .06)),
    dict(layer="mid", s=1.0, d=-1, y0=140, amp=20, f=1, ph=5, D=6, flap=.5, b=-1),
    dict(layer="mid", s=.75, d=1, y0=30, amp=10, f=2, ph=.3, D=12, flap=.6, b=-8),
    # near layer (large, black, crimson eyes, motion trails)
    dict(layer="near", s=1.7, d=1, y0=150, amp=25, f=1, ph=0, D=4, flap=.4, b=-1, dive=(.5, 110, .06), eye=1, ghost=1),
    dict(layer="near", s=2.0, d=-1, y0=90, amp=20, f=1, ph=1, D=6, flap=.5, b=-3.5, dive=(.7, 120, .07), eye=1, ghost=1),
    dict(layer="near", s=1.45, d=1, y0=215, amp=18, f=1.5, ph=2, D=12, flap=.5, b=-9, eye=1, ghost=1),
    dict(layer="near", s=1.8, d=-1, y0=50, amp=12, f=2, ph=4, D=4, flap=.4, b=-2.5),
]
COL = {"far": FAR, "mid": MID, "near": NEAR}
rnd = random.Random(7)
for i, r in enumerate(RAVENS):
    r["pts"] = flight_points(r["d"], r["y0"], r["amp"], r["f"], r["ph"], r.get("dive"))
    r["path"] = catmull(r["pts"])
    r["fb"] = -round(rnd.uniform(0, r["flap"]), 2)
    r["wob"] = rnd.choice([3, 4, 6])
    r["id"] = i


def raven_animated(r):
    col, s = COL[r["layer"]], r["s"]
    far_col = {"far": "#23252d", "mid": "#17181d", "near": "#0b0c10"}[r["layer"]]
    sc = f"scale({f(s)} {f(s * r['d'])})"
    nd = 1 if r["layer"] == "near" else 0
    vals = flap_values(nd)
    anim = (f'<animate attributeName="d" dur="{r["flap"]}s" begin="{r["fb"]}s" repeatCount="indefinite" '
            f'values="{vals}" keyTimes="{KT}" calcMode="spline" keySplines="{SPLINE}"/>')
    fb2 = round(r["fb"] - 0.07 * r["flap"], 3)
    anim2 = anim.replace(f'begin="{r["fb"]}s"', f'begin="{fb2}s"')
    first = wing_d(FLAP_CYCLE[0], SHOULDER, nd)
    far_wing = ""
    if r["layer"] != "far":
        far_wing = (f'<path d="{first}" fill="{far_col}" transform="translate(-2 -.5)">{anim2}</path>')
    rim = f' stroke="#2a2c34" stroke-width=".5" stroke-opacity=".6"' if r["layer"] == "near" else ""
    eye = ""
    if r.get("eye"):
        ex, ey = EYE_POS
        eye = (f'<circle cx="{ex}" cy="{ey}" r="3.4" fill="{EYE}" opacity=".3">'
               f'<animate attributeName="opacity" values=".18;.5;.18" dur="3s" repeatCount="indefinite"/></circle>'
               f'<circle cx="{ex}" cy="{ey}" r="1.15" fill="{EYE}"/>')
    inner = (f'{far_wing}<path d="{BODY}" fill="{col}"{rim}/>'
             f'<path d="{first}" fill="{col}"{rim}>{anim}</path>{eye}')
    bob = (f'<g><animateTransform attributeName="transform" type="translate" values="0 1.5;0 -2;0 1.5" '
           f'keyTimes="0;.45;1" dur="{r["flap"]}s" begin="{r["fb"]}s" repeatCount="indefinite"/>{inner}</g>')
    wob = (f'<g><animateTransform attributeName="transform" type="rotate" values="-3.5;3.5;-3.5" '
           f'dur="{r["wob"]}s" repeatCount="indefinite"/>{bob}</g>')
    motion = (f'<animateMotion dur="{r["D"]}s" begin="{r["b"]}s" repeatCount="indefinite" '
              f'rotate="auto" path="{r["path"]}"/>')
    out = f'<g>{motion}<g transform="{sc}">{wob}</g></g>'
    return out


def raven_ghosts(r):
    sc = f"scale({f(r['s'])} {f(r['s'] * r['d'])})"
    shape = BODY + wing_d(POSE_MIDDOWN)
    out = ""
    for k, (lag, op) in enumerate([(0.11, .22), (0.22, .11)]):
        out += (f'<g opacity="{op}"><animateMotion dur="{r["D"]}s" begin="{round(r["b"] + lag, 3)}s" '
                f'repeatCount="indefinite" rotate="auto" path="{r["path"]}"/>'
                f'<g transform="{sc}"><path d="{shape}" fill="{BURGUNDY}"/></g></g>')
    return out


def raven_static(r, t=T_STATIC):
    u = ((t - r["b"]) / r["D"]) % 1.0
    x, y, ang = point_on(r["pts"], u)
    phase = ((t - r["fb"]) / r["flap"]) % 1.0
    pose = pose_at(phase)
    col = COL[r["layer"]]
    far_col = {"far": "#23252d", "mid": "#17181d", "near": "#0b0c10"}[r["layer"]]
    far_pose = pose_at(((t - r["fb"] + 0.07 * r["flap"]) / r["flap"]) % 1.0)
    rim = ' stroke="#2a2c34" stroke-width=".5" stroke-opacity=".6"' if r["layer"] == "near" else ""
    eye = ""
    if r.get("eye"):
        ex, ey = EYE_POS
        eye = (f'<circle cx="{ex}" cy="{ey}" r="3.4" fill="{EYE}" opacity=".35"/>'
               f'<circle cx="{ex}" cy="{ey}" r="1.15" fill="{EYE}"/>')
    fw = "" if r["layer"] == "far" else f'<path d="{wing_d(far_pose)}" fill="{far_col}" transform="translate(-2 -.5)"/>'
    tr = f"translate({f(x)} {f(y)}) rotate({f(ang)}) scale({f(r['s'])} {f(r['s'] * r['d'])})"
    ghosts = ""
    if r.get("ghost"):
        shape = BODY + wing_d(POSE_MIDDOWN)
        for lag, op in [(0.11, .22), (0.22, .11)]:
            ug = ((t - r["b"] - lag) / r["D"]) % 1.0
            gx, gy, ga = point_on(r["pts"], ug)
            ghosts += (f'<g opacity="{op}" transform="translate({f(gx)} {f(gy)}) rotate({f(ga)}) '
                       f'scale({f(r["s"])} {f(r["s"] * r["d"])})"><path d="{shape}" fill="{BURGUNDY}"/></g>')
    return (ghosts + f'<g transform="{tr}">{fw}<path d="{BODY}" fill="{col}"{rim}/>'
            f'<path d="{wing_d(pose)}" fill="{col}"{rim}/>{eye}</g>')


# ------------------------------------------------------------------ scene pieces
def tree(x, y, height, seed, lean=0.0, color="#08090b", base=1.0, maxd=6):
    rr = random.Random(seed)
    levels = {}

    def branch(px, py, ang, ln, depth):
        x2, y2 = px + ln * math.sin(ang), py - ln * math.cos(ang)
        cx = (px + x2) / 2 + rr.uniform(-1, 1) * ln * .16
        cy = (py + y2) / 2 + rr.uniform(-1, 1) * ln * .10
        levels.setdefault(depth, []).append(f"M{f0(px)} {f0(py)}Q{f0(cx)} {f0(cy)} {f0(x2)} {f0(y2)}")
        if depth >= maxd:
            return
        for i in range(2 if rr.random() < .72 else 3):
            da = rr.uniform(.25, .7) * (1 if i % 2 == 0 else -1) + rr.uniform(-.12, .12)
            branch(x2, y2, ang + da, ln * rr.uniform(.62, .78), depth + 1)
    branch(x, y, lean, height * .30, 0)
    out = [f'<g fill="none" stroke="{color}" stroke-linecap="round">']
    for d in sorted(levels):
        w = max(.8, base * (11 - d * 1.5) * height / 300)
        out.append(f'<path d="{"".join(levels[d])}" stroke-width="{f(w)}"/>')
    out.append("</g>")
    return "".join(out)


def tomb(x, y, w, h, rot=0, kind="round", fill="#0a0b0e", rim="#24262c"):
    if kind == "round":
        d = f"M{f(x)} {f(y)}V{f(y - h + w / 2)}A{f(w / 2)} {f(w / 2)} 0 0 1 {f(x + w)} {f(y - h + w / 2)}V{f(y)}Z"
    elif kind == "broken":
        d = (f"M{f(x)} {f(y)}V{f(y - h * .7)}L{f(x + w * .25)} {f(y - h * .86)}L{f(x + w * .45)} {f(y - h * .66)}"
             f"L{f(x + w * .7)} {f(y - h * .8)}L{f(x + w)} {f(y - h * .55)}V{f(y)}Z")
    else:  # chamfered slab
        d = f"M{f(x)} {f(y)}V{f(y - h + w * .3)}L{f(x + w * .3)} {f(y - h)}H{f(x + w * .7)}L{f(x + w)} {f(y - h + w * .3)}V{f(y)}Z"
    return (f'<path d="{d}" fill="{fill}" stroke="{rim}" stroke-width=".8" '
            f'transform="rotate({rot} {f(x + w / 2)} {f(y)})"/>')


def arch_window(x, y, w, h, op=.75, flick=None):
    d = (f"M{f(x)} {f(y + h)}V{f(y + w * .9)}Q{f(x)} {f(y)} {f(x + w / 2)} {f(y - w * .5)}"
         f"Q{f(x + w)} {f(y)} {f(x + w)} {f(y + w * .9)}V{f(y + h)}Z")
    a = ""
    if flick:
        a = f'<animate attributeName="opacity" values="{op};{op * .45:.2f};{op}" dur="{flick}s" repeatCount="indefinite"/>'
    return f'<path d="{d}" fill="{BURGUNDY}" opacity="{op}">{a}</path>'


def cathedral(x0, yg):
    c = "#0b0c10"
    p = []
    p.append(f'<polygon points="{x0 + 55},{yg - 92} {x0 + 195},{yg - 152} {x0 + 335},{yg - 92}" fill="{c}"/>')
    p.append(f'<rect x="{x0 + 60}" y="{yg - 92}" width="270" height="92" fill="{c}"/>')
    # towers + spires
    for tx, tw, th, sh in [(x0, 74, 200, 118), (x0 + 296, 74, 160, 96)]:
        p.append(f'<rect x="{tx}" y="{yg - th}" width="{tw}" height="{th}" fill="{c}"/>')
        p.append(f'<polygon points="{tx - 5},{yg - th} {tx + tw / 2},{yg - th - sh} {tx + tw + 5},{yg - th}" fill="{c}"/>')
        for k in range(3):
            px = tx + 6 + k * (tw - 12) / 2
            p.append(f'<polygon points="{f(px - 5)},{yg - th} {f(px)},{yg - th - 26} {f(px + 5)},{yg - th}" fill="{c}"/>')
    # roof pinnacles
    for px in (x0 + 100, x0 + 195, x0 + 290):
        p.append(f'<polygon points="{px - 6},{yg - 100} {px},{yg - 132} {px + 6},{yg - 100}" fill="{c}"/>')
    # buttresses
    for bx in (x0 + 90, x0 + 150, x0 + 240, x0 + 300):
        p.append(f'<polygon points="{bx},{yg} {bx},{yg - 70} {bx + 12},{yg}" fill="{c}"/>')
    # lit pointed windows + plain rose window (no spokes)
    p.append(arch_window(x0 + 28, yg - 150, 18, 52, .8, 5))
    p.append(arch_window(x0 + 324, yg - 118, 18, 44, .6, 7))
    for wx in (x0 + 84, x0 + 124, x0 + 264, x0 + 304):
        p.append(arch_window(wx, yg - 64, 14, 40, .55))
    p.append(f'<circle cx="{x0 + 195}" cy="{yg - 98}" r="17" fill="{BURGUNDY}" opacity=".38"/>'
             f'<circle cx="{x0 + 195}" cy="{yg - 98}" r="17" fill="none" stroke="#050608" stroke-width="2.5"/>'
             f'<circle cx="{x0 + 195}" cy="{yg - 98}" r="8" fill="none" stroke="#050608" stroke-width="1.5"/>')
    p.append(arch_window(x0 + 182, yg - 40, 26, 40, .7))
    return "".join(p)


def gate(x, yg, w=145, h=104):
    c = "#050608"
    out = [f'<g transform="translate({x} {yg})" fill="{c}" stroke="{c}">']
    for px in (0, w - 14):
        out.append(f'<rect x="{px}" y="{-h}" width="14" height="{h}" stroke="none"/>'
                   f'<polygon points="{px - 2},{-h} {px + 16},{-h} {px + 7},{-h - 11}" stroke="none"/>'
                   f'<circle cx="{px + 7}" cy="{-h - 15}" r="3.6" stroke="none"/>')

    def leaf(x_start, n, gap, top, squeeze=1.0, hinge=0):
        s = f'<g transform="translate({hinge} 0) scale({squeeze} 1) translate({-hinge} 0)">'
        for i in range(n):
            bx = x_start + i * gap
            ty = -top + 16 * (1 - math.sin(math.pi * (i + .5) / n)) ** 1.2
            s += (f'<line x1="{f(bx)}" y1="0" x2="{f(bx)}" y2="{f(ty)}" stroke-width="2.2"/>'
                  f'<polygon points="{f(bx - 2.6)},{f(ty)} {f(bx)},{f(ty - 9)} {f(bx + 2.6)},{f(ty)}" stroke="none"/>')
        s += f'<circle cx="{f(x_start + (n - 1) * gap / 2)}" cy="{-top * .45}" r="8" fill="none" stroke-width="2"/></g>'
        return s
    inner = w - 28
    out.append(leaf(18, 7, 8.4, h - 10, squeeze=.55, hinge=14))                 # left leaf, ajar
    out.append(leaf(14 + inner / 2 + 6, 7, 8.4, h - 10))                       # right leaf
    out.append("</g>")
    return "".join(out)


def fog_layer(P, yc, count, rx_rng, ry_rng, alpha_id, seed, dur, direction, extra_h=0):
    rr = random.Random(seed)
    tile = [(rr.uniform(0, P), rr.uniform(-extra_h, extra_h), rr.uniform(*rx_rng), rr.uniform(*ry_rng)) for _ in range(count)]
    ell = []
    for j in range(-1, int(W / P) + 3):
        for (ex, ey, rx, ry) in tile:
            ell.append(f'<ellipse cx="{f(ex + j * P)}" cy="{f(yc + ey)}" rx="{f(rx)}" ry="{f(ry)}"/>')
    v = f"0 0;{-P * direction} 0"
    return (f'<g fill="url(#{alpha_id})"><animateTransform attributeName="transform" type="translate" '
            f'values="{v}" dur="{dur}s" repeatCount="indefinite"/>{"".join(ell)}</g>')


def clouds():
    rr = random.Random(21)
    out = []
    for i in range(16):
        cx, cy = rr.uniform(-40, W + 40), rr.uniform(8, 100)
        rx, ry = rr.uniform(150, 300), rr.uniform(20, 46)
        g = "cloudDark" if i % 3 else "cloudLight"
        out.append(f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="url(#{g})"/>')
    out.append(f'<ellipse cx="1060" cy="92" rx="260" ry="32" fill="url(#cloudRed)"/>')
    return "".join(out)


def defs():
    return f"""<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{OBSIDIAN}"/><stop offset=".55" stop-color="{CHARCOAL}"/><stop offset="1" stop-color="#1a1216"/></linearGradient>
<radialGradient id="moonGlow"><stop offset="0" stop-color="{BURGUNDY}" stop-opacity=".75"/><stop offset=".45" stop-color="{BURGUNDY}" stop-opacity=".25"/><stop offset="1" stop-color="{BURGUNDY}" stop-opacity="0"/></radialGradient>
<radialGradient id="cloudDark"><stop offset="0" stop-color="#050608" stop-opacity=".9"/><stop offset="1" stop-color="#050608" stop-opacity="0"/></radialGradient>
<radialGradient id="cloudLight"><stop offset="0" stop-color="{GRAVE}" stop-opacity=".85"/><stop offset="1" stop-color="{GRAVE}" stop-opacity="0"/></radialGradient>
<radialGradient id="cloudRed"><stop offset="0" stop-color="{CRIMSON}" stop-opacity=".5"/><stop offset="1" stop-color="{CRIMSON}" stop-opacity="0"/></radialGradient>
<radialGradient id="fogA"><stop offset="0" stop-color="{ASH}" stop-opacity=".075"/><stop offset="1" stop-color="{ASH}" stop-opacity="0"/></radialGradient>
<radialGradient id="fogB"><stop offset="0" stop-color="{ASH}" stop-opacity=".11"/><stop offset="1" stop-color="{ASH}" stop-opacity="0"/></radialGradient>
<radialGradient id="scrim"><stop offset="0" stop-color="{OBSIDIAN}" stop-opacity=".62"/><stop offset="1" stop-color="{OBSIDIAN}" stop-opacity="0"/></radialGradient>
<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".55" stop-color="{OBSIDIAN}" stop-opacity="0"/><stop offset="1" stop-color="{OBSIDIAN}" stop-opacity=".78"/></radialGradient>
<linearGradient id="horizon" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BURGUNDY}" stop-opacity="0"/><stop offset="1" stop-color="{BURGUNDY}" stop-opacity=".35"/></linearGradient>
</defs>"""


def title_block(x0):
    parts = []
    d, _ = text_path(CARDO_BOLD, "AYHAM ALHERSHEH", 20, x0, 166, 7)
    parts.append(f'<path d="{d}" fill="{ASH}"/>')
    d, wcd = text_path(CARDO_BOLD, "CD-DVD", 92, x0 - 4, 258, 2, prec=0)
    parts.append(f'<path d="{d}" fill="{BONE}"/>')
    parts.append(f'<rect x="{x0}" y="280" width="{f(wcd * .62)}" height="2" fill="{ACCENT}"/>'
                 f'<rect x="{f(x0 + wcd * .62 + 8)}" y="277" width="8" height="8" fill="{ACCENT}" transform="rotate(45 {f(x0 + wcd * .62 + 12)} 281)"/>')
    # tagline: separators in accent crimson
    segs = ["RED TEAM", "|", "PENETRATION TESTING", "|", "CYBERSECURITY"]
    cx = x0
    gap = 13
    for sgm in segs:
        d, wd = text_path(CRIMSON_SB, sgm, 13, cx, 312, 3)
        parts.append(f'<path d="{d}" fill="{ACCENT if sgm == "|" else ASH}"/>')
        cx += wd + gap + 3
    return "".join(parts), cx


def scene(animated=True, with_title=True):
    tx = 214
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="AYHAM ALHERSHEH, callsign CD-DVD. Ravens flying over a gothic cemetery at night.">'
         f'<title>AYHAM ALHERSHEH · CD-DVD · Red Team | Penetration Testing | Cybersecurity</title>',
         defs(), f'<rect width="{W}" height="{H}" fill="url(#sky)"/>']
    glow_anim = ('<animate attributeName="opacity" values=".8;1;.8" dur="6s" repeatCount="indefinite"/>' if animated else "")
    s.append(f'<circle cx="1060" cy="105" r="280" fill="url(#moonGlow)">{glow_anim}</circle>')
    s.append(f'<circle cx="1060" cy="105" r="44" fill="{BONE}" opacity=".10"/>')
    s.append(f'<circle cx="1050" cy="97" r="10" fill="{BONE}" opacity=".05"/><circle cx="1074" cy="118" r="6" fill="{BONE}" opacity=".05"/>')
    s.append(clouds())
    s.append(f'<rect y="250" width="{W}" height="120" fill="url(#horizon)"/>')

    def layer(name):
        rs = [r for r in RAVENS if r["layer"] == name]
        if animated:
            body = "".join(raven_ghosts(r) if r.get("ghost") else "" for r in rs) + "".join(raven_animated(r) for r in rs)
        else:
            body = "".join(raven_static(r) for r in rs)
        return f'<g>{body}</g>'
    s.append(layer("far"))
    s.append(cathedral(920, 345))
    # far hill, far tombstones
    s.append(f'<path d="M0 352C220 330 420 354 640 340S1040 324 1280 342V{H}H0Z" fill="#0c0e12"/>')
    ft = "".join(tomb(x, 346 + (i % 3) * 3, 9 + (i % 2) * 3, 16 + (i * 7) % 10, (i * 13) % 14 - 7, ["round", "slab", "broken"][i % 3],
                      fill="#090a0d", rim="#1a1c21") for i, x in enumerate(range(30, 1270, 61)))
    s.append(ft)
    if animated:
        s.append(fog_layer(320, 330, 4, (110, 200), (16, 28), "fogA", 5, 12, 1))
    else:
        s.append(static_fog(320, 330, 4, (110, 200), (16, 28), "fogA", 5))
    # trees + gate
    s.append(f'<g>{tree(1236, 430, 330, 3, -.10)}</g>')
    s.append(f'<g>{tree(725, 375, 92, 7, .12, color="#07080a")}</g>')
    s.append(f'<g>{tree(10, 430, 215, 11, .10)}</g>')
    s.append(gate(745, 356))
    s.append(layer("mid"))
    # ground + tombstones
    s.append(f'<path d="M0 372C180 356 330 380 560 368S900 352 1280 366V{H}H0Z" fill="#060709" stroke="#17191e" stroke-width="1"/>')
    stones = [(18, 392, 24, 40, -4, "round"), (60, 400, 20, 30, 6, "broken"), (140, 395, 26, 36, -8, "slab"),
              (260, 402, 18, 24, 3, "round"), (400, 398, 24, 30, 10, "broken"), (520, 404, 18, 22, -5, "slab"),
              (700, 394, 28, 44, -3, "round"), (780, 402, 22, 30, 9, "broken"), (850, 396, 26, 40, -6, "slab"),
              (940, 404, 20, 24, 4, "round"), (1010, 392, 30, 48, -2, "broken"), (1100, 400, 24, 34, 7, "round"),
              (1170, 396, 28, 42, -9, "slab"), (1236, 404, 22, 26, 5, "broken")]
    s.append("".join(tomb(x, y, w, h, rot, k, fill="#050608", rim="#2e3037") for x, y, w, h, rot, k in stones))
    if animated:
        s.append(fog_layer(240, 392, 5, (130, 260), (20, 38), "fogB", 9, 12, -1, extra_h=8))
    else:
        s.append(static_fog(240, 392, 5, (130, 260), (20, 38), "fogB", 9, extra_h=8))
    if with_title:
        s.append(f'<ellipse cx="460" cy="236" rx="470" ry="170" fill="url(#scrim)"/>')
        s.append(f'<g transform="translate(58 142) scale(.2656)">{emblem_inner()}</g>')
        tb, _end = title_block(tx)
        s.append(tb)
    s.append(layer("near"))
    s.append(f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')
    if animated:
        # fallback for viewers that ignore SMIL: static ravens, removed instantly where SMIL runs
        fb = "".join(raven_static(r) for r in RAVENS)
        s.append(f'<g id="fallback-static-ravens">{fb}<set attributeName="display" to="none" begin="0s" fill="freeze"/></g>')
    s.append("</svg>\n")
    out = "".join(s)
    if not animated:  # the static variant must contain no animation at all
        out = re.sub(r"<animate[^>]*/>", "", out)
    return out


def static_fog(P, yc, count, rx_rng, ry_rng, alpha_id, seed, extra_h=0):
    rr = random.Random(seed)
    tile = [(rr.uniform(0, P), rr.uniform(-extra_h, extra_h), rr.uniform(*rx_rng), rr.uniform(*ry_rng)) for _ in range(count)]
    ell = []
    for j in range(-1, int(W / P) + 3):
        for (ex, ey, rx, ry) in tile:
            ell.append(f'<ellipse cx="{f(ex + j * P - 60)}" cy="{f(yc + ey)}" rx="{f(rx)}" ry="{f(ry)}"/>')
    return f'<g fill="url(#{alpha_id})">{"".join(ell)}</g>'


# ------------------------------------------------------------------ divider / terminal / snake
def divider_svg():
    flap = (f'<animate attributeName="d" dur="1.2s" repeatCount="indefinite" values="{flap_values()}" '
            f'keyTimes="{KT}" calcMode="spline" keySplines="{SPLINE}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 44" width="1280" height="44" role="img" aria-label="section divider">'
            f'<defs><linearGradient id="l" x1="0" x2="1"><stop offset="0" stop-color="{ASH}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{ASH}" stop-opacity=".55"/></linearGradient>'
            f'<linearGradient id="r" x1="0" x2="1"><stop offset="0" stop-color="{ASH}" stop-opacity=".55"/>'
            f'<stop offset="1" stop-color="{ASH}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect x="60" y="21.5" width="500" height="1" fill="url(#l)"/><rect x="720" y="21.5" width="500" height="1" fill="url(#r)"/>'
            f'<rect x="574" y="18" width="7" height="7" fill="{ACCENT}" transform="rotate(45 577.5 21.5)"><animate attributeName="opacity" values=".4;1;.4" dur="3s" repeatCount="indefinite"/></rect>'
            f'<rect x="699" y="18" width="7" height="7" fill="{ACCENT}" transform="rotate(45 702.5 21.5)"><animate attributeName="opacity" values="1;.4;1" dur="3s" repeatCount="indefinite"/></rect>'
            f'<g transform="translate(640 27) scale(.42)"><path d="{BODY}" fill="{ASH}"/>'
            f'<path d="{wing_d(POSE_UP)}" fill="{ASH}">{flap}</path>'
            f'<circle cx="{EYE_POS[0]}" cy="{EYE_POS[1]}" r="1.6" fill="{EYE}"/></g></svg>\n')


TERM_BG = "#0d0f13"
FONT = "'DejaVu Sans Mono','SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace"


def terminal_svg():
    Wt, Ht, T = 880, 300, 20.0
    cw, fs = 8.2, 13.6
    lines = [
        ("# decorative animation: no commands are run and nothing is scanned", "c", 0.6, .018),
        ("$ whoami", "p", 2.2, .07),
        ("AYHAM ALHERSHEH  /  callsign: CD-DVD", "o", 3.2, .025),
        ("$ cat direction.txt", "p", 4.9, .06),
        ("Red Team | Penetration Testing | Cybersecurity", "o", 6.3, .025),
        ("$ cat status.txt", "p", 8.2, .06),
        ("learning in the open: labs, notes and small tools. no shortcuts.", "o", 9.6, .022),
        ("$ ", "p", 12.0, .06),
    ]
    y0, lh, x0 = 88, 26, 28
    body, covers = [], []
    for i, (txt, kind, ts, dt) in enumerate(lines):
        y = y0 + i * lh
        fill = {"c": "#6f6b66", "p": BONE, "o": ASH}[kind]
        esc = txt.replace("&", "&amp;").replace("<", "&lt;")
        if kind == "p":
            esc = f'<tspan fill="{ACCENT}">$</tspan>{esc[1:]}'
        body.append(f'<text x="{x0}" y="{y}" font-family="{FONT}" font-size="{fs}" fill="{fill}" xml:space="preserve">{esc}</text>')
        n = len(txt)
        kts, vals = ["0"], [f(x0)]
        for c in range(1, n + 1):
            kts.append("%.5f" % ((ts + c * dt) / T))
            vals.append(f(x0 + c * cw))
        kts.append("1")
        vals.append(f(x0 + n * cw))
        covers.append(f'<rect x="1200" y="{y - 17}" width="1200" height="24" fill="{TERM_BG}">'
                      f'<animate attributeName="x" calcMode="discrete" dur="{T}s" repeatCount="indefinite" '
                      f'keyTimes="{";".join(kts)}" values="{";".join(vals)}"/></rect>')
    cursor_x = x0 + 2 * cw
    cursor_y = y0 + 7 * lh
    cursor = (f'<rect x="{f(cursor_x)}" y="{cursor_y - 13}" width="8" height="16" fill="{ASH}" opacity="0">'
              f'<animate attributeName="opacity" values="0;0;1;0;1;0;1;0;1;0" keyTimes="0;.59;.6;.64;.68;.72;.76;.8;.84;.88" dur="{T}s" repeatCount="indefinite" calcMode="discrete"/></rect>')
    fade = (f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;.9;.97;1" dur="{T}s" repeatCount="indefinite"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wt} {Ht}" width="{Wt}" height="{Ht}" role="img" '
            f'aria-label="Decorative terminal animation introducing AYHAM ALHERSHEH, callsign CD-DVD. No real commands are executed.">'
            f'<title>Decorative terminal. Nothing here is executed.</title>'
            f'<rect width="{Wt}" height="{Ht}" rx="12" fill="{TERM_BG}"/>'
            f'<rect x=".5" y=".5" width="{Wt - 1}" height="{Ht - 1}" rx="12" fill="none" stroke="{GRAVE}"/>'
            f'<path d="M0 12A12 12 0 0 1 12 0H{Wt - 12}A12 12 0 0 1 {Wt} 12V38H0Z" fill="{CHARCOAL}"/>'
            f'<rect y="38" width="{Wt}" height="1" fill="{GRAVE}"/>'
            f'<circle cx="26" cy="19" r="5.5" fill="{GRAVE}"/><circle cx="46" cy="19" r="5.5" fill="{GRAVE}"/><circle cx="66" cy="19" r="5.5" fill="{CRIMSON}"/>'
            f'<text x="{Wt / 2}" y="23.5" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#6f6b66">cd-dvd  /  decorative terminal, not interactive</text>'
            f'<g>{fade}{"".join(body)}{"".join(covers)}{cursor}</g></svg>\n')


def snake_placeholder_svg():
    cols, rows, cell, gap = 53, 7, 12, 4
    Wt, Ht = cols * (cell + gap) + 8, rows * (cell + gap) + 38
    cells = (f'<defs><pattern id="g" width="{cell + gap}" height="{cell + gap}" patternUnits="userSpaceOnUse">'
             f'<rect width="{cell}" height="{cell}" rx="2.5" fill="{CHARCOAL}" stroke="{GRAVE}" stroke-width=".6"/></pattern></defs>'
             f'<rect x="4" y="4" width="{cols * (cell + gap)}" height="{rows * (cell + gap)}" fill="url(#g)"/>')
    # decorative serpentine path through the first columns (placeholder only, no contribution data)
    pts = []
    for c in range(0, cols):
        rr = range(rows) if c % 2 == 0 else range(rows - 1, -1, -1)
        for r in rr:
            pts.append((4 + c * (cell + gap) + cell / 2, 4 + r * (cell + gap) + cell / 2))
    path = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)
    segs = ""
    for k in range(7):
        op = 1 - k * .12
        segs += (f'<rect x="-6" y="-6" width="12" height="12" rx="3" fill="{ACCENT if k == 0 else CRIMSON}" opacity="{op:.2f}">'
                 f'<animateMotion dur="40s" begin="{-k * .5}s" repeatCount="indefinite" path="{path}"/></rect>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wt} {Ht}" width="{Wt}" height="{Ht}" role="img" '
            f'aria-label="Contribution snake placeholder. The snake workflow replaces this file with your real contribution graph.">'
            f'<title>Placeholder: replaced by the snake workflow</title>{cells}{segs}'
            f'<text x="{Wt / 2}" y="{Ht - 8}" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="#6f6b66">'
            f'placeholder grid. the snake workflow replaces this file with your real contribution graph</text></svg>\n')


def badge_svg(label, fg, bg, stroke):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 112 22" width="112" height="22" role="img" aria-label="{label}">'
            f'<title>{label}</title><rect x=".5" y=".5" width="111" height="21" rx="4" fill="{bg}" stroke="{stroke}"/>'
            f'<text x="56" y="14.6" text-anchor="middle" font-family="Verdana,\'DejaVu Sans\',Arial,sans-serif" font-size="9.5" '
            f'font-weight="700" letter-spacing="1.4" fill="{fg}">{label}</text></svg>\n')


def write(name, text):
    with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"wrote {name}: {len(text.encode()) / 1024:.1f} KB")


if __name__ == "__main__":
    write("cd-dvd-emblem.svg", emblem_svg())
    write("cd-dvd-avatar.svg", avatar_svg())
    write("ravens-animated.svg", scene(animated=True))
    write("ravens-static.svg", scene(animated=False))
    write("section-divider.svg", divider_svg())
    write("terminal-animation.svg", terminal_svg())
    write("contribution-snake.svg", snake_placeholder_svg())
    write("status-completed.svg", badge_svg("COMPLETED", BONE, CHARCOAL, ASH))
    write("status-in-progress.svg", badge_svg("IN PROGRESS", "#D9A0A9", BURGUNDY, ACCENT))
    write("status-planned.svg", badge_svg("PLANNED", ASH, CHARCOAL, GRAVE))
