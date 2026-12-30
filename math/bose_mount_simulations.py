"""Simulations for the BOSE Phase III mount write-up (steps 6 and 18).

1. Rubber-bush grip: an axisymmetric finite-element model of one 33 x 43 x 50 mm bush squeezed
   between the turned axle seat and the rigid steel sleeve. Rubber is nearly incompressible, so the
   model uses four-node rings with selective reduced integration (volumetric part at one point).
   Two contact limits bound the real fit: the rubber sliding freely along the steel, and the rubber
   stuck to it. The contact pressure, times the friction coefficient, gives the grip torque.
2. Pointing error: a Monte Carlo of hand pointing with a compass and a clinometer, with the
   fabrication drawings' angle tolerance on the welded axes and the step 17 level check of the turntable
   plate, evaluated with exact rotations over the three targets' tracks (step 18). Each trial is a fresh
   mount within tolerance; the beam is taken along the horn's mechanical axis.

Needs numpy, scipy and matplotlib, and ieee_style.py next to this file. Run:
    python bose_mount_simulations.py      -> ieee/fig06-bush-fe.png, ieee/fig11-pointing-mc.png, ieee/sims.json
SPDX-License-Identifier: MIT
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "_prep", "ieee"))
if not os.path.isdir(os.path.dirname(OUT)):
    OUT = os.path.join(HERE, "ieee")

g = 9.81
M_HORN = 7.5                      # kg (step 2)
E_HOLD = 0.050                    # m, design hold (step 6)
T_MIN = M_HORN * g * E_HOLD       # 3.68 N m, lower end of the design grip
T_TEST_MAX = 2 * 2.25 * g * 0.125 # 5.52 N m per axle: the step 14 test's upper mass, 125 mm out
T_MAX = 2 * T_TEST_MAX            # both axles
MU = 0.76                         # dry rubber on steel, sliding [8]

# ------------------------------------------------------------------ 1. bush finite elements
RI, RO, LB = 16.5, 21.5, 50.0     # mm: 33 mm bore, 43 mm OD (sleeve bore), 50 mm long
N_BUSH = 4                        # two per axle
K_RUBBER = 2000.0                 # MPa, bulk modulus of filled rubber (about 2 GPa)


def gent_E(shore_a):
    """Young's modulus (MPa) from Shore A hardness, Gent's relation [15]."""
    return 0.0981 * (56 + 7.62336 * shore_a) / (0.137505 * (254 - 2.54 * shore_a))


def _ring_stiffness(r0, dr, dz, Ddev, Dvol):
    """8 x 8 stiffness of one axisymmetric 4-node ring element, dofs (ur, uz) per node,
    nodes (r0, 0), (r0+dr, 0), (r0+dr, dz), (r0, dz). Deviatoric part 2 x 2 Gauss, volumetric 1 point."""
    xi = np.array([-1, 1, 1, -1.0]); eta = np.array([-1, -1, 1, 1.0])
    rn = np.array([r0, r0 + dr, r0 + dr, r0])
    def B_at(a, b):
        N = 0.25 * (1 + xi * a) * (1 + eta * b)
        dNr = 0.25 * xi * (1 + eta * b) * 2 / dr
        dNz = 0.25 * eta * (1 + xi * a) * 2 / dz
        r = N @ rn
        B = np.zeros((4, 8))
        B[0, 0::2] = dNr; B[1, 1::2] = dNz; B[2, 0::2] = N / r
        B[3, 0::2] = dNz; B[3, 1::2] = dNr
        return B, r
    det = dr * dz / 4
    K = np.zeros((8, 8))
    gp = 1 / math.sqrt(3)
    for a in (-gp, gp):
        for b in (-gp, gp):
            B, r = B_at(a, b)
            K += B.T @ Ddev @ B * 2 * math.pi * r * det
    B, r = B_at(0.0, 0.0)
    K += B.T @ Dvol @ B * 2 * math.pi * r * det * 4
    return K


def bush_fe(E, bonded, L=LB, ri=RI, ro=RO, u0=0.01, nr=12, nz=None, K=K_RUBBER):
    """Squeeze the bore outward by u0 (mm) against a rigid sleeve. Returns mean contact pressure
    on the bore (MPa), the bore pressure profile (z, p) and the nodal field for plotting."""
    nz = nz or int(round(nr * L / (ro - ri)))
    G = 3 * K * E / (9 * K - E)
    m = np.array([1, 1, 1, 0.0])
    Ddev = G * np.array([[4/3, -2/3, -2/3, 0], [-2/3, 4/3, -2/3, 0], [-2/3, -2/3, 4/3, 0], [0, 0, 0, 1.0]])
    Dvol = K * np.outer(m, m)
    dr, dz = (ro - ri) / nr, L / nz
    nn = (nr + 1) * (nz + 1)
    node = lambda i, j: j * (nr + 1) + i
    rows, cols, vals = [], [], []
    for i in range(nr):
        Ke = _ring_stiffness(ri + i * dr, dr, dz, Ddev, Dvol)
        j = np.arange(nz)
        n4 = np.stack([node(i, j), node(i + 1, j), node(i + 1, j + 1), node(i, j + 1)], 1)
        dofs = np.empty((nz, 8), int); dofs[:, 0::2] = 2 * n4; dofs[:, 1::2] = 2 * n4 + 1
        rows.append(np.repeat(dofs, 8, 1).ravel()); cols.append(np.tile(dofs, (1, 8)).ravel())
        vals.append(np.tile(Ke.ravel(), nz))
    Kg = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(2 * nn, 2 * nn))
    js = np.arange(nz + 1)
    inner_r = 2 * node(0, js); outer_r = 2 * node(nr, js)
    fixed = {**{d: u0 for d in inner_r}, **{d: 0.0 for d in outer_r}}
    if bonded:
        fixed.update({d + 1: 0.0 for d in inner_r}); fixed.update({d + 1: 0.0 for d in outer_r})
    else:
        fixed[2 * node(0, nz // 2) + 1] = 0.0          # stops axial rigid-body sliding only
    p_d = np.array(sorted(fixed)); p_v = np.array([fixed[d] for d in p_d])
    f_d = np.setdiff1d(np.arange(2 * nn), p_d)
    u = np.zeros(2 * nn); u[p_d] = p_v
    u[f_d] = spla.spsolve(Kg[f_d][:, f_d].tocsc(), -Kg[f_d][:, p_d] @ p_v)
    R = Kg @ u
    F = R[inner_r].sum()
    D = Ddev + Dvol
    sig_r = np.zeros((nz, nr))
    for i in range(nr):
        r0 = ri + i * dr; rc = r0 + dr / 2
        Bc = np.zeros((4, 8)); N = np.full(4, 0.25)
        xi = np.array([-1, 1, 1, -1.0]); eta = np.array([-1, -1, 1, 1.0])
        Bc[0, 0::2] = 0.25 * xi * 2 / dr; Bc[1, 1::2] = 0.25 * eta * 2 / dz; Bc[2, 0::2] = N / rc
        Bc[3, 0::2] = 0.25 * eta * 2 / dz; Bc[3, 1::2] = 0.25 * xi * 2 / dr
        j = np.arange(nz)
        n4 = np.stack([node(i, j), node(i + 1, j), node(i + 1, j + 1), node(i, j + 1)], 1)
        ue = np.empty((nz, 8)); ue[:, 0::2] = u[2 * n4]; ue[:, 1::2] = u[2 * n4 + 1]
        sig_r[:, i] = (ue @ (D @ Bc).T)[:, 0]
    trib = np.full(nz + 1, dz); trib[[0, -1]] = dz / 2
    p_z = R[inner_r] / (2 * math.pi * ri * trib)
    return F / (2 * math.pi * ri * L), (js * dz, p_z), (u, nr, nz, dr, dz, sig_r)


def gps_pressure(E, ri=RI, ro=RO, u0=0.01, K=K_RUBBER):
    """Closed-form check: an infinitely long sliding bush (generalised plane strain, no net axial force)."""
    G = 3 * K * E / (9 * K - E); lam = K - 2 * G / 3
    A_ = np.array([[ri, 1 / ri], [ro, 1 / ro]]); A, B = np.linalg.solve(A_, [u0, 0.0])
    C = -2 * A * lam / (lam + 2 * G)
    return -(lam * (2 * A + C) + 2 * G * (A - B / ri ** 2))


def grip_from_pressure(p_mean):
    """Total grip of the four bushes (N m) for a mean bore pressure (MPa)."""
    return N_BUSH * MU * p_mean * 2 * math.pi * RI ** 2 * LB / 1000


def bush_study():
    shores = (60, 70)
    res = {"shore": shores, "E_MPa": [round(gent_E(s), 2) for s in shores], "limits": {}}
    # closed-form check of the sliding model: a long bush matches generalised plane strain
    E65 = gent_E(65)
    p_long, _, _ = bush_fe(E65, False, L=400.0, nr=10, nz=800)
    _, (zz, pz), _ = bush_fe(E65, False, L=400.0, nr=10, nz=800)
    p_mid = pz[len(pz) // 2]
    p_gps = gps_pressure(E65)
    res["check_long_bush"] = {"fe_mid_kPa_per_10um": round(1000 * p_mid, 2), "closed_form": round(1000 * p_gps, 2),
                              "error_pct": round(100 * (p_mid / p_gps - 1), 2)}
    # mesh convergence on the real bush
    conv = []
    for nr in (6, 12, 24):
        conv.append([nr, round(1000 * bush_fe(E65, True, L=2 * LB, nr=nr)[0], 3), round(1000 * bush_fe(E65, False, nr=nr)[0], 3)])
    res["mesh"] = conv
    kb = bush_fe(E65, True, L=2 * LB)[0]
    res["stuck_K_sensitivity_pct"] = [round(100 * (bush_fe(E65, True, L=2 * LB, K=f * K_RUBBER)[0] / kb - 1), 1) for f in (0.75, 1.25)]
    for bonded in (False, True):
        key = "stuck" if bonded else "sliding"
        # stuck: the two bushes in each sleeve press on each other end to end, so they act as one 100 mm ring
        k = [bush_fe(gent_E(s), bonded, L=2 * LB if bonded else LB)[0] / 0.01 for s in shores]   # MPa per mm radial squeeze
        # diametral squeeze (mm) for the design grip band: T = grip_from_pressure(k * delta / 2)
        d_lo = [2 * T_MIN / grip_from_pressure(kk) for kk in k]
        d_hi = [2 * T_MAX / grip_from_pressure(kk) for kk in k]
        res["limits"][key] = {"k_MPa_per_mm": [round(x, 3) for x in k],
                              "squeeze_mm_for_T_min": [round(x, 4) for x in d_lo],
                              "squeeze_mm_for_T_max": [round(x, 4) for x in d_hi]}
    # pressure profiles for the figure (Shore 65 A, 10 um radial squeeze)
        res["_field"] = bush_fe(E65, True, L=2 * LB)[2]
    res["T_min_Nm"] = round(T_MIN, 2); res["T_max_Nm"] = round(T_MAX, 2)
    return res


# ------------------------------------------------------------------ 2. pointing Monte Carlo
LAT = 23.03
TARGETS = {"galactic centre": -28.9, "Cygnus": 40.7, "anticentre": 28.9}
ALT_MIN = 10.0                     # deg, lowest altitude used
TOL = {                            # half-ranges, deg (uniform)
    "compass reading": 2.0,                         # step 18
    "lining the horn up with the floor line": 0.5,  # by eye along a 0.66 m horn
    "clinometer reading": 0.5,                      # step 18
    "axle not square to the vertical axis": 0.5,    # drawing angle tolerance, sleeve welds
    "horn not square to the axle": 0.5,             # drawing angle tolerance, horn brackets
    "vertical-axis tilt": math.degrees(math.atan(2 / 130)),  # step 17: plate level within 2 mm at r = 130 mm
}
HP = (67 * (299792458 / 1420.405751e6) / 0.49692 + 56 * (299792458 / 1420.405751e6) / 0.39779) / 2


def _altaz(dec, H):
    d, p, h = map(np.radians, (dec, LAT, H))
    alt = np.arcsin(np.sin(d) * np.sin(p) + np.cos(d) * np.cos(p) * np.cos(h))
    az = np.arctan2(-np.sin(h) * np.cos(d), np.sin(d) * np.cos(p) - np.cos(d) * np.sin(p) * np.cos(h))
    return np.degrees(alt), np.degrees(az) % 360


def _unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def point_errors(alt, az, e, n):
    """Exact pointing error (deg) for targets (alt, az) and error draws e (dict of arrays, deg)."""
    R = np.radians
    t = np.stack([np.cos(R(alt)) * np.sin(R(az)), np.cos(R(alt)) * np.cos(R(az)), np.sin(R(alt))], -1)
    tau, psi = R(e["tilt"]), R(e["tilt_dir"])
    a = np.stack([np.sin(tau) * np.sin(psi), np.sin(tau) * np.cos(psi), np.cos(tau)], -1)
    north = np.broadcast_to([0, 1.0, 0], a.shape)
    eN = _unit(north - (north * a).sum(-1, keepdims=True) * a)
    eE = np.cross(eN, a)
    alpha = R(az + e["compass"] + e["lineup"])[:, None]
    f = np.cos(alpha) * eN + np.sin(alpha) * eE
    s0 = np.cos(alpha) * eE - np.sin(alpha) * eN
    c = R(e["nonperp"])[:, None]; b = R(e["collim"])[:, None]
    s = np.cos(c) * s0 + np.sin(c) * a
    fp = _unit(f - (f * s).sum(-1, keepdims=True) * s)
    up = np.cross(s, fp)
    target_alt = R(alt + e["clino"])
    lo = np.full(n, R(-20.0)); hi = np.full(n, R(110.0))
    for _ in range(60):                          # set the elevation until the clinometer reads the target
        mid = (lo + hi) / 2
        h = np.cos(b)[:, 0][:, None] * (np.cos(mid)[:, None] * fp + np.sin(mid)[:, None] * up) + np.sin(b) * s
        low = np.arcsin(np.clip(h[:, 2], -1, 1)) < target_alt
        lo = np.where(low, mid, lo); hi = np.where(low, hi, mid)
    h = _unit(h)
    return np.degrees(np.arccos(np.clip((h * t).sum(-1), -1, 1)))


def _draws(rng, n, only=None):
    def U(name, half):
        return rng.uniform(-half, half, n) if (only is None or only == name) else np.zeros(n)
    e = {"compass": U("compass reading", TOL["compass reading"]),
         "lineup": U("lining the horn up with the floor line", TOL["lining the horn up with the floor line"]),
         "clino": U("clinometer reading", TOL["clinometer reading"]),
         "nonperp": U("axle not square to the vertical axis", TOL["axle not square to the vertical axis"]),
         "collim": U("horn not square to the axle", TOL["horn not square to the axle"]),
         "tilt": (rng.uniform(0, TOL["vertical-axis tilt"], n) if only in (None, "vertical-axis tilt") else np.zeros(n)),
         "tilt_dir": rng.uniform(0, 360, n)}
    return e


def _targets(rng, n):
    alts, azs = [], []
    per = n // len(TARGETS)
    for dec in TARGETS.values():
        H = rng.uniform(-180, 180, per * 3)
        al, az = _altaz(dec, H)          # H: hour angle in degrees
        keep = al >= ALT_MIN
        alts.append(al[keep][:per]); azs.append(az[keep][:per])
    return np.concatenate(alts), np.concatenate(azs)


def pointing_study(n=180000, seed=1420):
    rng = np.random.default_rng(seed)
    alt, az = _targets(rng, n); n = len(alt)
    err = point_errors(alt, az, _draws(rng, n), n)
    loss = lambda x: 100 * (1 - np.exp(-4 * math.log(2) * (x / HP) ** 2))
    # self-check against the small-angle result: a compass error alone moves the beam by dAz cos(alt)
    e1 = _draws(rng, n, only="compass reading")
    chk = point_errors(alt, az, e1, n)
    small = np.abs(e1["compass"]) * np.cos(np.radians(alt))
    contrib = {}
    for name in TOL:
        x = point_errors(alt, az, _draws(rng, n, only=name), n)
        contrib[name] = round(float(np.sqrt(np.mean(x ** 2))), 3)
    # every error at its limit at once: all sign combinations, tilt at its limit in 10 deg steps
    import itertools
    sub_i = rng.choice(n, 900, replace=False)
    worst = 0.0; worst_alt = None
    for signs in itertools.product((-1, 1), repeat=5):
        for td in range(0, 360, 10):
            m = len(sub_i)
            e = {"compass": np.full(m, signs[0] * TOL["compass reading"]),
                 "lineup": np.full(m, signs[1] * TOL["lining the horn up with the floor line"]),
                 "clino": np.full(m, signs[2] * TOL["clinometer reading"]),
                 "nonperp": np.full(m, signs[3] * TOL["axle not square to the vertical axis"]),
                 "collim": np.full(m, signs[4] * TOL["horn not square to the axle"]),
                 "tilt": np.full(m, TOL["vertical-axis tilt"]), "tilt_dir": np.full(m, float(td))}
            x = point_errors(alt[sub_i], az[sub_i], e, m)
            if x.max() > worst:
                worst = float(x.max()); worst_alt = float(alt[sub_i][x.argmax()])
    q = np.percentile(err, [50, 95, 99.9])
    return {"n": int(n), "median_deg": round(float(q[0]), 2), "p95_deg": round(float(q[1]), 2),
            "p999_deg": round(float(q[2]), 2), "max_deg": round(float(err.max()), 2),
            "loss_p95_pct": round(float(loss(q[1])), 2), "loss_max_pct": round(float(loss(err.max())), 2),
            "all_at_limit_deg": round(worst, 2), "all_at_limit_loss_pct": round(float(loss(worst)), 2), "all_at_limit_alt_deg": round(worst_alt, 1),
            "hpbw_deg": round(HP, 2), "rms_alone_deg": contrib, "tolerances_deg": {k: round(v, 2) for k, v in TOL.items()},
            "check_small_angle_max_diff_deg": round(float(np.max(np.abs(chk - small))), 4),
            "_err": err}


# ------------------------------------------------------------------ figures
def figures(bush, point):
    import ieee_style as S
    from ieee_style import plt, BLACK, DARK, MID, LIGHT, PALE
    from matplotlib.patches import Rectangle
    os.makedirs(OUT, exist_ok=True)
    # Fig. 6: bush model
    fig = plt.figure(figsize=(7.0, 5.4))
    axa = fig.add_axes([0.07, 0.30, 0.25, 0.62])
    cax = fig.add_axes([0.335, 0.30, 0.016, 0.62])
    axb = fig.add_axes([0.52, 0.30, 0.44, 0.62])
    u, nr, nz, dr, dz, sig_r = bush["_field"]
    Lp = nz * dz
    r = RI + dr * np.arange(nr + 1); z = dz * np.arange(nz + 1)
    ur = u[0::2].reshape(nz + 1, nr + 1); uz = u[1::2].reshape(nz + 1, nr + 1)
    amp = 60.0                                   # displacement drawn 60 times larger
    Rg, Zg = np.meshgrid(r, z)
    pnorm = sig_r / sig_r.min()                  # compressive: 1 at the highest pressure
    pc = axa.pcolormesh(Rg + amp * ur, Zg + amp * uz, np.clip(pnorm, 0, 1), cmap="Greys", shading="flat", vmin=0, vmax=1)
    axa.add_patch(Rectangle((13.6, -2), RI - 13.6 + amp * 0.01, Lp + 4, facecolor="white", edgecolor=BLACK, hatch="////", lw=0.6))
    axa.add_patch(Rectangle((RO, -2), 24.4 - RO, Lp + 4, facecolor="white", edgecolor=BLACK, hatch="\\\\", lw=0.6))
    axa.plot([RI, RI], [-2, Lp + 2], color=BLACK, lw=0.7, ls=":")
    axa.plot([0, 30], [LB, LB], color=MID, lw=0.6, ls="--")
    axa.text(15.2, 0.78 * Lp, "axle", rotation=90, ha="center", va="center", fontsize=9, bbox=dict(fc="white", ec="none", pad=1))
    axa.text(23.0, 0.78 * Lp, "sleeve", rotation=90, ha="center", va="center", fontsize=9, bbox=dict(fc="white", ec="none", pad=1))
    axa.text(19.0, LB + 1.0, "joint", ha="center", va="bottom", fontsize=8, color=BLACK,
             bbox=dict(fc="white", ec="none", pad=0.6))
    axa.set_xlim(13.6, 24.4); axa.set_ylim(-2, Lp + 2)
    axa.set_xlabel("$r$ (mm)"); axa.set_ylabel("$z$ along the pair of bushes (mm)")
    axa.set_xticks([16.5, 21.5])
    cb = fig.colorbar(pc, cax=cax, ticks=[0, 0.5, 1])
    cb.ax.set_yticklabels(["0", "", "max"]); cb.ax.tick_params(labelsize=8)
    cb.set_label("contact pressure", fontsize=8.5)
    axa.text(0.0, 1.03, "(a)", transform=axa.transAxes, fontsize=10)
    d = np.linspace(0, 0.10, 201)
    for key, col in (("sliding", BLACK), ("stuck", MID)):
        for i, ls in enumerate(("-", "--")):
            k = bush["limits"][key]["k_MPa_per_mm"][i]
            axb.plot(d * 1000, grip_from_pressure(k * d / 2), ls=ls, color=col)
    axb.axhspan(T_MIN, T_MAX, color=PALE, zorder=0)
    axb.text(97, (T_MIN + T_MAX) / 2, "design grip\n%.1f\u2013%.0f N\u00b7m" % (T_MIN, T_MAX), ha="right", va="center", fontsize=9)
    axb.text(28, 15.5, "rubber slides", fontsize=9, bbox=dict(fc="white", ec="none", pad=1))
    axb.text(6.5, 17.5, "rubber\nsticks", fontsize=9, color=DARK)
    axb.text(97, 1.0, "solid: Shore 60 A\ndashed: Shore 70 A", ha="right", va="bottom", fontsize=8.5,
             bbox=dict(fc="white", ec=BLACK, lw=0.6, pad=2))
    axb.set_xlim(0, 100); axb.set_ylim(0, 20)
    axb.set_xlabel("seat diameter \u2212 bush bore (\u03bcm)")
    axb.set_ylabel("grip of the four bushes (N\u00b7m)")
    axb.grid(True)
    axb.text(0.0, 1.03, "(b)", transform=axb.transAxes, fontsize=10)
    S.caption(fig, "Fig. 6.", "Finite-element model of the rubber bushes (axisymmetric, Shore 60\u201370 A, \u03bc = %.2f). (a) The pair of "
              "bushes in one sleeve, rubber stuck to the steel: section deformed (\u00d760) by the axle and shaded by contact "
              "pressure; dotted, the bore before squeezing. (b) Grip of the four bushes against the squeeze, for rubber "
              "that slides on the steel and rubber that sticks; the real fit lies between." % MU)
    S.save(fig, os.path.join(OUT, "fig06-bush-fe.png"))

    # Fig. 11: pointing Monte Carlo
    err = np.sort(point["_err"])
    fig = plt.figure(figsize=(7.0, 4.9))
    axa = fig.add_axes([0.09, 0.30, 0.38, 0.62])
    axb = fig.add_axes([0.66, 0.30, 0.31, 0.62])
    cdf = np.arange(1, len(err) + 1) / len(err)
    axa.plot(err, 100 * cdf, color=BLACK)
    marks = ((point["median_deg"], "half\n%.2f\u00b0" % point["median_deg"], 10),
             (point["p95_deg"], "95 %%\n%.1f\u00b0" % point["p95_deg"], 30),
             (point["max_deg"], "largest trial\n%.1f\u00b0" % point["max_deg"], 55))
    for qv, lab, y in marks:
        axa.axvline(qv, color=MID, ls="--", lw=0.8)
        left = lab.startswith("largest")          # keep this label inside the axes
        axa.text(qv - 0.05 if left else qv + 0.05, y, lab, fontsize=9, ha="right" if left else "left")
    axa.set_xlim(0, 3.6); axa.set_ylim(0, 100)
    axa.set_xlabel("pointing error (deg)"); axa.set_ylabel("share of pointings within (%)")
    axa.grid(True); axa.text(0.0, 1.03, "(a)", transform=axa.transAxes, fontsize=10)
    names = list(point["rms_alone_deg"]); vals = [point["rms_alone_deg"][k] for k in names]
    order = np.argsort(vals)
    short = {"compass reading": "compass", "lining the horn up with the floor line": "horn line-up",
             "clinometer reading": "clinometer", "axle not square to the vertical axis": "axle squareness",
             "horn not square to the axle": "horn squareness", "vertical-axis tilt": "vertical-axis tilt"}
    axb.barh(range(len(names)), [vals[i] for i in order], color=LIGHT, edgecolor=BLACK, lw=0.6, height=0.6)
    for yi, i in enumerate(order):
        axb.text(vals[i] + 0.02, yi, "%.2f" % vals[i], va="center", fontsize=8.5)
    axb.set_yticks(range(len(names))); axb.set_yticklabels([short[names[i]] for i in order], fontsize=9)
    axb.tick_params(axis="y", which="minor", left=False, right=False)
    axb.set_xlabel("typical error, this source alone\n(deg, RMS)"); axb.set_xlim(0, 1.1)
    axb.text(0.0, 1.03, "(b)", transform=axb.transAxes, fontsize=10)
    S.caption(fig, "Fig. 11.", "Monte Carlo of hand pointing: %s random trials along the three targets' tracks above %d\u00b0, each "
              "error drawn uniformly within its range (step 18). (a) Share of pointings within a given error; (b) each "
              "source alone." % (format(point["n"], ",").replace(",", "\u2009"), ALT_MIN))
    S.save(fig, os.path.join(OUT, "fig11-pointing-mc.png"))


_CACHE = {}
def results():
    if not _CACHE:
        _CACHE["bush"] = bush_study(); _CACHE["point"] = pointing_study()
    return _CACHE["bush"], _CACHE["point"]


def main():
    bush, point = results()
    figures(bush, point)
    clean = lambda d: {k: v for k, v in d.items() if not k.startswith("_")}
    out = {"bush": clean(bush), "pointing": clean(point)}
    json.dump(out, open(os.path.join(OUT, "sims.json"), "w"), indent=1)
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=1))
