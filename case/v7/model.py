"""kukucs case v7: XIAO ESP32-S3 Sense + AKYGA LP852040 protected LiPo pouch (AKY0661) + 10x10 mm salvaged button board.

v7 after v6: the pouch cell stands on its long edge against the front wall (no cradle ribs), the case is taller so the
button drawer clears it, the shutter cap is square, and the antenna coax runs down the right side and across the back
of the board at mid height (the lid ribs moved out of its way).

Changes after the v5 print: the board is located by the case itself (open-top camera cradle, front posts near the top,
side stops), the hold-down tab moved out of the antenna cable's way, a looser and stronger button drawer, and a
deeper case for the wider cell with the antenna coax behind it.

The board is turned so the sensor's wide side runs left-right: pictures come out landscape.
Layout seen from the FRONT (lens side): board on the right, battery lying along the bottom on the left with the
shutter button above it. USB-C and the microSD slot are in the bottom wall.

Run:  python model.py            -> body.stl, lid.stl, cap.stl (print orientation) + case_assembled.step
Check: python check_fit.py <Seeed Sense .step>   (collision test against Seeed's official model)

Coordinates (assembled): origin = inner front-bottom-left corner of the cavity.
x -> right (seen from the front), y -> back (lens in the front wall, lid at the back), z -> up.
Print: body front-face down, lid plate down, cap flange down. No supports.
"""
import cadquery as cq

# ============================================================
# PARAMETERS (mm)
# ============================================================
nozzle = 0.6     # line width the walls are sized for: walls are whole multiples of it (no gap fill)
wall = 1.8       # shell; 3 perimeters with a 0.6 nozzle (1.6 left a gap fill that showed the rails through)
tol = 0.3        # clearance per side for parts that drop in
corner_r = 3.0   # outer corner radius around the front-back axis

# --- XIAO ESP32-S3 Sense stack (source: Seeed official 3D model, seeed-studio-xiao-esp32s3-sense-3d_model.zip)
# Seeed model axes: x along the board (USB-C end at +x), y up through the stack (lens side +y), z across the board.
pcb_edge_x = 12.28   # XIAO PCB edge at the USB-C end (model x)
top_x = -8.98        # far end of the stack: expansion board edge (model x)
mz_min, mz_max = -15.01, 2.79   # board width range (model z)
lens_top_y = 13.71   # top of lens barrel = front of stack (model y)
stack_d = 14.0       # lens top to XIAO back (model y -0.26 .. 13.71)
lens_c = (8.75, -6.75)        # lens centre (model x, z); barrel is ~6 mm across at the top
usb_c = (2.6, -6.12)          # USB-C mouth centre (model y, z); mouth is 8.94 x 3.21
usb_out = 13.81 - 12.28       # USB-C sticks out past the PCB edge (model x)
card_x_max = 15.39            # inserted microSD card sticks out 3.1 mm past the PCB edge
card_y = (6.60, 8.25)         # card thickness range (model y)
card_z = (-12.52, -1.34)      # card width range (model z)
btn_boot = (10.71, -0.19)     # BOOT button centre (model x, z), top-push, 0.11 mm travel
btn_reset = (10.71, -12.04)   # RESET button centre; the microSD card sits over it
btn_top_y = 1.73              # button top (model y)
ufl = ((-8.45, -5.45), (1.0, 2.25), (-12.39, -9.29))   # antenna u.FL connector on the XIAO, between the boards
pin2_x = 12.28 - 4.8          # D1 / GND (2nd castellated pin from the USB-C end), model x; wires soldered on the back
cam_x_max = 12.75             # camera holder overhangs the PCB USB-C edge by 0.47 mm
cam_y_min = 7.95              # camera holder bottom (model y)
cam_z = (-10.75, -2.75)       # camera holder width range (model z)
board_w = mz_max - mz_min     # 17.8

# --- openings
lens_d = 5.0          # smaller than the ~6 mm barrel: the barrel rests on the wall
usb_hole = (9.6, 3.9)  # rounded slot around the 8.94 x 3.21 metal mouth (+0.33 per side)
pin_d = 2.0           # paperclip / SIM-tool hole for BOOT and RESET (a 0.6 nozzle prints small holes undersize)
pin_tube_od = 4.4     # guide tube (wall = 2 lines) behind the BOOT hole (RESET has none: the camera holder is in the way)
pin_tube_len = 5.0    # stops before the microSD card (card starts 5.46 behind the front)

# --- battery: cylinder lying along the bottom of the left half
# AKYGA LP852040 datasheet, "assemblage dimension" incl. its protection board: 42.5 x 21 x 9 mm max, wires from one short end
bat_l = 42.5      # along x
bat_h = 21.0      # standing on its long edge (z)
bat_t = 9.0       # front to back (y); its big face rests on the front wall
bat_wire_end = 4.5   # room at the right end (wire end, towards the board) for the wires to bend
bat_gap = 0.5     # gap between the cell's back face and its stops (swelling); a thin foam tape on the front wall takes up the rest
bat_stop_t = 1.8  # stop thickness front to back (3 lines)
bat_stop_reach = 1.2   # how far the stops reach over the cell's edges (short: in print this is a flat overhang)

# --- shutter button: 10x10 PCB slides into rails under the top wall from the back (switch up),
#     a tab on the lid stops it sliding out; printed plunger cap through the top wall
btn_pcb = 10.0
btn_t = 1.6       # its PCB thickness
sw_h = 2.0        # switch height above its PCB  <- only remaining estimate
cap_w, cap_l, cap_r = 7.0, 7.0, 1.2   # square plunger (rounded corners): width (x), length (y), corner radius
flange = 1.0      # cap flange under the top wall
flange_extra = 1.5  # flange sticks out this much past the plunger on every side
cap_out = 1.2     # how far the cap sticks out above the case
sw_off = (0.0, 0.0)  # switch position relative to its PCB centre (x, y), if not centred
rail_t = 1.8      # rail wall thickness (3 lines; the 1.2 mm rails broke off)
ledge = 1.2       # how far the ledges reach in from the rails
ledge_h = 1.8     # ledge thickness
dr_tol = 0.45     # clearance per side for the button PCB (0.3 was too tight in print)
dr_zplay = 0.2    # vertical slack for the button stack
snap = 0.6        # stop bump on each rail behind the button PCB (one line wide): the PCB is pushed past it (0.15 interference per side)
wire_slot = 3.5   # the ledges stop this far before the drawer's back end: the switch wires drop out there
btn_cx = 26.0     # shutter button position along the top (x)

# --- keychain tunnel: straight hole through the top-left corner, top face -> left face
kc_d = 2.5        # fits a split ring or a lanyard cord
kc_inset = 6.5    # how far the tunnel sits in from the corner (bigger = stronger bridge)
kc_block = (6.0, 7.0, 6.0)  # solid corner block inside the cavity: width (x), depth (y), height (z)

# --- antenna: flat 40 x 20 mm FPC strip (Seeed XIAO antenna, 1.13 mm coax) stuck on the inside of the lid, left half
ant_w, ant_h = 40.5, 20.5   # strip 40 x 20 plus margin
ant_t = 0.25                # strip + adhesive thickness
feed_t = 1.6                # the coax soldered onto the strip sticks out this far from the lid face

# --- holding the board (v5 left it loose: the lid pushed it and the lens tipped up)
cam_sq = 8.0          # camera holder: 8 x 8 mm square from 3.65 mm behind the lens top (Seeed model)
fit = 0.25            # clearance per side for everything that locates the board (cradle, side stops, front posts)
seat_wall = 1.2
seat_d = 5.0          # cradle depth from the front wall; the microSD card starts at 5.46
stack_front = 6.53    # front face of the Sense board above the camera, behind the lens top (Seeed model)
board_top_edge_in = 0.51  # the sensor board's side edges near its top sit this far inside the XIAO's (Seeed model)
ant_x0 = 2.0                # left edge of the strip (x)
ant_margin = 0.5            # clear lid face above and below it, inside the lip ring

# --- lid
lip_wall = 1.2
snap_r = 0.5      # snap ridge on the lid lip / groove in the body; set 0 for friction only
snap_in = 0.3     # snap interference
notch_w = 10.0    # fingernail notch to pry the lid off
label = "kukucs"  # engraved on the outside of the lid ("" = none)
label_size = 11.0  # font size (9 in v5-v6; bigger strokes also print better with a 0.6 nozzle)
label_depth = 0.6 # engraving depth (lid plate is 1.6)
label_font = "/usr/share/fonts/liberation-sans-fonts/LiberationSans-Bold.ttf"  # any .ttf with these letters

# ============================================================
# DERIVED LAYOUT
# ============================================================
pad_h = 0.3                      # floor pads under the board's USB-end edge lift it off the floor
raise_ = usb_out + 0.2           # the board goes in from the back raised by this, then drops so USB-C seats in its slot
div_t = 1.2                      # wall between the battery and the board
div_y = 12.0                     # ...front part only; the back stays open for wires
stop_y = 13.5                    # side stops reach back to the XIAO PCB edges (y 12.7..13.9)
right_gap = 3.0                  # room right of the board for the antenna cable and button wires

lw = tol + bat_l + bat_wire_end   # left half (battery) width
Xb = lw + div_t + tol            # board's left edge
X0 = Xb + mz_max                 # case x of model z = 0 (x grows as model z falls)
Z0 = pcb_edge_x + pad_h          # case z of model x = 0 (z grows as model x falls)
board_top_z = Z0 - top_x         # top edge of the board stack
iw = Xb + board_w + right_gap    # cavity width
bat_top = tol + bat_h
ih = max(board_top_z + raise_ + tol,
         bat_top + tol + ledge_h + dr_zplay + btn_t + sw_h + flange,   # button drawer above the cell
         ant_h + 2 * (tol + lip_wall + ant_margin))   # cavity height: also tall enough for the antenna strip
id = max(stack_d + 2.5, tol + bat_t + feed_t + 0.2)   # cavity depth: wires behind the board, antenna behind the cell
lip = min(id - stack_d - tol - 0.2, 2.0)              # lid lip depth, stops short of the board
xr = Xb + board_w                # board's right edge


def to_case(mx, my, mz):
    """Seeed model coords -> case coords: a 180 degree turn about the axis (1, 0, -1), then a shift."""
    return (X0 - mz, lens_top_y - my, Z0 - mx)


lens_x, _, lens_z = to_case(lens_c[0], 0, lens_c[1])
usb_x, usb_y, _ = to_case(0, usb_c[0], usb_c[1])
sd_x0, sd_x1 = X0 - card_z[1], X0 - card_z[0]
sd_y0, sd_y1 = lens_top_y - card_y[1], lens_top_y - card_y[0]
card_out = Z0 - card_x_max       # (negative) case z of the card's end
boot_x, _, boot_z = to_case(btn_boot[0], 0, btn_boot[1])
reset_x, _, reset_z = to_case(btn_reset[0], 0, btn_reset[1])

p0 = btn_pcb / 2 + dr_tol                        # half slot width for the button PCB
dr_x = btn_cx                                    # drawer centre x
dr_y1 = stack_d + 0.2                            # drawer back end (as in v5): the button wires pass behind it
dr_y0 = dr_y1 - 2 * p0                           # button PCB front edge when pushed in
pcb_z0 = ih - flange - sw_h - btn_t - dr_zplay   # button PCB bottom face
btn_x, btn_y = dr_x + sw_off[0], dr_y1 - p0 + sw_off[1]   # switch / cap position
wire_z = (9.3, 12.3)                             # wire corridor behind the board: antenna coax + battery wires
ant_z0 = tol + lip_wall + ant_margin             # bottom edge of the antenna strip (z)

assert sd_y0 > pin_tube_len, "pin guide tubes would hit the microSD card"
for t in (rail_t, ledge, ledge_h, seat_wall, div_t, lip_wall, (pin_tube_od - pin_d) / 2):
    assert t >= 2 * nozzle - 1e-9, "a wall is thinner than two lines of the nozzle"
assert dr_y0 - rail_t > 0, "button drawer does not fit front-to-back"
assert dr_x - p0 - rail_t > kc_block[0], "button drawer runs into the keychain block"
assert dr_x + p0 + rail_t < lw, "button drawer runs into the divider"
assert pcb_z0 - ledge_h >= bat_top + tol - 1e-9, "button drawer sits on the battery"
assert ih - kc_block[2] > bat_top, "keychain block sits on the battery"


def box(x0, y0, z0, x1, y1, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(r, h, pnt, axis):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, h, cq.Vector(*pnt), cq.Vector(*axis)))


def rrect(w, l, r, z0, h, cx, cy):
    """Rounded-rectangle prism with its bottom at z0."""
    return (cq.Workplane("XY").workplane(offset=z0).center(cx, cy).rect(w, l).extrude(h)
            .edges("|Z").fillet(r))


# ============================================================
# BODY
# ============================================================
body = (box(-wall, -wall, -wall, iw + wall, id, ih + wall).edges("|Y").fillet(corner_r)
        .cut(box(0, 0, 0, iw, id + 1, ih)))

# wall between the battery and the board (front part only)
body = body.union(box(lw, 0, 0, lw + div_t, div_y, ih))

# floor pads under the PCB's USB-end edge; the USB-C slot and the lid tab hold the board in place
for px in (Xb + 0.5, Xb + board_w - 3.5):
    body = body.union(box(px, 12.9, -0.1, px + 3.0, 13.9, pad_h - 0.02))   # 0.02 under the PCB edge: coplanar faces confuse the fit check

# shutter button drawer: two rails with ledges + a front stop, open at the back; all start at the front wall,
# otherwise their front ends hang in mid-air when the body prints front-face down
for sx in (-1, 1):
    wall_x = dr_x + sx * p0
    body = body.union(box(min(wall_x, wall_x + sx * rail_t), 0, pcb_z0 - ledge_h,
                          max(wall_x, wall_x + sx * rail_t), dr_y1, ih))
    body = body.union(box(min(wall_x, wall_x - sx * ledge), 0, pcb_z0 - ledge_h,
                          max(wall_x, wall_x - sx * ledge), dr_y1 - wire_slot, pcb_z0))   # open at the back end for the wires
body = body.union(box(dr_x - p0, 0, pcb_z0 - ledge_h, dr_x + p0, dr_y0, ih))
# stop bumps on the rails' inner faces just behind the seated PCB: square face towards the PCB, ramp towards the open back
for sx in (-1, 1):
    wall_x = dr_x + sx * p0
    y0 = dr_y0 + btn_pcb + 0.05
    pts = [(wall_x + sx * 0.01, y0), (wall_x - sx * snap, y0), (wall_x - sx * snap, y0 + 0.3), (wall_x + sx * 0.01, dr_y1)]
    body = body.union(cq.Workplane("XY").workplane(offset=pcb_z0 - 0.3).polyline(pts).close().extrude(btn_t + 0.6))

# no cradle: the pouch lies against the front wall; thin stops behind its edges keep it from tipping back (open frame, no squeeze)
yb = tol + bat_t + bat_gap
body = body.union(box(0, yb, 2.0, bat_stop_reach, yb + bat_stop_t, bat_top - 3.0))                       # left wall
body = body.union(box(3.0, yb, -0.1, tol + bat_l - 4.0, yb + bat_stop_t, bat_stop_reach))                # floor
for sx in (-1, 1):                                                                                       # under the drawer rails
    wall_x = dr_x + sx * p0
    body = body.union(box(min(wall_x, wall_x + sx * rail_t), yb, pcb_z0 - ledge_h - bat_stop_reach,
                          max(wall_x, wall_x + sx * rail_t), yb + bat_stop_t, pcb_z0 - ledge_h + 0.01))

# pin guide tube behind the BOOT hole
body = body.union(cyl(pin_tube_od / 2, pin_tube_len, (boot_x, 0, boot_z), (0, 1, 0)))

# camera cradle: two walls beside the lens holder, open at the top because the board drops in from above
for sx in (-1, 1):
    inner = lens_x + sx * (cam_sq / 2 + fit)
    z0 = -0.1 if sx < 0 else reset_z + pin_d / 2 + 2 * nozzle   # the RESET pin hole runs through the right wall's foot
    body = body.union(box(min(inner, inner + sx * seat_wall), 0, z0,
                          max(inner, inner + sx * seat_wall), seat_d, lens_z + cam_sq / 2))
# two front posts near the top of the board: the lens bears at the bottom, the lid pushes in the middle, these stop the tipping
for px in (Xb + 1.5, xr - 3.5):
    body = body.union(box(px, -0.1, 17.0, px + 2.0, stack_front - fit, 20.5))
# side stops at the XIAO PCB edges (below the antenna cable)
for z0 in (9.0, 13.0):
    body = body.union(box(lw, 0, z0, Xb - fit, stop_y, z0 + 2.5))
    body = body.union(box(xr + fit, 0, z0, iw + 0.1, stop_y, z0 + 2.5))

# top side stops: the sensor board's edges sit further in than the XIAO's, and end in front of the antenna cable
for x0, x1 in ((lw, Xb + board_top_edge_in - fit), (xr - board_top_edge_in + fit, iw + 0.1)):
    body = body.union(box(x0, 0, 16.5, x1, 9.5, 19.0))

# solid corner block for the keychain tunnel (top-left, against the front wall)
body = body.union(box(0, 0, ih - kc_block[2], kc_block[0], kc_block[1], ih))

# --- cuts
# lens: 45-degree outer chamfer so the frame doesn't vignette
body = body.cut(cq.Workplane("XY").add(cq.Solid.makeCone(lens_d / 2 + wall, lens_d / 2, wall + 0.02,
                                                        cq.Vector(lens_x, -wall - 0.01, lens_z), cq.Vector(0, 1, 0))))
# USB-C: rounded slot through the floor, metal mouth sits just inside the outer surface
body = body.cut(cq.Workplane("XY").workplane(offset=-wall - 1).center(usb_x, usb_y)
                .slot2D(usb_hole[0], usb_hole[1], 0).extrude(wall + 2))
# shallow recess in the floor for the camera holder overhang
cam_in = cam_x_max - pcb_edge_x - pad_h + tol
body = body.cut(box(X0 - cam_z[1] - tol, -0.01, -cam_in, X0 - cam_z[0] + tol, lens_top_y - cam_y_min + tol, 0.01))
# microSD slot through the floor: the card pokes out of it (the slot also lets you pull the card)
body = body.cut(box(sd_x0 - tol, sd_y0 - tol, -wall - 1, sd_x1 + tol, sd_y1 + tol, 1))
# BOOT / RESET pin holes through the front wall and tubes
for px, pz in ((boot_x, boot_z), (reset_x, reset_z)):
    body = body.cut(cyl(pin_d / 2, wall + pin_tube_len + 1, (px, -wall - 0.5, pz), (0, 1, 0)))
# keychain tunnel at 45 degrees through the top-left corner
kc_dir = (-(2 ** -0.5), 0, -(2 ** -0.5))
kc_mid = (-wall + kc_inset / 2, kc_block[1] / 2, ih + wall - kc_inset / 2)
body = body.cut(cyl(kc_d / 2, 30, tuple(m - 15 * d for m, d in zip(kc_mid, kc_dir)), kc_dir))
# shutter cap hole (rounded rectangle)
body = body.cut(rrect(cap_w + 2 * tol, cap_l + 2 * tol, cap_r + tol, ih - 1, wall + 2, btn_x, btn_y))
# snap grooves in the top and bottom walls, where the lid lip sits
snap_y = id - lip / 2
if snap_r > 0:
    for gz in (0.0, ih):
        body = body.cut(cyl(snap_r, iw, (0, snap_y, gz), (1, 0, 0)))
# fingernail notch at the back edge of the bottom wall
body = body.cut(box(iw / 2 - notch_w / 2, id - 1.0, -wall - 1, iw / 2 + notch_w / 2, id + 1, 0.01))

# ============================================================
# LID
# ============================================================
lid = box(-wall, id, -wall, iw + wall, id + wall, ih + wall).edges("|Y").fillet(corner_r)
ring = (box(tol, id - lip, tol, iw - tol, id, ih - tol)
        .cut(box(tol + lip_wall, id - lip - 1, tol + lip_wall, iw - tol - lip_wall, id + 1, ih - tol - lip_wall)))
lid = lid.union(ring)
# snap ridges on the lip's top and bottom faces, reaching snap_in into the wall grooves
if snap_r > 0:
    for rz in (-snap_in + snap_r, ih + snap_in - snap_r):
        lid = lid.union(cyl(snap_r, iw - 2 * tol - 4, (tol + 2, snap_y, rz), (1, 0, 0)))
# two ribs press the board against the barrel/front wall; they sit at the board's edges (the centre stays free for
# the battery pads), above the D1/GND pins and below the antenna cable
for rx in (Xb + 1.5, xr - 6.5):   # above the wire corridor, and left of the coax coming down the right side
    lid = lid.union(box(rx, stack_d + 0.1, wire_z[1] + 0.7, rx + 2.0, id, 17.0))
# tab above the board's top edge: stops the board lifting out of its USB-C slot (it is only raised during assembly)
lid = lid.union(box(xr - 2.2, 9.0, board_top_z + 0.1, xr, id, ih - 0.1))   # the coax leaves the u.FL rightwards, below it
# second tab at the left, otherwise that side can lift
lid = lid.union(box(Xb + 2.0, 9.0, board_top_z + 0.1, Xb + 4.2, id, ih - 0.1))
# the left half of the lid face stays clear for the antenna strip (ant_x0, ant_z0, ant_w, ant_h): no battery rib
# (the battery has under 1 mm of slack front to back) and no button tab (friction ribs in the drawer instead)

# engraved name on the outside of the lid, reading correctly when seen from behind
if label:
    back = cq.Plane(origin=(iw / 2, id + wall, ih / 2), xDir=(-1, 0, 0), normal=(0, 1, 0))
    lid = lid.cut(cq.Workplane(back).text(label, label_size, -label_depth, combine=False, fontPath=label_font,
                                          halign="center", valign="center"))

# ============================================================
# CAP (printed flange-down): rounded-rectangle plunger with a flange under the top wall
# ============================================================
cap = (rrect(cap_w + 2 * flange_extra, cap_l + 2 * flange_extra, cap_r + flange_extra, 0, flange, 0, 0)
       .union(rrect(cap_w, cap_l, cap_r, 0, flange + wall + cap_out, 0, 0)))

# ============================================================
# EXPORT
# ============================================================
if __name__ == "__main__":
    opts = dict(tolerance=0.01, angularTolerance=0.1)
    cq.exporters.export(body.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 0, wall)), "body.stl", **opts)
    cq.exporters.export(lid.rotate((0, 0, 0), (1, 0, 0), -90).translate((0, 0, id + wall)), "lid.stl", **opts)
    cq.exporters.export(cap, "cap.stl", **opts)
    asm = cq.Assembly().add(body, name="body").add(lid, name="lid").add(
        cap.translate((btn_x, btn_y, ih - flange)), name="cap")
    asm.save("case_assembled.step")
    print(f"outside: {iw + 2 * wall:.1f} x {ih + 2 * wall:.1f} x {id + 2 * wall:.1f} mm")
    print(f"lens ({lens_x:.2f}, {lens_z:.2f})  usb ({usb_x:.2f}, {usb_y:.2f})  card pokes out {-card_out - wall:.2f} past the outer floor")
    print(f"BOOT ({boot_x:.2f}, {boot_z:.2f})  RESET ({reset_x:.2f}, {reset_z:.2f})  button ({btn_x:.2f}, {btn_y:.2f})")
