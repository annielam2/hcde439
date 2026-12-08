# Thwack schematic with standard symbols (same style as a5/schematic.py).
# Inputs: HC-SR04 ultrasonic (D7 trig / D8 echo), MPU-6500 accelerometer over I2C (A4/A5, 3.3V).
# Outputs: RGB LED (D5/D6/D10 through 220 ohm, common cathode), 12V white LED strip switched by
# an IRLZ44N MOSFET on D9, and the laptop (USB serial -> Chrome + p5.js plays the drum sounds).
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle, FancyArrowPatch
fig, ax = plt.subplots(figsize=(15, 11)); ax.set_aspect('equal'); ax.axis('off')
K = dict(color='black', lw=2)

def line(*pts, **kw): xs, ys = zip(*pts); ax.plot(xs, ys, **{**K, **kw})
def dot(x, y, c='k'): ax.plot(x, y, 'o', color=c, ms=7, zorder=5)
def box(x0, y0, w, h, title, fs=11.5):
    ax.add_patch(Rectangle((x0, y0), w, h, fill=False, lw=2))
    ax.text(x0 + w/2, y0 + h/2, title, ha='center', va='center', fontsize=fs, weight='bold')
def t(x, y, s, **kw): ax.text(x, y, s, **{'fontsize': 9.5, **kw})
def hres(x0, x1, y, label, dy=0.35):
    n = 7; xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    ys = [y] + [y + (0.17 if i % 2 else -0.17) for i in range(1, n)] + [y]
    line(*zip(xs, ys)); t((x0 + x1) / 2, y + dy, label, ha='center', fontsize=8.5)
def vres(x, y0, y1, label, w=0.2):
    n = 7; ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    xs = [x] + [x + (w if i % 2 else -w) for i in range(1, n)] + [x]
    line(*zip(xs, ys)); t(x - 0.35, (y0 + y1) / 2, label, ha='right', va='center')
def led(x, ytop, h=0.6, label=None):
    yb = ytop - h
    ax.add_patch(Polygon([(x - 0.25, ytop), (x + 0.25, ytop), (x, yb)], closed=True, fill=False, lw=2))
    line((x - 0.25, yb), (x + 0.25, yb))
    for dy in (0.1, 0.3):
        ax.add_patch(FancyArrowPatch((x + 0.3, ytop - dy - 0.05), (x + 0.65, ytop - dy + 0.12),
                                     arrowstyle='-|>', mutation_scale=8, lw=1.2, color='black'))
    if label: t(x - 0.35, ytop - h / 2, label, ha='right', va='center', fontsize=9, weight='bold')
    return yb
def nmos(xg, y):
    xp = xg + 0.55; xc = xp + 0.25; xd = xc + 0.7
    line((xg, y), (xp, y)); line((xp, y - 0.55), (xp, y + 0.55))
    for yc in (0.5, 0.0, -0.5): line((xc, y + yc - 0.17), (xc, y + yc + 0.17))
    line((xc, y + 0.5), (xd, y + 0.5)); line((xd, y + 0.5), (xd, y + 1.2))
    line((xc, y - 0.5), (xd, y - 0.5)); line((xd, y - 0.5), (xd, y - 1.2))
    line((xd, y), (xd, y - 0.5))
    ax.add_patch(FancyArrowPatch((xd, y), (xc + 0.02, y), arrowstyle='-|>', mutation_scale=13, lw=2, color='black'))
    return (xd, y + 1.2), (xd, y - 1.2)
def dcsource(x, yc, r=0.55):
    ax.add_patch(Circle((x, yc), r, fill=False, lw=2))
    t(x, yc + 0.18, '+', ha='center', va='center', fontsize=13, weight='bold')
    t(x, yc - 0.25, '−', ha='center', va='center', fontsize=13, weight='bold')
def ground(x, y):
    line((x, y), (x, y - 0.3))
    for k, w in enumerate((0.35, 0.22, 0.09)):
        line((x - w, y - 0.3 - k * 0.12), (x + w, y - 0.3 - k * 0.12))

PUR, RED, MAG = '#8e44ad', '#c0392b', '#c2185b'

# ---------------------------------------------------------------- rails ----
line((0.3, 13.2), (12.6, 13.2), color=RED)
t(0.3, 13.45, '+5 V logic rail  (Arduino 5V pin)', color=RED, weight='bold')
line((15.2, 12.2), (19.6, 12.2), color=PUR)
t(15.2, 12.45, '+12 V load rail  (LED strip only)', color=PUR, weight='bold')
line((0.3, 0), (19.6, 0))
t(0.3, -0.55, 'GND rail  —  Arduino GND and the 12V adapter’s − are tied together (common ground)', weight='bold')

# ------------------------------------------------------------ HC-SR04 -----
box(1.0, 8.0, 2.8, 2.6, 'HC-SR04\nultrasonic\n(input)', fs=11)
line((2.4, 10.6), (2.4, 13.2)); dot(2.4, 13.2, RED); t(2.55, 10.8, 'VCC')
line((1.0, 8.6), (0.5, 8.6), (0.5, 0)); dot(0.5, 0); t(0.55, 8.75, 'GND', fontsize=8.5)
line((3.8, 9.2), (5.6, 9.2)); t(3.9, 9.35, 'Trig ← D7', fontsize=9)
line((3.8, 8.6), (5.6, 8.6)); t(3.9, 8.2, 'Echo → D8', fontsize=9)

# ------------------------------------------------------------ MPU-6500 ----
box(1.0, 2.4, 2.8, 2.8, 'MPU-6500\naccelerometer\n(input, I²C\naddr 0x68)', fs=10.5)
line((2.4, 5.2), (2.4, 6.2), (5.6, 6.2), color=MAG); t(2.55, 5.35, 'VCC', fontsize=9)
t(3.0, 6.35, '3.3 V (not 5 V)', color=MAG, fontsize=9, weight='bold')
line((2.4, 2.4), (2.4, 0)); dot(2.4, 0); t(2.55, 2.0, 'GND', fontsize=9)
line((3.8, 4.6), (5.6, 4.6)); t(3.9, 4.75, 'SDA ↔ A4', fontsize=9)
line((3.8, 4.0), (5.6, 4.0)); t(3.9, 3.6, 'SCL ← A5', fontsize=9)

# ------------------------------------------------------------- Arduino ----
box(5.6, 3.6, 4.0, 6.0, 'Arduino Uno\n(Elegoo R3)')
line((7.6, 9.6), (7.6, 13.2)); dot(7.6, 13.2, RED); t(7.75, 9.8, '5V')
line((7.6, 3.6), (7.6, 0)); dot(7.6, 0); t(7.75, 3.15, 'GND')
for name, y in (('D7', 9.2), ('D8', 8.6), ('3.3V', 6.2), ('A4', 4.6), ('A5', 4.0)):
    t(5.7, y - 0.12, name, fontsize=9)
for name, y in (('D10', 9.0), ('D6', 8.4), ('D5', 7.8), ('D9', 4.2)):
    t(9.5, y - 0.12, name, ha='right', fontsize=9)

# -------------------------------------------------------------- Laptop ----
box(8.6, 10.3, 3.8, 2.1, 'Laptop: Chrome + p5.js\n(Web Serial)\nplays drum / crash sounds\n(output: sound)', fs=9.5)
line((9.1, 9.6), (9.1, 10.3), lw=3, color='#2471a3')
t(9.25, 9.85, 'USB: power + serial\n"DRUM" / "CRASH"', fontsize=8, color='#2471a3', va='center')

# ------------------------------------------------------------- RGB LED ----
# D5 -> red (x 12), D6 -> green (x 13), D10 -> blue (x 14); common cathode to ground
for name, y, x in (('R', 7.8, 12.0), ('G', 8.4, 13.0), ('B', 9.0, 14.0)):
    hres(9.6, 11.0, y, '220 Ω ×3' if name == 'B' else '')
    line((11.0, y), (x, y))
    yb = led(x, y, label=name)
    line((x, yb), (x, 6.6))
line((12.0, 6.6), (14.0, 6.6)); ground(13.0, 6.6)
t(14.3, 7.4, 'RGB LED\n(common cathode)\noutput: color\nper hit', fontsize=9, weight='bold')

# ------------------------------------- MOSFET switching the 12V strip ----
hres(9.6, 11.0, 4.2, 'R1  220 Ω')
line((11.0, 4.2), (12.0, 4.2)); dot(11.4, 4.2)
line((11.4, 4.2), (11.4, 3.4)); vres(11.4, 1.4, 3.4, 'R2\n10 kΩ'); line((11.4, 1.4), (11.4, 0)); dot(11.4, 0)
(dx, dy_), (sx, sy) = nmos(12.0, 4.2)
t(dx + 0.15, 4.2, 'IRLZ44N\nN-MOSFET', fontsize=9, weight='bold', va='center')
line((sx, sy), (sx, 0)); dot(sx, 0)
# drain -> strip (-); strip (+) -> +12V
line((dx, dy_), (dx, 5.9), (16.2, 5.9), (16.2, 7.0))
led(16.2, 7.6)
line((16.2, 7.6), (16.2, 12.2)); dot(16.2, 12.2, PUR)
t(16.55, 8.6, '12 V white\nLED strip\n(output:\nflash per hit)', fontsize=9, weight='bold')
# 12V adapter
dcsource(18.8, 6.0)
line((18.8, 6.55), (18.8, 12.2)); dot(18.8, 12.2, PUR)
line((18.8, 5.45), (18.8, 0)); dot(18.8, 0)
t(18.1, 6.0, '12 V\nadapter', ha='right', va='center', fontsize=9, weight='bold')

ax.set_xlim(0, 20); ax.set_ylim(-1.0, 14.0)
plt.tight_layout(); plt.savefig('thwack_schematic.png', dpi=150, facecolor='white')
print('saved')
