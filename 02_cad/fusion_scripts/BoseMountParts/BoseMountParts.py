# SPDX-License-Identifier: MIT
# BOSE Antenna Phase III - open-source hydrogen-line telescope mount, every part modelled.
# One Fusion component per part (legs, plates, tubes, sleeves, bushes, axles, brackets,
# lock screws, and every M8 bolt, nut and washer). Repeated parts are occurrences of one
# component, so the browser doubles as a bill of materials.
# Writes, next to this folder:  ../parts/<part>.step and .stl for every part,
#                               ../out/assembly.step, assembly.f3d, bom.json, renders.
# Units: millimetres in the constants below; the Fusion API itself works in centimetres.

import adsk.core, adsk.fusion, traceback, math, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', 'out'))
PARTS = os.path.normpath(os.path.join(HERE, '..', 'parts'))
LOG = []

# ---------------- dimensions (mm) ----------------
TUBE, WALL = 50.0, 2.0            # square hollow section, legs and fork
LEG_R = 750.0                     # centre of base to leg tip
N_LEGS = 5
PLATE_T = 5.0                     # all plates
HUB_D = 110.0                     # plate on the leg junction
PILLAR_D, PILLAR_H = 50.0, 200.0  # solid bar
TOP_D = 330.0                     # turntable plate
LS_W, LS_T = 120.0, 12.0          # lazy-susan bearing (square, two plates and a race)
LS_BOLT = 40.0                    # its bolt holes sit on +/-40 mm
FORK_IN, FORK_H = 760.0, 770.0    # inside width, bottom of beam to top of uprights
CAP_X, CAP_Y = 100.0, 70.0        # cap plate on each upright
SLV_OD, SLV_ID, SLV_L = 53.0, 43.0, 100.0   # sleeve pipe, 5 mm wall
BUSH_ID, BUSH_OD, BUSH_L = 33.0, 43.0, 50.0  # rubber bush, two per sleeve
AX_OD, AX_ID = 33.7, 28.5         # axle: 1-inch NB pipe (light), 33.7 OD x 2.6 wall
AX_L = 380.0                      # each axle, channel back to handle end
LOCK_X = 130.0                    # azimuth lock screws, from centre
H_A0, H_A1 = 158.23, 496.92       # horn panel widths (Shreesh's drawings)
H_B0, H_B1 = 59.1, 397.79
H_LEN, H_T = 657.76, 2.0
CG_FRAC = 0.539                   # balance point, between flange holes 7 and 8
WG_X, WG_Y, WG_H = 165.0, 57.0, 223.95       # waveguide box (horn drawings, sheet 6)
FIN_W, FIN_T = 22.0, 4.0                       # corner seam: two 2 mm flanges back to back
TAB_W = 30.0                                   # throat tab and waveguide flange width

# derived heights
Z_HUB = TUBE
Z_PILLAR = Z_HUB + PLATE_T
Z_TOP = Z_PILLAR + PILLAR_H
Z_PLATE_TOP = Z_TOP + PLATE_T
Z_FORK = Z_PLATE_TOP + LS_T
Z_UPR_TOP = Z_FORK + FORK_H
Z_CAP_TOP = Z_UPR_TOP + PLATE_T
Z_AXLE = Z_CAP_TOP + SLV_OD / 2.0 - 3.0
X_IN = FORK_IN / 2.0
X_OUT = X_IN + TUBE
X_MID = (X_IN + X_OUT) / 2.0
Z_THROAT = Z_AXLE - CG_FRAC * H_LEN
TILT = math.atan(((H_A1 - H_A0) / 2.0) / H_LEN)
X_FACE = (H_A0 + CG_FRAC * (H_A1 - H_A0)) / 2.0
X_CH_BACK = X_FACE + 3.0 + 40.0 - 35.0 * math.tan(TILT)   # 40 mm flanges at the throat end, tapered to the horn's side slope

NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation
CUT = adsk.fusion.FeatureOperations.CutFeatureOperation


def cm(v):
    return v / 10.0


def V(mm):
    return adsk.core.ValueInput.createByReal(cm(mm))


def log(m):
    LOG.append(str(m))


# ---------------- sketch / feature helpers ----------------
def plane_off(comp, base, d):
    if abs(d) < 1e-9:
        return base
    pi = comp.constructionPlanes.createInput()
    pi.setByOffset(base, V(d))
    return comp.constructionPlanes.add(pi)


def sp(sk, x, y, z):
    p = sk.modelToSketchSpace(adsk.core.Point3D.create(cm(x), cm(y), cm(z)))
    return adsk.core.Point3D.create(p.x, p.y, 0)


def poly(sk, pts):
    L = sk.sketchCurves.sketchLines
    q = [sp(sk, *p) for p in pts]
    first = L.addByTwoPoints(q[0], q[1])
    prev = first
    for i in range(2, len(q)):
        prev = L.addByTwoPoints(prev.endSketchPoint, q[i])
    L.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)


def circ(sk, x, y, z, d):
    sk.sketchCurves.sketchCircles.addByCenterRadius(sp(sk, x, y, z), cm(d / 2.0))


def biggest(sk):
    best, a = None, -1
    for p in sk.profiles:
        ar = p.areaProperties().area
        if ar > a:
            best, a = p, ar
    return best


def ring(sk):
    for p in sk.profiles:
        if p.profileLoops.count == 2:
            return p
    return biggest(sk)


def smallest(sk):
    best, a = None, 1e99
    for p in sk.profiles:
        ar = p.areaProperties().area
        if ar < a:
            best, a = p, ar
    return best


def extrude(comp, prof, d, op=NEW, neg=False, sym=False, into=None, allb=False):
    ef = comp.features.extrudeFeatures
    inp = ef.createInput(prof, op)
    if sym:
        inp.setSymmetricExtent(V(d), True)
    else:
        e = adsk.fusion.DistanceExtentDefinition.create(V(d))
        dirn = adsk.fusion.ExtentDirections.NegativeExtentDirection if neg else adsk.fusion.ExtentDirections.PositiveExtentDirection
        inp.setOneSideExtent(e, dirn)
    if into is not None:
        inp.participantBodies = [into]
    bs = ef.add(inp).bodies
    return [bs.item(i) for i in range(bs.count)] if allb else bs.item(0)


def shell(comp, ents, t):
    coll = adsk.core.ObjectCollection.create()
    for e in ents:
        coll.add(e)
    inp = comp.features.shellFeatures.createInput(coll, False)
    inp.insideThickness = V(t)
    comp.features.shellFeatures.add(inp)


def zcyl(comp, x, y, z0, z1, od, idia=0.0, op=NEW, into=None):
    lo, hi = min(z0, z1), max(z0, z1)
    sk = comp.sketches.add(plane_off(comp, comp.xYConstructionPlane, lo))
    circ(sk, x, y, lo, od)
    if idia > 0:
        circ(sk, x, y, lo, idia)
        return extrude(comp, ring(sk), hi - lo, op, into=into)
    return extrude(comp, biggest(sk), hi - lo, op, into=into)


def xcyl(comp, x0, x1, y, z, od, idia=0.0, op=NEW, into=None):
    lo, hi = min(x0, x1), max(x0, x1)
    sk = comp.sketches.add(plane_off(comp, comp.yZConstructionPlane, lo))
    circ(sk, lo, y, z, od)
    if idia > 0:
        circ(sk, lo, y, z, idia)
        return extrude(comp, ring(sk), hi - lo, op, into=into)
    return extrude(comp, biggest(sk), hi - lo, op, into=into)


def zbox(comp, x0, x1, y0, y1, z0, z1, op=NEW, into=None):
    sk = comp.sketches.add(plane_off(comp, comp.xYConstructionPlane, z0))
    poly(sk, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)])
    return extrude(comp, biggest(sk), z1 - z0, op, into=into)


def hexagon(sk, x, y, z, af):
    r = af / math.sqrt(3)
    poly(sk, [(x + r * math.cos(math.radians(30 + 60 * k)), y + r * math.sin(math.radians(30 + 60 * k)), z) for k in range(6)])


# ---------------- assembly helpers ----------------
class Asm:
    def __init__(self, design):
        self.d = design
        self.root = design.rootComponent
        self.parts = {}     # name -> dict(comp, occs, meta)

    def new(self, name, meta):
        occ = self.root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        occ.component.name = name
        occ.activate()
        self.parts[name] = {'comp': occ.component, 'occs': [occ], 'meta': meta}
        return occ.component

    def copy(self, name, m):
        p = self.parts[name]
        occ = self.root.occurrences.addExistingComponent(p['comp'], m)
        p['occs'].append(occ)
        return occ


def rotz(deg, about=(0, 0, 0)):
    m = adsk.core.Matrix3D.create()
    m.setToRotation(math.radians(deg), adsk.core.Vector3D.create(0, 0, 1),
                    adsk.core.Point3D.create(*[cm(v) for v in about]))
    return m


def moved(dx, dy, dz, rz=0.0, ry=0.0, about=(0, 0, 0)):
    m = adsk.core.Matrix3D.create()
    if ry:
        r = adsk.core.Matrix3D.create()
        r.setToRotation(math.radians(ry), adsk.core.Vector3D.create(0, 1, 0), adsk.core.Point3D.create(*[cm(v) for v in about]))
        m.transformBy(r)
    if rz:
        r = adsk.core.Matrix3D.create()
        r.setToRotation(math.radians(rz), adsk.core.Vector3D.create(0, 0, 1), adsk.core.Point3D.create(0, 0, 0))
        m.transformBy(r)
    t = adsk.core.Matrix3D.create()
    t.translation = adsk.core.Vector3D.create(cm(dx), cm(dy), cm(dz))
    m.transformBy(t)
    return m


# ---------------- parts ----------------
def leg(asm):
    c = asm.new('P01 Leg', {'material': 'MS square tube 50x50x2', 'qty_note': '72 deg apart',
                           'make': 'cut 750 mm, double 36 deg point at the hub end'})
    sk = c.sketches.add(c.xYConstructionPlane)
    h = TUBE / 2.0
    xin = h / math.tan(math.pi / N_LEGS)
    poly(sk, [(0, 0, 0), (h, xin, 0), (h, LEG_R, 0), (-h, LEG_R, 0), (-h, xin, 0)])
    b = extrude(c, biggest(sk), TUBE)
    b.name = 'Leg'
    ends = [f for f in b.faces if abs(f.centroid.y - cm(LEG_R)) < 0.01]
    shell(c, ends, WALL)
    for i in range(1, N_LEGS):
        asm.copy('P01 Leg', rotz(72 * i))


def hub(asm):
    c = asm.new('P02 Hub plate', {'material': 'MS plate 5 mm', 'make': 'disc 110 mm'})
    zcyl(c, 0, 0, Z_HUB, Z_PILLAR, HUB_D).name = 'Hub plate'


def pillar(asm):
    c = asm.new('P03 Pillar', {'material': 'MS round bar 50 mm', 'make': 'cut 200 mm, face both ends'})
    zcyl(c, 0, 0, Z_PILLAR, Z_TOP, PILLAR_D).name = 'Pillar'


def top_plate(asm):
    c = asm.new('P04 Turntable plate', {'material': 'MS plate 5 mm', 'make': 'disc 330 mm, 4 x 8.5 mm holes on 80 mm square'})
    b = zcyl(c, 0, 0, Z_TOP, Z_PLATE_TOP, TOP_D)
    b.name = 'Turntable plate'
    for sx in (-1, 1):
        for sy in (-1, 1):
            zcyl(c, sx * LS_BOLT, sy * LS_BOLT, Z_TOP - 1, Z_PLATE_TOP + 1, 8.5, op=CUT, into=b)


def lazy_susan(asm):
    c = asm.new('P05 Lazy-susan bearing', {'material': 'bought: steel turntable bearing, about 120 mm, rated about 100 kg', 'make': 'bought'})
    lo = zbox(c, -LS_W / 2, LS_W / 2, -LS_W / 2, LS_W / 2, Z_PLATE_TOP, Z_PLATE_TOP + 3)
    race = zcyl(c, 0, 0, Z_PLATE_TOP + 3, Z_FORK - 3, 100, 70)
    hi = zbox(c, -LS_W / 2, LS_W / 2, -LS_W / 2, LS_W / 2, Z_FORK - 3, Z_FORK)
    lo.name, race.name, hi.name = 'Lower plate', 'Ball race', 'Upper plate'
    for sx in (-1, 1):
        for sy in (-1, 1):
            zcyl(c, sx * LS_BOLT, sy * LS_BOLT, Z_PLATE_TOP - 1, Z_PLATE_TOP + 4, 8.5, op=CUT, into=lo)
    for sx in (-1, 1):
        zcyl(c, sx * LS_BOLT, 0, Z_FORK - 4, Z_FORK + 1, 8.5, op=CUT, into=hi)


def fork(asm):
    c = asm.new('P06 Fork beam', {'material': 'MS square tube 50x50x2', 'make': 'cut 860 mm long side, 45 deg both ends; 2 x 8.5 mm holes at +/-40 mm; 2 x 10.5 mm holes at +/-130 mm'})
    sk = c.sketches.add(c.xZConstructionPlane)
    poly(sk, [(-X_OUT, 0, Z_FORK), (X_OUT, 0, Z_FORK), (X_IN, 0, Z_FORK + TUBE), (-X_IN, 0, Z_FORK + TUBE)])
    b = extrude(c, biggest(sk), TUBE, sym=True)
    b.name = 'Fork beam'
    ends = [f for f in b.faces if abs(abs(f.centroid.x) - cm((X_OUT + X_IN) / 2)) < 0.3 and abs(f.centroid.z - cm(Z_FORK + TUBE / 2)) < 0.3]
    shell(c, ends, WALL)
    for sx in (-1, 1):
        zcyl(c, sx * LS_BOLT, 0, Z_FORK - 1, Z_FORK + TUBE + 1, 8.5, op=CUT, into=b)
        zcyl(c, sx * LOCK_X, 0, Z_FORK - 1, Z_FORK + TUBE + 1, 10.5, op=CUT, into=b)

    c = asm.new('P07 Fork upright', {'material': 'MS square tube 50x50x2', 'make': 'cut 770 mm long side, 45 deg at the bottom, square at the top'})
    sk = c.sketches.add(c.xZConstructionPlane)
    poly(sk, [(X_IN, 0, Z_FORK + TUBE), (X_OUT, 0, Z_FORK), (X_OUT, 0, Z_UPR_TOP), (X_IN, 0, Z_UPR_TOP)])
    u = extrude(c, biggest(sk), TUBE, sym=True)
    u.name = 'Upright'
    ends = [f for f in u.faces if abs(f.centroid.z - cm(Z_UPR_TOP)) < 0.01 or
            (abs(f.centroid.x - cm((X_OUT + X_IN) / 2)) < 0.3 and abs(f.centroid.z - cm(Z_FORK + TUBE / 2)) < 0.3)]
    shell(c, ends, WALL)
    asm.copy('P07 Fork upright', rotz(180))

    c = asm.new('P08 Cap plate', {'material': 'MS plate 5 mm', 'make': '100 x 70 mm'})
    zbox(c, X_MID - CAP_X / 2, X_MID + CAP_X / 2, -CAP_Y / 2, CAP_Y / 2, Z_UPR_TOP, Z_CAP_TOP).name = 'Cap plate'
    asm.copy('P08 Cap plate', rotz(180))

    c = asm.new('P09 Sleeve', {'material': 'MS pipe 53 OD x 5 wall', 'make': 'cut 100 mm; 43 mm bore as supplied, clean out scale'})
    xcyl(c, X_MID - SLV_L / 2, X_MID + SLV_L / 2, 0, Z_AXLE, SLV_OD, SLV_ID).name = 'Sleeve'
    asm.copy('P09 Sleeve', rotz(180))


def elevation(asm):
    c = asm.new('P10 Rubber bush', {'material': 'bought: rubber bush 33 bore x 43 OD x 50 long', 'make': 'bought'})
    xcyl(c, X_MID - BUSH_L, X_MID, 0, Z_AXLE, BUSH_OD, BUSH_ID).name = 'Bush'
    asm.copy('P10 Rubber bush', moved(BUSH_L, 0, 0))
    asm.copy('P10 Rubber bush', rotz(180))
    asm.copy('P10 Rubber bush', moved(BUSH_L, 0, 0, rz=180))

    c = asm.new('P11 Axle', {'material': 'MS pipe 1 inch NB, 33.7 OD x 2.6 wall', 'make': 'cut 380 mm, true on the lathe, 1 inch BSP thread on the outer end'})
    xcyl(c, X_CH_BACK, X_CH_BACK + AX_L, 0, Z_AXLE, AX_OD, AX_ID).name = 'Axle'
    asm.copy('P11 Axle', rotz(180))

    x_end = X_CH_BACK + AX_L
    c = asm.new('P12 GI tee 1 inch', {'material': 'bought: galvanised malleable tee, 1 inch', 'make': 'bought'})
    b = xcyl(c, x_end - 30, x_end + 20, 0, Z_AXLE, 44.0, 34.0)
    zcyl(c, x_end - 5, 0, Z_AXLE - 25, Z_AXLE + 25, 44.0, 34.0, op=JOIN, into=b)
    b.name = 'Tee'
    asm.copy('P12 GI tee 1 inch', rotz(180))

    c = asm.new('P13 Handle stub', {'material': 'GI pipe 1 inch', 'make': 'cut 100 mm, welded onto the tee in-line port; one each side so the handle balances'})
    zcyl(c, x_end - 5, 0, Z_AXLE + 25, Z_AXLE + 125, 33.7, 27.0).name = 'Handle'
    flip = adsk.core.Matrix3D.create()
    flip.setToRotation(math.pi, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, 0, cm(Z_AXLE)))
    asm.copy('P13 Handle stub', flip)
    asm.copy('P13 Handle stub', rotz(180))
    f2 = adsk.core.Matrix3D.create()
    f2.setToRotation(math.pi, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, 0, cm(Z_AXLE)))
    f2.transformBy(rotz(180))
    asm.copy('P13 Handle stub', f2)


def _v(a, b, k=1.0):
    return (a[0] + k * b[0], a[1] + k * b[1], a[2] + k * b[2])
def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def _unit(a):
    n = math.sqrt(_dot(a, a)); return (a[0] / n, a[1] / n, a[2] / n)


def corner_frame(sx, sy):
    """Frame of the corner seam on the A face x = sx*A(z)/2, corner y = sy*B(z)/2.
    Returns P0 (throat corner, mm), e (along the seam), w (across the flange fin, outward),
    m (fin normal, pointing to the A-face side), L (seam length)."""
    z0, z1 = Z_THROAT, Z_THROAT + H_LEN
    P0 = (sx * H_A0 / 2, sy * H_B0 / 2, z0)
    P1 = (sx * H_A1 / 2, sy * H_B1 / 2, z1)
    d = (P1[0] - P0[0], P1[1] - P0[1], P1[2] - P0[2])
    L = math.sqrt(_dot(d, d)); e = _unit(d)
    nA = _unit((sx, 0.0, -sx * (H_A1 - H_A0) / 2 / H_LEN))          # outward normal of the A face
    v = _unit(_cross(nA, e))
    if v[1] * sy < 0:
        v = (-v[0], -v[1], -v[2])                                     # in the face, pointing past the corner
    c45 = math.cos(math.radians(45.0)); s45 = math.sin(math.radians(45.0))
    w = _unit(_v((v[0] * c45, v[1] * c45, v[2] * c45), nA, s45))       # fin direction: 45 deg out of the face
    m = _unit(_v((nA[0] * c45, nA[1] * c45, nA[2] * c45), v, -s45))    # fin normal, towards the A face
    return P0, e, w, m, L


def frame_at(P, xa, za):
    """Matrix placing local (x, y, z) on the axes xa, za (ya = za x xa) at point P (mm)."""
    za = _unit(za)
    xa = _unit(_v(xa, za, -_dot(xa, za)))
    ya = _unit(_cross(za, xa))
    mtx = adsk.core.Matrix3D.create()
    mtx.setWithCoordinateSystem(adsk.core.Point3D.create(cm(P[0]), cm(P[1]), cm(P[2])),
                                adsk.core.Vector3D.create(*xa), adsk.core.Vector3D.create(*ya),
                                adsk.core.Vector3D.create(*za))
    return mtx, ya


def move_bodies(comp, bodies, mtx):
    coll = adsk.core.ObjectCollection.create()
    for b in bodies:
        coll.add(b)
    mi = comp.features.moveFeatures.createInput2(coll)
    mi.defineAsFreeMove(mtx)
    comp.features.moveFeatures.add(mi)


SEAM_HOLES = [25.0 + 54.17 * k for k in range(13)]                   # hole k+1 along the seam, from the throat


def brackets(asm):
    def xface(z):                       # horn side face (A panel) at height z
        return X_FACE + (z - Z_AXLE) * math.tan(TILT)
    z0, z1 = Z_AXLE - 35.0, Z_AXLE + 35.0
    c = asm.new('P14 Channel bracket', {'material': 'MS channel 70 x 40 x 3',
                                        'make': 'cut 70 mm; taper both flanges to the horn side slope, 14.4 deg (40 mm deep at the throat end, 22 mm at the aperture end)'})
    sk = c.sketches.add(c.xZConstructionPlane)
    poly(sk, [(xface(z0) + 3.0, 0, z0), (X_CH_BACK, 0, z0), (X_CH_BACK, 0, z1), (xface(z1) + 3.0, 0, z1)])
    body = extrude(c, biggest(sk), 70.0, sym=True)
    zbox(c, xface(z0), X_CH_BACK - 3.0, -32.0, 32.0, z0 - 1.0, z1 + 1.0, op=CUT, into=body)
    body.name = 'Channel'
    asm.copy('P14 Channel bracket', rotz(180))

    c = asm.new('P15 Wedge plate', {'material': 'MS sheet 3 mm',
                                    'make': 'cut from drawing D12: flat pattern 303/255 x 95 mm, 22 mm ears bent up 46.8 deg, 4 x 8.5 mm holes drilled after bending; this STEP is a fit model'})
    sk = c.sketches.add(plane_off(c, c.yZConstructionPlane, X_FACE))
    kB = (H_B1 - H_B0) / H_LEN
    def yh(sl):                          # half-width of the A face at slant distance sl from the axle
        return (H_B0 + (CG_FRAC * H_LEN + sl * math.cos(TILT)) * kB) / 2.0
    zb, zt = Z_AXLE - 47.5, Z_AXLE + 47.5
    poly(sk, [(X_FACE, -yh(-47.5), zb), (X_FACE, yh(-47.5), zb), (X_FACE, yh(47.5), zt), (X_FACE, -yh(47.5), zt)])
    web = extrude(c, biggest(sk), 3.0)
    web.name = 'Web'
    try:
        mt = adsk.core.Matrix3D.create()
        mt.setToRotation(TILT, adsk.core.Vector3D.create(0, 1, 0), adsk.core.Point3D.create(cm(X_FACE), 0, cm(Z_AXLE)))
        move_bodies(c, [web], mt)
    except Exception as ex:
        log('wedge tilt: %s' % ex)
    ez = H_LEN / math.sqrt(H_LEN ** 2 + ((H_A1 - H_A0) / 2) ** 2 + ((H_B1 - H_B0) / 2) ** 2)
    s_lo = (CG_FRAC * H_LEN - 47.5 * math.cos(TILT)) / ez
    s_hi = (CG_FRAC * H_LEN + 47.5 * math.cos(TILT)) / ez
    for sy in (1, -1):
        P0, e, w, m, L = corner_frame(1, sy)
        up = _dot(_cross(e, w), m) > 0                               # does local +y point to the A side?
        ear = zbox(c, 0.0, FIN_W, 0.0 if up else -3.0, 3.0 if up else 0.0, s_lo, s_hi)   # ear on the A side of the fin
        ske = c.sketches.add(c.xZConstructionPlane)
        for sk_ in (SEAM_HOLES[6], SEAM_HOLES[7]):
            circ(ske, FIN_W / 2, 0, sk_, 8.5)
        holes = adsk.core.ObjectCollection.create()
        for pr in ske.profiles:
            if pr.areaProperties().area < 1.0:
                holes.add(pr)
        try:
            extrude(c, holes, 20.0, op=CUT, sym=True, into=ear)
        except Exception as ex:
            log('ear holes: %s' % ex)
        ear.name = 'Ear'
        mtx, ya = frame_at(P0, w, e)
        move_bodies(c, [ear], mtx)
    asm.copy('P15 Wedge plate', rotz(180))


def locks(asm):
    c = asm.new('P16 Lock screw M10x150', {'material': 'bought: M10 x 150 hex bolt, grade 8.8', 'make': 'bought; handle welded across the head'})
    zb = Z_PLATE_TOP + 3.0          # screw end sits 5 mm into the rubber tip on the plate
    zt = zb + 150.0
    b = zcyl(c, LOCK_X, 0, zb, zt, 10.0)
    sk = c.sketches.add(plane_off(c, c.xYConstructionPlane, zt))
    hexagon(sk, LOCK_X, 0, zt, 17.0)
    extrude(c, biggest(sk), 6.4, op=JOIN, into=b)
    b.name = 'Lock screw'
    asm.copy('P16 Lock screw M10x150', rotz(180))

    c = asm.new('P17 Lock handle', {'material': 'MS tube 16 OD x 2', 'make': 'cut 110 mm, weld across the screw head'})
    sk = c.sketches.add(c.xZConstructionPlane)
    circ(sk, LOCK_X, 0, zt + 6.4 + 8.0, 16)
    circ(sk, LOCK_X, 0, zt + 6.4 + 8.0, 12)
    extrude(c, ring(sk), 110.0, sym=True).name = 'Handle'
    asm.copy('P17 Lock handle', rotz(180))

    c = asm.new('P18 Rubber tip', {'material': 'bought: rubber tip 18 mm', 'make': 'bought; push onto the screw end'})
    zcyl(c, LOCK_X, 0, Z_PLATE_TOP, Z_PLATE_TOP + 8.0, 18.0).name = 'Tip'
    asm.copy('P18 Rubber tip', rotz(180))

    c = asm.new('P19 Weld nut M10', {'material': 'bought: M10 hex nut', 'make': 'weld on top of the fork beam over the 10.5 mm hole (drawing D05)'})
    sk = c.sketches.add(plane_off(c, c.xYConstructionPlane, Z_FORK + TUBE))
    hexagon(sk, LOCK_X, 0, Z_FORK + TUBE, 17.0)
    circ(sk, LOCK_X, 0, Z_FORK + TUBE, 10.0)
    extrude(c, ring(sk), 8.0).name = 'Nut'
    asm.copy('P19 Weld nut M10', rotz(180))


def m8_hardware(asm):
    """M8 bolts, nuts and washers for the turntable (6 sets) and the horn brackets (8 sets)."""
    def bolt(name, L):
        c = asm.new(name, {'material': 'bought: M8 hex bolt, grade 8.8, zinc plated',
                       'make': 'bought; M8 x 65: 3 + 50 + 1.6 + 6.8 + 1.25 = 62.65 mm needed' if name.startswith('P21') else 'bought'})
        b = zcyl(c, 0, 0, -L, 0, 8.0)
        sk = c.sketches.add(c.xYConstructionPlane)
        hexagon(sk, 0, 0, 0, 13.0)
        extrude(c, biggest(sk), 5.3, op=JOIN, into=b)
        b.name = 'Bolt'
        return c
    def nut():
        c = asm.new('P22 Nut M8', {'material': 'bought: M8 hex nut', 'make': 'bought'})
        sk = c.sketches.add(c.xYConstructionPlane)
        hexagon(sk, 0, 0, 0, 13.0)
        circ(sk, 0, 0, 0, 8.0)
        extrude(c, ring(sk), 6.5).name = 'Nut'
    def washer():
        c = asm.new('P23 Washer M8', {'material': 'bought: M8 flat washer, 16 OD', 'make': 'bought'})
        zcyl(c, 0, 0, 0, 1.6, 16.0, 8.4).name = 'Washer'
    bolt('P20 Bolt M8x25', 25.0)
    bolt('P21 Bolt M8x65', 65.0)
    nut()
    washer()
    def frame(x, y, z, zdir):
        zdir = _unit(zdir)
        zx, zy, zz = zdir
        xa = (1, 0, 0) if abs(zx) < 0.9 else (0, 1, 0)
        xa = _unit(_v(xa, zdir, -_dot(xa, zdir)))                     # make it exactly square to zdir
        ya = (zy * xa[2] - zz * xa[1], zz * xa[0] - zx * xa[2], zx * xa[1] - zy * xa[0])
        m = adsk.core.Matrix3D.create()
        m.setWithCoordinateSystem(adsk.core.Point3D.create(cm(x), cm(y), cm(z)),
                                  adsk.core.Vector3D.create(*xa), adsk.core.Vector3D.create(*ya),
                                  adsk.core.Vector3D.create(zx, zy, zz))
        return m
    # turntable (step 12): 4 bolts dropped through the upper ring's access hole, heads on the lower ring,
    # down through the turntable plate, washer and nut underneath
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * LS_BOLT, sy * LS_BOLT
            asm.copy('P20 Bolt M8x25', frame(x, y, Z_PLATE_TOP + 3.0, (0, 0, 1)))
            asm.copy('P23 Washer M8', frame(x, y, Z_TOP, (0, 0, -1)))
            asm.copy('P22 Nut M8', frame(x, y, Z_TOP - 1.6, (0, 0, -1)))
    # fork to upper ring: 2 long bolts up from under the upper ring (step 12), washer and nut on top of the beam
    for sx in (-1, 1):
        x = sx * LS_BOLT
        asm.copy('P21 Bolt M8x65', frame(x, 0, Z_FORK - 3.0, (0, 0, -1)))
        asm.copy('P23 Washer M8', frame(x, 0, Z_FORK + TUBE, (0, 0, 1)))
        asm.copy('P22 Nut M8', frame(x, 0, Z_FORK + TUBE + 1.6, (0, 0, 1)))
    # horn brackets: through each wedge-plate ear and the seam flange under it, at seam holes 7 and 8
    for side in (1, -1):
        for sy in (1, -1):
            P0, e, w, mm_, L = corner_frame(side, sy)
            for sk_ in (SEAM_HOLES[6], SEAM_HOLES[7]):
                P = _v(_v(P0, e, sk_), w, FIN_W / 2)
                asm.copy('P20 Bolt M8x25', frame(*_v(P, mm_, 3.0), mm_))
                neg = (-mm_[0], -mm_[1], -mm_[2])
                asm.copy('P23 Washer M8', frame(*_v(P, mm_, -FIN_T), neg))
                asm.copy('P22 Nut M8', frame(*_v(P, mm_, -FIN_T - 1.6), neg))
    for k in ('P20 Bolt M8x25', 'P21 Bolt M8x65', 'P22 Nut M8', 'P23 Washer M8'):
        o = asm.parts[k]['occs'].pop(0)
        try:
            o.deleteMe()
        except Exception as e:
            log('delete origin %s: %s' % (k, e))


def horn(asm):
    c = asm.new('R01 Horn (reference)', {'material': 'aluminium sheet 2 mm, per the horn drawings', 'make': "reference: modelled from the horn team's drawings"})
    z0, z1 = Z_THROAT, Z_THROAT + H_LEN
    s0 = c.sketches.add(plane_off(c, c.xYConstructionPlane, z0))
    poly(s0, [(-H_A0 / 2, -H_B0 / 2, z0), (H_A0 / 2, -H_B0 / 2, z0), (H_A0 / 2, H_B0 / 2, z0), (-H_A0 / 2, H_B0 / 2, z0)])
    s1 = c.sketches.add(plane_off(c, c.xYConstructionPlane, z1))
    poly(s1, [(-H_A1 / 2, -H_B1 / 2, z1), (H_A1 / 2, -H_B1 / 2, z1), (H_A1 / 2, H_B1 / 2, z1), (-H_A1 / 2, H_B1 / 2, z1)])
    li = c.features.loftFeatures.createInput(NEW)
    li.loftSections.add(biggest(s0))
    li.loftSections.add(biggest(s1))
    li.isSolid = True
    h = c.features.loftFeatures.add(li).bodies.item(0)
    h.name = 'Horn'
    caps = [f for f in h.faces if abs(f.centroid.z - cm(z0)) < 0.01 or abs(f.centroid.z - cm(z1)) < 0.01]
    shell(c, caps, H_T)
    # throat tabs (bent 105 deg on the panels, square to the axis) and the waveguide's matching flange
    ox, oy = WG_X / 2 + TAB_W, WG_Y / 2 + TAB_W
    tab = zbox(c, -ox, ox, -oy, oy, z0, z0 + H_T)
    zbox(c, -H_A0 / 2, H_A0 / 2, -H_B0 / 2, H_B0 / 2, z0 - 1, z0 + H_T + 1, op=CUT, into=tab)
    tab.name = 'Throat tabs'
    wg = zbox(c, -WG_X / 2, WG_X / 2, -WG_Y / 2, WG_Y / 2, z0 - WG_H, z0)
    wg.name = 'Waveguide box'
    shell(c, [f for f in wg.faces if abs(f.centroid.z - cm(z0)) < 0.01], H_T)
    fl = zbox(c, -ox, ox, -oy, oy, z0 - H_T, z0)
    zbox(c, -WG_X / 2 + H_T, WG_X / 2 - H_T, -WG_Y / 2 + H_T, WG_Y / 2 - H_T, z0 - H_T - 1, z0 + 1, op=CUT, into=fl)
    fl.name = 'Waveguide flange'
    for x in (-62.5, 0.0, 62.5):                                   # 3 bolts on each long side
        for sy in (-1, 1):
            zcyl(c, x, sy * (WG_Y / 2 + TAB_W / 2), z0 - H_T - 6.5, z0 + H_T + 5.3, 8.0).name = 'Throat bolt'
    # corner seams: two 2 mm flanges back to back, 13 bolts each (holes 7 and 8 carry the bracket bolts)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P0, e, w, m, L = corner_frame(sx, sy)
            up = _dot(_cross(e, w), m) > 0
            fin = zbox(c, 0.0, FIN_W, -FIN_T if up else 0.0, 0.0 if up else FIN_T, 0.0, L)   # fin on the B side
            skf = c.sketches.add(c.xZConstructionPlane)
            for sk_ in SEAM_HOLES:
                circ(skf, FIN_W / 2, 0, sk_, 8.5)
            holes = adsk.core.ObjectCollection.create()
            for pr in skf.profiles:
                if pr.areaProperties().area < 1.0:
                    holes.add(pr)
            try:
                extrude(c, holes, 30.0, op=CUT, sym=True, into=fin)
            except Exception as ex:
                log('fin holes: %s' % ex)
            fin.name = 'Seam flange'
            bolts = []
            skb = c.sketches.add(c.xZConstructionPlane)
            for k, sk_ in enumerate(SEAM_HOLES):
                if k in (6, 7) and sx == 1 or k in (6, 7) and sx == -1:
                    continue                                       # these two take the bracket bolts
                circ(skb, FIN_W / 2, 0, sk_, 8.0)
            prs = adsk.core.ObjectCollection.create()
            for pr in skb.profiles:
                prs.add(pr)
            try:
                for bb in extrude(c, prs, 24.0, sym=True, allb=True):
                    bb.name = 'Seam bolt'
                    bolts.append(bb)
            except Exception as ex:
                log('seam bolts: %s' % ex)
            mtx, ya = frame_at(P0, w, e)
            move_bodies(c, [fin] + bolts, mtx)


# ---------------- outputs ----------------
def set_materials(app, asm):
    def find(names, kind):
        for lib in app.materialLibraries:
            for n in names:
                try:
                    x = (lib.materials if kind == 'm' else lib.appearances).itemByName(n)
                    if x:
                        return x
                except Exception:
                    pass
        return None
    steel = find(['Steel', 'Steel, Mild'], 'm')
    alu = find(['Aluminum 6061', 'Aluminum'], 'm')
    rub = find(['Rubber', 'Rubber, Silicone'], 'm')
    paint = find(['Paint - Enamel Glossy (Red)'], 'a')
    zinc = find(['Zinc', 'Steel - Satin'], 'a')
    for name, p in asm.parts.items():
        meta = p['meta']['material'].lower()
        mat = alu if 'alumin' in meta else rub if 'rubber' in meta else steel
        app_ = None
        if name[:3] in ('P01', 'P02', 'P03', 'P04', 'P06', 'P07', 'P08', 'P09', 'P11', 'P14', 'P15', 'P17'):
            app_ = paint
        elif 'bolt' in meta or 'nut' in meta or 'washer' in meta or 'galvanised' in meta or 'gi pipe' in meta:
            app_ = zinc
        for b in p['comp'].bRepBodies:
            try:
                if mat:
                    b.material = mat
                if app_:
                    b.appearance = app_
            except Exception as e:
                log('mat %s: %s' % (name, e))


def bbox_mm(comp):
    bb = comp.boundingBox
    return sorted([round(abs(bb.maxPoint.x - bb.minPoint.x) * 10, 1), round(abs(bb.maxPoint.y - bb.minPoint.y) * 10, 1),
                   round(abs(bb.maxPoint.z - bb.minPoint.z) * 10, 1)], reverse=True)


def snapshot(app, name, eye, target, w=2400, h=1800):
    vp = app.activeViewport
    cam = vp.camera
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.eye = adsk.core.Point3D.create(*[cm(v) for v in eye])
    cam.target = adsk.core.Point3D.create(*[cm(v) for v in target])
    cam.upVector = adsk.core.Vector3D.create(0, 0, 1)
    cam.isFitView = True
    vp.camera = cam
    vp.refresh()
    adsk.doEvents()
    opt = adsk.core.SaveImageFileOptions.create(os.path.join(OUT, name))
    opt.width, opt.height = w, h
    opt.isAntiAliased = True
    opt.isBackgroundTransparent = True
    vp.saveAsImageFileWithOptions(opt)


def run(context):
    app = adsk.core.Application.get()
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PARTS, exist_ok=True)
    result = {}
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        if design is None or design.rootComponent.occurrences.count or design.rootComponent.bRepBodies.count:
            app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
            design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        asm = Asm(design)
        for fn in (leg, hub, pillar, top_plate, lazy_susan, fork, elevation, brackets, locks, m8_hardware, horn):
            try:
                fn(asm)
            except Exception:
                log('%s: %s' % (fn.__name__, traceback.format_exc()))
        design.activateRootComponent()
        set_materials(app, asm)
        root = design.rootComponent
        for o in root.allOccurrences:
            try:
                o.component.isConstructionFolderLightBulbOn = False
                o.component.isSketchFolderLightBulbOn = False
            except Exception:
                pass
        em = design.exportManager
        bom = []
        for name, p in asm.parts.items():
            comp = p['comp']
            pp = comp.getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy)
            safe = name.replace(' ', '_').replace('(', '').replace(')', '')
            try:
                em.execute(em.createSTEPExportOptions(os.path.join(PARTS, safe + '.step'), comp))
                stl = em.createSTLExportOptions(comp, os.path.join(PARTS, safe + '.stl'))
                stl.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementMedium
                em.execute(stl)
            except Exception as e:
                log('export %s: %s' % (name, e))
            bom.append({'part': name, 'qty': len(p['occs']), 'unit_mass_kg': round(pp.mass, 4),
                        'size_mm': bbox_mm(comp), **p['meta']})
        result['bom'] = bom
        whole = root.getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy)
        mount = 0.0
        mz = 0.0
        for o in root.allOccurrences:
            if o.component.name.startswith('R01'):
                continue
            pp = o.getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy)
            mount += pp.mass
            mz += pp.mass * pp.centerOfMass.z * 10
        hm = hz = 0.0
        for o in root.allOccurrences:
            if o.component.name.startswith('R01'):
                pp = o.getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy)
                hm += pp.mass
                hz += pp.mass * pp.centerOfMass.z * 10
        if hm:
            result['horn_mass_kg'] = round(hm, 3)
            result['horn_com_z_mm'] = round(hz / hm, 1)
            result['horn_balance_fraction'] = round((hz / hm - Z_THROAT) / H_LEN, 4)
        result['mount_mass_kg'] = round(mount, 2)
        result['mount_com_z_mm'] = round(mz / mount, 1) if mount else None
        result['whole_mass_kg'] = round(whole.mass, 2)
        result['heights_mm'] = {'plate_top': Z_PLATE_TOP, 'fork_bottom': Z_FORK, 'upright_top': Z_UPR_TOP,
                                'axle': round(Z_AXLE, 1), 'throat': round(Z_THROAT, 1)}
        try:
            app.activeViewport.visualStyle = adsk.core.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle
        except Exception:
            pass
        snapshot(app, 'parts_iso.png', (2400, -3000, 1900), (0, 0, 600))
        snapshot(app, 'parts_front.png', (0, -5000, 700), (0, 0, 700))
        # exploded: horn up, upper assembly up, hardware stays with its parent
        upper_prefix = ('P05', 'P06', 'P07', 'P08', 'P09', 'P10', 'P11', 'P12', 'P13', 'P14', 'P15', 'P16', 'P17', 'P18', 'P19', 'P21')
        saved = []
        for o in root.allOccurrences:
            n = o.component.name
            dz = 0.0
            if n.startswith('R01'):
                dz = 700.0
            elif n.startswith(upper_prefix):
                dz = 350.0
            if dz:
                saved.append((o, o.transform))
                m = o.transform.copy()
                t = adsk.core.Matrix3D.create()
                t.translation = adsk.core.Vector3D.create(0, 0, cm(dz))
                m.transformBy(t)
                o.transform = m
        snapshot(app, 'parts_exploded.png', (2400, -3000, 2300), (0, 0, 1000))
        for o, m in saved:
            o.transform = m
        try:
            em.execute(em.createSTEPExportOptions(os.path.join(OUT, 'assembly.step')))
            em.execute(em.createFusionArchiveExportOptions(os.path.join(OUT, 'assembly.f3d')))
        except Exception as e:
            log('assembly export: %s' % e)
    except Exception:
        log(traceback.format_exc())
    finally:
        result['log'] = LOG
        with open(os.path.join(OUT, 'bom.json'), 'w') as f:
            json.dump(result, f, indent=2)
