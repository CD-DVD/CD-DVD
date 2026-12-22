"""Shared helpers for the CD-DVD asset generator (palette, outlined text, raven geometry)."""
import math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

# ---- palette (from the brief) -------------------------------------------
OBSIDIAN = "#08090B"
CHARCOAL = "#111318"
GRAVE = "#202126"
BURGUNDY = "#3D1119"
CRIMSON = "#641D27"
ASH = "#A7A19A"
BONE = "#D8D4D0"
EYE = "#A8283A"  # brightened crimson, used only for tiny emissive raven eyes

FONT_DIR = "/usr/share/fonts/truetype/google-fonts/ofl"
CARDO_BOLD = f"{FONT_DIR}/cardo/Cardo-Bold.ttf"
CRIMSON_SB = f"{FONT_DIR}/crimsontext/CrimsonText-SemiBold.ttf"

_fonts = {}


def f(v):
    s = ("%.1f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def f0(v):
    s = "%d" % round(v)
    return "0" if s == "-0" else s


def _font(path):
    if path not in _fonts:
        t = TTFont(path)
        _fonts[path] = (t, t.getGlyphSet(), t.getBestCmap(), t["head"].unitsPerEm, t["hmtx"])
    return _fonts[path]


def text_width(path, text, size, spacing=0.0):
    _, _, cmap, upm, hmtx = _font(path)
    w = 0.0
    for ch in text:
        w += hmtx[cmap[ord(ch)]][0] * size / upm + spacing
    return w - spacing


def text_path(path, text, size, x, y, spacing=0.0, anchor="start", prec=1):
    """Return (svg path data, width) for text converted to outlines."""
    _, gs, cmap, upm, hmtx = _font(path)
    sc = size / upm
    width = text_width(path, text, size, spacing)
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    pen = SVGPathPen(gs, ntos=(lambda v: ("%.1f" % v).rstrip("0").rstrip(".")) if prec else (lambda v: "%d" % round(v)))
    cx = x
    for ch in text:
        g = cmap[ord(ch)]
        tp = TransformPen(pen, (sc, 0, 0, -sc, cx, y))
        gs[g].draw(tp)
        cx += hmtx[g][0] * sc + spacing
    return pen.getCommands(), width


# ---- raven geometry (faces +x, origin near body centre, ~80 units long) --
BODY = ("M-16 -1C-10 -8 4 -9.5 13 -10.5C15 -15 23 -16 27 -12.5L46 -8L44.5 -6.6L29 -5"
        "C27 -3.5 23 -1 18.5 .5C12 6.5 0 8.5 -8 5.5C-11 4.5 -13.5 3.5 -16 3"
        "L-42 9L-37.5 1.5L-43.5 -2Z")
EYE_POS = (23.5, -11)
SHOULDER = (2, -6)
LIN = 24  # inner (arm) length; outer wing is skinned beyond it

# wing outline in (a = distance along arm, b = chord toward trailing edge)
_WP = [(0, -1), (10, -3), (20, -4), (32, -3), (42, -1.5), (50, .5),
             (51, 3), (45, 3.5), (47, 7), (40, 7.5), (41, 11), (34, 11),
             (35, 14.5), (28, 14), (29, 17.5), (22, 16), (21, 19), (16, 18),
             (14, 21), (9, 19.5), (7, 22), (3, 20), (0, 16)]
WING_POLY = [(a * 1.2, b * 0.85) for a, b in _WP]

# keyframes: (arm angle, outer angle, chord angle) degrees. angle 0 = straight up, 90 = straight back
POSE_UP = (12, 2, 12)
POSE_MIDDOWN = (65, 50, 30)
POSE_DOWN = (120, 128, -42)
POSE_MIDUP = (75, 100, -28)
FLAP_CYCLE = [POSE_UP, POSE_MIDDOWN, POSE_DOWN, POSE_MIDUP, POSE_UP]
FLAP_KEYTIMES = [0, 0.22, 0.45, 0.75, 1]


def _vec(deg):
    r = math.radians(deg)
    return (-math.sin(r), -math.cos(r))


def wing_d(pose, shoulder=SHOULDER, nd=1):
    q = f if nd else f0
    phi_in, phi_out, alpha = pose
    ui, uo = _vec(phi_in), _vec(phi_out)
    a = math.radians(alpha)
    n = (-math.cos(a), math.sin(a))
    sx, sy = shoulder
    wx, wy = sx + LIN * ui[0], sy + LIN * ui[1]
    pts = []
    for (aa, bb) in WING_POLY:
        if aa <= LIN:
            bx, by = sx + aa * ui[0], sy + aa * ui[1]
        else:
            bx, by = wx + (aa - LIN) * uo[0], wy + (aa - LIN) * uo[1]
        pts.append((bx + bb * n[0], by + bb * n[1]))
    return "M" + "L".join(f"{q(x)} {q(y)}" for x, y in pts) + "Z"


def flap_values(nd=1):
    return ";".join(wing_d(p, SHOULDER, nd) for p in FLAP_CYCLE)


def pose_at(phase):
    """Interpolated pose for phase in [0,1) (used to freeze static frames)."""
    for i in range(len(FLAP_KEYTIMES) - 1):
        t0, t1 = FLAP_KEYTIMES[i], FLAP_KEYTIMES[i + 1]
        if t0 <= phase <= t1:
            k = (phase - t0) / (t1 - t0)
            k = k * k * (3 - 2 * k)
            a, b = FLAP_CYCLE[i], FLAP_CYCLE[i + 1]
            return tuple(a[j] + (b[j] - a[j]) * k for j in range(3))
    return FLAP_CYCLE[0]


# ---- smooth paths --------------------------------------------------------
def catmull(pts):
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i > 0 else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{f(c1[0])} {f(c1[1])} {f(c2[0])} {f(c2[1])} {f(p2[0])} {f(p2[1])}"
    return d


def flight_points(direction, y0, amp, freq, phase, dive=None, x0=-170, x1=1450, n=40):
    pts = []
    for i in range(n + 1):
        u = i / n
        x = x0 + (x1 - x0) * u if direction > 0 else x1 - (x1 - x0) * u
        y = y0 + amp * math.sin(2 * math.pi * freq * u + phase)
        if dive:
            ud, depth, wd = dive
            y += depth * math.exp(-((u - ud) / wd) ** 2)
        pts.append((x, y))
    return pts


def point_on(pts, u):
    """Position and heading (deg) at fraction u along a sampled flight path."""
    n = len(pts) - 1
    u = u % 1.0
    i = min(int(u * n), n - 1)
    k = u * n - i
    x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k
    y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k
    ang = math.degrees(math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0]))
    return x, y, ang
