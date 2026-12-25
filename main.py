#!/usr/bin/env python3
"""Wordless family portrait: one human grandmother, every relative a robot.

Drawn from scratch with Pillow at 2x supersampling, then downscaled to the
required 1024x1024. No text, letters, numbers, logos or watermarks anywhere.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2  # supersample factor; all coordinates below are in 1024-space


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def rr(d, x0, y0, x1, y1, r, **kw):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), **kw)


def ell(d, x0, y0, x1, y1, **kw):
    d.ellipse(box(x0, y0, x1, y1), **kw)


def circ(d, cx, cy, r, **kw):
    ell(d, cx - r, cy - r, cx + r, cy + r, **kw)


def line(d, pts, fill, w):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=int(sc(w)),
           joint="curve")
    for x, y in pts:  # round caps / joints
        circ(d, x, y, w / 2, fill=fill)


def poly(d, pts, **kw):
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)


def heart(d, cx, cy, size, fill):
    pts = []
    for i in range(41):
        t = 2 * math.pi * i / 40
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * size / 16, cy - y * size / 16))
    poly(d, pts, fill=fill)


def arc(d, x0, y0, x1, y1, a0, a1, fill, w):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=int(sc(w)))


# ---------------------------------------------------------------- background
def draw_room(d):
    # warm wall with a soft vertical gradient
    for y in range(1024):
        t = y / 1024
        r = int(255 - 26 * t)
        g = int(226 - 52 * t)
        b = int(196 - 58 * t)
        d.line([(0, sc(y)), (sc(1024), sc(y))], fill=(r, g, b), width=S)
    # floor
    d.rectangle(box(0, 862, 1024, 1024), fill=(176, 118, 84))
    for x in range(-200, 1200, 170):
        line(d, [(x, 1024), (x + 120, 862)], (158, 102, 70), 5)
    line(d, [(0, 862), (1024, 862)], (150, 96, 64), 7)
    # round rug
    ell(d, 92, 884, 932, 1010, fill=(214, 92, 88))
    ell(d, 150, 902, 874, 994, fill=(232, 126, 112))
    ell(d, 228, 920, 796, 978, fill=(244, 164, 140))
    # picture frames on the wall (abstract blobs only, no letters)
    for (x0, y0, x1, y1, inner) in [(66, 84, 238, 238, (168, 205, 220)),
                                    (786, 84, 958, 238, (250, 205, 150))]:
        rr(d, x0, y0, x1, y1, 10, fill=(140, 92, 62))
        rr(d, x0 + 14, y0 + 14, x1 - 14, y1 - 14, 6, fill=inner)
    circ(d, 152, 140, 30, fill=(250, 190, 90))          # little sun
    poly(d, [(96, 210), (152, 150), (208, 210)], fill=(120, 170, 130))
    heart(d, 872, 158, 44, (224, 96, 104))
    # bunting across the top
    cols = [(224, 96, 104), (246, 178, 92), (110, 180, 170),
            (126, 156, 214), (238, 138, 170)]
    for i in range(9):
        x = 92 + i * 105
        sag = 26 * math.sin(math.pi * (i + 0.5) / 9)
        poly(d, [(x, 30 + sag), (x + 62, 34 + sag), (x + 31, 92 + sag)],
             fill=cols[i % len(cols)])
    # sofa behind everyone
    rr(d, 58, 560, 966, 920, 70, fill=(96, 140, 150))
    rr(d, 58, 560, 966, 700, 70, fill=(112, 158, 168))
    for x in (300, 512, 724):
        line(d, [(x, 585), (x, 905)], (84, 124, 134), 8)
    rr(d, 30, 660, 150, 930, 55, fill=(84, 124, 134))   # armrests
    rr(d, 874, 660, 994, 930, 55, fill=(84, 124, 134))
    circ(d, 90, 700, 16, fill=(66, 104, 114))
    circ(d, 934, 700, 16, fill=(66, 104, 114))


# ------------------------------------------------------------------- robots
def robot_arm(d, pts, metal, dark, w=34):
    line(d, pts, dark, w + 10)
    line(d, pts, metal, w)
    for x, y in pts[1:-1]:  # elbow / shoulder joints with a bolt
        circ(d, x, y, w * 0.62, fill=dark)
        circ(d, x, y, w * 0.30, fill=metal)
        circ(d, x, y, 5, fill=dark)


def claw(d, cx, cy, dark, spread=26, flip=1):
    for a in (-0.9, -0.3, 0.3, 0.9):
        ex = cx + flip * spread * math.cos(a)
        ey = cy + spread * math.sin(a)
        line(d, [(cx, cy), (ex, ey)], dark, 13)
        circ(d, ex, ey, 9, fill=dark)
    circ(d, cx, cy, 15, fill=dark)


def robot(d, cx, cy, w, h, metal, dark, accent, eye=(140, 240, 255),
          bow=False, cap=False, heart_eyes=False, mouth="smile",
          look=(0, 0)):
    """A clearly-mechanical relative: riveted head, antenna, dial ears."""
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    # antenna
    line(d, [(cx, y0 + 6), (cx, y0 - 52)], dark, 11)
    circ(d, cx, y0 - 66, 17, fill=accent)
    circ(d, cx - 6, y0 - 72, 6, fill=(255, 255, 255))
    # dial ears
    for ex in (x0 - 8, x1 + 8):
        circ(d, ex, cy, 26, fill=dark)
        circ(d, ex, cy, 16, fill=metal)
        circ(d, ex, cy, 6, fill=accent)
    # head shell
    rr(d, x0, y0, x1, y1, 46, fill=dark)
    rr(d, x0 + 9, y0 + 9, x1 - 9, y1 - 9, 40, fill=metal)
    # face screen
    fx0, fy0, fx1, fy1 = x0 + 30, y0 + 34, x1 - 30, y1 - 30
    rr(d, fx0, fy0, fx1, fy1, 34, fill=(38, 48, 66))
    # rivets in the shell corners
    for rx, ry in [(x0 + 24, y0 + 24), (x1 - 24, y0 + 24),
                   (x0 + 24, y1 - 24), (x1 - 24, y1 - 24)]:
        circ(d, rx, ry, 7, fill=dark)
        circ(d, rx, ry, 3, fill=accent)
    # eyes
    ey = cy - h * 0.10
    for ex in (cx - w * 0.20, cx + w * 0.20):
        if heart_eyes:
            heart(d, ex, ey, 26, (255, 120, 150))
        else:
            circ(d, ex, ey, 21, fill=eye)
            circ(d, ex + look[0], ey + look[1], 9, fill=(30, 44, 60))
            circ(d, ex - 6, ey - 7, 5, fill=(255, 255, 255))
    # rosy cheek lights
    circ(d, cx - w * 0.33, cy + h * 0.14, 13, fill=(255, 150, 150))
    circ(d, cx + w * 0.33, cy + h * 0.14, 13, fill=(255, 150, 150))
    # mouth: speaker grille smile or open laugh
    my = cy + h * 0.20
    if mouth == "laugh":
        ell(d, cx - 34, my - 12, cx + 34, my + 34, fill=(255, 214, 120))
        ell(d, cx - 34, my - 12, cx + 34, my + 16, fill=(38, 48, 66))
    elif mouth == "o":
        circ(d, cx, my + 8, 16, fill=(255, 214, 120))
    else:
        arc(d, cx - 40, my - 26, cx + 40, my + 30, 15, 165,
            (255, 214, 120), 10)
        for gx in (-24, -8, 8, 24):  # grille ticks inside the smile
            line(d, [(cx + gx, my + 12), (cx + gx, my + 22)],
                 (255, 214, 120), 5)
    if bow:  # a metal bow on the antenna base
        poly(d, [(cx, y0 - 6), (cx - 52, y0 - 38), (cx - 52, y0 + 22)],
             fill=accent)
        poly(d, [(cx, y0 - 6), (cx + 52, y0 - 38), (cx + 52, y0 + 22)],
             fill=accent)
        circ(d, cx, y0 - 6, 14, fill=dark)
    if cap:  # party cone, worn at a jaunty tilt
        poly(d, [(cx - 58, y0 + 16), (cx + 40, y0 - 92), (cx + 66, y0 + 22)],
             fill=accent)
        circ(d, cx + 42, y0 - 96, 16, fill=(255, 240, 200))
        circ(d, cx + 2, y0 - 34, 11, fill=(255, 240, 200))
        circ(d, cx - 20, y0 - 2, 9, fill=(255, 240, 200))


def robot_body(d, cx, top, w, h, metal, dark, accent):
    x0, x1 = cx - w / 2, cx + w / 2
    rr(d, x0, top, x1, top + h, 42, fill=dark)
    rr(d, x0 + 9, top + 9, x1 - 9, top + h - 9, 36, fill=metal)
    # chest panel: gauge, lights, heart core kept high so it stays visible
    rr(d, cx - w * 0.30, top + 30, cx + w * 0.30, top + min(h - 36, 190), 22,
       fill=(38, 48, 66))
    heart(d, cx, top + 92, 36, (255, 110, 140))
    for i, c in enumerate([(255, 190, 90), (140, 240, 255), (170, 240, 170)]):
        circ(d, cx - 44 + i * 44, top + 152, 11, fill=c)
    for rx, ry in [(x0 + 26, top + 26), (x1 - 26, top + 26),
                   (x0 + 26, top + h - 26), (x1 - 26, top + h - 26)]:
        circ(d, rx, ry, 7, fill=dark)


# ------------------------------------------------------------------ grandma
def grandma(d):
    cx = 512
    skin = (255, 205, 170)
    skin_shadow = (240, 178, 140)
    # warm halo behind her so she is the unmistakable focus
    circ(d, cx, 438, 174, fill=(255, 240, 205))
    circ(d, cx, 438, 160, fill=(255, 232, 188))
    # floral dress + cardigan body (seated, centre of the sofa)
    poly(d, [(cx - 128, 585), (cx + 128, 585), (cx + 196, 940),
             (cx - 196, 940)], fill=(196, 74, 92))
    poly(d, [(cx - 128, 585), (cx - 40, 585), (cx - 70, 940),
             (cx - 196, 940)], fill=(150, 96, 170))   # cardigan left
    poly(d, [(cx + 128, 585), (cx + 40, 585), (cx + 70, 940),
             (cx + 196, 940)], fill=(150, 96, 170))   # cardigan right
    for fx, fy in [(cx - 30, 660), (cx + 34, 712), (cx - 44, 790),
                   (cx + 20, 848), (cx - 8, 905), (cx + 52, 640)]:
        for a in range(5):  # little dress flowers
            px = fx + 13 * math.cos(a * 2 * math.pi / 5)
            py = fy + 13 * math.sin(a * 2 * math.pi / 5)
            circ(d, px, py, 9, fill=(255, 214, 150))
        circ(d, fx, fy, 7, fill=(255, 240, 210))
    # her arms rest open toward the little bots
    line(d, [(cx - 118, 630), (cx - 196, 742), (cx - 238, 812)],
         (150, 96, 170), 52)
    line(d, [(cx + 118, 630), (cx + 196, 742), (cx + 238, 812)],
         (150, 96, 170), 52)
    circ(d, cx - 244, 820, 27, fill=skin)
    circ(d, cx + 244, 820, 27, fill=skin)
    # neck + pearl necklace
    rr(d, cx - 34, 540, cx + 34, 606, 16, fill=skin_shadow)
    for i in range(9):
        a = math.pi * (0.15 + 0.7 * i / 8)
        circ(d, cx + 62 * math.cos(a), 578 + 40 * math.sin(a), 10,
             fill=(255, 248, 235))
    # head (deliberately the biggest face in the picture)
    ell(d, cx - 140, 306, cx + 140, 584, fill=skin)
    circ(d, cx - 140, 458, 26, fill=skin)   # ears
    circ(d, cx + 140, 458, 26, fill=skin)
    circ(d, cx - 140, 496, 10, fill=(246, 196, 90))   # earrings
    circ(d, cx + 140, 496, 10, fill=(246, 196, 90))
    # white hair: bun + swept cap with curls
    circ(d, cx, 288, 64, fill=(246, 246, 250))
    circ(d, cx - 38, 268, 32, fill=(232, 234, 242))
    circ(d, cx + 40, 270, 30, fill=(232, 234, 242))
    ell(d, cx - 152, 288, cx + 152, 458, fill=(246, 246, 250))
    ell(d, cx - 124, 348, cx + 124, 514, fill=skin)  # face opening
    for hx, hy, hr in [(-120, 396, 34), (120, 396, 34), (-96, 348, 34),
                       (96, 348, 34), (-46, 322, 34), (48, 322, 34),
                       (0, 314, 36)]:
        circ(d, cx + hx, hy, hr, fill=(246, 246, 250))
    circ(d, cx + 90, 312, 16, fill=(224, 96, 104))  # hair flower
    circ(d, cx + 90, 312, 7, fill=(255, 226, 150))
    # rosy cheeks + nose
    ell(d, cx - 118, 486, cx - 54, 530, fill=(255, 158, 150))
    ell(d, cx + 54, 486, cx + 118, 530, fill=(255, 158, 150))
    arc(d, cx - 15, 470, cx + 17, 510, 300, 140, skin_shadow, 8)
    # happy closed eyes (laughing arcs) + brows, drawn before the glasses
    arc(d, cx - 90, 432, cx - 28, 478, 190, 350, (90, 60, 50), 11)
    arc(d, cx + 28, 432, cx + 90, 478, 190, 350, (90, 60, 50), 11)
    arc(d, cx - 92, 408, cx - 26, 442, 200, 340, (205, 205, 214), 10)
    arc(d, cx + 26, 408, cx + 92, 442, 200, 340, (205, 205, 214), 10)
    # big open laughing mouth
    ell(d, cx - 54, 510, cx + 54, 582, fill=(140, 52, 58))
    ell(d, cx - 47, 512, cx + 47, 540, fill=(255, 252, 246))  # teeth
    ell(d, cx - 30, 546, cx + 30, 580, fill=(232, 110, 118))  # tongue
    arc(d, cx - 54, 510, cx + 54, 582, 0, 360, (170, 80, 84), 6)
    # glasses knocked properly askew by the little bot: one lens lifted
    # high over her eyebrow, the other slipped down her cheek
    draw_tilted_glasses(d, cx, 452, tilt=-0.38, lift=36)


def draw_tilted_glasses(d, cx, cy, tilt, lift):
    def rot(x, y):
        ca, sa = math.cos(tilt), math.sin(tilt)
        return (cx + x * ca - y * sa, cy + x * sa + y * ca)
    frame = (96, 64, 140)
    for side in (-1, 1):
        # open lens rings only, so her laughing eyes stay visible inside
        pts = []
        for i in range(37):
            a = 2 * math.pi * i / 36
            pts.append(rot(side * 60 + 50 * math.cos(a),
                           (-lift if side < 0 else 10) + 46 * math.sin(a)))
        d.line([(sc(x), sc(y)) for x, y in pts], fill=frame, width=int(sc(10)),
               joint="curve")
        sx, sy = rot(side * 60 - 22, (-lift if side < 0 else 10) - 24)
        line(d, [(sx, sy), (sx + 18, sy + 16)], (255, 255, 255), 7)
    line(d, [rot(-12, -14), rot(12, 4)], frame, 10)         # bridge
    line(d, [rot(-110, -lift - 8), rot(-146, -lift - 34)], frame, 9)
    line(d, [rot(110, 2), rot(144, -18)], frame, 9)


# -------------------------------------------------------------------- scene
def build():
    img = Image.new("RGB", (1024 * S, 1024 * S), (255, 226, 196))
    d = ImageDraw.Draw(img)
    draw_room(d)

    steel, steel_d = (168, 188, 206), (96, 116, 140)
    copper, copper_d = (232, 168, 138), (168, 108, 84)
    mint, mint_d = (150, 214, 190), (88, 150, 128)
    lilac, lilac_d = (190, 170, 228), (128, 108, 178)
    butter, butter_d = (246, 206, 120), (196, 150, 76)

    # back-row relatives peeking over the sofa, heads clear of the parents
    robot_body(d, 104, 466, 188, 342, mint, mint_d, (255, 150, 170))
    robot(d, 104, 374, 188, 176, mint, mint_d, (255, 150, 170),
          heart_eyes=True, mouth="laugh", cap=True)
    robot_body(d, 920, 466, 188, 342, lilac, lilac_d, (140, 240, 255))
    robot(d, 920, 374, 188, 176, lilac, lilac_d, (140, 240, 255),
          mouth="laugh", look=(-6, 2))

    # tall parents either side of Grandma, arms around her shoulders
    robot_body(d, 262, 500, 232, 400, steel, steel_d, (255, 190, 90))
    robot(d, 262, 392, 228, 206, steel, steel_d, (255, 190, 90),
          mouth="smile", look=(7, 3))
    robot_body(d, 762, 500, 232, 400, copper, copper_d, (224, 96, 104))
    robot(d, 762, 392, 228, 206, copper, copper_d, (224, 96, 104),
          bow=True, mouth="laugh", look=(-7, 3))

    grandma(d)

    # hugging arms resting on her cardigan shoulders (drawn after her
    # so the hug reads at a glance)
    robot_arm(d, [(330, 548), (388, 584), (404, 628)], steel, steel_d, 36)
    claw(d, 408, 644, steel_d, 23, flip=1)
    robot_arm(d, [(694, 548), (636, 584), (620, 628)], copper, copper_d, 36)
    claw(d, 616, 644, copper_d, 23, flip=-1)
    # back-row waving arms
    robot_arm(d, [(52, 540), (34, 436), (58, 348)], mint, mint_d, 30)
    claw(d, 62, 330, mint_d, 24, flip=-1)
    robot_arm(d, [(972, 540), (990, 436), (966, 348)], lilac, lilac_d, 30)
    claw(d, 962, 330, lilac_d, 24, flip=1)

    # front-right little bot: both claws up in delight, heart eyes
    robot_body(d, 756, 806, 190, 190, butter, butter_d, (224, 96, 104))
    robot_arm(d, [(824, 840), (892, 770), (900, 688)], butter, butter_d, 28)
    claw(d, 902, 670, butter_d, 22, flip=1)
    robot_arm(d, [(688, 840), (640, 790), (628, 724)], butter, butter_d, 28)
    claw(d, 626, 706, butter_d, 22, flip=-1)
    robot(d, 756, 716, 196, 176, butter, butter_d, (224, 96, 104),
          heart_eyes=True, mouth="laugh")

    # front-left little bot: the funny detail — stretching right up on
    # tiptoe to grab Grandma's glasses, which have slipped askew
    robot_body(d, 262, 812, 184, 184, mint, mint_d, (246, 178, 92))
    robot_arm(d, [(196, 846), (150, 920), (158, 972)], mint, mint_d, 28)
    claw(d, 160, 986, mint_d, 20, flip=-1)
    robot(d, 262, 722, 190, 172, mint, mint_d, (246, 178, 92),
          mouth="o", look=(9, -7))
    # the long reaching arm, drawn last so it crosses in front
    robot_arm(d, [(330, 800), (404, 668), (438, 540), (446, 470)],
              mint, mint_d, 26)
    claw(d, 448, 452, mint_d, 22, flip=1)

    # floating hearts: the love around her
    heart(d, 512, 196, 46, (224, 96, 104))
    heart(d, 404, 240, 30, (238, 138, 170))
    heart(d, 622, 240, 30, (238, 138, 170))
    heart(d, 332, 168, 22, (246, 178, 92))
    heart(d, 694, 168, 22, (246, 178, 92))

    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    out = os.environ.get("OUTPUT_PATH") or "/output/entry.png"
    try:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        build().save(out, "PNG", optimize=True)
    except OSError:
        build().save("entry.png", "PNG", optimize=True)


if __name__ == "__main__":
    main()
