# Breadboard wiring view of the Thwack circuit (same style as a5/breadboard.py).
# Top rails = Arduino 5V logic power. Bottom rails = 12V adapter power for the LED strip.
# GND rails jumpered together. The Uno is powered by USB from the laptop (needed for sound).
# The HC-SR04, MPU-6500 and RGB LED sit off the board on female-to-male jumpers (mounted on the box).
#   HC-SR04: VCC 5V, Trig D7, Echo D8, GND
#   MPU-6500 (board labeled MPU-9250/6500/9255): VCC 3.3V, GND, SCL A5, SDA A4
#   RGB LED (common cathode): R D5, G D6, B D10, each through 220 ohm; common leg -> GND
#   IRLZ44N: D9 -> 220 ohm -> Gate, 10k Gate -> GND, Source -> GND, Drain -> strip (-), strip (+) -> 12V
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle

fig, ax = plt.subplots(figsize=(16, 11.5)); ax.set_aspect('equal'); ax.axis('off')
HALO = [pe.withStroke(linewidth=6, foreground='white')]

def wire(pts, c, lw=3.2, ends=True):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, solid_capstyle='round', zorder=4, path_effects=HALO)
    if ends:
        for (x, y) in (pts[0], pts[-1]):
            ax.plot(x, y, 'o', ms=5, color='#222', zorder=5)
def t(x, y, s, **kw): ax.text(x, y, s, **{'fontsize': 9.5, 'zorder': 9, **kw})
def resistor_h(x0, x1, y, bands, label, ly):
    ax.plot([x0, x1], [y, y], color='#888', lw=1.6, zorder=6)
    m = (x0 + x1) / 2
    ax.add_patch(Rectangle((m - 0.45, y - 0.13), 0.9, 0.26, fc='#d8b47a', ec='#8a6d3b', zorder=7))
    for k, c in enumerate(bands):
        ax.add_patch(Rectangle((m - 0.3 + k * 0.2, y - 0.13), 0.07, 0.26, fc=c, zorder=8))
    for x in (x0, x1): ax.plot(x, y, 'o', ms=4, color='#666', zorder=7)
    t(m, ly, label, ha='center', fontsize=9, weight='bold')
def resistor_v(x, y0, y1, bands, label=None, lx=None):
    ax.plot([x, x], [y0, y1], color='#888', lw=1.6, zorder=6)
    m = (y0 + y1) / 2
    ax.add_patch(Rectangle((x - 0.13, m - 0.3), 0.26, 0.6, fc='#d8b47a', ec='#8a6d3b', zorder=7))
    for k, c in enumerate(bands):
        ax.add_patch(Rectangle((x - 0.13, m + 0.18 - k * 0.15), 0.26, 0.06, fc=c, zorder=8))
    for y in (y0, y1): ax.plot(x, y, 'o', ms=4, color='#666', zorder=7)
    if label: t(lx if lx is not None else x - 0.25, m - 0.1, label, ha='right', fontsize=9, weight='bold')
def upright_module(x0, x1, y, fc, label, pins, label_y):
    """A module standing upright in one row (seen from above it's a thin board)."""
    ax.add_patch(Rectangle((x0 - 0.3, y - 0.12), (x1 - x0) + 0.6, 0.24, fc=fc, ec='#111', zorder=6))
    for i, p in enumerate(pins):
        x = x0 + 0.5 * i
        ax.plot(x, y, 'o', ms=4, color='#ccc', zorder=7)
        t(x, y - 0.38, p, ha='center', fontsize=7, weight='bold', color='#333')
    t((x0 + x1) / 2, label_y, label, ha='center', va='center', fontsize=9, weight='bold')

R220 = ('#c0392b', '#c0392b', '#6e3b1f')      # red red brown
R10K = ('#6e3b1f', '#111', '#e67e22')         # brown black orange
RED, BLK, PUR = '#c0392b', '#222', '#8e44ad'
TRIG, ECHO = '#d4ac0d', '#e67e22'
SCL, SDA = '#16a085', '#2471a3'
D9C, D5C, D6C, D10C = '#1e8449', '#ec7063', '#58d68d', '#5dade2'

# ---------------------------------------------------------------- breadboard ----
ax.add_patch(Rectangle((6.6, 2.15), 15.4, 8.95, fc='#f4f1ea', ec='#bbb', lw=1.5, zorder=0))
cols = [7.0 + 0.5 * i for i in range(30)]
rail_rows = (10.6, 10.1, 3.0, 2.5)
term_rows = (9.2, 8.7, 8.2, 7.7, 7.2, 5.9, 5.4, 4.9, 4.4, 3.9)
for x in cols:
    for y in rail_rows + term_rows:
        ax.plot(x, y, 's', ms=3.2, color='#a8a8a8', zorder=1)
ax.add_patch(Rectangle((6.8, 6.15), 15.0, 0.8, fc='#e8e4da', ec='none', zorder=1))
ax.plot([6.8, 21.8], [10.85, 10.85], color=RED, lw=1.4, zorder=1)
ax.plot([6.8, 21.8], [9.85, 9.85], color='#2471a3', lw=1.4, zorder=1)
ax.plot([6.8, 21.8], [3.25, 3.25], color='#2471a3', lw=1.4, zorder=1)
ax.plot([6.8, 21.8], [2.25, 2.25], color=RED, lw=1.4, zorder=1)
t(22.15, 10.5, '+5 V  (Arduino, logic)', color=RED, weight='bold')
t(22.15, 10.0, 'GND', color='#2471a3', weight='bold')
t(6.45, 2.9, 'GND', ha='right', color='#2471a3', weight='bold')
t(6.45, 2.4, '+12 V', ha='right', color=PUR, weight='bold')
for lab, y in zip('abcdefghij', term_rows):
    t(6.75, y - 0.1, lab, ha='right', color='#999', fontsize=7.5)

# ---------------------------------------------------------------- Arduino -------
ax.add_patch(FancyBboxPatch((0.2, 2.6), 4.3, 8.0, boxstyle='round,pad=0.1', fc='#1b6ca8', ec='#0d3b5e', lw=2, zorder=2))
t(1.7, 6.1, 'Arduino\nUno', ha='center', color='white', fontsize=14, weight='bold')
t(1.7, 5.2, '(powered by USB\nfrom the laptop)', ha='center', color='#cfe3f5', fontsize=8.5)
# The Uno has three GND pins; the sensors each use their own.
ard = [('3.3V', 10.3), ('GND', 10.0), ('A5', 9.7), ('A4', 9.4), ('GND', 9.1), ('D8', 8.8), ('D7', 8.5),
       ('5V', 8.1), ('GND', 7.8), ('D9', 5.15), ('D5', 4.65), ('D6', 4.15), ('D10', 3.65)]
for n, y in ard:
    ax.add_patch(Rectangle((4.3, y - 0.11), 0.26, 0.22, fc='black', zorder=5))
    t(4.15, y - 0.09, n, ha='right', color='white', weight='bold', fontsize=8.5)
wire([(4.43, 8.1), (6.15, 8.1), (6.15, 10.6), (7.0, 10.6)], RED)    # 5V  -> +5V rail
wire([(4.43, 7.8), (6.4, 7.8), (6.4, 10.1), (7.0, 10.1)], BLK)      # GND -> GND rail

def fem(x, y):
    """Female end of a female-to-male jumper, pushed onto a module pin."""
    ax.add_patch(Rectangle((x - 0.09, y - 0.28), 0.18, 0.3, fc='#111', ec='#111', zorder=7))

def module_pins(x0, step, y, names, fs=6.5):
    xs = [x0 + step * i for i in range(len(names))]
    for x, n in zip(xs, names):
        ax.plot([x, x], [y, y + 0.22], color='#c9a227', lw=2, zorder=6)
        t(x, y + 0.32, n, ha='center', fontsize=fs, weight='bold', color='white')
    return xs

PIN_Y = 12.55   # bottom of the module pins (where the jumpers' female ends sit)
END_Y = PIN_Y - 0.28

# ---------------------------------------------------------------- MPU-6500 ------
# off the board, on 4 female-to-male jumpers straight to the Uno (VCC -> 3.3V!)
ax.add_patch(Rectangle((0.5, PIN_Y + 0.15), 3.7, 1.15, fc='#6c3483', ec='#111', zorder=6))
mx = module_pins(0.75, 0.35, PIN_Y, ['VCC', 'GND', 'SCL', 'SDA', 'EDA', 'ECL', 'AD0', 'INT', 'NCS', 'FSY'], fs=5.8)
t(2.35, PIN_Y + 0.95, 'MPU-6500 accelerometer', ha='center', fontsize=8.5, weight='bold', color='white')
V33 = '#c2185b'
for (x, lane, level, pin_y, c) in ((mx[0], 4.75, 11.3, 10.3, V33),   # VCC -> 3.3V
                                   (mx[1], 4.95, 11.5, 10.0, BLK),   # GND -> GND
                                   (mx[2], 5.15, 11.7, 9.7, SCL),    # SCL -> A5
                                   (mx[3], 5.35, 11.9, 9.4, SDA)):   # SDA -> A4
    fem(x, PIN_Y)
    wire([(x, END_Y), (x, level), (lane, level), (lane, pin_y), (4.43, pin_y)], c)
t(0.5, 11.05, 'VCC → 3.3 V (not 5 V!)', color=V33, weight='bold', fontsize=8.5)

# ---------------------------------------------------------------- HC-SR04 -------
# off the board (seen from the back, so the pins read GND Echo Trig VCC), on 4 jumpers
ax.add_patch(Rectangle((7.0, PIN_Y + 0.15), 2.5, 1.15, fc='#2e86c1', ec='#111', zorder=6))
for cx in (7.6, 8.9):
    ax.add_patch(Circle((cx, PIN_Y + 0.8), 0.36, fc='#d5d8dc', ec='#555', zorder=7))
hx = module_pins(7.5, 0.5, PIN_Y, ['GND', 'Echo', 'Trig', 'VCC'])
t(8.25, PIN_Y + 1.45, 'HC-SR04 ultrasonic (back view)', ha='center', fontsize=8.5, weight='bold')
for (x, lane, level, pin_y, c) in ((hx[0], 5.55, 11.9, 9.1, BLK),    # GND  -> GND
                                   (hx[1], 5.75, 11.6, 8.8, ECHO),   # Echo -> D8
                                   (hx[2], 5.95, 11.3, 8.5, TRIG)):  # Trig -> D7
    fem(x, PIN_Y)
    wire([(x, END_Y), (x, level), (lane, level), (lane, pin_y), (4.43, pin_y)], c)
fem(hx[3], PIN_Y)
wire([(hx[3], END_Y), (hx[3], 10.6)], RED)                            # VCC -> +5V rail

# ---------------------------------------------------------------- RGB LED -------
# off the board (it pokes up through the lid), on 4 jumpers. Order R, C (long leg), G, B.
lx = [15.5, 16.0, 16.5, 17.0]
ax.add_patch(Circle((16.25, 13.25), 0.45, fc='#eef3ff', ec='#888', lw=1.2, zorder=7))
for dx, c in ((-0.16, '#e74c3c'), (0.0, '#2ecc71'), (0.16, '#3498db')):
    ax.add_patch(Circle((16.25 + dx, 13.25), 0.08, fc=c, zorder=8))
for x in lx:
    ax.plot([x, x], [PIN_Y, 12.9], color='#999', lw=1.5, zorder=6)
    fem(x, PIN_Y)
for x, n in zip(lx, 'RCGB'):
    t(x + 0.12, PIN_Y - 0.55, n, fontsize=7.5, weight='bold', color='#333')
t(17.45, 13.15, 'RGB LED\n(long leg = C)', fontsize=8.5, weight='bold')
wire([(15.5, END_Y), (15.5, 9.2)], D5C)    # R -> row a, col 15.5
wire([(16.0, END_Y), (16.0, 10.1)], BLK)   # C -> GND rail
wire([(16.5, END_Y), (16.5, 9.2)], D6C)    # G -> row a, col 16.5
wire([(17.0, END_Y), (17.0, 9.2)], D10C)   # B -> row a, col 17.0
# 220 ohm resistors stay on the board, bridging the center gap from row e (top) to row f (bottom)
for x in (15.5, 16.5, 17.0):
    resistor_v(x, 7.2, 5.9, R220)
t(15.3, 6.45, '220 Ω ×3', ha='right', fontsize=8.5, weight='bold')
wire([(4.43, 4.65), (15.5, 4.65), (15.5, 4.9)], D5C)              # D5 -> red
wire([(4.43, 4.15), (16.5, 4.15), (16.5, 4.4)], D6C)              # D6 -> green
wire([(4.43, 3.65), (17.0, 3.65), (17.0, 3.9)], D10C)             # D10 -> blue
t(7.2, 4.75, 'D5 → R', color='#c0392b', weight='bold', fontsize=8.5)
t(7.2, 4.25, 'D6 → G', color='#1e8449', weight='bold', fontsize=8.5)
t(7.2, 3.75, 'D10 → B', color='#1f618d', weight='bold', fontsize=8.5)

t(6.8, 1.2, 'Black ends = female-to-male jumpers pushed onto the module pins.\nSensors and RGB LED mount on the box; resistors and MOSFET stay on the breadboard.',
  fontsize=9, color='#444', va='center')

# ---------------------------------------------------------------- IRLZ44N -------
# legs in row f: Gate 19.0, Drain 19.5, Source 20.0 (text side facing you); body over the gap
ax.add_patch(Rectangle((18.7, 6.85), 1.6, 0.22, fc='#b8bcc2', ec='#777', zorder=6))
ax.add_patch(Circle((19.5, 6.96), 0.07, fc='#f4f1ea', zorder=7))
ax.add_patch(Rectangle((18.7, 6.05), 1.6, 0.8, fc='#222', ec='#111', zorder=6))
t(19.5, 6.6, 'IRLZ44N', ha='center', color='white', fontsize=7.5, weight='bold')
for x, lab in ((19.0, 'G'), (19.5, 'D'), (20.0, 'S')):
    ax.plot([x, x], [5.9, 6.05], color='#bbb', lw=3, zorder=6)
    t(x, 6.22, lab, ha='center', color='#ddd', fontsize=7.5, weight='bold')
    ax.plot(x, 5.9, 'o', ms=4, color='#666', zorder=7)
# D9 -> column 17.5 (row g); R1 220 ohm in row h from 17.5 to the Gate column 19.0
wire([(4.43, 5.15), (17.5, 5.15), (17.5, 5.4)], D9C)
t(7.2, 5.25, 'D9 (PWM) → R1 → Gate', color=D9C, weight='bold', fontsize=8.5)
resistor_h(17.5, 19.0, 4.9, R220, '', 4.45)
t(18.25, 5.12, 'R1 220 Ω', ha='center', fontsize=8, weight='bold')
# R2 10k pulldown from the Gate column (row j) into the bottom GND rail
resistor_v(18.95, 3.9, 3.0, R10K)
ax.plot([19.0, 18.95], [3.9, 3.9], color='#888', lw=1.6, zorder=6)
t(18.7, 3.35, 'R2 10 kΩ', ha='right', fontsize=8, weight='bold')
# Source -> GND rail
wire([(20.0, 3.9), (20.0, 3.0)], BLK)

# ---------------------------------------------------------------- 12V LED strip -
ax.add_patch(Rectangle((18.8, 0.45), 2.5, 0.6, fc='#fafafa', ec='#999', lw=1.5, zorder=3))
for k in range(4):
    ax.add_patch(Rectangle((19.7 + k * 0.4, 0.6), 0.24, 0.3, fc='#ffffff', ec='#c9a227', zorder=4))
t(20.05, -0.2, '12 V white LED strip', ha='center', fontsize=10.5, weight='bold')
t(19.0, 1.25, '−', ha='center', fontsize=12, weight='bold', color='#222')
t(20.75, 1.25, '+', ha='center', fontsize=12, weight='bold', color=RED)
# Drain (row i) -> strip (-), routed between holes
wire([(19.5, 4.4), (19.5, 4.15), (19.25, 4.15), (19.25, 1.05)], '#555')
# strip (+) -> +12V rail
wire([(20.5, 1.05), (20.5, 2.5)], PUR)

# ---------------------------------------------------------------- 12V adapter ---
ax.add_patch(FancyBboxPatch((22.6, -0.2), 2.2, 2.0, boxstyle='round,pad=0.05', fc='#333', ec='#111', lw=2, zorder=3))
t(23.7, 0.8, '12 V\nadapter\n(LED strip\npower only)', ha='center', va='center', color='white', fontsize=8, weight='bold')
wire([(22.6, 0.4), (21.5, 0.4), (21.5, 2.5)], PUR)               # + -> +12V rail
wire([(22.6, 1.3), (22.25, 1.3), (22.25, 3.0), (21.5, 3.0)], BLK)  # - -> GND rail

# ---------------------------------------------------------------- common ground -
wire([(21.0, 10.1), (21.0, 3.0)], BLK)
t(22.15, 7.6, 'GND rails\njumpered\n(common\nground)', fontsize=8, color='#444')

ax.set_xlim(-0.2, 25.2); ax.set_ylim(-0.6, 14.0)
plt.tight_layout(); plt.savefig('thwack_breadboard.png', dpi=150, facecolor='white')
print('saved')
