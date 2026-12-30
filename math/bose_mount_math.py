"""IEEE-style figures and tables for the BOSE Phase III mount write-up.

Every number here comes from: the per-part Fusion model (bom.txt), the horn drawings,
the Fusion stress study (fea_results.txt) and the team's measurements. Put bom.txt and
fea_results.txt next to this file (both are attached on the page; they are JSON text), then run:
    python bose_mount_math.py         -> ieee/*.png and ieee/numbers.json
SPDX-License-Identifier: MIT
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import ieee_style as S
import bose_mount_simulations as SIM     # Figs. 6 and 11: bush finite elements, pointing Monte Carlo
from ieee_style import plt, BLACK, DARK, MID, LIGHT, PALE
from matplotlib.patches import Polygon, Circle, Rectangle, Arc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "_prep", "ieee"))
if not os.path.isdir(os.path.dirname(OUT)):
    OUT = os.path.join(HERE, "ieee")
os.makedirs(OUT, exist_ok=True)
g = 9.81

# ------------------------------------------------------------------ inputs
def first(*paths):
    for p in paths:
        if os.path.exists(p):
            return p
    sys.exit("missing input: " + paths[0] + "  (download it from the page and put it next to this script)")
bom = json.load(open(first(os.path.join(HERE, "bom.txt"), os.path.join(HERE, "bom.json"), os.path.join(HERE, "..", "cad", "out", "bom.json"))))
FEA = {"peak_vm_MPa": None, "min_sf": None, "max_disp_mm": None}
fea_path = first(os.path.join(HERE, "fea_results.txt"), os.path.join(HERE, "fea_results.json"))
if fea_path:
    FEA.update(json.load(open(fea_path)))

R = 0.75
OLD_HALF, OLD_TUBE = 0.350, 3.75    # old mount (Phase I drawing [1]): 700 mm square of 50 mm tube with a cross: 2 x 0.7 + 3 x 0.6 + 2 x 0.275 m
m_mount = bom["mount_mass_kg"]
z_mount = bom["mount_com_z_mm"] / 1000
z_axle = bom["heights_mm"]["axle"] / 1000
m_horn = 7.5
m_tot = m_mount + m_horn
z_cg = (m_mount * z_mount + m_horn * z_axle) / m_tot
margin = R * math.cos(math.radians(36))
tip_deg = math.degrees(math.atan(margin / z_cg))
P_tip = m_tot * g * margin / z_axle
A_ap = 0.49692 * 0.39779
v_tip = {cd: math.sqrt(2 * P_tip / (1.2 * cd * A_ap)) for cd in (1.2, 1.4)}
lam = 299792458 / 1420.405751e6
hp_H, hp_E = 67 * lam / 0.49692, 56 * lam / 0.39779
hp = (hp_H + hp_E) / 2
loss = lambda e: 1 - math.exp(-4 * math.log(2) * (e / hp) ** 2)
P1, P2 = 2 * (158.23 + 59.1), 2 * (496.92 + 397.79)
f_sheet = (P1 + 2 * P2) / (3 * (P1 + P2))
f_model = bom["horn_balance_fraction"]  # Fusion horn model R01: sheet, seam flanges, bolts, waveguide box
m_model = bom["horn_mass_kg"]
# The waveguide box was not on for the plumb-line test. Take the box, its flange and the six throat bolts off the
# Fusion model (sizes from the horn drawings, z from the throat, 2 mm aluminium) to get the horn that was hung.
H_LEN = 657.76                                   # mm, throat to aperture
_box = [((165 * 57 - 161 * 53) * 223.95, -223.95 / 2), (161 * 53 * 2.0, -222.95),          # walls, closed end
        ((225 * 117 - 161 * 53) * 2.0, -1.0), (6 * math.pi / 4 * 8 ** 2 * 15.8, 0.0)]     # flange, bolts
m_box = sum(v for v, _ in _box) * 2.70e-6
z_box = sum(v * z for v, z in _box) / sum(v for v, _ in _box)
m_bare = m_model - m_box
f_bare = (m_model * f_model - m_box * z_box / H_LEN) / m_bare
f_lo = (m_model * f_model + (m_horn - m_model) * 0.50) / m_horn
f_hi = (m_model * f_model + (m_horn - m_model) * f_sheet) / m_horn
holes = [25 + 54.17 * k for k in range(13)]
parts = {b["part"][:3]: b for b in bom.get("bom", [])}
def pm(k, default):
    return parts[k]["unit_mass_kg"] if k in parts else default
m_side = (pm("P11", .758) + pm("P12", .405) + 2 * pm("P13", .251) + pm("P14", .228) + pm("P15", .524)
          + 2 * pm("P10", .028) + 4 * (pm("P20", .016) + pm("P22", .0049) + pm("P23", .0018)))
W_ax = (m_horn + 2 * m_side) * g
SIG_AX = (75.0 + m_side * g * 0.5) * 0.165 * 1000 / (math.pi * (33.7 ** 4 - 28.5 ** 4) / 64 / 16.85)
r_ax = 0.01685                       # 1-inch NB pipe, 33.7 mm OD (bending, unturned pipe)
R_FR = 0.0165                        # friction radius: the turned bush seat, Ø33.0 mm
MU_LO, MU_HI, MU_HALF = 0.76, 0.80, 0.38      # dry rubber on dry steel, sliding and static [8]; half of sliding
T_bush = {mu: mu * W_ax * R_FR for mu in (MU_HALF, MU_LO, MU_HI)}
T_brg = 0.0015 * W_ax * R_FR
e_bush = {mu: T / (m_horn * g) * 1000 for mu, T in T_bush.items()}
# Upper limit of the working range: one person tilts the horn by its rim with a comfortable push.
F_HAND = 50.0                                   # N, design one-hand push
LEVER = 0.30                                    # m, axle (54 % from throat) to aperture rim, 0.46 x 658 mm
TAU_HAND = F_HAND * LEVER                       # N m
E_HAND = TAU_HAND / (m_horn * g) * 1000         # mm
A_BUSH = 4 * math.pi * 0.0330 * 0.050           # m^2, contact area of the four bushes on the Ø33.0 seats
# Lower limit of the working range: hold a 50 mm balance offset, half as much again as the 33 mm worst case of step 7
E_GRIP = 0.050                                  # m
T_MIN = m_horn * g * E_GRIP                     # N m, about 3.68, grip set in step 14 (both axles)
T_GRIP_MAX = 11.0                               # N m, highest grip, both axles
P_GRIP = [T / (MU_LO * A_BUSH * R_FR) / 1000 for T in (T_MIN, T_GRIP_MAX)]   # kPa, grip contact pressure
# Grip test, step 14: a pure couple, mass m hanging from one stub end and an equal upward pull m g at the other,
# each 125 mm from the axle, so the test torque is 2 m g (0.125 m) per axle and only the axle, tee and stubs load
# the bushes. Hold mass checked in the calculations PDF, section 3 (it must prove T_MIN / 2 per axle).
D_TEST = 0.125                       # m, stub end to axle
M_TEST = [0.80, 2.25]                # kg each side: must hold, must turn
T_TEST = [2 * m * g * D_TEST for m in M_TEST]   # N m per axle
# Weight plus a 50 N push, lever load (calculations PDF, section 2)
T_PUSH = MU_LO * (m_horn * g + F_HAND) * (2 * 0.165 + 0.100) / 0.100 * R_FR   # N m
e_brg = T_brg / (m_horn * g) * 1000
# Load on the bushes, lever model (calculations PDF, section 2): each axle is a lever; the horn hangs A_BR inboard of the sleeve,
# which holds the axle over L_SL, with the reactions taken at the sleeve ends.
A_BR, L_SL = 0.165, 0.100                       # m
F_SIDE = m_horn * g / 2                          # N, half the horn per side
R_IN = F_SIDE * (A_BR + L_SL) / L_SL             # N, inner sleeve end
R_OUT = F_SIDE * A_BR / L_SL                     # N, outer sleeve end
N_BUSH = m_horn * g * (2 * A_BR + L_SL) / L_SL   # N, total bush load, both sides (= 2 (R_IN + R_OUT))
T_8b = {mu: mu * N_BUSH * r_ax for mu in (MU_HALF, MU_LO, MU_HI)}
e_8b = {mu: mu * R_FR * (2 * A_BR + L_SL) / L_SL * 1000 for mu in (MU_HALF, MU_LO, MU_HI)}   # mm
# Plumb-line range: balance point at most 27 mm from the axle along the 700 mm seam
E_MEAS = 27 * 658 / 700                          # mm along the horn's axis
# Finished horn, waveguide box on, Eq. (10): offset from the axle (midway between holes 7 and 8), along the horn's axis
F_AXLE = (25 + 54.17 * 6.5) / 700
E_FIN = [(F_AXLE - f) * H_LEN for f in (f_hi, f_lo)]                                      # mm
E_MAX = max([E_MEAS] + E_FIN)
# Pointing error: Monte Carlo of hand pointing (bose_mount_simulations.py, Fig. 11)
SIM_BUSH, SIM_PT = SIM.results()
D_POINT, D_POINT_MAX = SIM_PT["p95_deg"], SIM_PT["max_deg"]
SQ = SIM_BUSH["limits"]                          # diametral squeeze (mm) for the design grip, both contact limits
D_3PC = hp * math.sqrt(-math.log(0.97) / (4 * math.log(2)))    # error that costs 3 %
# Base radius for a 45 deg lean, Eq. (5): d_min >= z_cg
R_45 = z_cg / math.cos(math.radians(36))
# Pillar-foot weld at the tipping push: 5 mm fillet (3.5 mm throat) round the 50 mm bar
M_WELD = P_tip * (z_axle - 0.055)
Z_WELD = math.pi * 25 ** 2 * 3.5 / 1e9           # m^3, thin-ring section modulus of the throat
S_WELD = M_WELD / Z_WELD / 1e6                   # MPa
# Azimuth locks: weight above the bearing, and the most each lock may push
UPPER = ["P06", "P07", "P07", "P08", "P08", "P09", "P09", "P11", "P11", "P12", "P12", "P14", "P14",
         "P15", "P15", "P16", "P16", "P17", "P17", "P18", "P18", "P19", "P19"] + ["P10"] * 4 + ["P13"] * 4
m_upper = (sum(pm(k, 0.0) for k in UPPER) + 2 * (pm("P21", 0.0) + pm("P22", 0.0) + pm("P23", 0.0))   # fork-to-bearing bolts
           + 8 * (pm("P20", 0.0) + pm("P22", 0.0) + pm("P23", 0.0)))                                  # wedge-plate bolts
F_LOCK = (m_upper + m_horn) * g / 2              # N per lock
T_LOCK = 0.10 * F_LOCK * 0.010 + MU_LO * F_LOCK * 0.006   # N m: thread (mu = 0.15 on the 9.03 mm pitch diameter, K = 0.10, lower than step 12's 0.2 because no nut or head face turns under load) + Ø18 tip turning, (2/3) r = 6 mm
T_HOLD = 2 * MU_LO * F_LOCK * 0.13               # N m, two rubber tips at 130 mm
# Base by the CAD (step 11), and the three pieces it comes apart into (step 17)
BASE = {"legs": 5 * pm("P01", 0.0), "pillar": pm("P03", 0.0), "turntable plate": pm("P04", 0.0), "hub plate": pm("P02", 0.0)}
m_base = sum(BASE.values())
m_base_piece = m_base + pm("P05", 0.0) + 4 * (pm("P20", 0.0) + pm("P22", 0.0) + pm("P23", 0.0)) + 2 * pm("P21", 0.0)   # + bearing, its bolts, the two fork bolts left standing
m_fork_piece = m_mount - m_base_piece

N = {"mount_mass_kg": round(m_mount, 1), "mount_cg_m": round(z_mount, 3), "axle_m": round(z_axle, 3),
     "total_mass_kg": round(m_tot, 1), "total_cg_m": round(z_cg, 3), "margin_m": round(margin, 3),
     "tip_deg": round(tip_deg, 1), "P_tip_N": round(P_tip), "wind_kmh": [round(v_tip[1.4] * 3.6), round(v_tip[1.2] * 3.6)],
     "wind_ms": [round(v_tip[1.4], 1), round(v_tip[1.2], 1)], "lambda_mm": round(lam * 1000, 1),
     "hpbw": [round(hp_H, 1), round(hp_E, 1)], "loss3": round(100 * loss(3), 1), "loss5": round(100 * loss(5), 1),
     "f_sheet": round(f_sheet, 3), "f_model": f_model, "m_model": m_model, "f_whole": [round(f_lo, 3), round(f_hi, 3)],
     "m_box": round(m_box, 2), "m_bare": round(m_bare, 2), "f_bare": round(f_bare, 3), "e_finished_mm": [round(x) for x in E_FIN],
     "W_axle_N": round(W_ax, 1), "T_bush": [round(T_bush[MU_LO], 2), round(T_bush[MU_HI], 2)], "T_half": round(T_bush[MU_HALF], 2), "T_brg": round(T_brg, 4),
     "e_bush_mm": [round(e_bush[MU_LO], 1), round(e_bush[MU_HI], 1)], "e_half_mm": round(e_bush[MU_HALF], 1), "e_brg_mm": round(e_brg, 3), "sigma_axle_MPa": round(SIG_AX, 2), "tau_hand_Nm": round(TAU_HAND, 1), "e_hand_mm": round(E_HAND), "T_min_Nm": round(T_MIN, 2), "e_grip_mm": round(E_GRIP * 1000), "grip_kPa": [round(x) for x in P_GRIP], "test_mass_kg": [round(x, 2) for x in M_TEST], "test_torque_Nm": [round(x, 2) for x in T_TEST], "T_push_8b_Nm": round(T_PUSH, 1),
     "bush_load_N": {"F_side": round(F_SIDE, 1), "R_in": round(R_IN, 1), "R_out": round(R_OUT, 1), "N": round(N_BUSH), "N_over_W": round(N_BUSH / W_ax, 2)},
     "T_8b_Nm": [round(T_8b[MU_LO], 2), round(T_8b[MU_HI], 2)], "T_8b_half_Nm": round(T_8b[MU_HALF], 2),
     "e_8b_mm": [round(e_8b[MU_LO], 1), round(e_8b[MU_HI], 1)], "e_8b_half_mm": round(e_8b[MU_HALF], 1),
     "e_measured_max_mm": round(E_MEAS), "hold_factor": round(E_GRIP * 1000 / E_MAX, 1),
     "pointing_error_deg": round(D_POINT, 1), "pointing_loss_pct": round(100 * loss(D_POINT), 1),
     "pointing_mc": {k: v for k, v in SIM_PT.items() if not k.startswith("_")},
     "bush_fe": {k: v for k, v in SIM_BUSH.items() if not k.startswith("_")}, "error_for_3pct_deg": round(D_3PC, 1),
     "R_for_45deg_m": round(R_45, 3), "weld_M_Nm": round(M_WELD), "weld_MPa": round(S_WELD), "weld_sf": round(145 / S_WELD, 1),
     "upper_mass_kg": round(m_upper, 1), "on_bearing_N": round((m_upper + m_horn) * g), "lock_F_N": round(F_LOCK),
     "lock_torque_Nm": round(T_LOCK, 2), "lock_handle_push_N": round(T_LOCK / 0.055), "lock_hold_Nm": round(T_HOLD), "axle_side_kg": round(m_side, 2),
     "base_kg": round(m_base, 1), "base_parts_kg": {k: round(v, 1) for k, v in BASE.items()},
     "base_piece_kg": round(m_base_piece, 1), "fork_piece_kg": round(m_fork_piece, 1), "R_friction_m": R_FR,
     "fea": FEA}


def fig_ax(w=7.0, h=5.0, rect=(0.11, 0.25, 0.85, 0.70)):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes(rect)
    return fig, ax


# ------------------------------------------------------------------ Fig: tip margin
def f_tip_margin():
    fig = plt.figure(figsize=(7.0, 4.6))
    # (a) geometry
    a = fig.add_axes([0.03, 0.27, 0.40, 0.66]); a.set_aspect("equal"); a.axis("off")
    pts = [(math.cos(math.radians(90 + 72 * i)), math.sin(math.radians(90 + 72 * i))) for i in range(5)]
    for x, y in pts:
        a.plot([0, x], [0, y], color=DARK, lw=3.2, solid_capstyle="butt")
    a.add_patch(Polygon(pts, closed=True, fill=False, ec=BLACK, lw=0.8, ls=(0, (4, 2))))
    a.add_patch(Circle((0, 0), math.cos(math.radians(36)), fill=False, ec=MID, lw=0.7, ls=":"))
    hs = OLD_HALF / R                                     # old 700 mm square frame, same scale
    a.add_patch(Rectangle((-hs, -hs), 2 * hs, 2 * hs, fill=False, ec=MID, lw=1.6))
    a.text(hs + 0.03, -hs + 0.02, "old\nbase", fontsize=8.5, color=DARK, va="bottom")
    mx, my = (pts[2][0] + pts[3][0]) / 2, (pts[2][1] + pts[3][1]) / 2
    a.annotate("", (mx, my), (0, 0), arrowprops=dict(arrowstyle="-|>", color=BLACK, lw=0.8))
    a.text(0.05, -0.62, r"$d_{min}$", fontsize=11, ha="left")
    a.annotate("", pts[0], (0, 0), arrowprops=dict(arrowstyle="-|>", color=BLACK, lw=0.8))
    a.text(0.06, 0.55, r"$R$", fontsize=11)
    a.add_patch(Arc((0, 0), 0.5, 0.5, theta1=90, theta2=162, color=BLACK, lw=0.7))
    a.text(-0.30, 0.30, "72\u00b0", fontsize=10)
    a.set_xlim(-1.15, 1.15); a.set_ylim(-1.0, 1.15)
    a.text(-1.12, 1.12, "(a)", ha="left", va="top", fontsize=10.5)
    # (b) curve
    b = fig.add_axes([0.55, 0.30, 0.42, 0.60])
    n = np.arange(3, 11)
    k = np.cos(np.pi / n)
    h1, = b.plot(n, k, color=BLACK, marker="o", mfc="white", mec=BLACK, lw=1.0)
    b.plot([5], [math.cos(math.pi / 5)], marker="o", color=BLACK, ms=6, ls="none")
    b.set_xlabel("number of legs, $n$")
    b.set_ylabel(r"weakest margin $/\,R$")
    b.set_xlim(2.6, 10.4); b.set_ylim(0.45, 1.0)
    b.grid(True, which="major")
    b.annotate("chosen: $n=5$, 0.809", (5, 0.809), (6.0, 0.62), fontsize=9.5,
               arrowprops=dict(arrowstyle="-", color=BLACK, lw=0.6))
    b.legend([h1], ["$d_{min}/R = \\cos(\\pi/n)$"], loc="lower right", fontsize=9.5)
    b.text(0.03, 0.97, "(b)", ha="left", va="top", fontsize=10.5, transform=b.transAxes)
    S.caption(fig, "Fig. 2.", "(a) An n-leg base tips about the line joining two feet, a distance $d_{min}$ from the "
              "centre; grey square: the old 700 mm base [1] to the same scale. (b) $d_{min}/R$ = cos(\u03c0/n) against the number of legs.")
    S.save(fig, os.path.join(OUT, "fig01-tip-margin.png"))


# ------------------------------------------------------------------ Fig: tipping
def f_tipping():
    fig = plt.figure(figsize=(7.0, 4.8))
    ax = fig.add_axes([0.03, 0.24, 0.94, 0.72]); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-1.2, 1.2); ax.set_ylim(-0.12, 1.45)
    ax.plot([-1.2, 1.2], [0, 0], color=BLACK, lw=0.8)
    for xx in np.arange(-1.15, 1.2, 0.06):
        ax.plot([xx, xx - 0.04], [0, -0.04], color=BLACK, lw=0.5)
    lw = 0.9
    ax.add_patch(Rectangle((-R, 0), R + margin, 0.05, fill=False, ec=BLACK, lw=lw))
    ax.text(-R, -0.09, "foot, R = %.2f m" % R, ha="left", va="top", fontsize=10)
    ax.add_patch(Rectangle((-0.025, 0.055), 0.05, 0.20, fill=False, ec=BLACK, lw=lw))
    ax.add_patch(Rectangle((-0.165, 0.255), 0.33, 0.005, fill=True, fc=BLACK, ec=BLACK, lw=lw))
    ax.add_patch(Rectangle((-0.025, 0.272), 0.05, 0.77, fill=False, ec=BLACK, lw=lw))
    zt = z_axle - 0.539 * 0.658
    ax.add_patch(Polygon([(-0.03, zt), (0.03, zt), (0.199, zt + 0.658), (-0.199, zt + 0.658)], closed=True,
                         fill=False, ec=MID, lw=0.8))
    ax.plot(0, z_axle, "o", color=BLACK, ms=4)
    ax.text(-0.23, z_axle + 0.08, "axle, %.2f m" % z_axle, ha="right", va="center", fontsize=10)
    ax.plot(0, z_cg, "o", mfc="white", mec=BLACK, ms=9, mew=1.2)
    ax.plot(0, z_cg, "+", color=BLACK, ms=9, mew=1.0)
    ax.text(-0.09, z_cg, "G  (%.2f m)" % z_cg, ha="right", va="center", fontsize=10)
    ax.plot([margin, 0], [0, z_cg], color=BLACK, lw=1.0)
    ax.plot([margin, margin], [0, 0.62], color=BLACK, lw=0.6, ls=(0, (4, 2)))
    th = math.degrees(math.atan2(z_cg, -margin))
    ax.add_patch(Arc((margin, 0), 0.42, 0.42, theta1=90, theta2=th, color=BLACK, lw=0.8))
    ax.text(margin - 0.07, 0.25, r"$\theta_{tip}$", fontsize=12, ha="right")
    ax.annotate("", (0, -0.075), (margin, -0.075), arrowprops=dict(arrowstyle="<|-|>", color=BLACK, lw=0.6,
                                                                    shrinkA=0, shrinkB=0))
    ax.text(margin / 2, -0.09, r"$d_{min}=R\,\cos 36^{\circ}=%.3f$ m" % margin, ha="center", va="top", fontsize=10)
    ax.annotate("", (-0.13, z_axle), (-0.60, z_axle), arrowprops=dict(arrowstyle="-|>", color=BLACK, lw=0.8))
    ax.text(-0.62, z_axle, r"$P$", ha="right", va="center", fontsize=11)
    ax.text(0.42, 1.30, r"$\tan\theta_{tip} = \dfrac{d_{min}}{\bar{z}}$,  $\theta_{tip}$ = %.1f" % tip_deg + "\u00b0", fontsize=11)
    ax.text(0.42, 1.16, r"$P\,z_a = M g\, d_{min} \Rightarrow P = %d$ N" % round(P_tip), fontsize=11)
    S.caption(fig, "Fig. 3.", "Side view through the weakest direction. G: combined centre of mass of mount (%.1f kg) "
              "and horn (7.5\u00a0kg). P: horizontal push at the axle, towards the weakest edge." % m_mount)
    S.save(fig, os.path.join(OUT, "fig02-tipping.png"))


# ------------------------------------------------------------------ Fig: pointing
def f_pointing():
    fig, ax = fig_ax(rect=(0.11, 0.22, 0.85, 0.72))
    x = np.linspace(0, 12, 400)
    for hpw, ls, lab in ((hp_H, "-", "H-plane, %.1f\u00b0" % hp_H), (hp_E, "--", "E-plane, %.1f\u00b0" % hp_E)):
        ax.plot(x, 100 * np.exp(-4 * np.log(2) * (x / hpw) ** 2), color=BLACK, ls=ls, lw=1.1, label=lab)
    for e, tx, ty in ((3, 0.4, 86.0), (5, 5.4, 74.0)):
        v = 100 * (1 - loss(e))
        ax.plot([e, e], [60, v], color=MID, lw=0.6, ls=":")
        ax.plot(e, v, "o", mfc="white", mec=BLACK, ms=4.5, zorder=5)
        ax.annotate("%d\u00b0 error: %.1f %% loss" % (e, 100 * loss(e)), (e, v), (tx, ty), fontsize=9.5,
                    arrowprops=dict(arrowstyle="-", color=BLACK, lw=0.5))
    ax.set_xlim(0, 12); ax.set_ylim(60, 101)
    ax.set_xlabel("pointing error (deg)")
    ax.set_ylabel("relative received power (%)")
    ax.grid(True)
    ax.legend(loc="lower left")
    S.caption(fig, "Fig. 1.", "Received power against pointing error, Eq. (2). Losses quoted for the mean beamwidth, %.1f\u00b0." % hp)
    S.save(fig, os.path.join(OUT, "fig03-pointing.png"))


# ------------------------------------------------------------------ Fig: friction
def f_friction():
    fig, ax = fig_ax(h=5.6, rect=(0.10, 0.29, 0.87, 0.67))
    X = 62.0
    YT = 5.0
    e = np.linspace(0, X, 400)
    # balance offsets of step 7: measured without the waveguide box, calculated with it
    ax.axvspan(0, E_MAX, facecolor=PALE, edgecolor="none", zorder=0)
    ax.text(E_MAX / 2 - 1, 2.95, "balance offsets, measured\nand calculated (step 7)", ha="center", va="top", fontsize=8.8)
    ax.plot(e, m_horn * g * e / 1000, color=BLACK, lw=1.2, label=r"gravity, $m_h g e$")
    # grip a 50 mm hold needs (a pass in the step 14 test means at least 3.9 N m for the pair)
    ax.plot([0, X], [T_MIN, T_MIN], color=BLACK, lw=1.8)
    ax.plot([E_GRIP * 1000] * 2, [0, T_MIN], color=BLACK, lw=0.8, ls=(0, (3, 1.5)))
    ax.plot(E_GRIP * 1000, T_MIN, "o", color=BLACK, ms=5.5, zorder=6)
    ax.text(0.8, T_MIN - 0.07, "grip a %d mm hold needs: %.2f N\u00b7m (a step 14 pass means \u2265 3.9)" % (round(E_GRIP * 1000), T_MIN),
            ha="left", va="top", fontsize=9.2, fontweight="bold")
    ax.text(E_GRIP * 1000 - 0.6, 0.08, "%.0f" % (E_GRIP * 1000), ha="right", fontsize=9, fontweight="bold")
    # weight only, Eq. (8)
    T = T_bush[MU_LO]
    ax.plot([0, X], [T, T], color=DARK, lw=1.1, ls=(0, (1, 1.6)))
    ax.text(X - 0.8, T + 0.05, "weight only, Eq. (8): %.2f N\u00b7m" % T, ha="right", va="bottom", fontsize=8.8, color=DARK,
            bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none"), zorder=7)
    # ball bearings: 0.0031 N m lies on the axis at this scale
    ax.annotate("ball bearings, %.4f N\u00b7m:\nhold only %.2f mm" % (T_brg, e_brg),
                (0.25, 0.012), (13.5, 0.30), fontsize=8.8, ha="left", va="center", linespacing=1.3,
                arrowprops=dict(arrowstyle="-|>", color=BLACK, lw=0.7, shrinkA=2, shrinkB=0, relpos=(0.86, 0.0)),
                annotation_clip=False, zorder=8)
    ax.set_xlim(0, X); ax.set_ylim(0, YT)
    ax.set_xticks(range(0, 61, 10))
    ax.set_xlabel("balance-point offset from the axle, $e$ (mm)")
    ax.set_ylabel("torque (N\u00b7m)")
    ax.grid(True)
    ax.legend(loc="upper left", bbox_to_anchor=(0.005, 0.995), fontsize=9)
    S.caption(fig, "Fig. 5.", "Gravity torque against friction torque. The horn holds where gravity is below the friction line; "
              "bold: the grip a %d mm hold needs." % round(E_GRIP * 1000))
    S.save(fig, os.path.join(OUT, "fig04-friction.png"))


# ------------------------------------------------------------------ Fig: horn balance
def f_balance():
    fig = plt.figure(figsize=(7.0, 4.4))
    ax = fig.add_axes([0.05, 0.28, 0.90, 0.66])
    ax.set_xlim(-10, 710); ax.set_ylim(-1.6, 4.0)
    for s_ in ("left", "right", "top"):
        ax.spines[s_].set_visible(False)
    ax.yaxis.set_visible(False)
    ax.tick_params(axis="x", which="both", top=False)
    ax.set_xlabel("distance along the 700 mm flange seam from the throat (mm)")
    ax.axvspan(holes[6], holes[7], ymin=0, ymax=1, facecolor=PALE, edgecolor="none")
    ax.plot([0, 700], [0, 0], color=BLACK, lw=0.8)
    ax.plot(holes, [0] * 13, "o", mfc="white", mec=BLACK, ms=6)
    for kk, hx in enumerate(holes, 1):
        ax.text(hx, -0.45, str(kk), ha="center", va="top", fontsize=9)
    ax.text(150, -1.05, "flange hole number", ha="center", fontsize=9.5)
    rows = [(f_sheet * 700, None, 3.2, "four bare panels: %.1f %%" % (100 * f_sheet), "-"),
            (f_bare * 700, None, 2.3, "with flanges and bolts: %.1f %%" % (100 * f_bare), "--"),
            (f_lo * 700, f_hi * 700, 1.4, "finished, box on: %.1f\u2013%.1f %% (%.0f\u2013%.0f mm)" % (100 * f_lo, 100 * f_hi, 700 * f_lo, 700 * f_hi), "-")]
    for x, x2, y, t, ls in rows:
        if x2 is None:
            ax.plot([x, x], [0.15, y], color=BLACK, lw=0.9, ls=ls)
            ax.plot(x, 0.15, marker="v", color=BLACK, ms=5)
            xe = x
        else:
            ax.add_patch(Rectangle((x, 0.2), x2 - x, 0.25, fill=False, ec=BLACK, hatch="////", lw=0.7))
            ax.plot([x2, x2], [0.45, y], color=BLACK, lw=0.9)
            xe = x2
        ax.plot([xe, 442], [y, y], color=BLACK, lw=0.5, ls=":")
        ax.text(450, y, t, va="center", fontsize=9.8)
    ax.text((holes[6] + holes[7]) / 2, 3.75, "measured,\nbox off", ha="center", va="top", fontsize=9.5)
    ax.plot([(holes[6] + holes[7]) / 2], [-0.02], marker="^", color=BLACK, ms=7, zorder=6)
    ax.text((holes[6] + holes[7]) / 2, -0.45, "axle", fontsize=9, ha="center", va="top")
    S.caption(fig, "Fig. 7.", "Horn balance point along the 700 mm flange seam: models, plumb-line measurement without the "
              "waveguide box (shaded), and the axle position between holes 7 and 8.")
    S.save(fig, os.path.join(OUT, "fig05-balance.png"))


# ------------------------------------------------------------------ Fig: sky
def altaz(dec, lat, H):
    Hr = np.radians(H * 15); d = math.radians(dec); p = math.radians(lat)
    sa = np.sin(d) * np.sin(p) + np.cos(d) * np.cos(p) * np.cos(Hr)
    a = np.degrees(np.arcsin(sa))
    A = np.degrees(np.arctan2(-np.sin(Hr) * np.cos(d), np.sin(d) * np.cos(p) - np.cos(d) * np.sin(p) * np.cos(Hr))) % 360
    return a, A


def f_sky():
    lat = 23.03
    fig = plt.figure(figsize=(7.0, 5.0))
    a1 = fig.add_axes([0.11, 0.60, 0.85, 0.34])
    a2 = fig.add_axes([0.11, 0.24, 0.85, 0.30], sharex=a1)
    H = np.linspace(-12, 12, 2001)
    tg = [("galactic centre, $\\delta$ = \u221228.9\u00b0", -28.94, "-"), ("Cygnus ($l$ = 80\u00b0), $\\delta$ = +40.7\u00b0", 40.66, "--"),
          ("anticentre, $\\delta$ = +28.9\u00b0", 28.94, ":")]
    for lab, dec, ls in tg:
        a, A = altaz(dec, lat, H)
        a1.plot(H, a, color=BLACK, ls=ls, lw=1.1, label=lab)
        up = a > 0
        A2 = np.where(up, A, np.nan)
        jumps = np.where(np.abs(np.diff(A2)) > 180)[0]
        A2[jumps] = np.nan
        a2.plot(H, A2, color=BLACK, ls=ls, lw=1.1)
    a1.axhline(0, color=MID, lw=0.6)
    a1.set_ylim(-60, 90); a1.set_ylabel("altitude (deg)")
    a1.grid(True); a1.legend(loc="lower center", ncol=1, fontsize=8.8)
    plt.setp(a1.get_xticklabels(), visible=False)
    a2.set_ylim(0, 360); a2.set_yticks([0, 90, 180, 270, 360]); a2.set_ylabel("azimuth (deg)")
    a2.set_xlim(-12, 12); a2.set_xticks(range(-12, 13, 3)); a2.set_xlabel("hour angle, $H$ (h)")
    a2.grid(True)
    S.caption(fig, "Fig. 9.", "Altitude and azimuth of three hydrogen-line targets from Ahmedabad (\u03c6 = 23.03\u00b0 N), "
              "Eqs. (11)\u2013(12).")
    S.save(fig, os.path.join(OUT, "fig06-sky.png"))


# ------------------------------------------------------------------ Fig: leg cut
def f_legcut():
    fig = plt.figure(figsize=(7.0, 4.2))
    ax = fig.add_axes([0.02, 0.24, 0.96, 0.72]); ax.set_aspect("equal"); ax.axis("off")
    w = 0.05; xin = (w / 2) / math.tan(math.radians(36)); L = 0.40
    cx = -0.62
    for i in range(5):
        a = math.radians(90 + 72 * i); ca, sa = math.cos(a), math.sin(a)
        poly_ = [(0, 0), (xin, -w / 2), (L, -w / 2), (L, w / 2), (xin, w / 2)]
        Pp = [(cx + px * ca - py * sa, px * sa + py * ca) for px, py in poly_]
        ax.add_patch(Polygon(Pp, closed=True, fc=PALE if i else LIGHT, ec=BLACK, lw=0.8))
    ax.add_patch(Arc((cx, 0), 0.28, 0.28, theta1=90, theta2=162, color=BLACK, lw=0.7))
    ax.text(cx - 0.12, 0.17, "72\u00b0", fontsize=10.5)
    ox, oy, s = 0.12, -0.02, 4.0
    leg = [(0, 0), (xin * s, -w / 2 * s), (0.62, -w / 2 * s), (0.62, w / 2 * s), (xin * s, w / 2 * s)]
    ax.add_patch(Polygon([(ox + x, oy + y) for x, y in leg], closed=True, fc=LIGHT, ec=BLACK, lw=1.0))
    ax.plot([ox - 0.05, ox + 0.62], [oy, oy], color=BLACK, lw=0.5, ls=(0, (8, 2, 1, 2)))
    for sgn in (1, -1):
        ax.add_patch(Arc((ox, oy), 0.30, 0.30, theta1=min(0, sgn * 36), theta2=max(0, sgn * 36), color=BLACK, lw=0.7))
        ax.text(ox + 0.17, oy + sgn * 0.045 - 0.012, "36\u00b0", fontsize=10.5)
    ax.annotate("", (ox + xin * s, oy + w / 2 * s + 0.04), (ox, oy + w / 2 * s + 0.04),
                arrowprops=dict(arrowstyle="<|-|>", color=BLACK, lw=0.6, shrinkA=0, shrinkB=0))
    ax.text(ox + xin * s / 2, oy + w / 2 * s + 0.055, "34.4", ha="center", fontsize=9.5)
    ax.annotate("", (ox + 0.66, oy + w / 2 * s), (ox + 0.66, oy - w / 2 * s),
                arrowprops=dict(arrowstyle="<|-|>", color=BLACK, lw=0.6, shrinkA=0, shrinkB=0))
    ax.text(ox + 0.675, oy, "50", va="center", fontsize=9.5)
    ax.set_xlim(-1.08, 0.84); ax.set_ylim(-0.46, 0.46)
    S.caption(fig, "Fig. 8.", "Leg hub-end geometry: two faces at 36\u00b0 to the leg axis (54\u00b0 from a square cut). "
              "Dimensions in mm.")
    S.save(fig, os.path.join(OUT, "fig07-legcut.png"))


# ------------------------------------------------------------------ tables
def tables():
    T = S.table_image
    fea = FEA
    sf = ("%.1f" % fea["min_sf"]) if fea.get("min_sf") else "pending"
    vm = ("%.2f MPa" % fea["peak_vm_MPa"]) if fea.get("peak_vm_MPa") else "pending"
    dp = ("%.3f mm" % fea["max_disp_mm"]) if fea.get("max_disp_mm") else "pending"
    T(os.path.join(OUT, "tab01-specs.png"), "I", "Principal specifications",
      ["Parameter", "Value"],
      [["Load", "Pyramidal horn, 7.5 kg (weighed roughly), aperture 497 \u00d7 398 mm"],
       ["Mount mass (CAD, without horn)", "%.1f kg" % m_mount],
       ["Base", "5 legs at 72\u00b0, R = 750 mm, 50\u00d750\u00d72 SHS"],
       ["Elevation axle", "1-inch NB pipe, 33.7 mm, in 4 rubber bushes"],
       ["Elevation axis height", "%.2f m" % z_axle],
       ["Azimuth", "360\u00b0 on a lazy-susan bearing, 2 screw locks"],
       ["Elevation", "full sweep, held by friction, no brake"],
       ["Tipping angle (with horn)", "%.1f\u00b0" % tip_deg],
       ["Peak stress (150 N on sleeves)", "%s (frame, Fusion); 9.3 MPa (axle at \u00d833.0 seats, by hand)" % vm],
       ["Safety factor, same load (207 MPa)", "22 (axle at its \u00d833.0\u201333.1 bush seats); frame %s (Fusion)" % sf],
       ["Disassembly", "3 pieces, M8 bolts"]],
      col_align=["left", "left"], col_widths=[0.37, 0.63])
    fab = [("P01", "Leg", "SHS 50\u00d750\u00d72", "750, 72\u00b0 point", 5), ("P02", "Hub plate", "Plate 5", "\u00d8110", 1),
           ("P03", "Pillar", "Round bar \u00d850", "200", 1), ("P04", "Turntable plate", "Plate 5", "\u00d8330, 4\u00d7\u00d88.5", 1),
           ("P06", "Fork beam", "SHS 50\u00d750\u00d72", "860, 45\u00b0 both ends", 1), ("P07", "Fork upright", "SHS 50\u00d750\u00d72", "770, 45\u00b0 one end", 2),
           ("P08", "Cap plate", "Plate 5", "100 \u00d7 70", 2), ("P09", "Sleeve", "Pipe OD 53 \u00d7 5", "100, bore 43", 2),
           ("P11", "Axle", "1 in NB pipe, 33.7 \u00d7 2.6", "380, 1 in BSP", 2), ("P13", "Handle stub", "GI pipe 1 in", "100, welded onto tee", 4),
           ("P14", "Channel bracket", "Channel 70\u00d740\u00d73", "70, flanges tapered 14.4\u00b0", 2), ("P15", "Wedge plate", "Sheet 3", "303/255 \u00d7 95, bent", 2),
           ("P17", "Lock handle", "Tube OD 16 \u00d7 2", "110", 2)]
    rows = []
    for no, nm, st, cut, q in fab:
        mass = pm(no, None)
        rows.append([no, nm, st, cut, str(q), ("%.2f" % mass) if mass else "\u2013"])
    T(os.path.join(OUT, "tab02-fabricated.png"), "II", "Fabricated parts (cut list)",
      ["No.", "Part", "Stock", "Cut size (mm)", "Qty", "kg each"], rows,
      col_align=["left", "left", "left", "left", "right", "right"], col_widths=[0.07, 0.19, 0.24, 0.27, 0.07, 0.11],
      notes=["Masses from the Fusion model (steel 7.85 g/cm\u00b3). SHS: square hollow section.",
             "TIG settings for each joint are in Table VII; we stick-welded the sleeves (step 12).",
             "P15: %.2f kg is the CAD fit model; the D12 blank is %.2f kg." % (pm("P15", 0.64), (255 + 303) / 2 * 95 * 3 * 7.85e-6)])
    bought = [("P05", "Lazy-susan bearing, square 120 mm, 12 mm overall (two 3 mm plates, \u2265 6 mm clear),", 1),
              ("", "mounting holes outside the ball race (race \u2264 \u00d865), rated \u2265 100 kg (load 215 N, step 13);", ""),
              ("", "upper ring 2 \u00d7 \u00d88.5 at \u00b140 on one axis, lower ring 4 \u00d7 \u00d88.5 on the 80 \u00d7 80 square (D04);", ""),
              ("", "one access hole of at least \u00d815 in each ring, on the other ring's bolt radius", ""),
              ("", "(r = 40 in the lower ring, 56.6 in the upper); upper-ring hole at least 35\u00b0", ""),
              ("", "from the fork-bolt axis (step 12)", ""), ("P10", "Rubber bush, 33 ID \u00d7 43 OD \u00d7 50", 4),
              ("P12", "GI malleable tee, 1 in", 2), ("P16", "Hex screw M10 \u00d7 150, fully threaded, 8.8 (lock)", 2),
              ("P18", "Rubber tip \u00d818 \u00d7 8, push-on, blind hole for M10", 2), ("P19", "Hex nut M10 (weld nut)", 2), ("P20", "Hex bolt M8 \u00d7 25, 8.8, zinc", 12),
              ("P21", "Hex bolt M8 \u00d7 65, 8.8, zinc", 2), ("P22", "Hex nut M8", 14), ("P23", "Flat washer M8, 16 OD", 14),
              ("\u2013", "Flat washer M10, one on each lock screw (step 13)", 2),
              ("\u2013", "Red oxide primer, PTFE thread tape, aluminium tape", "\u2013")]
    T(os.path.join(OUT, "tab03-bought.png"), "III", "Bought parts and hardware",
      ["No.", "Item", "Qty"], [[a, b, str(c)] for a, b, c in bought],
      col_align=["left", "left", "right"], col_widths=[0.09, 0.79, 0.12])
    rows = []
    for n in range(3, 9):
        k = math.cos(math.pi / n)
        gain = "" if n == 3 else "+%.0f %%" % (100 * (k / math.cos(math.pi / (n - 1)) - 1))
        rows.append([str(n), "%.3f" % k, "%.0f" % (1000 * R * k), gain, "%.0f %%" % (100 * (1 - k)), "%.3f" % (k / n)])
    rows.append(["old square", "\u2013", "%.0f" % (1000 * OLD_HALF), "\u2013", "%.0f %%" % (100 * (1 - 1 / math.sqrt(2))), "%.3f" % (OLD_HALF / OLD_TUBE)])
    T(os.path.join(OUT, "tab04-legs.png"), "IV", "Base stability against leg count",
      ["Legs n", "cos(\u03c0/n)", "Margin (mm)", "Gain", "Variation", "Margin per leg-metre"], rows,
      col_align=["center"] * 6, col_widths=[0.11, 0.14, 0.16, 0.13, 0.16, 0.30],
      notes=["R = 750 mm. Margin per leg-metre: cos(\u03c0/n)/n, the margin divided by the total leg length nR.",
             "Old square: the previous mount's 700 mm frame [1], 3.75 m of tube, the same as five 750 mm legs; margin per metre = 0.350/3.75.",
             "Variation: drop from the strongest (over a foot, R) to the weakest direction as the horn turns."])
    Fb = 75 + (pm("P07", 2.25) + pm("P08", 0.275) + pm("P09", 0.59)) * g
    Mself = pm("P06", 2.43) * (430 - 60) / 860 * g * 0.185      # beam's own weight beyond the turntable
    Mb = Fb * 0.345 + Mself
    Zb = (50 ** 4 - 46 ** 4) / 12 / 25
    Ma = (75.0 + m_side * g * 0.5) * 0.165          # same 2x-horn case: 75 N per side
    Za = math.pi * (33.0 ** 4 - 28.5 ** 4) / 64 / 16.5    # at the turned bush seat
    T(os.path.join(OUT, "tab05-structure.png"), "V", "Structural check with 75 N on each sleeve",
      ["Quantity", "Hand calculation", "Fusion static stress"],
      [["Fork beam, bending", "(%.0f N \u00d7 0.345 m + %.1f N\u00b7m)/%.2f cm\u00b3 = %.1f MPa" % (Fb, Mself, Zb / 1000, Mb * 1000 / Zb), vm],
       ["Axle at the bush seat, bending", "%.0f N \u00d7 0.165 m/%.2f cm\u00b3 = %.1f MPa" % (Ma / 0.165, Za / 1000, Ma * 1000 / Za), "\u2013"],
       ["Largest deflection", "\u2013", dp],
       ["Min. safety factor", "%.0f (axle, at the \u00d833.0 seat)" % (207 / 9.3), sf + " (frame only)"]],
      col_align=["left", "left", "left"], col_widths=[0.35, 0.47, 0.18],
      notes=["Load: 75 N per side (150 N in all, 2\u00d7 horn weight) plus gravity. Safety factors use yield 207 MPa.",
             "Fork beam: 75 N + upright, cap and sleeve weight, 345 mm out from the edge of the 120 mm bearing",
             "(405 \u2212 60 mm), plus the beam's own weight (1.05 kg at 185 mm).",
             "Axle: 75 N + half an axle assembly, 165 mm out from the sleeve; Z = \u03c0(D\u2074 \u2212 d\u2074)/(32D) = 1.57 cm\u00b3",
             "at the bush seat, turned to 33.0 mm OD with a 28.5 mm bore (1.84 cm\u00b3 on the unturned pipe)."])
    import textwrap
    notes7 = ["Current: about 1 A per 0.025 mm (0.001 in) of thickness [9], set a little lower for 5 mm. Tungsten: 2 % lanthanated; sizes and argon per [10]. Aim the arc at the thicker part.",
              "Stick (SMAW): E6013 rutile electrode, \u00d83.15 mm core, 35\u201340 A per mm of core, welded flat or horizontal; 5 mm fillet on both sides along the 100 mm sleeve."]
    T(os.path.join(OUT, "tab06-tig.png"), "VII", "Welding parameters for mild steel (TIG: direct current, electrode negative (DCEN), argon; stick: SMAW)",
      ["Joint", "Current", "Tungsten", "Filler", "Argon", "Fillet (mm)"],
      [["2 mm tube to tube (legs, fork)", "70\u201390 A", "1.6 mm", "1.6\u20132.4 mm ER70S-2", "6\u20138 L/min", "2, all round"],
       ["2 mm tube to 5 mm plate", "90\u2013120 A", "1.6\u20132.4 mm", "2.4 mm ER70S-2", "7\u20139 L/min", "3"],
       ["3 mm channel, plate, axle", "100\u2013130 A", "1.6\u20132.4 mm", "1.6\u20132.4 mm ER70S-2", "6\u20138 L/min", "3, all round"],
       ["5 mm pipe or plate", "150\u2013190 A", "2.4 mm", "2.4\u20133.2 mm ER70S-2", "8\u201310 L/min", "5"],
       ["SMAW, 5 mm sleeve to cap", "110\u2013125 A", "\u2013", "E6013 \u00d83.15", "\u2013", "5, both sides"]],
      col_align=["left", "center", "center", "center", "center", "center"], col_widths=[0.28, 0.12, 0.13, 0.21, 0.12, 0.14], width_in=7.6,
      notes=[ln for nt in notes7 for ln in textwrap.wrap(nt, 132)])
    def hp(f):                     # flange holes either side of a position, hole k at 25 + 54.17 (k - 1) mm
        x = 700 * f; k = int((x - 25) // 54.17) + 1
        return "%d\u2013%d" % (k, k + 1)
    T(os.path.join(OUT, "tab07-balance.png"), "VI", "Balance point: models and measurement",
      ["Model", "Position along the 700 mm seam", "Between holes"],
      [["Four bare panels, Eq. (9)", "%.1f %%  (%.0f mm)" % (100 * f_sheet, 700 * f_sheet), hp(f_sheet)],
       ["Plus flanges and bolts (%.1f kg)" % m_bare, "%.1f %%  (%.0f mm)" % (100 * f_bare, 700 * f_bare), hp(f_bare)],
       ["Measured, plumb line, box off", "50\u201358 %  (350\u2013404 mm)", "7\u20138"],
       ["Axle (bracket centre)", "54 %  (377 mm)", "7\u20138"],
       ["Fusion model, box on (%.1f kg)" % m_model, "%.1f %%  (%.0f mm)" % (100 * f_model, 700 * f_model), hp(f_model)],
       ["Finished horn, Eq. (10) (7.5 kg)", "%.1f\u2013%.1f %%  (%.0f\u2013%.0f mm)" % (100 * f_lo, 100 * f_hi, 700 * f_lo, 700 * f_hi), "6\u20138"],
       "Offset from the axle, along the horn's axis",
       ["Measured, box off", "at most %.0f mm" % E_MEAS, ""],
       ["Finished horn, calculated", "%.0f\u2013%.0f mm" % tuple(E_FIN), ""],
       ["Held by the design grip, %.2f N\u00b7m" % T_MIN, "%.0f mm" % (E_GRIP * 1000), ""],
       ["Held by weight only, Eq. (8)", "%.0f mm" % e_bush[MU_LO], ""]],
      col_align=["left", "center", "center"], col_widths=[0.36, 0.48, 0.16],
      notes=["Hole 1 is 25 mm from the throat end of the seam; hole k is at 25 + 54.17 (k \u2212 1) mm."])
    T(os.path.join(OUT, "tab08-requirements.png"), "VIII", "Requirements and results",
      ["Requirement (Step 1)", "Result", "Evidence"],
      [["1. One person can point it", "1 person (old mount: 2\u20133)", "observed by the team; design rim push"],
       ["", "", "12\u201337 N plus up to 8 N offset, calculated"],
       ["2. Holds any elevation, no brake", "holds at every angle tried", "observed (step 6); finite elements: design grip"],
       ["", "", "at %.1f\u2013%.0f \u03bcm squeeze, stuck to sliding (Fig. 6); offset" % (1000 * min(SQ["stuck"]["squeeze_mm_for_T_min"]), 1000 * max(SQ["sliding"]["squeeze_mm_for_T_max"]))],
       ["", "", "\u2264 33 mm (step 7) vs 50 mm hold at the step 6"],
       ["", "", "design minimum grip (%.2f N\u00b7m)" % T_MIN],
       ["3. Stable in every direction", "leans %.1f\u00b0, %d N to tip" % (tip_deg, round(P_tip)), "calculated, Eqs. (5)\u2013(6)"],
       ["4. Comes apart", "3 pieces, M8 bolts", "observed; order of work in step 17"],
       ["5. Low cost", "under INR 5,000 (US\\$55)", "rough figure, without the horn (made by a vendor)"],
       ["Pointing error (step 2: 3\u00b0 costs 2.9 %)", "%.1f\u00b0 (95 %%), %.1f %% loss" % (D_POINT, 100 * loss(D_POINT)), "simulated (Monte Carlo), Fig. 11; every"],
       ["", "", "error at its limit: %.1f\u00b0 (step 18)" % SIM_PT["all_at_limit_deg"]]],
      col_align=["left", "left", "left"], col_widths=[0.30, 0.22, 0.48], width_in=8.2,
      notes=["Rim push: 3.7/0.30 and 11/0.30 N\u00b7m/m, plus up to 73.6 N \u00d7 0.033 m / 0.30 m = 8 N.",
             "Row 3: weakest direction; push at axle height. If the foot\u2013floor friction coefficient is below 0.57,",
             "the base slides before it tips (step 4)."])


if __name__ == "__main__":
    f_tip_margin(); f_tipping(); f_pointing(); f_friction(); f_balance(); f_sky(); f_legcut(); tables()
    SIM.figures(SIM_BUSH, SIM_PT)
    json.dump(N, open(os.path.join(OUT, "numbers.json"), "w"), indent=2)
    print(json.dumps(N, indent=1))
