# SPDX-License-Identifier: MIT
"""Fabrication drawing set for the BOSE Phase III alt-azimuth mount.

One A4 landscape sheet per fabricated part plus an assembly overview (D00).
First-angle projection, millimetres. All page coordinates are paper mm.

Run:  python bose_mount_drawings.py   (next to bom.txt and ieee_style.py)
"""
import json, math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)          # needed because -I drops the script folder
import ieee_style                 # noqa: E402  (fonts, black/grey rcParams)

import matplotlib.pyplot as plt   # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages            # noqa: E402
from matplotlib.patches import Arc, Circle, Polygon             # noqa: E402

ROOT = os.path.dirname(HERE)
# Run inside the project (writes files/ and _prep/drawings/) or alone next to bom.json (writes here).
_inproject = os.path.isdir(os.path.join(ROOT, "files"))
PDF = os.path.join(ROOT, "files", "BOSE-mount-fabrication-drawings.pdf") if _inproject else os.path.join(HERE, "BOSE-mount-fabrication-drawings.pdf")
PNGDIR = os.path.join(ROOT, "_prep", "drawings") if _inproject else os.path.join(HERE, "drawings")

K, G, LG = ieee_style.BLACK, ieee_style.DARK, ieee_style.PALE
PW, PH = 297.0, 210.0
THICK, THIN, HID = 0.95, 0.45, 0.55
FS = 8.5                          # dimension text, pt
NSHEETS = 14
PROJECT = "BOSE Antenna Phase III \u2013 H-line telescope mount"
RHO = 7850e-9                     # kg/mm^3, mild steel
_bp = [p for p in (os.path.join(HERE, "bom.txt"), os.path.join(HERE, "bom.json"), os.path.join(ROOT, "cad", "out", "bom.json")) if os.path.exists(p)]
if not _bp:
    sys.exit("missing bom.txt: put it next to this script (it is attached on the page)")
BOM = {r["part"][:3]: r["unit_mass_kg"] for r in json.load(open(_bp[0]))["bom"]}   # title-block masses


def shs_mass(mean_len):
    return (50 ** 2 - 46 ** 2) * mean_len * RHO


def tube_mass(od, t, length):
    return math.pi / 4 * (od ** 2 - (od - 2 * t) ** 2) * length * RHO


def disc_mass(d, t):
    return math.pi / 4 * d * d * t * RHO


# ------------------------------------------------------------------ primitives
class Sheet:
    def __init__(self):
        self.fig = plt.figure(figsize=(PW / 25.4, PH / 25.4))
        a = self.ax = self.fig.add_axes([0, 0, 1, 1])
        a.set_xlim(0, PW)
        a.set_ylim(0, PH)
        a.axis("off")

    def line(self, pts, lw=THICK, ls="-", c=K, z=3):
        xs, ys = zip(*pts)
        self.ax.plot(xs, ys, color=c, lw=lw, ls=ls, solid_capstyle="butt",
                     solid_joinstyle="miter", zorder=z)

    def poly(self, pts, lw=THICK, fc="none", z=3, hatch=None):
        self.ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=K, lw=lw,
                                  zorder=z, hatch=hatch, joinstyle="miter"))

    def rect(self, x, y, w, h, lw=THICK, fc="none", z=3, hatch=None):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], lw, fc, z, hatch)

    def circle(self, x, y, r, lw=THICK, ls="-", fc="none", z=3):
        self.ax.add_patch(Circle((x, y), r, fc=fc, ec=K, lw=lw, ls=ls, zorder=z))

    def hidden(self, pts):
        self.line(pts, lw=HID, ls=(0, (5, 2.5)))

    def centre(self, p, q):
        self.line([p, q], lw=0.35, ls=(0, (14, 2.5, 2.5, 2.5)), c=G, z=4)

    def cross(self, x, y, r, ext=2.0):
        self.centre((x - r - ext, y), (x + r + ext, y))
        self.centre((x, y - r - ext), (x, y + r + ext))

    def text(self, x, y, s, size=FS, ha="center", va="center", bg=False,
             rot=0, bold=False, z=6):
        box = dict(boxstyle="square,pad=0.08", fc="white", ec="none") if bg else None
        self.ax.text(x, y, s, fontsize=size, ha=ha, va=va, rotation=rot,
                     rotation_mode="anchor", bbox=box, zorder=z,
                     fontweight="bold" if bold else "normal", linespacing=1.25)

    def arrow(self, tip, direction, L=2.6, W=0.85):
        dx, dy = direction
        n = math.hypot(dx, dy)
        dx, dy = dx / n, dy / n
        bx, by = tip[0] - dx * L, tip[1] - dy * L
        self.ax.add_patch(Polygon([tip, (bx - dy * W / 2, by + dx * W / 2),
                                   (bx + dy * W / 2, by - dx * W / 2)],
                                  closed=True, fc=K, ec=K, lw=0.2, zorder=5))

    # ------------------------------------------------------------ dimensions
    def dim(self, p1, p2, off, label, size=FS, outside=None, shift=0.0):
        """Aligned dimension between p1 and p2, dimension line offset `off`
        to the left of the direction p1->p2 (negative = right)."""
        (x1, y1), (x2, y2) = p1, p2
        L = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        nx, ny = -uy, ux
        s = 1 if off >= 0 else -1
        a = (x1 + nx * off, y1 + ny * off)
        b = (x2 + nx * off, y2 + ny * off)
        for p, q in ((p1, a), (p2, b)):
            if abs(off) > 2:
                self.line([(p[0] + nx * s * 1.0, p[1] + ny * s * 1.0),
                           (q[0] + nx * s * 1.8, q[1] + ny * s * 1.8)], lw=THIN)
        ang = math.degrees(math.atan2(uy, ux))
        if ang > 90.01:
            ang -= 180
        elif ang <= -89.99:
            ang += 180
        tx, ty = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
        if outside is None:
            outside = L < 9
        if outside:
            self.line([(a[0] - ux * 6, a[1] - uy * 6), (b[0] + ux * 6, b[1] + uy * 6)], lw=THIN)
            self.arrow(a, (ux, uy))
            self.arrow(b, (-ux, -uy))
            w = len(label) * size * 0.19
            m = (b[0] + ux * (7 + w / 2 + shift), b[1] + uy * (7 + w / 2 + shift))
            self.text(m[0], m[1], label, size, bg=True, rot=ang)
        else:
            self.line([a, b], lw=THIN)
            self.arrow(a, (-ux, -uy))
            self.arrow(b, (ux, uy))
            m = ((a[0] + b[0]) / 2 + ux * shift + tx * 1.9,
                 (a[1] + b[1]) / 2 + uy * shift + ty * 1.9)
            self.text(m[0], m[1], label, size, rot=ang, bg=True)

    def hdim(self, x1, y1, x2, y2, ydim, label, **kw):
        """Horizontal dimension, extension lines from (x1,y1) and (x2,y2)."""
        for x, y in ((x1, y1), (x2, y2)):
            s = 1 if ydim >= y else -1
            if abs(ydim - y) > 2:
                self.line([(x, y + s), (x, ydim + 1.8 * s)], lw=THIN)
        self.dim((x1, ydim), (x2, ydim), 0, label, **kw)

    def vdim(self, x1, y1, x2, y2, xdim, label, **kw):
        for x, y in ((x1, y1), (x2, y2)):
            s = 1 if xdim >= x else -1
            if abs(xdim - x) > 2:
                self.line([(x + s, y), (xdim + 1.8 * s, y)], lw=THIN)
        self.dim((xdim, y1), (xdim, y2), 0, label, **kw)

    def angle(self, c, r, a1, a2, label, lpos=None, size=FS):
        """Arc dimension about c from a1 to a2 (degrees, ccw)."""
        self.ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=a1, theta2=a2, lw=THIN, ec=K, zorder=4))
        for a, sgn in ((a1, -1), (a2, 1)):
            t = math.radians(a)
            tip = (c[0] + r * math.cos(t), c[1] + r * math.sin(t))
            self.arrow(tip, (-math.sin(t) * sgn, math.cos(t) * sgn), L=2.2, W=0.75)
        if lpos is None:
            m = math.radians((a1 + a2) / 2)
            lpos = (c[0] + (r + 4.5) * math.cos(m), c[1] + (r + 4.5) * math.sin(m))
        self.text(lpos[0], lpos[1], label, size, bg=True)

    def leader(self, tip, elbow, label, size=FS, side=1):
        end = (elbow[0] + 3 * side, elbow[1])
        self.line([tip, elbow, end], lw=THIN)
        self.arrow(tip, (tip[0] - elbow[0], tip[1] - elbow[1]))
        self.text(end[0] + side, end[1], label, size, ha="left" if side > 0 else "right", bg=True)

    def view_title(self, x, y, s):
        self.text(x, y, s, 8, bold=True)

    def notes(self, lines, x=14, y=42):
        self.text(x, y, "NOTES", 8.5, ha="left", bold=True)
        num = 0
        for i, ln in enumerate(lines):
            cont = ln.startswith(" ")
            num += 0 if cont else 1
            self.text(x + (4.3 if cont else 0), y - 5.2 * (i + 1),
                      ln.strip() if cont else "%d.  %s" % (num, ln), 8, ha="left")

    # ------------------------------------------------------------ frame
    def frame(self, no, part, name, material, qty, mass, scale, keep_mass=False):
        if part in BOM and not keep_mass:
            mass = "%.2f" % BOM[part]
        self.rect(7, 7, PW - 14, PH - 14, lw=1.3)
        x, y, w, h = PW - 7 - 122, 7, 122, 39
        self.rect(x, y, w, h, lw=1.1, fc="white", z=2)
        for yy in (y + 9, y + 18, y + 29):
            self.line([(x, yy), (x + w, yy)], lw=0.5)

        def cell(cx, cy, cw, ch, head, val, size=8.2):
            self.text(cx + 1.2, cy + ch - 2.1, head, 5.5, ha="left")
            self.text(cx + cw / 2, cy + (ch - 3) / 2 + 0.2, val, size)

        # row 1
        cell(x, y + 29, w, 10, "PROJECT", PROJECT, 9)
        # row 2
        cell(x, y + 18, 24, 11, "DWG / PART", part if part.startswith("D") else "D%02d / %s" % (no - 1, part), 8.5)
        cell(x + 24, y + 18, 98, 11, "PART NAME", name, 11)
        self.line([(x + 24, y + 18), (x + 24, y + 29)], lw=0.5)
        # row 3
        cols = [("MATERIAL", material, 52), ("QTY", str(qty), 12), ("MASS, EACH (kg)", mass, 26),
                ("SCALE", scale, 16), ("SHEET", "%d of %d" % (no, NSHEETS), 16)]
        cx = x
        for head, val, cw in cols:
            cell(cx, y + 9, cw, 9, head, val, 8 if len(val) < 30 else 7)
            if cx > x:
                self.line([(cx, y + 9), (cx, y + 18)], lw=0.5)
            cx += cw
        # row 4
        cols = [("REV", "A", 22), ("DRAWN", "BOSE Phase III team", 37),
                ("LICENCE", "CC BY-SA 4.0", 29)]
        cx = x
        for head, val, cw in cols:
            cell(cx, y, cw, 9, head, val, 7.6)
            cx += cw
            self.line([(cx, y), (cx, y + 9)], lw=0.5)
        # first-angle symbol: frustum (small end left) then the two circles
        self.text(cx + 1.2, y + 6.9, "FIRST ANGLE", 5.5, ha="left")
        sx, sy = cx + 5, y + 3.4
        self.poly([(sx, sy - 1.3), (sx + 8, sy - 2.6), (sx + 8, sy + 2.6), (sx, sy + 1.3)], lw=0.7)
        self.centre((sx - 1.5, sy), (sx + 9.5, sy))
        ccx = sx + 16
        self.circle(ccx, sy, 2.6, lw=0.7)
        self.circle(ccx, sy, 1.3, lw=0.7)
        self.cross(ccx, sy, 2.6, 0.8)
        self.text(PW - 8, y + h + 3, "Dimensions in mm.  General tolerance \u00b11 mm, angles \u00b10.5\u00b0, "
                  "unless noted.", 7.5, ha="right")


# ------------------------------------------------------------------ sheets
def d01():
    s = Sheet()
    k = 1 / 4.0
    x0 = 42.0                       # tip
    x1 = x0 + 750 * k
    w = 50 * k
    e = 25 / math.tan(math.radians(36))
    xe = x0 + e * k
    # front elevation (side of the tube)
    yf = 160.0
    s.view_title((x0 + x1) / 2, 188, "SIDE VIEW (elevation)")
    s.rect(x0, yf, x1 - x0, w)
    s.line([(xe, yf), (xe, yf + w)])
    s.hidden([(xe, yf + 2 * k), (x1, yf + 2 * k)])
    s.hidden([(xe, yf + w - 2 * k), (x1, yf + w - 2 * k)])
    s.vdim(x1, yf, x1, yf + w, x1 + 10, "50")
    # plan
    yc = 115.0
    s.poly([(x0, yc), (xe, yc + w / 2), (x1, yc + w / 2), (x1, yc - w / 2), (xe, yc - w / 2)])
    s.hidden([(xe, yc + w / 2 - 2 * k), (x1, yc + w / 2 - 2 * k)])
    s.hidden([(xe, yc - w / 2 + 2 * k), (x1, yc - w / 2 + 2 * k)])
    s.centre((x0 - 5, yc), (x1 + 5, yc))
    s.hdim(x0, yc, x1, yc + w / 2, 135, "750  (tip to foot end)")
    s.vdim(x1, yc - w / 2, x1, yc + w / 2, x1 + 10, "50")
    s.view_title(x1 - 22, 128, "PLAN VIEW")
    # detail of the pointed hub end, 1:1
    s.circle(x0 + 4, yc, 10, lw=THIN)
    s.text(x0 - 9, yc + 9, "A", 10, bold=True)
    m = 1.0
    tx, ty = 82.0, 72.0
    H = 25 * m
    ex = tx + e * m
    xr = tx + 75 * m
    s.line([(xr, ty + H), (ex, ty + H), (tx, ty), (ex, ty - H), (xr, ty - H)])
    s.line([(xr, ty + H + 2), (xr - 2, ty + 7), (xr + 2, ty - 7), (xr, ty - H - 2)], lw=THIN)
    s.hidden([(ex + 1.5, ty + H - 2 * m), (xr - 1, ty + H - 2 * m)])
    s.hidden([(ex + 1.5, ty - H + 2 * m), (xr - 1, ty - H + 2 * m)])
    s.centre((tx - 8, ty), (xr + 6, ty))
    s.line([(ex, ty + H), (ex, ty - H)], lw=THIN, c=G)
    s.hdim(tx, ty, ex, ty - H, ty - H - 6, "34.4")
    s.vdim(ex, ty - H, ex, ty + H, xr + 9, "50")
    s.angle((tx, ty), 17, 0, 36, "36\u00b0", lpos=(tx + 23.5, ty + 5.5))
    s.angle((tx, ty), 12, -36, 36, "72\u00b0", lpos=(tx - 17, ty + 5))
    s.line([(tx - 12, ty + 5), (tx - 2, ty + 5), (tx + 9.5, ty + 7.2)], lw=THIN)
    s.view_title(tx + 42, 101, "DETAIL A (1:1)")
    s.text(215, 78, "DETAIL A  (scale 1:1)\nPointed hub end, plan.\nBoth faces 36\u00b0 to the\n"
           "tube centreline; point\non the centreline.", 8.5, ha="left")
    s.text((x0 + x1) / 2, 151, "50 \u00d7 50 \u00d7 2 SHS, wall 2", 8.5)
    s.notes(["Deburr all cuts; foot end open.", "Foot end cut square.",
             "Cut five identical legs (legs sit 72\u00b0 apart)."])
    s.frame(2, "P01", "Leg", "MS SHS 50\u00d750\u00d72", 5, "%.2f" % shs_mass(750 - e / 2), "1:4")
    return s


def disc_sheet(no, part, name, d, t, holes, scale, scale_txt, qty, notes, mass):
    s = Sheet()
    cx, cy = 105.0, 127.0
    r = d / 2 * scale
    s.view_title(cx, 197, "FRONT VIEW (face)")
    s.circle(cx, cy, r)
    s.cross(cx, cy, r, 4)
    # edge view to the right
    ex = 215.0
    tw = t * scale
    s.rect(ex, cy - r, tw, 2 * r)
    s.centre((ex - 5, cy), (ex + tw + 5, cy))
    s.view_title(ex + tw / 2, 197, "SIDE VIEW")
    s.hdim(ex, cy - r, ex + tw, cy - r, cy - r - 8, "%g" % t)
    s.vdim(ex + tw, cy - r, ex + tw, cy + r, ex + tw + 12, "\u00d8%g" % d)
    if holes:
        a = 40 * scale
        for hx in (-a, a):
            for hy in (-a, a):
                s.circle(cx + hx, cy + hy, 4.25 * scale)
                s.cross(cx + hx, cy + hy, 4.25 * scale, 1.5)
                s.hidden([(ex, cy + hy + 4.25 * scale), (ex + tw, cy + hy + 4.25 * scale)])
                s.hidden([(ex, cy + hy - 4.25 * scale), (ex + tw, cy + hy - 4.25 * scale)])
        top = cy + a + 14
        s.hdim(cx - a, cy + a, cx + a, cy + a, top, "80")
        left = cx - r - 8
        s.vdim(cx - a, cy - a, cx - a, cy + a, left, "80")
        s.hdim(cx - a, cy - a, cx, cy, cy - a - 10, "40")
        s.vdim(cx + a, cy, cx + a, cy + a, cx + a + 11, "40")
        ang = math.radians(-45)
        hx, hy = cx + a + 4.25 * scale * math.cos(ang), cy - a + 4.25 * scale * math.sin(ang)
        s.leader((hx, hy), (cx + r + 8, cy - r + 8), "4 holes \u00d88.5")
    s.notes(notes)
    s.frame(no, part, name, "MS plate 5", qty, mass, scale_txt)
    return s


def d02():
    return disc_sheet(3, "P02", "Hub plate", 110, 5, False, 1.0, "1:1", 1,
                      ["Weld centred on the leg junction.", "Deburr all edges."],
                      "%.2f" % disc_mass(110, 5))


def d04():
    m = disc_mass(330, 5) - 4 * disc_mass(8.5, 5)
    return disc_sheet(5, "P04", "Turntable plate", 330, 5, True, 0.4, "1:2.5", 1,
                      ["Drill to suit actual bearing.",
                       "Holes on an 80 \u00d7 80 square (\u00b140 from the centre).", "Deburr all edges."],
                      "%.2f" % m)


def d03():
    s = Sheet()
    x0, cy, L, r = 30.0, 120.0, 200.0, 25.0
    s.view_title(x0 + L / 2, 172, "FRONT VIEW")
    s.rect(x0, cy - r, L, 2 * r)
    s.centre((x0 - 6, cy), (x0 + L + 6, cy))
    s.hdim(x0, cy - r, x0 + L, cy - r, cy - r - 12, "200")
    s.vdim(x0, cy - r, x0, cy + r, x0 - 12, "\u00d850")
    ex = 259.0
    s.view_title(ex, 172, "END VIEW")
    s.circle(ex, cy, r)
    s.cross(ex, cy, r, 4)
    s.text(x0 + L / 2, cy + 8, "solid round bar", 9, bg=True)
    s.notes(["Face both ends square, \u00b10.5.", "Solid bar; chamfer sharp edges before welding."])
    s.frame(4, "P03", "Pillar", "MS round bar \u00d850", 1, "%.2f" % disc_mass(50, 200), "1:1")
    return s


def section_aa(s, cx, cy, k, title="SECTION A\u2013A"):
    a, i = 25 * k, 23 * k
    s.rect(cx - a, cy - a, 2 * a, 2 * a, fc="white", hatch="//////")
    s.rect(cx - i, cy - i, 2 * i, 2 * i, fc="white", z=3.2)
    s.cross(cx, cy, a, 3)
    s.hdim(cx - a, cy - a, cx + a, cy - a, cy - a - 8, "50")
    s.vdim(cx + a, cy - a, cx + a, cy + a, cx + a + 8, "50")
    s.leader((cx - a + k, cy + a - k), (cx - a - 3, cy + a + 8), "wall 2", side=-1)
    s.view_title(cx, cy + a + 16, title + " (1:%g)" % round(1 / k, 2))


def cut_marks(s, x, y0, y1):
    for y, d in ((y1 + 7, -1), (y0 - 7, 1)):
        s.line([(x, y), (x, y + 4 * d)], lw=1.3)
        s.line([(x, y), (x + 5, y)], lw=THIN)
        s.arrow((x + 6.5, y), (1, 0))
        s.text(x - 3, y, "A", 9, bold=True)


def d05():
    s = Sheet()
    k = 0.25
    x0 = 24.0
    L, h = 860 * k, 50 * k
    x1 = x0 + L
    mid = (x0 + x1) / 2
    yf = 145.0
    s.view_title(mid, 190, "FRONT VIEW (elevation, long side down)")
    s.poly([(x0, yf), (x1, yf), (x1 - h, yf + h), (x0 + h, yf + h)])
    s.hidden([(x0 + 2 * k, yf + 2 * k), (x1 - 2 * k, yf + 2 * k)])
    s.hidden([(x0 + h - 2 * k, yf + h - 2 * k), (x1 - h + 2 * k, yf + h - 2 * k)])
    holes = [(-130, 10.5), (-40, 8.5), (40, 8.5), (130, 10.5)]
    for px, d in holes:
        X = mid + px * k
        for sg in (-1, 1):
            s.hidden([(X + sg * d / 2 * k, yf), (X + sg * d / 2 * k, yf + h)])
        s.centre((X, yf - 3), (X, yf + h + 3))
    s.centre((mid, yf - 6), (mid, yf + h + 6))
    s.hdim(x0 + h, yf + h, x1 - h, yf + h, yf + h + 9, "760  (top face)")
    s.hdim(x0, yf, x1, yf, yf - 10, "860  (long side)")
    s.angle((x0, yf), 14, 0, 45, "45\u00b0", lpos=(x0 + 20, yf + 6))
    s.angle((x1, yf), 14, 135, 180, "45\u00b0", lpos=(x1 - 20, yf + 6))
    cut_marks(s, mid - 60, yf, yf + h)
    # plan
    yc = 98.0
    s.rect(x0, yc - h / 2, L, h)
    s.line([(x0 + h, yc - h / 2), (x0 + h, yc + h / 2)])
    s.line([(x1 - h, yc - h / 2), (x1 - h, yc + h / 2)])
    s.centre((x0 - 5, yc), (x1 + 5, yc))
    s.centre((mid, yc - h / 2 - 5), (mid, yc + h / 2 + 5))
    for px, d in holes:
        X = mid + px * k
        s.circle(X, yc, d / 2 * k)
        s.centre((X, yc - 4), (X, yc + 4))
    s.hdim(mid - 40 * k, yc + 2, mid, yc + h / 2, yc + 14, "40", outside=False)
    s.hdim(mid, yc + h / 2, mid + 40 * k, yc + 2, yc + 14, "40", outside=False)
    s.hdim(mid - 130 * k, yc - 2, mid, yc - h / 2, yc - 14, "130")
    s.hdim(mid, yc - h / 2, mid + 130 * k, yc - 2, yc - 14, "130")
    s.leader((mid - 40 * k - 0.8, yc + 0.8), (mid - 30, yc + 20), "2 holes \u00d88.5 through", side=-1)
    s.leader((mid + 130 * k + 1, yc + 0.9), (mid + 48, yc + 16),
             "2 holes \u00d810.5 through")
    s.view_title(mid, 73, "PLAN VIEW")
    section_aa(s, 263, 135, 0.5)
    s.notes(["45\u00b0 mitres at both ends, to meet P07.",
             "\u00d88.5 holes at \u00b140 from centre: bearing bolts.",
             "\u00d810.5 holes at \u00b1130: lock screws; weld M10 nuts on top of the beam, over the holes.",
             "Holes on the tube centreline, through both walls."], y=43)
    s.frame(6, "P06", "Fork beam", "MS SHS 50\u00d750\u00d72", 1, "%.2f" % shs_mass(810), "1:4")
    return s


def d06():
    s = Sheet()
    k = 0.25
    L, h = 770 * k, 50 * k
    x0 = 28.0
    x1 = x0 + L
    yf = 135.0
    s.view_title((x0 + x1) / 2, 185, "FRONT VIEW (drawn lying down; mitred end at left)")
    s.poly([(x0, yf), (x1, yf), (x1, yf + h), (x0 + h, yf + h)])
    s.hidden([(x0 + 2 * k, yf + 2 * k), (x1, yf + 2 * k)])
    s.hidden([(x0 + h - 2 * k, yf + h - 2 * k), (x1, yf + h - 2 * k)])
    s.hdim(x0, yf, x1, yf, yf - 12, "770  (outside face)")
    s.hdim(x0 + h, yf + h, x1, yf + h, yf + h + 9, "(720)  inside face, reference")
    s.angle((x0, yf), 14, 0, 45, "45\u00b0", lpos=(x0 + 20, yf + 6))
    s.text(x1 + 3, yf + h / 2, "square cut\n(top)", 8, ha="left")
    cut_marks(s, x0 + 130, yf, yf + h)
    yc = 85.0
    s.rect(x0, yc - h / 2, L, h)
    s.line([(x0 + h, yc - h / 2), (x0 + h, yc + h / 2)])
    s.centre((x0 - 5, yc), (x1 + 5, yc))
    s.view_title((x0 + x1) / 2, 68, "PLAN VIEW")
    section_aa(s, 260, 130, 0.5)
    s.notes(["45\u00b0 mitre at the bottom end, square cut at the top.",
             "Cut two; the mitred ends meet the ends of P06.", "Deburr all cuts."])
    s.frame(7, "P07", "Fork upright", "MS SHS 50\u00d750\u00d72", 2, "%.2f" % shs_mass(745), "1:4")
    return s


def d07():
    s = Sheet()
    x0, y0 = 55.0, 90.0
    s.view_title(x0 + 50, 180, "FRONT VIEW")
    s.rect(x0, y0, 100, 70)
    s.centre((x0 - 6, y0 + 35), (x0 + 106, y0 + 35))
    s.centre((x0 + 50, y0 - 6), (x0 + 50, y0 + 76))
    s.hdim(x0, y0, x0 + 100, y0, y0 - 14, "100")
    s.vdim(x0, y0, x0, y0 + 70, x0 - 14, "70")
    ex = 215.0
    s.view_title(ex + 2.5, 180, "SIDE VIEW")
    s.rect(ex, y0, 5, 70)
    s.centre((ex - 6, y0 + 35), (ex + 11, y0 + 35))
    s.hdim(ex, y0, ex + 5, y0, y0 - 14, "5")
    s.text(x0 + 50, y0 + 52, "sleeve axis parallel to this side", 8, bg=True)
    s.arrow((x0 + 80, y0 + 45), (1, 0))
    s.arrow((x0 + 20, y0 + 45), (-1, 0))
    s.line([(x0 + 20, y0 + 45), (x0 + 80, y0 + 45)], lw=THIN)
    s.notes(["Weld centred on the upright top.",
             "Sleeve (P09) welded on top, axis parallel to the 100 mm side.", "Deburr all edges."])
    s.frame(8, "P08", "Cap plate", "MS plate 5", 2, "%.2f" % (100 * 70 * 5 * RHO), "1:1")
    return s


def d08():
    s = Sheet()
    cy = 122.0
    x0, L = 62.0, 100.0 * 1.25
    k = 1.25
    R, r = 53 / 2 * k, 43 / 2 * k
    s.view_title(x0 + L / 2, 184, "SECTION B\u2013B (longitudinal)")
    for a, b in ((r, R), (-R, -r)):
        s.rect(x0, cy + a, L, b - a, fc="white", hatch="//////")
    s.line([(x0, cy - r), (x0, cy + r)])
    s.line([(x0 + L, cy - r), (x0 + L, cy + r)])
    s.centre((x0 - 8, cy), (x0 + L + 8, cy))
    s.hdim(x0, cy - R, x0 + L, cy - R, cy - R - 12, "100")
    s.vdim(x0, cy - R, x0, cy + R, x0 - 14, "\u00d853")
    s.vdim(x0 + L, cy - r, x0 + L, cy + r, x0 + L + 14, "\u00d843")
    ex = 240.0
    s.view_title(ex, 184, "END VIEW")
    s.circle(ex, cy, R)
    s.circle(ex, cy, r)
    s.cross(ex, cy, R, 5)
    s.line([(ex, cy + R + 4), (ex, cy + R + 9)], lw=1.3)
    s.line([(ex, cy - R - 4), (ex, cy - R - 9)], lw=1.3)
    for y in (cy + R + 9, cy - R - 9):
        s.line([(ex - 6, y), (ex, y)], lw=THIN)
        s.arrow((ex - 7.5, y), (-1, 0))
        s.text(ex + 4, y, "B", 9, bold=True)
    s.notes(["Bore 43 as supplied (53 OD x 5 wall); clean out scale and spatter",
             " so the 43 OD rubber bushes (P10) push in snug.",
             "Both sleeves must be coaxial within 0.5 mm; check with",
             " a straight bar before final welding."])
    s.frame(9, "P09", "Sleeve", "MS pipe OD53 \u00d7 5 wall", 2, "%.2f" % tube_mass(53, 5, 100), "1.25:1")
    return s


def thread(s, x_end, x_start, cy, r, rm):
    """Thin minor-diameter lines and the thread-end line."""
    for sg in (-1, 1):
        s.line([(x_start, cy + sg * rm), (x_end, cy + sg * rm)], lw=THIN)
    s.line([(x_start, cy - r), (x_start, cy + r)])


def pipe_end(s, ex, cy, R, r, title="END VIEW"):
    s.circle(ex, cy, R)
    if r:
        s.circle(ex, cy, r)
    s.cross(ex, cy, R, 5)
    s.view_title(ex, cy + R + 14, title)


def d09():
    s = Sheet()
    k = 0.5
    x0, L, cy = 35.0, 380 * k, 128.0
    R, r = 16.85 * k, 14.25 * k
    x1 = x0 + L
    s.view_title(x0 + L / 2, 170, "FRONT VIEW  (1:2)")
    s.rect(x0, cy - R, L, 2 * R)
    s.hidden([(x0, cy + r), (x1 - 25 * k, cy + r)])
    s.hidden([(x0, cy - r), (x1 - 25 * k, cy - r)])
    thread(s, x1, x1 - 25 * k, cy, R, R - 0.9)
    s.centre((x0 - 6, cy), (x1 + 6, cy))
    s.hdim(x0, cy - R, x1, cy - R, cy - R - 16, "380")
    s.hdim(x1 - 25 * k, cy + R, x1, cy + R, cy + R + 9, "25")
    s.leader((x1 - 6, cy - R + 0.2), (x1 + 3, cy - 20), "R 1 thread")
    s.text(x0 + 2, cy - R - 6, "inner end (to P14)", 8, ha="left")
    # bush seats: 145 to 255 from the inner end; the bushes sit 150.6 to 250.6 (sleeve 355-455 mm from the
    # centre, axle starts 204.4 mm from the centre), 5 mm extra each end for the +/-1 mm part tolerances
    s.hdim(x0, cy + R, x0 + 145 * k, cy + R, cy + R + 9, "145")
    s.hdim(x0 + 145 * k, cy + R, x0 + 255 * k, cy + R, cy + R + 9, "110")
    s.leader((x0 + 200 * k, cy + R), (x0 + 168 * k, cy + R + 24), "\u00d833.0\u201333.1 (bush seats)", side=-1)
    s.text(x1 - 17, cy + R + 9, "outer end", 8, ha="right")
    pipe_end(s, 263, cy, 16.85, 14.25, "END VIEW (1:1)")
    s.vdim(263, cy - 16.85, 263, cy + 16.85, 263 - 24, "\u00d833.7 nom.")
    s.leader((263 + 11.2, cy - 11.2), (263 + 7, cy - 29), "wall 2.6", side=-1)
    s.notes(["1 in NB pipe (33.7 OD). R 1 taper thread (ISO 7-1, 1 in BSPT) on the outer 25 mm.",
             "Bush seats \u00d833.0\u201333.1 from 145 to 255 mm from the inner end; scribe a ring at 145; the step 14 grip test governs.",
             "Inner end welded to the channel bracket, P14.",
             "Do not turn the threaded 25 below \u00d833.62 (full form needed for 16.2 from the end).",
             "Wall under the thread root 0.57 at the end, 0.9 at the gauge plane."])
    s.frame(10, "P11", "Axle", "MS pipe 1 in NB, OD33.7 \u00d7 2.6", 2, "%.2f" % tube_mass(33.7, 2.6, 380), "1:2")
    return s


def d10():
    s = Sheet()
    x0, L, cy = 85.0, 100.0, 122.0
    R = 33.7 / 2                      # nominal 1 in pipe, outline only (not dimensioned)
    r = R - 3.2
    x1 = x0 + L
    s.view_title(x0 + L / 2, 172, "FRONT VIEW")
    s.rect(x0, cy - R, L, 2 * R)
    s.hidden([(x0, cy + r), (x1, cy + r)])
    s.hidden([(x0, cy - r), (x1, cy - r)])
    s.centre((x0 - 6, cy), (x1 + 6, cy))
    s.hdim(x0, cy - R, x1, cy - R, cy - R - 16, "100")
    s.leader((x1 - 6, cy - R), (x1 - 22, cy - R - 26), "weld onto tee port", side=-1)
    pipe_end(s, 263, cy, R, r)
    s.text(x0 + L / 2, cy + 6, "1 in GI pipe", 9, bg=True)
    s.notes(["Welded onto the GI tee's in-line port, P12; grind the zinc off the weld area first.",
             "Two per tee, one in each in-line port (axle in the threaded branch outlet), so the handle balances.",
             "Stock 1 in GI pipe. Deburr the outer end."])
    s.frame(11, "P13", "Handle stub", "GI pipe 1 inch", 4, "0.25", "1:1")
    return s


def d11():
    s = Sheet()
    # front view: the back of the channel, 70 x 70
    x0, y0 = 108.0, 120.0
    s.view_title(x0 + 35, 200 - 3, "FRONT VIEW (back of channel)")
    s.rect(x0, y0, 70, 70)
    s.hidden([(x0 + 3, y0), (x0 + 3, y0 + 70)])
    s.hidden([(x0 + 67, y0), (x0 + 67, y0 + 70)])
    s.circle(x0 + 35, y0 + 35, 16, lw=THIN, ls=(0, (7, 2, 1.5, 2, 1.5, 2)))
    s.cross(x0 + 35, y0 + 35, 16, 6)
    s.vdim(x0, y0, x0, y0 + 70, x0 - 12, "70")
    s.leader((x0 + 35 + 11.3, y0 + 35 + 11.3), (x0 + 82, y0 + 62), "axle P11, welded at centre")
    # plan view (below, first angle): U profile
    yb = 98.0                      # back face (nearest to front view)
    yt = yb - 40
    u = [(x0, yb), (x0 + 70, yb), (x0 + 70, yt), (x0 + 67, yt), (x0 + 67, yb - 3),
         (x0 + 3, yb - 3), (x0 + 3, yt), (x0, yt)]
    s.poly(u, fc=LG)
    s.centre((x0 + 35, yt - 5), (x0 + 35, yb + 6))
    s.hdim(x0, yt, x0 + 70, yt, yt - 9, "70")
    s.vdim(x0, yt, x0, yb, x0 - 12, "40")
    s.leader((x0 + 68.5, yt + 12), (x0 + 82, yt + 16), "3 thick")
    s.text(x0 + 82, yt + 4, "PLAN VIEW (channel profile)", 8, ha="left", bold=True)
    # side view (first angle: seen from the left, drawn on the right): tapered flange
    xs, ys = 232.0, 98.0
    s.view_title(xs + 20, 197, "SIDE VIEW (flange taper)")
    s.poly([(xs, ys), (xs + 40, ys), (xs + 22, ys + 70), (xs, ys + 70)])
    s.line([(xs + 3, ys), (xs + 3, ys + 70)], lw=THIN)
    s.hdim(xs, ys, xs + 40, ys, ys - 8, "40")
    s.hdim(xs, ys + 70, xs + 22, ys + 70, ys + 77, "22")
    s.line([(xs + 40, ys), (xs + 40, ys + 28)], lw=THIN)
    s.angle((xs + 40, ys), 22, 90, 90 + 14.4, "14.4\u00b0", lpos=(xs + 46, ys + 26))
    s.text(xs + 20, ys - 15, "throat end", 8)
    s.text(xs + 11, ys + 84, "aperture end", 8)
    s.notes(["Channel 70 x 40 x 3, cut 70 long. Taper both flanges to the horn's",
             " 14.4\u00b0 side slope: 40 deep at the throat end, 22 at the aperture end.",
             "Axle P11 welded to the centre of the back.",
             "Flange edges welded to the wedge plate, P15."])
    s.frame(12, "P14", "Channel bracket", "MS channel 70\u00d740\u00d73", 2,
            "%.2f" % ((70 + 2 * 37) * 3 * 70 * RHO), "1:1")
    return s


def d12():
    s = Sheet()
    k = 1 / 1.5
    cx, y0 = 132.0, 108.0
    B, T, H, E = 303 * k, 255 * k, 95 * k, 22 * k
    # bend lines: 3.4 mm inboard of each horn corner, (2 + 1.5 - 1.5 cos 46.8)/sin 46.8
    SB, ST = 258.5 * k, 211.1 * k          # bend-line spacing at the long (aperture) and short (throat) edges
    BL, BR = (cx - B / 2, y0), (cx + B / 2, y0)
    TL, TR = (cx - T / 2, y0 + H), (cx + T / 2, y0 + H)
    s.view_title(cx, 196, "FLAT PATTERN")
    s.poly([BL, BR, TR, TL])
    bends = {}
    for sg, P, Q in ((1, BL, TL), (-1, BR, TR)):
        p = (cx - sg * SB / 2, y0)
        q = (cx - sg * ST / 2, y0 + H)
        bends[sg] = (p, q)
        s.line([p, q], lw=0.6, ls=(0, (9, 2, 1.5, 2)))
        # two holes per ear, 54.17 apart, on the ear mid-line
        m0 = ((P[0] + p[0]) / 2, y0)
        m1 = ((Q[0] + q[0]) / 2, y0 + H)
        L = math.hypot(m1[0] - m0[0], m1[1] - m0[1])
        ux, uy = (m1[0] - m0[0]) / L, (m1[1] - m0[1]) / L
        mx, my = (m0[0] + m1[0]) / 2, (m0[1] + m1[1]) / 2
        pts = []
        for t in (-54.17 / 2 * k, 54.17 / 2 * k):
            h = (mx + ux * t, my + uy * t)
            pts.append(h)
            s.circle(h[0], h[1], 4.25 * k)
            s.cross(h[0], h[1], 4.25 * k, 1.2)
        s.centre((pts[0][0] - ux * 7, pts[0][1] - uy * 7), (pts[1][0] + ux * 7, pts[1][1] + uy * 7))
        if sg == 1:
            s.dim(pts[0], pts[1], E / 2 + 10, "54.17")
        else:
            right_holes = pts
    s.hdim(BL[0], BL[1], BR[0], BR[1], y0 - 11, "303  (long edge)")
    s.hdim(bends[1][0][0], y0, bends[-1][0][0], y0, y0 - 20, "258.5  (bend lines)")
    s.hdim(TL[0], TL[1], TR[0], TR[1], y0 + H + 9, "255  (short edge)")
    s.hdim(bends[1][1][0], y0 + H, bends[-1][1][0], y0 + H, y0 + H + 18, "211.1  (bend lines)")
    s.vdim(BL[0], BL[1], TL[0], TL[1], BL[0] - 16, "95")
    # ear width, perpendicular to the right end edge
    ux, uy = (TR[0] - BR[0]) / math.hypot(TR[0] - BR[0], H), H / math.hypot(TR[0] - BR[0], H)
    n = (-uy, ux)                        # into the plate
    a = (BR[0] + ux * H * 0.9, BR[1] + uy * H * 0.9)
    b = (a[0] + n[0] * E, a[1] + n[1] * E)
    s.dim(b, a, 0, "21.3 (22 along the parallel edges)", outside=True, shift=1.0)
    s.leader((right_holes[0][0] + 2.0, right_holes[0][1] - 2.0), (cx + 106, y0 + 4.0),
             "4 holes \u00d88.5\n(2 per ear)", side=1)
    # channel P14 footprint (dashed): flanges 32-35 each side of the centre line, 12.5 to 82.5 from the long edge
    ya, yb = y0 + 12.5 * k, y0 + 82.5 * k
    for sg in (1, -1):
        xi, xo = cx + sg * 32 * k, cx + sg * 35 * k
        s.hidden([(xi, ya), (xo, ya), (xo, yb), (xi, yb), (xi, ya)])
    s.hidden([(cx - 32 * k, ya), (cx + 32 * k, ya)])
    s.hidden([(cx - 32 * k, yb), (cx + 32 * k, yb)])
    yc = y0 + 47.5 * k
    s.cross(cx, yc, 1.2, 1.5)
    s.text(cx, yc + 3.6, "axle centre", 6.5, bg=True)
    s.text(cx, ya + 3.2, "22 mm flange end", 6.5, bg=True)
    s.text(cx, yb - 3.2, "40 mm end", 6.5, bg=True)
    s.vdim(cx + 35 * k, ya, cx + 35 * k, y0, cx + 29, "12.5", outside=False)
    s.vdim(cx, yc, cx + 35 * k, y0, cx + 37, "47.5")
    s.vdim(cx + 35 * k, yb, cx + 35 * k, y0, cx + 45, "82.5")
    s.hdim(cx - 35 * k, yb, cx + 35 * k, yb, yb + 4.5, "70 (\u00b135)")
    bx = bends[1][0][0] + (bends[1][1][0] - bends[1][0][0]) * 10 / H
    s.leader((bx + 0.3, y0 + 10), (cx - 62, y0 + 18), "bend line")
    # edge view, bent
    ye = 66.0
    web = (SB + ST) / 2
    xa, xb = cx - web / 2, cx + web / 2
    c, sn = math.cos(math.radians(46.8)), math.sin(math.radians(46.8))
    t = 3 * k
    outer = [(xa - E * c, ye + E * sn), (xa, ye), (xb, ye), (xb + E * c, ye + E * sn)]
    tan = math.tan(math.radians(46.8) / 2)
    inner = [(xa - E * c + t * sn, ye + E * sn + t * c), (xa + t * tan, ye + t),
             (xb - t * tan, ye + t), (xb + E * c - t * sn, ye + E * sn + t * c)]
    s.poly(outer + inner[::-1], lw=0.8, fc=LG)
    s.line([(xb, ye), (xb + 22, ye)], lw=THIN)
    s.angle((xb, ye), 17, 0, 46.8, "46.8\u00b0", lpos=(xb + 28, ye + 6))
    s.line([(xa, ye), (xa - 22, ye)], lw=THIN)
    s.angle((xa, ye), 17, 133.2, 180, "46.8\u00b0", lpos=(xa - 28, ye + 6))
    s.text(cx, ye + 11, "EDGE VIEW after bending (both ears up)", 8, bold=True)
    s.leader((cx + 20, ye), (cx + 27, ye - 8), "3 thick")
    s.notes(["Ears, 22 wide, bent up 46.8\u00b0: half the horn's 93.55\u00b0 corner dihedral D, cos(180\u00b0 \u2212 D) = sin\u00b2 14.4\u00b0.",
             "Holes at horn flange holes 7 and 8 (pitch 54.17), on the ear centre line, 10.7 from the end",
             " edge, square to the bend, 21.2 and 73.8 from the long edge (47.5 \u00b1 27.09 \u00d7 cos 14.0\u00b0).",
             "Long (303) edge towards the aperture. Drill the holes after bending, marking them through from the horn.",
             "Bend lines 3.4 inboard of each horn corner: the ear lies on the flange face 2 off the seam plane,",
             " (2 + 1.5 \u2212 1.5 cos 46.8\u00b0)/sin 46.8\u00b0 = 3.4. Spacing 217.9 \u2212 6.8 = 211.1 (short edge), 265.3 \u2212 6.8 = 258.5",
             " (long edge). Blank = spacing + 2 \u00d7 22 = 255/303 \u00d7 95.",
             " Bend lines are mould lines; inside radius about 3 mm (1t). Mark the holes after bending.",
             "Channel P14 (dashed) centred, flanges \u00b135 (inner faces \u00b132) welded to this plate; 22 mm ends to the 303 edge."], y=57.5)
    s.frame(13, "P15", "Wedge plate", "MS sheet 3", 2,
            "%.2f" % ((255 + 303) / 2 * 95 * 3 * RHO), "1:1.5", keep_mass=True)
    return s


def d13():
    s = Sheet()
    k = 1.5
    x0, L, cy = 45.0, 110 * k, 122.0
    R, r = 8 * k, 6 * k
    x1 = x0 + L
    s.view_title(x0 + L / 2, 165, "FRONT VIEW")
    s.rect(x0, cy - R, L, 2 * R)
    s.hidden([(x0, cy + r), (x1, cy + r)])
    s.hidden([(x0, cy - r), (x1, cy - r)])
    s.centre((x0 - 6, cy), (x1 + 6, cy))
    s.centre((x0 + L / 2, cy - R - 5), (x0 + L / 2, cy + R + 5))
    s.hdim(x0, cy - R, x1, cy - R, cy - R - 15, "110")
    s.leader((x0 + L / 2 + 0.3, cy + R), (x0 + L / 2 + 14, cy + R + 14), "centre: weld to screw head (P16)")
    pipe_end(s, 255, cy, R, r, "END VIEW")
    s.vdim(255, cy - R, 255, cy + R, 255 - R - 12, "\u00d816")
    s.leader((255 + r * 0.8, cy - r * 0.9), (255 + 8, cy - 26), "wall 2", side=-1)
    s.notes(["Weld across the head of the M10\u00d7150 lock screw, centred.", "Deburr both ends."])
    s.frame(14, "P17", "Lock handle", "MS tube OD16 \u00d7 2", 2, "%.2f" % tube_mass(16, 2, 110), "1.5:1")
    return s


# ------------------------------------------------------------------ D00
PARTS = [
    ("P01", "Leg", "MS SHS 50\u00d750\u00d72", 5),
    ("P02", "Hub plate", "MS plate 5", 1),
    ("P03", "Pillar", "MS round bar \u00d850", 1),
    ("P04", "Turntable plate", "MS plate 5", 1),
    ("P05", "Lazy-susan bearing", "bought, 120 sq \u00d7 12, race \u2264 \u00d865,\n\u2265 100 kg; ring holes: see note 2", 1),
    ("P06", "Fork beam", "MS SHS 50\u00d750\u00d72", 1),
    ("P07", "Fork upright", "MS SHS 50\u00d750\u00d72", 2),
    ("P08", "Cap plate", "MS plate 5", 2),
    ("P09", "Sleeve", "MS pipe OD53 \u00d7 5 wall", 2),
    ("P10", "Rubber bush 33 ID \u00d7 43 OD \u00d7 50", "bought", 4),
    ("P11", "Axle", "MS pipe 1 in NB, OD33.7", 2),
    ("P12", "GI tee 1 inch", "bought", 2),
    ("P13", "Handle stub", "GI pipe 1 inch, 100", 4),
    ("P14", "Channel bracket", "MS channel 70\u00d740\u00d73", 2),
    ("P15", "Wedge plate", "MS sheet 3", 2),
    ("P16", "Lock screw M10\u00d7150", "bought, grade 8.8", 2),
    ("P17", "Lock handle", "MS tube OD16 \u00d7 2", 2),
    ("P18", "Rubber tip \u00d818", "bought", 2),
    ("P19", "Weld nut M10", "bought", 2),
    ("P20", "Bolt M8\u00d725", "bought, 8.8 zinc", 12),
    ("P21", "Bolt M8\u00d765", "bought, 8.8 zinc", 2),
    ("P22", "Nut M8", "bought", 14),
    ("P23", "Washer M8", "bought", 14),
]


def balloon(s, label, pos, tip):
    r = 3.8
    dx, dy = tip[0] - pos[0], tip[1] - pos[1]
    n = math.hypot(dx, dy)
    s.line([(pos[0] + dx / n * r, pos[1] + dy / n * r), tip], lw=THIN)
    s.circle(tip[0], tip[1], 0.55, lw=0.2, fc=K, z=5)
    s.circle(pos[0], pos[1], r, lw=0.7, fc="white", z=5)
    s.text(pos[0], pos[1], label, 6.3, z=7)


def d00():
    s = Sheet()
    # ---------- front view, 1:15
    k = 1 / 15.0
    cx, fl = 76.0, 103.0

    def P(x, z):
        return (cx + x * k, fl + z * k)

    def box(x1, z1, x2, z2, **kw):
        kw.setdefault("lw", 0.7)
        s.rect(cx + x1 * k, fl + z1 * k, (x2 - x1) * k, (z2 - z1) * k, **kw)

    s.text(12, 199, "FRONT VIEW", 8, ha="left", bold=True)
    s.text(12, 195, "(1:15)", 8, ha="left", bold=True)
    s.line([P(-760, 0), P(760, 0)], lw=THIN, c=G)
    # legs as seen from the front (projected)
    s72, s36 = math.sin(math.radians(72)), math.sin(math.radians(36))
    box(-750 * s72, 0, 750 * s72, 50)
    for x in (-750 * s36, 0, 750 * s36):
        s.line([P(x, 0), P(x, 50)], lw=0.7)
    box(-55, 50, 55, 55)                       # hub plate
    box(-25, 55, 25, 255)                      # pillar
    box(-165, 255, 165, 260)                   # turntable
    box(-60, 260, 60, 272, fc=LG)              # bearing
    s.poly([P(-430, 272), P(430, 272), P(380, 322), P(-380, 322)], lw=0.7)
    for sg in (-1, 1):
        s.poly([P(sg * 430, 272), P(sg * 430, 1042), P(sg * 380, 1042), P(sg * 380, 322)], lw=0.7)
        box(sg * 405 - 50, 1042, sg * 405 + 50, 1047)          # cap (end-on schematic)
        box(min(sg * 355, sg * 455), 1047, max(sg * 355, sg * 455), 1100)   # sleeve
        # axle, hidden inside the sleeve
        for x1, x2 in ((204, 355), (455, 554)):
            box(min(sg * x1, sg * x2), 1054, max(sg * x1, sg * x2), 1086)
        s.hidden([P(sg * 355, 1054), P(sg * 455, 1054)])
        s.hidden([P(sg * 355, 1086), P(sg * 455, 1086)])
        box(min(sg * 554, sg * 604), 1045, max(sg * 554, sg * 604), 1095)   # tee
        s.circle(*P(sg * 579, 1070), 17 * k, lw=0.6)           # handle pipe, towards viewer
        box(min(sg * 173, sg * 204), 1035, max(sg * 173, sg * 204), 1105)   # channel bracket
        box(min(sg * 170, sg * 173), 975, max(sg * 170, sg * 173), 1165, fc=LG)  # wedge plate
        # lock screw: from above, rubber tip on the turntable, weld nut on top of the beam
        box(sg * 130 - 9, 260, sg * 130 + 9, 268, fc=K, lw=0.3)
        box(sg * 130 - 9, 322, sg * 130 + 9, 330, fc="white", lw=0.5)
        s.line([P(sg * 130, 330), P(sg * 130, 418)], lw=1.4)
        box(sg * 130 - 55, 418, sg * 130 + 55, 434, lw=0.6)
        s.hidden([P(sg * 130, 268), P(sg * 130, 322)])
    s.centre(P(-690, 1070), P(690, 1070))
    s.centre(P(0, -30), P(0, 380))
    # vertical dimensions (left)
    xl = cx - 750 * k
    s.vdim(xl, fl, P(-165, 260)[0], P(0, 260)[1], 23, "260")
    s.vdim(xl, fl, P(-430, 272)[0], P(0, 272)[1], 17, "272", shift=6.5)
    s.vdim(xl, fl, P(-650, 1070)[0], P(0, 1070)[1], 12, "1071")
    s.vdim(P(430, 272)[0], P(0, 272)[1], P(455, 1042)[0], P(0, 1042)[1], P(540, 0)[0], "770")
    s.dim(P(-380, 900), P(380, 900), 0, "760 inside")
    s.hdim(*P(-430, 272), *P(430, 272), P(0, 720)[1], "860")
    s.hdim(*P(-604, 1070), *P(604, 1070), P(0, 1420)[1], "1209 (handle ends)")
    # balloons
    xr = 143.0
    right = (("P09", P(440, 1095)), ("P10", P(365, 1080)), ("P08", P(450, 1044)),
             ("P07", P(405, 900)), ("P17", P(165, 426)), ("P16", P(130, 365)),
             ("P06", P(250, 300)), ("P19", P(136, 327)), ("P18", P(130, 263)),
             ("P04", P(150, 257)), ("P03", P(15, 150)), ("P01", P(600, 25)))
    for i, (lab, tip) in enumerate(right):
        balloon(s, lab, (xr, 185.0 - i * 8.0), tip)
    for i, (lab, tip) in enumerate((("P13", P(-579, 1070)), ("P12", P(-599, 1050)),
                                    ("P11", P(-505, 1075)), ("P14", P(-188, 1100)),
                                    ("P15", P(-171.5, 1150)))):
        balloon(s, lab, (32 + i * 10.0, 192), tip)
    # bearing and its fasteners share one leader
    bx, by = 58.0, 141.0
    s.line([(bx + 16, by - 3.8), P(-40, 266)], lw=THIN)
    s.circle(*P(-40, 266), 0.55, lw=0.2, fc=K, z=5)
    for i, lab in enumerate(("P05", "P20", "P21", "P22", "P23")):
        s.circle(bx + i * 8.0, by, 3.8, lw=0.7, fc="white", z=5)
        s.text(bx + i * 8.0, by, lab, 6.3, z=7)
    s.line([(bx, by - 3.8), P(-40, 266)], lw=THIN)               # P05 leader to the bearing
    s.text(bx + 16, by + 7.5, "stacked: bearing, bolts, nuts, washers", 6.5)
    # ---------- plan of the base, 1:18
    k2 = 1 / 18.0
    px, py = 75.0, 53.0
    R = 750 * k2
    hw = 25 * k2
    e = 25 / math.tan(math.radians(36)) * k2
    tips = []
    for i in range(5):
        th = math.radians(90 + 72 * i)
        u = (math.cos(th), math.sin(th))
        n = (-u[1], u[0])

        def q(a, b):
            return (px + u[0] * a + n[0] * b, py + u[1] * a + n[1] * b)

        s.poly([q(0, 0), q(e, hw), q(R, hw), q(R, -hw), q(e, -hw)], lw=0.7)
        s.centre(q(0, 0), q(R + 3, 0))
        tips.append(q(R, 0))
    s.circle(px, py, 55 * k2, lw=0.7)
    s.text(12, 97, "PLAN OF BASE (1:18)", 8, ha="left", bold=True)
    # 882 between the two lower feet (tips[2], tips[3])
    a, b = tips[2], tips[3]
    s.hdim(a[0], a[1], b[0], b[1], a[1] - 7, "882")
    # 750 along the upper-right leg (tips[4])
    s.dim(tips[4], (px, py), 9, "750")
    s.angle((px, py), 17, 90, 162, "72\u00b0",
            lpos=(px + 22 * math.cos(math.radians(122)), py + 22 * math.sin(math.radians(122))))
    u = (math.cos(math.radians(18)), math.sin(math.radians(18)))
    balloon(s, "P01", (px + 55, py - 6), (px + u[0] * 32, py + u[1] * 32))
    balloon(s, "P02", (px + 24, py + 36), (px + 1.5, py + 2.2))
    # ---------- parts list
    tx = 156.0
    cols = [11, 56, 53, 11]
    xs = [tx]
    for w in cols:
        xs.append(xs[-1] + w)
    top, rh = 196.0, 5.3
    n = len(PARTS) + 1
    s.text((xs[0] + xs[-1]) / 2, 199.5, "PARTS LIST", 8.5, bold=True)
    for i in range(n + 1):
        s.line([(xs[0], top - i * rh), (xs[-1], top - i * rh)], lw=0.9 if i in (0, 1, n) else 0.3)
    for x in xs:
        s.line([(x, top), (x, top - n * rh)], lw=0.6)
    for i, row in enumerate([("No.", "Part", "Material", "Qty")] + PARTS):
        y = top - (i + 0.5) * rh
        for j, c in enumerate(row):
            c = str(c)
            size = 5.7 if "\n" in c else 7.2
            if j in (0, 3):
                s.text((xs[j] + xs[j + 1]) / 2, y, c, size, bold=i == 0)
            else:
                s.text(xs[j] + 1.5, y, c, size, ha="left", bold=i == 0)
    import textwrap
    d00_notes = ["1. Axle height 1071 with the sleeve seated 3 into the cap plate (1042 + 5 + 26.5 \u2212 3 = 1070.5);"
                 " 1073.5 if the sleeve rests on the plate.",
                 "2. P05: upper ring 2 \u00d7 \u00d88.5 at \u00b140 on one axis, lower ring 4 \u00d7 \u00d88.5 on the 80 \u00d7 80 square (D04);"
                 " one access hole of at least \u00d815 in each ring, on the other ring's bolt radius (r = 40 in the lower ring,"
                 " 56.6 in the upper); the upper-ring hole at least 35\u00b0 from the fork-bolt axis (arcsin(32.5/56.6), clear of the beam)."]
    ny = top - n * rh - 2.5
    s.text(xs[0], ny, "NOTES", 6.8, ha="left", va="top", bold=True)
    s.text(xs[0], ny - 3.2, "\n".join(ln for nt in d00_notes for ln in textwrap.wrap(nt, 112, subsequent_indent="    ")),
           6.2, ha="left", va="top")
    s.frame(1, "D00", "Assembly overview", "see parts list", 1, "\u2013", "as noted")
    return s


SHEETS = [("D00-assembly-overview", d00), ("D01-P01-leg", d01), ("D02-P02-hub-plate", d02),
          ("D03-P03-pillar", d03), ("D04-P04-turntable-plate", d04), ("D05-P06-fork-beam", d05),
          ("D06-P07-fork-upright", d06), ("D07-P08-cap-plate", d07), ("D08-P09-sleeve", d08),
          ("D09-P11-axle", d09), ("D10-P13-handle-pipe", d10), ("D11-P14-channel-bracket", d11),
          ("D12-P15-wedge-plate", d12), ("D13-P17-lock-handle", d13)]


def main():
    plt.rcParams["hatch.linewidth"] = 0.4
    plt.rcParams["pdf.fonttype"] = 42
    os.makedirs(PNGDIR, exist_ok=True)
    os.makedirs(os.path.dirname(PDF), exist_ok=True)
    meta = {"Title": "BOSE Phase III mount - fabrication drawings", "Author": "BOSE Phase III team"}
    with PdfPages(PDF, metadata=meta) as pdf:
        for name, fn in SHEETS:
            s = fn()
            pdf.savefig(s.fig)
            s.fig.savefig(os.path.join(PNGDIR, name + ".png"), dpi=200, facecolor="white")
            plt.close(s.fig)
            print("ok", name)
    print(PDF)


if __name__ == "__main__":
    main()
