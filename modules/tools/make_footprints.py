"""Draws the footprints that KiCad does not include, from the makers' drawings.
x to the right, y down, mm, seen from the parts side. Sources are in each footprint's description."""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "PulseModules.pretty")
n = lambda v: f"{v:.3f}".rstrip("0").rstrip(".") or "0"

def fp(name, descr, pads, body, court, silk, extra="", ref_y=None):
    x0, y0, x1, y1 = court
    ln = lambda a, b, c, d, l, w: f'\t(fp_line (start {n(a)} {n(b)}) (end {n(c)} {n(d)}) (stroke (width {w}) (type solid)) (layer "{l}"))\n'
    box = lambda r, l, w: "".join(ln(*s, l, w) for s in [(r[0], r[1], r[2], r[1]), (r[2], r[1], r[2], r[3]), (r[2], r[3], r[0], r[3]), (r[0], r[3], r[0], r[1])])
    t = f'(footprint "{name}"\n\t(version 20241229)\n\t(generator "pulsephone")\n\t(layer "F.Cu")\n\t(descr "{descr}")\n\t(attr smd)\n'
    t += f'\t(property "Reference" "REF**" (at 0 {n(y0-0.9)} 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
    t += f'\t(property "Value" "{name}" (at 0 {n(y1+0.9)} 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
    t += '\t(fp_text user "${REFERENCE}" (at 0 0 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
    for b in body: t += box(b, "F.Fab", 0.1)
    t += box(court, "F.CrtYd", 0.05) + "".join(ln(*s, "F.SilkS", 0.12) for s in silk) + extra
    for num, x, y, w, h, layers in pads:
        t += f'\t(pad "{num}" smd rect (at {n(x)} {n(y)}) (size {n(w)} {n(h)}) (layers {layers}))\n'
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + ".kicad_mod"), "w", newline="\n").write(t + ")\n")

SMT = '"F.Cu" "F.Mask" "F.Paste"'
dot = lambda x, y: f'\t(fp_circle (center {n(x)} {n(y)}) (end {n(x+0.15)} {n(y)}) (stroke (width 0.12) (type solid)) (fill yes) (layer "F.SilkS"))\n'

# Vishay TSOP753.. (Heimdall), top view version TT: lenses look up, leads on the lower edge.
# Pads 0.8 x 1.8, pitch 1.27. The drawing does not place them against the body; here they reach
# 0.5 mm past the lead edge and 1.3 mm under the body, which covers the 1.2 mm long lead feet.
fp("Vishay_TSOP75xxxTT_TopView", "Vishay TSOP753 TSOP755 infrared receiver, Heimdall, top view (TT), https://www.vishay.com/docs/82495/tsop753.pdf page 7",
   [(i+1, -1.905+1.27*i, 1.1, 0.8, 1.8, SMT) for i in range(4)], [(-3.4, -1.5, 3.4, 1.5)], (-3.65, -1.75, 3.65, 2.25),
   [(-3.51, -1.61, 3.51, -1.61), (-3.51, -1.61, -3.51, 1.61), (3.51, -1.61, 3.51, 1.61), (-3.51, 1.61, -2.6, 1.61), (2.6, 1.61, 3.51, 1.61)], dot(-2.85, 2.1))

# Vishay VSMB2020X01 (gullwing). Pads 1.35 x 0.75, 2.45 between, 5.15 outside. Pad 1 = cathode.
fp("Vishay_VSMB2020X01", "Vishay VSMB2020X01 infrared LED, gullwing, pad 1 cathode, https://www.vishay.com/docs/81930/vsmb2000.pdf page 5",
   [(1, -1.9, 0, 1.35, 0.75, SMT), (2, 1.9, 0, 1.35, 0.75, SMT)], [(-1.15, -1.15, 1.15, 1.15)], (-2.85, -1.4, 2.85, 1.4),
   [(-1.26, -1.26, 1.26, -1.26), (-1.26, 1.26, 1.26, 1.26), (-1.26, -1.26, -1.26, -0.6), (-1.26, 0.6, -1.26, 1.26), (1.26, -1.26, 1.26, -0.6), (1.26, 0.6, 1.26, 1.26)], dot(-1.7, 0.85))

# CUI / Same Sky CMS-15113-078S. Bare contact pads 2 x 2.4, no solder paste: the springs press on them.
# The maker draws them from the speaker's back, so left and right are swapped here. Pad 1 = plus.
BARE = '"F.Cu" "F.Mask"'
fp("Speaker_SameSky_CMS-15113-078S", "Same Sky (CUI) CMS-15113-078S speaker, spring contacts, 15 x 11 x 3 mm, data sheet 08/05/2022 page 2, pad 1 plus, bare contact pads",
   [(1, 4.9, 6.5, 2, 2.4, BARE), (2, -4.9, 6.5, 2, 2.4, BARE)], [(-5.5, -7.5, 5.5, 7.5)], (-6.15, -7.75, 6.15, 7.95),
   [(-5.61, -7.61, 5.61, -7.61), (-5.61, -7.61, -5.61, 5.0), (5.61, -7.61, 5.61, 5.0), (-3.6, 7.61, 3.6, 7.61), (2.6, 6.5, 3.4, 6.5), (3.0, 6.1, 3.0, 6.9)])

# Hirose FH34SRJ, catalog Jun 2025 pages 6, 8, 9. Contact 1 is on the right with the leads at the top;
# the cable goes in from the bottom. B = first to last contact, E / F = inside / outside of the tabs, A = body.
for c, A, B, E, F in [(30, 17.0, 14.5, 16.1, 16.9), (10, 7.0, 4.5, 6.1, 6.9), (6, 5.0, 2.5, 4.1, 4.9)]:
    a, tw, tx = A/2, (F-E)/2, (E+F)/4
    pads = [(i+1, B/2-0.5*i, -1.25, 0.3, 0.8, SMT) for i in range(c)] + [("MP", s*tx, 1.25, tw, 0.8, SMT) for s in (-1, 1)]
    fp(f"Hirose_FH34SRJ-{c}S-0.5SH_1x{c:02d}-1MP_P0.50mm_Horizontal", f"Hirose FH34SRJ-{c}S-0.5SH flat cable connector, 0.5 mm pitch, contact 1 right, cable enters at the bottom, Hirose FH34 catalog Jun 2025 pages 6, 8, 9",
       pads, [(-a, -1.1, a, 1.8), (-a+0.25, -2.0, a-0.25, -1.1)], (-a-0.25, -2.25, a+0.25, 2.05),
       [(-a-0.11, -1.2, -a-0.11, 0.6), (a+0.11, -1.2, a+0.11, 0.6), (-a+0.9, 1.91, a-0.9, 1.91)], dot(B/2+0.55, -1.9))

# Diodes U-DFN3030-8 (Type E) for the PAM8302A. KiCad's similar footprint has its pads 0.225 mm too far out
# for this package. Pads 0.65 x 0.35, 3.3 outside, metal pad 1.6 x 2.35 (paste split in two, about 60%).
P = [(i+1, -1.325, -0.975+0.65*i, 0.65, 0.35, SMT) for i in range(4)] + [(8-i, 1.325, -0.975+0.65*i, 0.65, 0.35, SMT) for i in range(4)]
fp("Diodes_U-DFN3030-8_TypeE", "Diodes U-DFN3030-8 Type E, 3 x 3 mm, 0.65 mm pitch, https://www.diodes.com/assets/Datasheets/PAM8302A.pdf page 12",
   P + [(9, 0, 0, 1.6, 2.35, BARE), ("", 0, -0.58, 1.25, 0.9, '"F.Paste"'), ("", 0, 0.58, 1.25, 0.9, '"F.Paste"')], [(-1.5, -1.5, 1.5, 1.5)], (-1.9, -1.75, 1.9, 1.75),
   [(-1.5, -1.61, 1.5, -1.61), (-1.5, 1.61, 1.5, 1.61)], dot(-1.9, -1.45))

# Plain solder pads for wires. No printed ring, so they can sit close together.
for w, h in [(1.5, 1.5)]:
    fp(f"SolderPad_{w}x{h}mm", "Bare solder pad for a wire", [(1, 0, 0, w, h, BARE)], [], (-w/2-0.15, -h/2-0.15, w/2+0.15, h/2+0.15), [])

# Same Sky CMS-15113-078L100, the same speaker with wires. It lies on top of the audio board, and its wires go round
# the board's edge to two solder pads on the underside. Pad 1 = plus = red wire.
UNDER = '"B.Cu" "B.Mask"'
fp("Speaker_SameSky_CMS-15113-078L100_WiresUnderneath", "Same Sky (CUI) CMS-15113-078L100 speaker with wires, 15 x 11 x 3 mm, data sheet 08/05/2022 page 2, pad 1 plus (red), wire pads on the underside",
   [(1, 4.49, 6.2, 1.3, 2, UNDER), (2, 4.94, 3.5, 1.3, 2, UNDER)], [(-5.5, -7.5, 5.5, 7.5)], (-5.75, -7.75, 5.75, 7.75),
   [(-5.61, -7.0, -5.61, 7.0), (5.61, -7.0, 5.61, 7.0)])
