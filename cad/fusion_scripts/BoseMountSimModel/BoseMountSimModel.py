# BOSE Antenna Phase III - as-built alt-az mount
# Builds the mount as it was actually made (not the V5 beta CAD): five-leg base,
# short pillar, lazy-susan azimuth, U-fork, bushed elevation axle, horn brackets
# and the pyramidal horn. Dimensions are the as-built values, rounded.
# Run from Fusion: Utilities > Add-Ins > Scripts and Add-Ins > (+) > this folder.
# All lengths below are in millimetres; the Fusion API works in centimetres.

import adsk.core, adsk.fusion, traceback, math, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', 'out'))
SIM_ONLY = os.path.basename(HERE) == 'BoseMountSimModel'   # base, lazy susan and fork only
LOG = []

# ---------------- as-built dimensions (mm) ----------------
TUBE = 50.0          # square hollow section, legs and fork
WALL = 2.0           # SHS wall
LEG_R = 750.0        # centre of base to leg tip
N_LEGS = 5
RING_D, RING_T = 110.0, 5.0      # small plate on the leg junction
PILLAR_D, PILLAR_H = 50.0, 200.0  # solid bar
TOP_D, TOP_T = 330.0, 5.0        # large round plate
LS_W, LS_T = 120.0, 12.0          # lazy-susan bearing (square)
FORK_IN = 760.0      # inside width between the uprights
FORK_H = 770.0       # bottom of beam to top of uprights
SADDLE_X, SADDLE_Y, SADDLE_T = 100.0, 70.0, 5.0   # plate on top of each upright
SLV_OD, SLV_ID, SLV_L = 53.0, 43.0, 100.0          # sleeve that holds two bushes
AX_OD, AX_ID = 33.7, 28.5          # 1-inch NB pipe axle (33.7 x 2.6 mm)
BUSH_L = 50.0                      # rubber bush length (2 per side)
LOCK_X = 130.0                     # azimuth T-screws, distance from centre
# horn (from the horn drawings): panels 158.23->496.92 and 59.1->397.79 wide, 700 slant
H_A0, H_A1 = 158.23, 496.92        # along the axle (X)
H_B0, H_B1 = 59.1, 397.79          # across (Y)
H_LEN = 657.76                     # axial length, throat to aperture
H_T = 2.0                          # aluminium sheet
CG_FRAC = 0.539                    # measured balance point (between holes 7 and 8)
WG_X, WG_Y, WG_H = 165.0, 82.5, 229.0   # waveguide box under the throat

# derived heights
Z_LEG_TOP = TUBE
Z_RING_TOP = Z_LEG_TOP + RING_T
Z_PILLAR_TOP = Z_RING_TOP + PILLAR_H
Z_TOP_PLATE = Z_PILLAR_TOP + TOP_T          # top face of the large plate
Z_FORK_BOT = Z_TOP_PLATE + LS_T             # fork sits on the lazy susan
Z_UPR_TOP = Z_FORK_BOT + FORK_H
Z_SADDLE_TOP = Z_UPR_TOP + SADDLE_T
Z_AXLE = Z_SADDLE_TOP + SLV_OD / 2.0 - 3.0  # sleeve sunk 3 mm into the plate (weld)
X_UPR_IN = FORK_IN / 2.0
X_UPR_OUT = X_UPR_IN + TUBE
X_UPR_MID = (X_UPR_IN + X_UPR_OUT) / 2.0
Z_THROAT = Z_AXLE - CG_FRAC * H_LEN
TILT = math.atan(((H_A1 - H_A0) / 2.0) / H_LEN)


def cm(v):
    return v / 10.0


def V(v_mm):
    return adsk.core.ValueInput.createByReal(cm(v_mm))


def log(msg):
    LOG.append(str(msg))


def offset_plane(comp, base, d_mm):
    pi = comp.constructionPlanes.createInput()
    pi.setByOffset(base, V(d_mm))
    return comp.constructionPlanes.add(pi)


def sp(sk, x, y, z):
    p = sk.modelToSketchSpace(adsk.core.Point3D.create(cm(x), cm(y), cm(z)))
    return adsk.core.Point3D.create(p.x, p.y, 0)


def polygon(sk, pts):
    lines = sk.sketchCurves.sketchLines
    q = [sp(sk, *p) for p in pts]
    first = lines.addByTwoPoints(q[0], q[1])
    prev = first
    for i in range(2, len(q)):
        prev = lines.addByTwoPoints(prev.endSketchPoint, q[i])
    lines.addByTwoPoints(prev.endSketchPoint, first.startSketchPoint)


def circle(sk, x, y, z, d):
    sk.sketchCurves.sketchCircles.addByCenterRadius(sp(sk, x, y, z), cm(d / 2.0))


def biggest(sk):
    best, area = None, -1
    for p in sk.profiles:
        a = p.areaProperties().area
        if a > area:
            best, area = p, a
    return best


def ring_profile(sk):
    for p in sk.profiles:
        if p.profileLoops.count == 2:
            return p
    return biggest(sk)


def extrude(comp, prof, d_mm, op, neg=False, sym=False, into=None):
    ef = comp.features.extrudeFeatures
    inp = ef.createInput(prof, op)
    if sym:
        inp.setSymmetricExtent(V(d_mm), True)
    else:
        ext = adsk.fusion.DistanceExtentDefinition.create(V(d_mm))
        dirn = adsk.fusion.ExtentDirections.NegativeExtentDirection if neg else adsk.fusion.ExtentDirections.PositiveExtentDirection
        inp.setOneSideExtent(ext, dirn)
    if into is not None:
        inp.participantBodies = [into]
    return ef.add(inp)


NEW = adsk.fusion.FeatureOperations.NewBodyFeatureOperation
JOIN = adsk.fusion.FeatureOperations.JoinFeatureOperation


def shell(comp, faces_or_body, t_mm):
    coll = adsk.core.ObjectCollection.create()
    for f in faces_or_body:
        coll.add(f)
    inp = comp.features.shellFeatures.createInput(coll, False)
    inp.insideThickness = V(t_mm)
    return comp.features.shellFeatures.add(inp)


def x_cyl(comp, x0, x1, y, z, od, idia=0.0, op=NEW, into=None):
    """Cylinder (or tube) along X from x0 to x1."""
    lo, hi = min(x0, x1), max(x0, x1)
    pl = offset_plane(comp, comp.yZConstructionPlane, lo)
    sk = comp.sketches.add(pl)
    circle(sk, lo, y, z, od)
    if idia > 0:
        circle(sk, lo, y, z, idia)
        prof = ring_profile(sk)
    else:
        prof = biggest(sk)
    return extrude(comp, prof, hi - lo, op, into=into)


def z_cyl(comp, x, y, z0, z1, od, idia=0.0, op=NEW, into=None):
    lo, hi = min(z0, z1), max(z0, z1)
    pl = offset_plane(comp, comp.xYConstructionPlane, lo) if lo != 0 else comp.xYConstructionPlane
    sk = comp.sketches.add(pl)
    circle(sk, x, y, lo, od)
    if idia > 0:
        circle(sk, x, y, lo, idia)
        prof = ring_profile(sk)
    else:
        prof = biggest(sk)
    return extrude(comp, prof, hi - lo, op, into=into)


def z_box(comp, x0, x1, y0, y1, z0, z1, op=NEW, into=None):
    pl = offset_plane(comp, comp.xYConstructionPlane, z0) if z0 != 0 else comp.xYConstructionPlane
    sk = comp.sketches.add(pl)
    polygon(sk, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)])
    return extrude(comp, biggest(sk), z1 - z0, op, into=into)


def find_lib_material(app, names):
    for lib in app.materialLibraries:
        for n in names:
            try:
                m = lib.materials.itemByName(n)
                if m:
                    return m
            except Exception:
                pass
    return None


def find_appearance(app, names):
    for lib in app.materialLibraries:
        for n in names:
            try:
                a = lib.appearances.itemByName(n)
                if a:
                    return a
            except Exception:
                pass
    return None


def set_mat(bodies, mat, app_=None):
    for b in bodies:
        try:
            if mat:
                b.material = mat
            if app_:
                b.appearance = app_
        except Exception as e:
            log('material: %s' % e)


def new_comp(root, name):
    occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
    occ.component.name = name
    return occ, occ.component


# ---------------- parts ----------------

def build_base(comp):
    # five legs as one mitred star, 72 degrees apart, then hollow to 2 mm wall
    sk = comp.sketches.add(comp.xYConstructionPlane)
    half = TUBE / 2.0
    x_in = half / math.tan(math.pi / N_LEGS)       # where neighbouring legs meet (36 deg mitre)
    pts = []
    for i in range(N_LEGS):
        a = math.radians(90 + 360.0 / N_LEGS * i)
        ca, sa = math.cos(a), math.sin(a)
        def rot(px, py):
            return (px * ca - py * sa, px * sa + py * ca, 0.0)
        pts.append(rot(x_in, -half))
        pts.append(rot(LEG_R, -half))
        pts.append(rot(LEG_R, half))
    polygon(sk, pts)
    star = extrude(comp, biggest(sk), TUBE, NEW).bodies.item(0)
    star.name = 'Base weldment'
    ends = []
    for f in star.faces:
        c = f.centroid
        if abs(math.hypot(c.x, c.y) - cm(LEG_R)) < 0.05:
            ends.append(f)
    try:
        shell(comp, ends, WALL)
    except Exception as e:
        log('base shell: %s' % e)
    z_cyl(comp, 0, 0, Z_LEG_TOP, Z_RING_TOP, RING_D, op=JOIN, into=star)
    z_cyl(comp, 0, 0, Z_RING_TOP, Z_PILLAR_TOP, PILLAR_D, op=JOIN, into=star)
    z_cyl(comp, 0, 0, Z_PILLAR_TOP, Z_TOP_PLATE, TOP_D, op=JOIN, into=star)
    return [star]


def build_fork(comp):
    # U of square tube, drawn on the XZ plane and extruded 50 mm about the centre
    sk = comp.sketches.add(comp.xZConstructionPlane)
    polygon(sk, [(-X_UPR_OUT, 0, Z_FORK_BOT), (X_UPR_OUT, 0, Z_FORK_BOT), (X_UPR_OUT, 0, Z_UPR_TOP),
                 (X_UPR_IN, 0, Z_UPR_TOP), (X_UPR_IN, 0, Z_FORK_BOT + TUBE), (-X_UPR_IN, 0, Z_FORK_BOT + TUBE),
                 (-X_UPR_IN, 0, Z_UPR_TOP), (-X_UPR_OUT, 0, Z_UPR_TOP)])
    fork = extrude(comp, biggest(sk), TUBE, NEW, sym=True).bodies.item(0)
    fork.name = 'Fork weldment'
    try:
        shell(comp, [fork], WALL)
    except Exception as e:
        log('fork shell: %s' % e)
    for s in (-1, 1):
        xm = s * X_UPR_MID
        z_box(comp, xm - SADDLE_X / 2, xm + SADDLE_X / 2, -SADDLE_Y / 2, SADDLE_Y / 2,
              Z_UPR_TOP, Z_SADDLE_TOP, op=JOIN, into=fork)
        x_cyl(comp, xm - SLV_L / 2, xm + SLV_L / 2, 0, Z_AXLE, SLV_OD, SLV_ID, op=JOIN, into=fork)
    bodies = [fork]
    # azimuth locks: screw through the beam, T-handle on top, rubber tip below
    locks, tips = [], []
    for s in (-1, 1):
        if SIM_ONLY:
            break
        x = s * LOCK_X
        tips.append(z_cyl(comp, x, 0, Z_TOP_PLATE, Z_TOP_PLATE + 6, 18).bodies.item(0))
        scr = z_cyl(comp, x, 0, Z_TOP_PLATE + 6, Z_FORK_BOT + TUBE + 70, 12).bodies.item(0)
        locks.append(scr)
        # hollow-rod handle across the top of the screw (symmetric about y = 0)
        zt = Z_FORK_BOT + TUBE + 70 - 8
        sk = comp.sketches.add(comp.xZConstructionPlane)
        circle(sk, x, 0, zt, 16)
        circle(sk, x, 0, zt, 11)
        locks.append(extrude(comp, ring_profile(sk), 110.0, NEW, sym=True).bodies.item(0))
    return bodies, locks, tips


def build_lazy_susan(comp):
    if SIM_ONLY:
        b = z_box(comp, -LS_W / 2, LS_W / 2, -LS_W / 2, LS_W / 2, Z_TOP_PLATE, Z_FORK_BOT).bodies.item(0)
        b.name = 'Lazy susan (solid for analysis)'
        return [b]
    lo = z_box(comp, -LS_W / 2, LS_W / 2, -LS_W / 2, LS_W / 2, Z_TOP_PLATE, Z_TOP_PLATE + 3).bodies.item(0)
    race = z_cyl(comp, 0, 0, Z_TOP_PLATE + 3, Z_FORK_BOT - 3, 100, 70).bodies.item(0)
    hi = z_box(comp, -LS_W / 2, LS_W / 2, -LS_W / 2, LS_W / 2, Z_FORK_BOT - 3, Z_FORK_BOT).bodies.item(0)
    lo.name, race.name, hi.name = 'Lazy susan lower plate', 'Lazy susan ball race', 'Lazy susan upper plate'
    return [lo, race, hi]


def build_axle_side(comp, s):
    """Axle, two bushes, tee handle, channel and wedge plate for one side (s = +1 right, -1 left)."""
    x_face = (H_A0 + CG_FRAC * (H_A1 - H_A0)) / 2.0     # horn side face at axle height
    b_face = H_B0 + CG_FRAC * (H_B1 - H_B0)             # its width there
    x_back = x_face + 40.0                              # back of the 40 mm deep channel
    x_end = X_UPR_OUT + 160.0
    steel, rubber = [], []
    ax = x_cyl(comp, s * x_back, s * x_end, 0, Z_AXLE, AX_OD, AX_ID).bodies.item(0)
    ax.name = 'Axle'
    steel.append(ax)
    xm = s * X_UPR_MID
    for x0 in (xm - BUSH_L, xm):
        b = x_cyl(comp, x0, x0 + BUSH_L, 0, Z_AXLE, SLV_ID, AX_OD).bodies.item(0)
        b.name = 'Rubber bush'
        rubber.append(b)
    # GI tee on the threaded end, with a short pipe through it as the handle
    tee = x_cyl(comp, s * (x_end - 40), s * (x_end + 10), 0, Z_AXLE, 42.0, 34.0).bodies.item(0)
    tee.name = 'GI tee'
    steel.append(tee)
    hx = s * (x_end - 15)
    hdl = z_cyl(comp, hx, 0, Z_AXLE - 30, Z_AXLE + 200, AX_OD, AX_ID).bodies.item(0)
    hdl.name = 'Handle pipe'
    steel.append(hdl)
    # channel ("protrusion"): U section, 70 x 70, 40 deep, welded to the axle end
    zc0 = Z_AXLE - 35.0
    pl = offset_plane(comp, comp.xYConstructionPlane, zc0)
    sk = comp.sketches.add(pl)
    xi, xb, xo = s * (x_face + 3.0), s * (x_back - 3.0), s * x_back
    polygon(sk, [(xi, -35, zc0), (xo, -35, zc0), (xo, 35, zc0), (xi, 35, zc0),
                 (xi, 32, zc0), (xb, 32, zc0), (xb, -32, zc0), (xi, -32, zc0)])
    ch = extrude(comp, biggest(sk), 70.0, NEW).bodies.item(0)
    ch.name = 'Channel bracket'
    steel.append(ch)
    # wedge plate: trapezoid lying on the horn's side face, bolted to holes 7 and 8
    pl = offset_plane(comp, comp.yZConstructionPlane, s * x_face)
    sk = comp.sketches.add(pl)
    dz = 46.0
    def bw(z):
        return H_B0 + (z - Z_THROAT) / H_LEN * (H_B1 - H_B0)
    xf = s * x_face
    polygon(sk, [(xf, -bw(Z_AXLE - dz) / 2, Z_AXLE - dz), (xf, bw(Z_AXLE - dz) / 2, Z_AXLE - dz),
                 (xf, bw(Z_AXLE + dz) / 2, Z_AXLE + dz), (xf, -bw(Z_AXLE + dz) / 2, Z_AXLE + dz)])
    wp_feat = extrude(comp, biggest(sk), 3.0, NEW, neg=(s < 0))
    wp = wp_feat.bodies.item(0)
    wp.name = 'Wedge plate'
    steel.append(wp)
    try:
        m = adsk.core.Matrix3D.create()
        m.setToRotation(s * TILT, adsk.core.Vector3D.create(0, 1, 0),
                        adsk.core.Point3D.create(cm(xf), 0, cm(Z_AXLE)))
        coll = adsk.core.ObjectCollection.create()
        coll.add(wp)
        mf = comp.features.moveFeatures
        try:
            mi = mf.createInput2(coll)
            mi.defineAsFreeMove(m)
        except Exception:
            mi = mf.createInput(coll, m)
        mf.add(mi)
    except Exception as e:
        log('wedge tilt: %s' % e)
    return steel, rubber


def build_horn(comp):
    z0, z1 = Z_THROAT, Z_THROAT + H_LEN
    p0 = offset_plane(comp, comp.xYConstructionPlane, z0)
    p1 = offset_plane(comp, comp.xYConstructionPlane, z1)
    s0 = comp.sketches.add(p0)
    polygon(s0, [(-H_A0 / 2, -H_B0 / 2, z0), (H_A0 / 2, -H_B0 / 2, z0), (H_A0 / 2, H_B0 / 2, z0), (-H_A0 / 2, H_B0 / 2, z0)])
    s1 = comp.sketches.add(p1)
    polygon(s1, [(-H_A1 / 2, -H_B1 / 2, z1), (H_A1 / 2, -H_B1 / 2, z1), (H_A1 / 2, H_B1 / 2, z1), (-H_A1 / 2, H_B1 / 2, z1)])
    lf = comp.features.loftFeatures
    li = lf.createInput(NEW)
    li.loftSections.add(biggest(s0))
    li.loftSections.add(biggest(s1))
    li.isSolid = True
    horn = lf.add(li).bodies.item(0)
    horn.name = 'Horn'
    caps = []
    for f in horn.faces:
        c = f.centroid
        if abs(c.z - cm(z0)) < 0.01 or abs(c.z - cm(z1)) < 0.01:
            caps.append(f)
    try:
        shell(comp, caps, H_T)
    except Exception as e:
        log('horn shell: %s' % e)
    # waveguide box under the throat, open at the top
    wg = z_box(comp, -WG_X / 2, WG_X / 2, -WG_Y / 2, WG_Y / 2, z0 - WG_H, z0).bodies.item(0)
    wg.name = 'Waveguide box'
    tops = [f for f in wg.faces if abs(f.centroid.z - cm(z0)) < 0.01]
    try:
        shell(comp, tops, H_T)
    except Exception as e:
        log('wg shell: %s' % e)
    return [horn, wg]


def props(obj):
    pp = obj.getPhysicalProperties(adsk.fusion.CalculationAccuracy.HighCalculationAccuracy)
    c = pp.centerOfMass
    return {'mass_kg': round(pp.mass, 3), 'com_mm': [round(c.x * 10, 1), round(c.y * 10, 1), round(c.z * 10, 1)]}


def snapshot(app, name, eye, target, up=(0, 0, 1), w=2400, h=2000):
    vp = app.activeViewport
    cam = vp.camera
    cam.cameraType = adsk.core.CameraTypes.PerspectiveCameraType
    cam.eye = adsk.core.Point3D.create(*[cm(v) for v in eye])
    cam.target = adsk.core.Point3D.create(*[cm(v) for v in target])
    cam.upVector = adsk.core.Vector3D.create(*up)
    cam.isFitView = True
    vp.camera = cam
    vp.refresh()
    adsk.doEvents()
    path = os.path.join(OUT, name)
    try:
        opt = adsk.core.SaveImageFileOptions.create(path)
        opt.width, opt.height = w, h
        opt.isAntiAliased = True
        opt.isBackgroundTransparent = True
        vp.saveAsImageFileWithOptions(opt)
    except Exception:
        vp.saveAsImageFile(path, w, h)
    return path


def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    os.makedirs(OUT, exist_ok=True)
    result = {}
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        if design is None or design.rootComponent.occurrences.count or design.rootComponent.bRepBodies.count:
            app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
            design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.ParametricDesignType
        root = design.rootComponent
        up = design.userParameters
        for n, v, c in [('leg_reach', LEG_R, 'centre to leg tip'), ('tube', TUBE, 'SHS size'),
                        ('wall', WALL, 'SHS wall'), ('pillar_h', PILLAR_H, 'solid pillar'),
                        ('top_plate_d', TOP_D, 'round plate under the lazy susan'),
                        ('fork_inside', FORK_IN, 'between uprights'), ('fork_height', FORK_H, 'U height')]:
            try:
                up.add(n, adsk.core.ValueInput.createByString('%g mm' % v), 'mm', c)
            except Exception as e:
                log('param %s: %s' % (n, e))

        steel = find_lib_material(app, ['Steel', 'Steel, Mild', 'Steel AISI 1020', 'Steel, Carbon'])
        alu = find_lib_material(app, ['Aluminum 6061', 'Aluminum', 'Aluminum 5052'])
        rub = find_lib_material(app, ['Rubber', 'Rubber, Silicone', 'Rubber, Natural'])
        paint = find_appearance(app, ['Paint - Enamel Glossy (Red)', 'Paint - Metal Flake (Red)', 'Powder Coat (Red)'])
        log('materials: %s / %s / %s / paint %s' % (steel and steel.name, alu and alu.name, rub and rub.name, paint and paint.name))

        occ_b, base = new_comp(root, 'Base')
        occ_b.activate()
        bb = build_base(base)
        set_mat(bb, steel, paint)

        occ_f, fork = new_comp(root, 'Fork')
        occ_f.activate()
        fb, locks, tips = build_fork(fork)
        set_mat(fb, steel, paint)
        set_mat(locks, steel)
        set_mat(tips, rub)
        for b in locks:
            b.name = 'Azimuth T-screw'
        for b in tips:
            b.name = 'Rubber tip'

        occ_l, ls = new_comp(root, 'Lazy susan')
        occ_l.activate()
        set_mat(build_lazy_susan(ls), steel)

        if SIM_ONLY:
            design.activateRootComponent()
            for o in root.allOccurrences:
                try:
                    o.component.isConstructionFolderLightBulbOn = False
                    o.component.isSketchFolderLightBulbOn = False
                except Exception:
                    pass
            result['sim_base'] = props(base)
            result['sim_fork'] = props(fork)
            result['sim_whole'] = props(root)
            result['heights_mm'] = {'top_plate': Z_TOP_PLATE, 'fork_bottom': Z_FORK_BOT, 'axle': round(Z_AXLE, 1)}
            return
        side = {}
        for s, nm in ((1, 'Elevation axle R'), (-1, 'Elevation axle L')):
            occ_a, ac = new_comp(root, nm)
            occ_a.activate()
            st, rb = build_axle_side(ac, s)
            set_mat(st, steel, paint)
            set_mat(rb, rub)
            side[nm] = occ_a

        occ_h, hc = new_comp(root, 'Horn')
        occ_h.activate()
        set_mat(build_horn(hc), alu)

        design.activateRootComponent()
        for o in root.allOccurrences:
            try:
                o.component.isConstructionFolderLightBulbOn = False
                o.component.isSketchFolderLightBulbOn = False
            except Exception:
                pass

        result['base'] = props(base)
        result['fork_weldment_and_locks'] = props(fork)
        result['lazy_susan'] = props(ls)
        result['axle_R'] = props(side['Elevation axle R'].component)
        result['axle_L'] = props(side['Elevation axle L'].component)
        result['horn_model_2mm'] = props(hc)
        result['whole'] = props(root)
        result['heights_mm'] = {'top_plate': Z_TOP_PLATE, 'fork_bottom': Z_FORK_BOT, 'upright_top': Z_UPR_TOP,
                                'axle': round(Z_AXLE, 1), 'throat': round(Z_THROAT, 1),
                                'aperture': round(Z_THROAT + H_LEN, 1)}
        result['tilt_deg'] = round(math.degrees(TILT), 2)

        vp = app.activeViewport
        try:
            vp.visualStyle = adsk.core.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle
        except Exception:
            pass
        snapshot(app, 'cad_iso.png', (2600, -3200, 2100), (0, 0, 650))
        snapshot(app, 'cad_front.png', (0, -5000, 750), (0, 0, 750))
        snapshot(app, 'cad_side.png', (5000, 0, 750), (0, 0, 750))
        snapshot(app, 'cad_top.png', (0, 0, 6000), (0, 0, 0), up=(0, 1, 0))

        # three-piece teardown: lift the horn, then the upper half, for an exploded view
        upper = [occ_f, occ_l] + list(side.values())
        def lift(occs, dz, dx=0.0):
            for o in occs:
                t = adsk.core.Matrix3D.create()
                t.translation = adsk.core.Vector3D.create(cm(dx), 0, cm(dz))
                o.transform = t
        lift([occ_h], 750.0, 0.0)
        lift(upper, 350.0)
        snapshot(app, 'cad_exploded.png', (2600, -3200, 2300), (0, 0, 1000))
        lift([occ_h] + upper, 0.0)
        snapshot(app, 'cad_iso2.png', (-2400, -3000, 1500), (0, 0, 700))

        try:
            em = design.exportManager
            em.execute(em.createSTEPExportOptions(os.path.join(OUT, 'BOSE-mount-as-built.step')))
            em.execute(em.createFusionArchiveExportOptions(os.path.join(OUT, 'BOSE-mount-as-built.f3d')))
        except Exception as e:
            log('export: %s' % e)
    except Exception:
        log(traceback.format_exc())
    finally:
        result['log'] = LOG
        with open(os.path.join(OUT, 'build_result_sim.json' if SIM_ONLY else 'build_result.json'), 'w') as f:
            json.dump(result, f, indent=2)
