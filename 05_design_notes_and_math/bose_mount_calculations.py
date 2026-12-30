"""Supporting calculations for the BOSE Phase III mount (files/BOSE-mount-calculations.pdf).

The Instructable keeps the headline results and their derivations. The secondary checks a builder
does not need on the page (bolt preload, thread geometry, the lift-off integral, the weld section
and similar) are worked here. Every input comes from the same formulas and data as
bose_mount_math.py, which this script imports, and the shared values are
checked against ieee/numbers.json before the PDF is written.

Put it next to bose_mount_math.py, ieee_style.py, bom.txt and fea_results.txt, run
python bose_mount_math.py first (it writes ieee/numbers.json), then:  python bose_mount_calculations.py
Needs ReportLab (pip install reportlab).
SPDX-License-Identifier: MIT
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import bose_mount_math as F
try:
    import reportlab
except ImportError:                               # python -I hides the user site, where pip --user puts reportlab
    import site
    sys.path.append(site.getusersitepackages())
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib

OUT_DIR = HERE                                    # outputs next to this script
OUT_PDF = os.path.join(OUT_DIR, "BOSE-mount-calculations.pdf")
g = F.g

# ------------------------------------------------------------------ fonts (STIX ships with Matplotlib)
ttf = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
for name, f in (("Stix", "STIXGeneral.ttf"), ("Stix-Bold", "STIXGeneralBol.ttf"),
                ("Stix-Italic", "STIXGeneralItalic.ttf"), ("Stix-BoldItalic", "STIXGeneralBolIta.ttf")):
    pdfmetrics.registerFont(TTFont(name, os.path.join(ttf, f)))
pdfmetrics.registerFontFamily("Stix", normal="Stix", bold="Stix-Bold", italic="Stix-Italic", boldItalic="Stix-BoldItalic")

# ------------------------------------------------------------------ calculations
C = {}

# 1. Axle height in the CAD and as built (step 4)
z_ax_cad = F.z_axle
z_ax_real = 1.042 + 0.005 + 0.0265               # pillar-to-cap stack: cap top 1042 mm + 5 mm plate + 26.5 mm sleeve radius
m_above = F.m_horn + 2 * F.m_side + 2 * F.pm("P09", 0.59)   # kg that rises with the sleeves: horn, both axle sides, sleeves
dz = m_above * 0.003 / F.m_tot
tip_real = math.degrees(math.atan(F.margin / (F.z_cg + dz)))
MU_FLOOR = 0.45                                   # example foot-floor friction coefficient (step 4)
F_slide = MU_FLOOR * F.m_tot * g
v_slide = math.sqrt(2 * F_slide / (1.2 * 1.4 * F.A_ap))
C["s1"] = dict(z_real=z_ax_real, dz_mm=dz * 1000, tip_cad=F.tip_deg, tip_real=tip_real,
               M_tip=F.m_tot * g * F.margin, P_real=F.m_tot * g * F.margin / z_ax_real,
               mu_slide=F.margin / F.z_axle, F_slide=F_slide, v_slide=v_slide)

# 2. Bush load on the lever model (step 6)
C["s2"] = dict(F_side=F.F_SIDE, R_in=F.R_IN, R_out=F.R_OUT, N=F.N_BUSH, N_over_W=F.N_BUSH / F.W_ax,
               T=[F.T_8b[F.MU_LO], F.T_8b[F.MU_HI]], e=[F.e_8b[F.MU_LO], F.e_8b[F.MU_HI]])

# 3. The fit grip is a floor, and what the step 14 grip test proves (steps 6 and 14)
r, mu, L = F.R_FR, F.MU_LO, 0.100                 # friction radius (turned seat), sliding coefficient, bush length per axle


def p0_of(T_axle):                                # uniform fit pressure that gives a friction torque T_axle per axle
    return T_axle / (mu * 2 * math.pi * r * r * L)


def ring(k):                                      # ∫ max(0, 1 + k cos θ) dθ over a full turn, for a load ratio k = p1/p0
    k = abs(k)
    if k <= 1:
        return 2 * math.pi
    tc = math.acos(-1 / k)
    return 2 * (tc + k * math.sin(tc))


def ring_load(k):                                 # ∫ max(0, 1 + k cos θ) cos θ dθ (sign of k), the load the clipped pressure carries
    a = abs(k)
    if a <= 1:
        return math.pi * k
    tc = math.acos(-1 / a)
    return math.copysign(2 * math.sin(tc) + a * (tc + math.sin(tc) * math.cos(tc)), k)


XS = np.linspace(-L / 2, L / 2, 401)              # along the sleeve, from its middle


def loaded_torque(p0, Fz, Mz):
    """Friction torque of one axle whose bushes carry a vertical load Fz and a moment Mz about the middle
    of the sleeve, on top of the fit pressure p0. Rigid axle on an elastic layer: the load amplitude
    p1(x) = a + b x is found from force and moment balance with the clipped pressure, then the friction
    is μ r ∫∫ max(0, p0 + p1 cos θ) r dθ dx."""
    def res(v):
        q = np.array([r * p0 * ring_load((v[0] + v[1] * x) / p0) for x in XS])
        return np.array([np.trapezoid(q, XS) - Fz, np.trapezoid(q * XS, XS) - Mz])
    v = np.array([Fz / (math.pi * r * L), 12 * Mz / (math.pi * r * L ** 3)])   # uncut elastic solution as the start
    for _ in range(50):
        f0 = res(v)
        if np.abs(f0).max() < 1e-9:
            break
        J = np.zeros((2, 2))
        for j in range(2):
            dv = np.zeros(2); dv[j] = max(abs(v[j]) * 1e-6, 1e-3)
            J[:, j] = (res(v + dv) - f0) / dv[j]
        v = v - np.linalg.solve(J, f0)
    h = np.array([r * p0 * ring((v[0] + v[1] * x) / p0) for x in XS])
    pmax = p0 + max(abs(v[0] - v[1] * L / 2), abs(v[0] + v[1] * L / 2))
    return mu * r * np.trapezoid(h, XS), v, pmax


def proved_grip(T_test, Fz, Mz):                  # the smallest fit grip that still holds T_test under the test load
    lo, hi = 0.0, p0_of(T_test)
    for _ in range(60):
        mid = (lo + hi) / 2
        if loaded_torque(mid, Fz, Mz)[0] >= T_test:
            hi = mid
        else:
            lo = mid
    return mu * 2 * math.pi * r * r * L * hi, hi


T_axle_min = F.T_MIN / 2
p0_min = p0_of(T_axle_min)
q_lift = math.pi * r * p0_min                     # N/m, line load at which the rubber just lifts off
m_axle, m_tee, m_stub = F.pm("P11", 0.758), F.pm("P12", 0.405), F.pm("P13", 0.251)
Fz_test = (m_axle + m_tee + 2 * m_stub) * g       # N: the cords cancel, so only the axle, tee and stubs load the bushes
x_tee, x_axle = 0.174, -0.0106                    # m from the middle of the sleeve (CAD): tee centre outboard, axle centre inboard
Mz_test = (m_tee + 2 * m_stub) * g * x_tee + m_axle * g * x_axle
T_hold = 2 * F.M_TEST[0] * g * F.D_TEST           # N m, the hold test
T_turn = 2 * F.M_TEST[1] * g * F.D_TEST           # N m, the turn test
T_proved, p0_proved = proved_grip(T_hold, Fz_test, Mz_test)
assert T_proved >= T_axle_min, "raise the hold mass: the test proves only %.3f N m" % T_proved
_, v_test, _ = loaded_torque(p0_proved, Fz_test, Mz_test)
q_end = r * p0_proved * ring_load((v_test[0] + v_test[1] * L / 2) / p0_proved)
C["s3"] = dict(p0=p0_min, q_lift=float(q_lift), bush_lift=q_lift * 0.050, horn_per_bush=F.W_ax / 4,
               Fz=Fz_test, Mz=Mz_test, T_hold=T_hold, T_turn=T_turn, T_proved=T_proved, p0_proved=p0_proved,
               q_lift_proved=math.pi * r * p0_proved, q_peak=float(abs(v_test[0]) + abs(v_test[1]) * L / 2) * math.pi * r,
               bound=T_hold - mu * r * 4 / math.pi * Fz_test, gain=T_hold - T_proved, T_need=T_axle_min,
               m_per_d=[T_hold / (2 * g), T_turn / (2 * g)])

# 4. The user's push and the top of the grip window (step 6)
p0_max = p0_of(F.T_GRIP_MAX / 2)
lift_bush = math.pi * r * 0.050 * p0_max          # N per bush
rigid_bush = (F.W_ax + F.F_HAND) / 4
inner_bush = (F.m_horn * g + F.F_HAND) / 2 * (F.A_BR + F.L_SL) / F.L_SL
k_push = inner_bush / lift_bush
gain_inner = ring(k_push) / (2 * math.pi)
T_push = F.T_GRIP_MAX * (2 + 2 * gain_inner) / 4
C["s4"] = dict(p0=p0_max, lift_bush=lift_bush, rigid=rigid_bush, inner=inner_bush, k=k_push,
               I=ring(k_push), gain=gain_inner, T=T_push)

# 5. Pillar-foot weld (step 11)
C["s5"] = dict(M=F.M_WELD, Z_cm3=F.Z_WELD * 1e6, s=F.S_WELD, allow=0.30 * 482, sf=0.30 * 482 / F.S_WELD)

# 6. Turntable bolts (step 12)
K_nut, d_b = 0.2, 0.008
T_bolt = 2.0
Fp = T_bolt / (K_nut * d_b)
T_thread = Fp * (1.25 / (2 * math.pi) + 0.15 * 7.188 / (2 * math.cos(math.radians(30)))) / 1000
T_head = 0.15 * Fp * 5.0 / 1000
W_bearing = (F.m_upper + F.m_horn) * g
arm = F.z_axle - 0.272
M_push = F.F_HAND * arm
M_res = (2 * Fp + W_bearing) * 0.025
m_p = 207 * 2 ** 2 / 4
P_wall = 4 * math.pi * m_p / (1 - 2 * 8 / (3 * 23))
C["s6"] = dict(Fp=Fp, T_thread=T_thread, T_head=T_head, W=W_bearing, arm=arm, M_push=M_push, M_res=M_res,
               f_rock=M_res / M_push, m_p=m_p, P_wall=P_wall, f_wall=P_wall / Fp,
               L_fork=3 + 50 + 1.6 + 6.8 + 1.25, L_ring=3 + 5 + 1.6 + 6.8 + 1.25,
               stack=5.3 + 1.6, sweep_fork=(40 - 7.2, 40 + 7.2), sweep_ring=(56.6 - 7.2, 56.6 + 7.2),
               m_base_piece=F.m_base_piece, m_fork_piece=F.m_fork_piece, standup=65 - 3)

# 7. Azimuth locks (step 13)
C["s7"] = dict(F=F.F_LOCK, W=W_bearing, T_thread=0.10 * F.F_LOCK * 0.010, T_tip=mu * F.F_LOCK * 0.006,
               T=F.T_LOCK, push=F.T_LOCK / 0.055, hold=F.T_HOLD, rim=F.T_HOLD / 0.30,
               travel=12 - 8, turns=(12 - 8) / 1.5, hold_05=2 * 0.5 * F.F_LOCK * 0.13, rim_05=2 * 0.5 * F.F_LOCK * 0.13 / 0.30)

# 9. Horn brackets (step 15): stack-up along the axle and the wedge-plate bolts
half_horn = 340.6 / 2                             # mm, horn half-width over the flanges at the bracket (CAD)
x_axle_in = half_horn + 3 + 31                    # wedge plate 3 mm, channel 31 mm to the axle end
x_sleeve_in = 455 - 100                           # sleeve outer face 455 mm from the centre, 100 mm long
seat_start = x_axle_in + 145                      # bush seat begins 145 mm from the inner end (D09)
Fp_wedge = 4.0 / (0.2 * 0.008)                    # N, 4 N m on an M8 bolt, K = 0.2
A_washer = math.pi / 4 * (16 ** 2 - 8.4 ** 2)     # mm^2 under a 16 mm washer
C["s9"] = dict(x_axle_in=x_axle_in, x_sleeve_in=x_sleeve_in, bare=x_sleeve_in - x_axle_in, seat_start=seat_start,
               seat_inboard=x_sleeve_in - seat_start, Fp=Fp_wedge, A=A_washer, sigma=Fp_wedge / A_washer)

# 8. Axle thread and wall (step 14)
d_gauge, gauge_len, pitch, h_thr = 33.249, 10.4, 25.4 / 11, 1.479
d_end = d_gauge - gauge_len / 16
need = gauge_len + 2.5 * pitch
D_min = d_end + need / 16
root_end, root_gauge = d_end - 2 * h_thr, d_gauge - 2 * h_thr
J = math.pi * (root_end ** 4 - 28.5 ** 4) / 32
T_tw = F.F_HAND * 0.125 * 1000                    # N mm
tau = T_tw * (root_end / 2) / J
C["s8"] = dict(d_end=d_end, need=need, makeup=2.5 * pitch, D_min=D_min, reach_full=(33.7 - d_end) * 16,
               reach_min=(33.62 - d_end) * 16, wall_end=(root_end - 28.5) / 2, wall_gauge=(root_gauge - 28.5) / 2,
               J=J, T=T_tw / 1000, tau=tau, vm=math.sqrt(3) * tau, sf=207 / (math.sqrt(3) * tau),
               stub_T=2 * m_stub * g * 0.075)

# ------------------------------------------------------------------ consistency with numbers.json
nj = os.path.join(F.OUT, "numbers.json")              # written by bose_mount_math.py
if os.path.exists(nj):
    N = json.load(open(nj, encoding="utf8"))
    checks = [("weld_M_Nm", round(F.M_WELD)), ("weld_MPa", round(F.S_WELD)), ("weld_sf", round(145 / F.S_WELD, 1)),
              ("on_bearing_N", round(W_bearing)), ("lock_F_N", round(F.F_LOCK)), ("lock_torque_Nm", round(F.T_LOCK, 2)),
              ("lock_hold_Nm", round(F.T_HOLD)), ("T_min_Nm", round(F.T_MIN, 2)), ("tip_deg", round(F.tip_deg, 1)),
              ("P_tip_N", round(F.P_tip)), ("test_mass_kg", [round(v, 2) for v in F.M_TEST]),
              ("fork_piece_kg", round(F.m_fork_piece, 1)), ("T_bush", [round(F.T_bush[F.MU_LO], 2), round(F.T_bush[F.MU_HI], 2)])]
    bad = [(k, N.get(k), v) for k, v in checks if N.get(k) != v]
    if bad:
        sys.exit("numbers.json is out of date, rerun bose_mount_math.py first: %s" % bad)
else:
    sys.exit("run bose_mount_math.py first: it writes ieee/numbers.json, which this script checks against")

# ------------------------------------------------------------------ PDF
body = ParagraphStyle("body", fontName="Stix", fontSize=10.2, leading=13.4, alignment=TA_JUSTIFY, spaceAfter=5)
eq = ParagraphStyle("eq", parent=body, alignment=TA_CENTER, spaceBefore=2, spaceAfter=6)
h1 = ParagraphStyle("h1", fontName="Stix-Bold", fontSize=15, leading=19, alignment=TA_CENTER, spaceAfter=4)
sub = ParagraphStyle("sub", parent=body, alignment=TA_CENTER, fontName="Stix-Italic", spaceAfter=12)
h2 = ParagraphStyle("h2", fontName="Stix-Bold", fontSize=11.2, leading=14, spaceBefore=9, spaceAfter=4)
note = ParagraphStyle("note", parent=body, fontSize=9, leading=11.5)

story = []
P = lambda t, s=body: story.append(Paragraph(t, s))
E = lambda t, n=None: story.append(Paragraph(t + ("&nbsp;&nbsp;&nbsp;&nbsp;(C%d)" % n if n else ""), eq))
H = lambda t: story.append(Paragraph(t, h2))


cell = ParagraphStyle("cell", fontName="Stix", fontSize=9.4, leading=11.5)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Stix-Bold")


def tab(rows, widths):
    rows = [[Paragraph(c, cellb if i == 0 else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(rows, colWidths=[w * mm for w in widths])
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Stix", 9.4), ("FONT", (0, 0), (-1, 0), "Stix-Bold", 9.4),
                           ("LINEABOVE", (0, 0), (-1, 0), 0.8, colors.black), ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.black),
                           ("LINEBELOW", (0, -1), (-1, -1), 0.8, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    story.append(t)
    story.append(Spacer(1, 6))


P("Supporting Calculations", h1)
P("BOSE Phase III hydrogen-line telescope mount, companion to the Instructable "
  "&#8220;Why Five Legs? Math That Keeps Our Radio Telescope Standing&#8221;", sub)
P("The Instructable keeps the headline results and the derivations that carry them. This file works the secondary "
  "checks behind its build steps. Every value is calculated, not measured, from the same inputs as "
  "<i>bose_mount_math.py</i>: the Fusion model (<i>bom.txt</i>), the horn drawings and the weighed 7.5 kg horn. "
  "Equation numbers C1, C2, &#8230; are local to this file; numbers such as Eq. (8) refer to the Instructable. "
  "Symbols: <i>m</i><sub>h</sub> = 7.5 kg horn mass, <i>g</i> = 9.81 m/s&#178;, <i>r</i> = 16.5 mm friction radius on the turned &#216;33.0 seat, "
  "&#956; = 0.76 dry rubber on steel (sliding), yield 207 MPa (Fusion library Steel).")

s = C["s1"]
H("1. Axle height, sliding and wind (step 4)")
P("The CAD sets each sleeve 3 mm into its cap plate, so it puts the axle at %.1f mm (<i>z</i><sub>a</sub> = 1.071 m on the page). "
  "With the sleeve resting on the plate, the axle is at 1042 + 5 + 26.5 = %.1f mm. The %.1f kg that rises with it "
  "(the horn, both axle assemblies and the sleeves) lifts the combined centre of mass by" % (z_ax_cad * 1000, s["z_real"] * 1000, m_above))
E("&#916;<i>z</i> = %.1f &#215; 0.003 / %.1f = %.1f mm" % (m_above, F.m_tot, s["dz_mm"]), 1)
P("and Eq. (5) then gives &#952;<sub>tip</sub> = arctan(%.4f / %.4f) = %.2f&#176; instead of %.2f&#176;. The tipping moment "
  "<i>M g d</i><sub>min</sub> = %.1f N&#183;m does not change, so the push at the higher axle is %.1f / %.4f = %.0f N, the same "
  "227 N to the nearest newton." % (F.margin, F.z_cg + s["dz_mm"] / 1000, s["tip_real"], s["tip_cad"], s["M_tip"],
                                     s["M_tip"], s["z_real"], s["P_real"]))
P("<b>Sliding.</b> A push at the axle slides the base before it tips it if the foot&#8211;floor friction coefficient is "
  "below <i>d</i><sub>min</sub>/<i>z</i><sub>a</sub> = %.2f. At &#956; = %.2f, for example, the base slides at "
  "%.2f &#215; %.0f N = %.0f N. Setting that equal to the drag on the open aperture (<i>C</i><sub>d</sub> = 1.4, "
  "<i>S</i> = %.4f m&#178;) gives the wind speed that slides it:" % (s["mu_slide"], MU_FLOOR, MU_FLOOR, F.m_tot * g,
                                                                     s["F_slide"], F.A_ap))
E("<i>v</i> = &#8730;(2 &#215; %.0f / (1.2 &#215; 1.4 &#215; %.4f)) = %.1f m/s = %.0f km/h"
  % (s["F_slide"], F.A_ap, s["v_slide"], s["v_slide"] * 3.6))

s = C["s2"]
H("2. Bush load on the lever model (step 6)")
P("Equation (8) takes the load on the bushes as the weight on the axle, <i>W</i><sub>a</sub> = %.1f N. The sleeves "
  "actually pinch each axle harder, because the axle is a short lever. The horn hangs from its bracket "
  "<i>a</i> = 165 mm inboard of the sleeve (the load reaches the axle at the channel's mid-depth, 170.3 + 3 + 15.5 = 189 mm "
  "from the centre, and the sleeve's inner face is at 355 mm: 355 &#8722; 189 = 166 mm, taken as 165 mm; section 9), and "
  "the sleeve holds the axle over <i>L</i> = 100 mm. Taking the "
  "sleeve ends as supports, each side carries <i>F</i> = <i>m</i><sub>h</sub><i>g</i>/2 = %.1f N and the ends push back with"
  % (F.W_ax, s["F_side"]))
E("<i>R</i><sub>in</sub> = <i>F</i>(<i>a</i> + <i>L</i>)/<i>L</i> = %.1f N,&nbsp;&nbsp; <i>R</i><sub>out</sub> = <i>F a</i>/<i>L</i> = %.1f N"
  % (s["R_in"], s["R_out"]), 2)
P("so the four bushes are pressed with <i>N</i> = <i>m</i><sub>h</sub><i>g</i>(2<i>a</i> + <i>L</i>)/<i>L</i> = %.0f N, "
  "%.2f times <i>W</i><sub>a</sub>. The horn holds while <i>m</i><sub>h</sub><i>g e</i> &#8804; &#956;<i>N r</i>, and the "
  "horn's mass cancels:" % (s["N"], s["N_over_W"]))
E("<i>e</i> &#8804; &#956; <i>r</i> (2<i>a</i> + <i>L</i>)/<i>L</i> = %.0f to %.0f mm&nbsp;&nbsp;(&#956; = 0.76 to 0.80; "
  "&#964; = %.2f to %.2f N&#183;m)" % (s["e"][0], s["e"][1], s["T"][0], s["T"][1]), 3)
P("This is an upper limit. The model lets each axle tilt freely in its sleeve, while the horn, wedge plates, channels "
  "and axles form one stiff body that settles almost evenly into all four bushes and brings the load back towards "
  "<i>W</i><sub>a</sub>. Only the %.0f mm of Eq. (8) is sure for weight alone (%.0f mm over-states it), which is why the "
  "page relies on the fit grip the step 14 test requires instead (section 3)." % (F.e_bush[F.MU_LO], s["e"][0]))

s = C["s3"]
H("3. The fit grip is a floor, and what the grip test proves (steps 6 and 14)")
P("The interference fit presses the rubber on the axle with a uniform pressure <i>p</i><sub>0</sub>. A load adds a "
  "pressure <i>p</i><sub>1</sub> cos &#952; around the axle (positive on the loaded side). Rubber cannot pull, so the "
  "contact pressure is max(0, <i>p</i><sub>0</sub> + <i>p</i><sub>1</sub> cos &#952;). The load it carries per unit "
  "length and the friction it gives are")
E("<i>q</i> = <i>r</i> &#8747; max(0, <i>p</i><sub>0</sub> + <i>p</i><sub>1</sub> cos &#952;) cos &#952; d&#952;,"
  "&nbsp;&nbsp; <i>T</i>&#8242; = &#956; <i>r</i>&#178; &#8747; max(0, <i>p</i><sub>0</sub> + <i>p</i><sub>1</sub> cos &#952;) d&#952;", 4)
P("with both integrals over a full turn. While |<i>p</i><sub>1</sub>| &#8804; <i>p</i><sub>0</sub> the cosine term "
  "integrates to zero in the friction, so <i>T</i>&#8242; = 2&#960; &#956; <i>r</i>&#178; <i>p</i><sub>0</sub> whatever the "
  "load, and <i>q</i> = &#960; <i>r p</i><sub>1</sub>: the rubber lifts off where <i>q</i> &gt; &#960; <i>r p</i><sub>0</sub>. "
  "Beyond that the clipped pressure carries the load and the friction rises, never falls; as <i>p</i><sub>0</sub> &#8594; 0 "
  "the normal force tends to (4/&#960;) <i>q</i>, so a load <i>F</i> can raise the friction torque by at most &#956; <i>r</i> (4/&#960;) <i>F</i>. "
  "The grip of the fit is therefore a floor on the friction with the horn on.")
P("<b>Weight only.</b> Without any fit grip, the weight on the axles, <i>W</i><sub>a</sub> = %.1f N, gives at least "
  "&#956; <i>W</i><sub>a</sub> <i>r</i> = %.2f N&#183;m, which holds %.1f mm (Eq. 8). If the rubber wraps the axle, the "
  "normal force can approach (4/&#960;) <i>W</i><sub>a</sub>, so at most 4/&#960; &#215; %.2f = %.2f N&#183;m, which holds "
  "%.2f / %.1f N = %.0f mm. Neither reaches the 33 mm that the finished horn can be off (step 7), so the "
  "design relies on the fit grip that the step 14 test proves."
  % (F.W_ax, F.T_bush[F.MU_LO], F.e_bush[F.MU_LO], F.T_bush[F.MU_LO], 4 / math.pi * F.T_bush[F.MU_LO],
     4 / math.pi * F.T_bush[F.MU_LO], F.m_horn * g, 4 / math.pi * F.e_bush[F.MU_LO]))
P("<b>With the horn on.</b> At the minimum grip, %.2f N&#183;m per axle over 100 mm of bush, <i>p</i><sub>0</sub> = "
  "<i>T</i> / (2&#960; &#956; <i>r</i>&#178; <i>L</i>) = %.1f kPa and the rubber lifts off above %.2f N/mm, or %.0f N per "
  "50 mm bush. Spread over the four bushes, the horn puts %.1f / 4 = %.0f N on each, below that, so the horn meets the "
  "fit grip itself." % (s["T_need"], s["p0"] / 1000, s["q_lift"] / 1000, s["bush_lift"], F.W_ax, s["horn_per_bush"]))
P("<b>The grip test.</b> In step 14 a mass <i>m</i> hangs from one stub end and an equal upward pull <i>m g</i> acts at the "
  "other, each %.3f m from the axle. The two cords cancel as forces and add as a couple, 2<i>m g d</i>, so the test reads "
  "the torque directly and only the axle (%.3f kg), tee (%.3f kg) and two stubs (%.3f kg each) load the bushes: "
  "<i>F</i> = %.1f N, with a moment <i>M</i> = %.2f N&#183;m about the middle of the sleeve (tee 174 mm outboard, axle centre "
  "11 mm inboard, from the CAD)." % (F.D_TEST, m_axle, m_tee, m_stub, s["Fz"], s["Mz"]))
P("Treat the axle as rigid on an elastic rubber layer, so the load amplitude varies linearly along the sleeve, "
  "<i>p</i><sub>1</sub>(<i>x</i>) = <i>a</i> + <i>b x</i>. For a trial <i>p</i><sub>0</sub>, <i>a</i> and <i>b</i> follow "
  "from force and moment balance computed with the clipped pressure of (C4),")
E("&#8747; <i>q</i>(<i>x</i>) d<i>x</i> = <i>F</i>,&nbsp;&nbsp; &#8747; <i>q</i>(<i>x</i>) <i>x</i> d<i>x</i> = <i>M</i>", 5)
P("and the friction is <i>T</i> = &#8747; <i>T</i>&#8242;(<i>x</i>) d<i>x</i> over the 100 mm. The script finds the smallest "
  "<i>p</i><sub>0</sub> for which the axle still holds the test couple. Holding %.2f kg each side (2 &#215; %.2f &#215; "
  "9.81 &#215; %.3f = %.2f N&#183;m) needs <i>p</i><sub>0</sub> &#8805; %.1f kPa: the load lifts the rubber only near the "
  "sleeve's outer end and adds %.3f N&#183;m, so the test proves a fit grip of at least %.2f N&#183;m per axle, above the "
  "%.2f N&#183;m the 50 mm hold needs (%.2f N&#183;m for the pair). Even if the whole %.1f N load counted with the 4/&#960; "
  "limit, it could add no more than %.2f N&#183;m."
  % (F.M_TEST[0], F.M_TEST[0], F.D_TEST, s["T_hold"], s["p0_proved"] / 1000, s["gain"], s["T_proved"], s["T_need"],
     F.T_MIN, s["Fz"], s["T_hold"] - s["bound"]))
P("The turn test caps the grip: since a load can only raise the friction, an axle that turns under %.2f kg each side "
  "(%.2f N&#183;m) has a fit grip below that, %.1f N&#183;m for the pair, inside the 15 N&#183;m one-hand ceiling. With "
  "the stub ends <i>d</i> metres from the axle, the same couples need %.2f/<i>d</i> kg and %.2f/<i>d</i> kg each side."
  % (F.M_TEST[1], s["T_turn"], 2 * s["T_turn"], s["m_per_d"][0], s["m_per_d"][1]))

s = C["s4"]
H("4. The user's push and the top of the grip window (step 6)")
P("At the top of the window, 11 N&#183;m for the pair, <i>p</i><sub>0</sub> = %.1f kPa and a bush lifts off above "
  "&#960; <i>r L p</i><sub>0</sub> = %.0f N. Under a 50 N push the rigid-body load per bush is (%.1f + 50)/4 = %.0f N, "
  "so the friction stays at the grip. Even on the lever model of section 2, the two inner bushes carry "
  "(%.1f + 50)/2 &#215; 2.65 = %.0f N, a load ratio <i>k</i> = %.2f, and"
  % (s["p0"] / 1000, s["lift_bush"], F.W_ax, s["rigid"], F.m_horn * g, s["inner"], s["k"]))
E("&#8747; max(0, 1 + %.2f cos &#952;) d&#952; = %.2f against 2&#960; = 6.28" % (s["k"], s["I"]), 6)
P("so those two bushes grip %.0f %% harder and the pair's friction rises to %.1f N&#183;m, still below the 15 N&#183;m "
  "one-hand ceiling." % (100 * (s["gain"] - 1), s["T"]))

s = C["s5"]
H("5. Pillar-foot weld (step 11)")
P("At the tipping push of %.0f N at the axle, the weld at the foot of the pillar, 55 mm above the floor, carries" % F.P_tip)
E("<i>M</i> = %.0f &#215; (%.3f &#8722; 0.055) = %.0f N&#183;m" % (F.P_tip, F.z_axle, s["M"]), 7)
P("A 5 mm fillet round the &#216;50 bar has a 3.5 mm throat; as a thin ring its section modulus is "
  "&#960; &#215; 25&#178; &#215; 3.5 = %.2f cm&#179;, so the throat stress is %.0f MPa. The allowable shear on a fillet weld "
  "with 70 ksi (482 MPa) filler such as ER70S is 0.30 &#215; 482 = %.0f MPa (AWS D1.1), a safety factor of %.1f."
  % (s["Z_cm3"], s["s"], s["allow"], s["sf"]))

s = C["s6"]
H("6. Turntable bolts (step 12)")
P("<b>Lengths and clearances.</b> The bearing's rings are 3 mm plates with 6 mm clear between them, so every head "
  "sits in the gap with its nut outside.")
tab([["Check", "Calculation", "Result"],
     ["Fork bolt length", "3 + 50 + 1.6 + 6.8 + 1.25 (ring, beam, washer, nut, 1 pitch)", "%.2f mm &#8804; 65" % s["L_fork"]],
     ["Ring bolt length", "3 + 5 + 1.6 + 6.8 + 1.25 (ring, plate, washer, nut, 1 pitch)", "%.2f mm; %.1f mm tail" % (s["L_ring"], 25 - s["L_ring"])],
     ["Washer under fork head", "5.3 head + 1.6 washer", "%.1f mm &gt; 6 mm gap: none" % s["stack"]],
     ["Fork heads sweep", "r = 40 &#177; 7.2 (14.4 mm across corners)", "%.1f to %.1f mm" % s["sweep_fork"]],
     ["Ring heads sweep", "r = 56.6 &#177; 7.2", "%.1f to %.1f mm" % s["sweep_ring"]],
     ["Ball race", "inside the fork-head sweep (r &lt; 32.8 mm)", "race &#8804; &#216;65"]],
    [42, 88, 40])
P("The ring-bolt tail hangs 7.4 mm below the turntable plate, 56.6 mm from the centre, clear of the &#216;50 pillar. "
  "On a bearing with a larger race, drill the beam holes at &#177;<i>r</i><sub>f</sub> with <i>r</i><sub>f</sub> + 7.2 "
  "&#8804; race ID/2 (for example &#177;25 mm on a &#216;70 race ID); the race OD must not exceed 2 &#215; (56.6 &#8722; 7.2) "
  "= 98.8 mm unless the ring bolts move out so that <i>r</i><sub>ring</sub> &#8722; 7.2 &#8805; race OD/2.")
P("<b>Preload.</b> With the nut factor <i>K</i> = 0.2 (a bolt tightened by its nut, friction under the nut included), "
  "2.0 N&#183;m preloads an M8 bolt to")
E("<i>F</i> = <i>T</i> / (<i>K d</i>) = 2.0 / (0.2 &#215; 0.008) = %.0f N" % s["Fp"], 8)
P("The thread takes %.0f &#215; (1.25/2&#960; + 0.15 &#215; 7.188 / (2 cos 30&#176;)) N&#183;mm = %.2f N&#183;m of that "
  "torque, while friction under the head resists only 0.15 &#215; %.0f N &#215; 5.0 mm = %.2f N&#183;m, so the head must be "
  "held with a slim spanner or it turns." % (s["Fp"], s["T_thread"], s["Fp"], s["T_head"]))
P("<b>Rocking.</b> About %.1f kg above the bearing plus the horn put %.0f N on it. A 50 N push at axle height, "
  "%.3f m above the beam's underside, applies %.0f N&#183;m. The beam tips about its edge 25 mm from the bolt line, where "
  "the two bolts and the weight resist (2 &#215; %.0f + %.0f) N &#215; 0.025 m = %.0f N&#183;m, a factor of %.1f."
  % (F.m_upper, s["W"], s["arm"], s["M_push"], s["Fp"], s["W"], s["M_res"], s["f_rock"]))
P("<b>Tube wall under the washer.</b> The 2 mm top wall of the 50 mm tube, loaded through a &#216;16 washer "
  "(<i>c</i> = 8 mm) on an effective radius <i>R</i> = 23 mm, collapses plastically at")
E("<i>P</i> = 4&#960; <i>m</i><sub>p</sub> / (1 &#8722; 2<i>c</i>/3<i>R</i>) = %.1f kN,&nbsp;&nbsp; <i>m</i><sub>p</sub> = "
  "207 &#215; 2&#178;/4 = %.0f N&#183;mm/mm" % (s["P_wall"] / 1000, s["m_p"]), 9)
P("a factor of %.1f on the preload." % s["f_wall"])
P("<b>Taking it apart (step 17).</b> The telescope is <i>M</i> = %.1f kg. By the CAD the base with the bearing, its four "
  "bolts and the two fork bolts left standing is %.1f kg, so the fork with its axles, tees and wedge plates is "
  "%.1f &#8722; 7.5 &#8722; %.1f = %.1f kg. The fork bolts stand %d &#8722; 3 = %d mm above the upper ring (their length less "
  "the 3 mm ring they hang from), so the fork must be lifted at least that far, straight up, to clear them."
  % (F.m_tot, s["m_base_piece"], F.m_tot, s["m_base_piece"], s["m_fork_piece"], 65, s["standup"]))

s = C["s7"]
H("7. Azimuth locks (step 13)")
P("<b>Stack-up.</b> On the 12 mm bearing only the 8 mm rubber tip sits in the gap under the beam, leaving "
  "12 &#8722; 8 = %d mm of travel, %.1f turns of the 1.5 mm M10 pitch. A nut welded under the beam as well would need "
  "8 + 8 = 16 mm, so the nut goes on top." % (s["travel"], s["turns"]))
P("<b>Force limit.</b> The reaction of each lock runs up the screw and lifts the fork. The weight on the bearing, "
  "%.0f N, holds the fork down, so each of the two locks may push with at most %.0f N." % (s["W"], s["F"]))
P("<b>Torque.</b> Thread friction (&#956; = 0.15 on the 9.03 mm pitch diameter, <i>K</i> = 0.10, lower than step 12's "
  "0.2 because no nut or head face turns under load) needs 0.10 &#215; %.0f N &#215; 0.010 m = %.2f N&#183;m. The &#216;18 "
  "rubber tip turning on the plate adds &#956;<i>F</i>(2/3)<i>r</i> = 0.76 &#215; %.0f N &#215; 0.006 m = %.2f N&#183;m. The "
  "total, %.2f N&#183;m, is an %.0f N push at the end of the 110 mm T-handle, 55 mm from the screw."
  % (s["F"], s["T_thread"], s["F"], s["T_tip"], s["T"], s["push"]))
P("<b>Hold.</b> The two tips at 130 mm hold the fork against 2 &#215; 0.76 &#215; %.0f N &#215; 0.13 m = %.0f N&#183;m, "
  "which takes a %.0f N push at the horn's rim, 0.30 m from the azimuth axis, to overcome."
  % (s["F"], s["hold"], s["rim"]))
P("The 0.76 is the rubber-on-steel value of step 6; on the primed plate the coefficient may be lower. At &#956; = 0.5 the "
  "hold is 2 &#215; 0.5 &#215; %.0f N &#215; 0.13 m = %.0f N&#183;m, a %.0f N push at the rim." % (s["F"], s["hold_05"], s["rim_05"]))

s = C["s8"]
H("8. Axle thread and handle stubs (step 14)")
P("<b>Minimum blank diameter.</b> The R 1 thread (11 tpi, pitch %.3f mm, taper 1:16 on diameter, depth 1.479 mm) has "
  "a major diameter of 33.249 mm at the gauge plane, 10.4 mm from the end, so %.2f mm at the end. Full form is needed "
  "over the gauge length plus 2.5 turns of make-up, 10.4 + %.1f = %.1f mm. The taper reaches a blank of diameter "
  "<i>D</i> at (<i>D</i> &#8722; %.2f) &#215; 16 mm from the end, so" % (pitch, s["d_end"], s["makeup"], s["need"], s["d_end"]))
E("<i>D</i> &#8805; %.3f + %.1f / 16 = %.2f mm" % (s["d_end"], s["need"], s["D_min"]), 10)
P("The full 33.7 mm pipe gives %.1f mm of full form and the &#216;33.62 limit on drawing D09 gives %.1f mm, both enough."
  % (s["reach_full"], s["reach_min"]))
P("<b>Wall strength.</b> Under the thread root the wall is %.2f mm at the end and %.2f mm at the gauge plane (bore "
  "28.5 mm). A 50 N pull on a stub end, 125 mm out, twists the axle with %.2f N&#183;m. On the thinnest section, "
  "<i>J</i> = &#960;(%.2f<super>4</super> &#8722; 28.5<super>4</super>)/32 = %.0f mm<super>4</super>, so the shear stress is "
  "%.1f MPa, the equivalent stress &#8730;3 &#215; %.1f = %.1f MPa and the safety factor %.0f on 207 MPa."
  % (s["wall_end"], s["wall_gauge"], s["T"], s["d_end"] - 2 * 1.479, s["J"], s["tau"], s["tau"], s["vm"], s["sf"]))
P("<b>Handle stubs.</b> With a stub on both sides of each tee the handle adds no torque about the axle. Stubs on one side "
  "only would add 2 &#215; %.2f kg &#215; 9.81 m/s&#178; &#215; 0.075 m = %.2f N&#183;m over the two handles, a tenth of the "
  "3.7 N&#183;m minimum grip." % (m_stub, s["stub_T"]))

s = C["s9"]
H("9. Horn brackets (step 15)")
P("<b>Where the bush seat starts.</b> At the brackets the horn is 340.6 mm across its flanges (CAD), so the inner end of "
  "each axle sits 340.6/2 + 3 (wedge plate) + 31 (channel) = %.0f mm from the centre. The sleeve runs from its outer face "
  "at 455 mm to 455 &#8722; 100 = %.0f mm, which leaves %.0f mm of bare axle between the bracket and the sleeve. The bush "
  "seat begins 145 mm from the inner end (D09), at %.1f mm, that is %.0f mm inboard of the sleeve's inner face. Step 15 "
  "accepts 0 to 10 mm, which keeps both 50 mm bushes on the turned seat." % (s["x_axle_in"], s["x_sleeve_in"], s["bare"],
                                                                            s["seat_start"], s["seat_inboard"]))
P("<b>Where the load meets the axle.</b> The horn's load passes through the channel to the axle at the channel's mid-depth, "
  "15.5 mm into the 31 mm channel: 170.3 + 3 + 15.5 = %.0f mm from the centre, so %.0f &#8722; %.0f = %.0f mm inboard of the "
  "sleeve's inner face. The hand checks (step 5, section 2) use 165 mm." % (half_horn + 3 + 15.5, s["x_sleeve_in"],
                                                                            half_horn + 3 + 15.5, s["x_sleeve_in"] - (half_horn + 3 + 15.5)))
P("<b>Wedge-plate bolts.</b> With <i>K</i> = 0.2, 4 N&#183;m preloads an M8 bolt to 4 / (0.2 &#215; 0.008) = %.0f N. Under a "
  "&#216;16 washer (%.0f mm&#178; outside the 8.4 mm hole) that presses the aluminium flange at %.0f MPa, far below its "
  "yield, so the washer goes on the aluminium side." % (s["Fp"], s["A"], s["sigma"]))

P("&#160;", body)
P("Generated from the same formulas and inputs as bose_mount_math.py. "
  "Text and figures CC BY-SA 4.0; code MIT (see LICENSE.txt).", note)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Stix", 8.5)
    canvas.drawCentredString(A4[0] / 2, 12 * mm, "BOSE Phase III mount: supporting calculations    %d" % doc.page)
    canvas.restoreState()


os.makedirs(os.path.dirname(OUT_PDF), exist_ok=True)
doc = SimpleDocTemplate(OUT_PDF, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm,
                        bottomMargin=20 * mm, title="BOSE mount: supporting calculations", author="BOSE Phase III team")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
json.dump({k: {kk: (list(vv) if isinstance(vv, tuple) else vv) for kk, vv in v.items()} for k, v in C.items()},
          open(os.path.join(OUT_DIR, "calc_appendix.json"), "w"), indent=1)
print("wrote", OUT_PDF)
for k, v in C.items():
    print(k, {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()})
