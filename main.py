#!/usr/bin/env python3
"""Wordless western standoff: robot vacuum vs one stubborn sock. Stdlib only."""
import math, os, struct, zlib

W = H = 1024
S = 2  # supersample, downscaled for smooth edges

class Canvas:
    def __init__(self):
        self.w, self.h = W * S, H * S
        self.px = bytearray(self.w * self.h * 3)
    def put(self, x, y, c, a=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if a >= 1.0:
                self.px[i:i+3] = bytes(c)
            else:
                for k in range(3):
                    self.px[i+k] = int(self.px[i+k] * (1-a) + c[k] * a)
    def rect(self, x0, y0, x1, y1, c, a=1.0):
        for y in range(int(y0*S), int(y1*S)):
            for x in range(int(x0*S), int(x1*S)):
                self.put(x, y, c, a)
    def ellipse(self, cx, cy, rx, ry, c, a=1.0):
        for y in range(int((cy-ry)*S), int((cy+ry)*S)+1):
            for x in range(int((cx-rx)*S), int((cx+rx)*S)+1):
                if ((x/S-cx)/rx)**2 + ((y/S-cy)/ry)**2 <= 1.0:
                    self.put(x, y, c, a)
    def circle(self, cx, cy, r, c, a=1.0):
        self.ellipse(cx, cy, r, r, c, a)
    def ring(self, cx, cy, rx, ry, t, c, a=1.0):
        for y in range(int((cy-ry-t)*S), int((cy+ry+t)*S)+1):
            for x in range(int((cx-rx-t)*S), int((cx+rx+t)*S)+1):
                d = math.sqrt(((x/S-cx)/rx)**2 + ((y/S-cy)/ry)**2)
                if abs(d - 1.0) * min(rx, ry) <= t:
                    self.put(x, y, c, a)
    def poly(self, pts, c, a=1.0):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)*S), int(max(ys)*S)+1):
            y = yy / S
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]; x1, y1 = pts[(i+1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs)-1, 2):
                for xx in range(int(xs[i]*S), int(xs[i+1]*S)+1):
                    self.put(xx, yy, c, a)
    def line(self, x0, y0, x1, y1, t, c, a=1.0):
        n = max(2, int(math.hypot(x1-x0, y1-y0) * S))
        for i in range(n+1):
            f = i / n
            self.circle(x0 + (x1-x0)*f, y0 + (y1-y0)*f, t/2, c, a)
    def curve(self, pts, t, c, a=1.0):
        # Catmull-Rom through pts
        p = [pts[0]] + list(pts) + [pts[-1]]
        for i in range(len(p)-3):
            for j in range(41):
                f = j / 40
                x = 0.5*((2*p[i+1][0]) + (-p[i][0]+p[i+2][0])*f +
                         (2*p[i][0]-5*p[i+1][0]+4*p[i+2][0]-p[i+3][0])*f*f +
                         (-p[i][0]+3*p[i+1][0]-3*p[i+2][0]+p[i+3][0])*f**3)
                y = 0.5*((2*p[i+1][1]) + (-p[i][1]+p[i+2][1])*f +
                         (2*p[i][1]-5*p[i+1][1]+4*p[i+2][1]-p[i+3][1])*f*f +
                         (-p[i][1]+3*p[i+1][1]-3*p[i+2][1]+p[i+3][1])*f**3)
                self.circle(x, y, t/2, c, a)
    def save(self, path):
        raw = bytearray()
        for y in range(H):
            raw.append(0)
            for x in range(W):
                r = g = b = 0
                for dy in range(S):
                    for dx in range(S):
                        i = ((y*S+dy)*self.w + x*S+dx) * 3
                        r += self.px[i]; g += self.px[i+1]; b += self.px[i+2]
                n = S*S
                raw += bytes((r//n, g//n, b//n))
        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
        png = (b"\x89PNG\r\n\x1a\n" +
               chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
               chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
               chunk(b"IEND", b""))
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "wb") as f:
            f.write(png)

def mix(c1, c2, f):
    return tuple(int(c1[i] + (c2[i]-c1[i])*f) for i in range(3))

def draw():
    cv = Canvas()
    # --- wall: warm adobe gradient, high-noon glow top centre
    for y in range(0, 560, 4):
        cv.rect(0, y, W, y+4, mix((252, 214, 150), (232, 164, 104), y/560))
    for r in range(340, 0, -20):
        cv.circle(512, 120, r, (255, 236, 180), 0.10)
    # window with blazing sun + blinds slats
    cv.rect(392, 46, 632, 330, (120, 74, 44))
    cv.rect(408, 62, 616, 314, (255, 224, 140))
    cv.circle(512, 150, 62, (255, 250, 215))
    cv.circle(512, 150, 88, (255, 240, 170), 0.45)
    for i in range(7):
        y = 84 + i*34
        cv.rect(408, y, 616, y+9, (176, 112, 62), 0.85)
    cv.rect(504, 62, 520, 314, (120, 74, 44))
    # light shafts slanting down to the rug
    cv.poly([(420, 320), (600, 320), (760, 700), (300, 700)], (255, 240, 190), 0.20)
    cv.poly([(470, 320), (560, 320), (640, 700), (420, 700)], (255, 246, 205), 0.18)
    # sofa silhouette left-back, plant right-back, lamp far left
    cv.rect(28, 356, 330, 470, (146, 84, 66))
    cv.rect(28, 330, 330, 400, (164, 98, 76))
    cv.rect(48, 348, 168, 420, (182, 116, 88))
    cv.rect(188, 348, 308, 420, (182, 116, 88))
    cv.rect(14, 386, 56, 486, (128, 72, 56))
    cv.rect(302, 386, 344, 486, (128, 72, 56))
    cv.poly([(880, 470), (960, 470), (944, 392), (896, 392)], (150, 82, 52))
    for ang, ln in [(-70, 130), (-45, 160), (-18, 175), (12, 165), (42, 140), (68, 115)]:
        a = math.radians(ang - 90)
        x1, y1 = 920 + ln*math.cos(a), 400 + ln*math.sin(a)
        cv.curve([(920, 400), ((920+x1)/2 + 14, (400+y1)/2), (x1, y1)], 15, (74, 128, 72))
        cv.ellipse(x1, y1, 26, 13, (92, 150, 84))
    cv.line(96, 470, 96, 250, 8, (96, 60, 40))
    cv.poly([(58, 250), (134, 250), (118, 178), (74, 178)], (244, 196, 116))
    # --- floor boards + big rug (the dusty arena)
    for y in range(470, H, 4):
        cv.rect(0, y, W, y+4, mix((186, 128, 82), (140, 90, 56), (y-470)/554))
    for i in range(9):
        y = 500 + i*62
        cv.line(0, y, W, y, 3, (120, 76, 46), 0.5)
    cv.poly([(120, 540), (904, 540), (1004, 972), (20, 972)], (172, 62, 52))
    cv.poly([(158, 566), (866, 566), (948, 940), (76, 940)], (196, 84, 62))
    cv.poly([(206, 596), (818, 596), (884, 906), (140, 906)], (222, 158, 96))
    cv.poly([(252, 626), (772, 626), (820, 874), (204, 874)], (206, 120, 74))
    for cx, cy in [(512, 750), (330, 690), (694, 690), (330, 820), (694, 820)]:
        cv.poly([(cx, cy-34), (cx+44, cy), (cx, cy+34), (cx-44, cy)], (240, 196, 128), 0.8)
        cv.poly([(cx, cy-18), (cx+24, cy), (cx, cy+18), (cx-24, cy)], (172, 62, 52), 0.9)
    for i in range(26):  # fringe
        x = 34 + i*38
        cv.line(x, 972, x-6, 1006, 5, (238, 210, 160))
    # long duel shadows stretching toward viewer
    cv.poly([(170, 760), (430, 760), (520, 985), (120, 985)], (90, 44, 40), 0.38)
    cv.poly([(700, 800), (830, 800), (920, 985), (660, 985)], (90, 44, 40), 0.38)
    # dust motes in the light
    motes = [(430,420),(520,470),(610,430),(480,540),(580,560),(400,560),
             (650,520),(512,620),(360,640),(680,640),(300,720),(740,720)]
    for i, (x, y) in enumerate(motes):
        cv.circle(x, y, 4 + (i % 3)*2, (255, 244, 200), 0.65)
    # tumbleweed of dust + hair rolling centre stage
    for k in range(14):
        a = k * math.pi / 7
        cv.ring(512 + 26*math.cos(a), 700 + 16*math.sin(a), 34, 24, 3,
                (190, 162, 124), 0.85)
    cv.ellipse(512, 744, 66, 12, (90, 44, 40), 0.35)

    # ================= ROBOT VACUUM (left duelist) =================
    vx, vy = 300, 712
    cv.ellipse(vx, vy+66, 168, 34, (70, 34, 32), 0.45)          # contact shadow
    cv.ellipse(vx, vy+38, 172, 72, (52, 56, 68))                # lower body
    cv.ellipse(vx, vy+6, 172, 78, (84, 92, 110))                # main shell
    cv.ellipse(vx, vy-12, 158, 66, (112, 122, 144))             # top deck
    cv.ellipse(vx-96, vy+86, 34, 20, (36, 38, 46))              # wheel hint
    cv.ellipse(vx+84, vy+88, 34, 20, (36, 38, 46))
    cv.ellipse(vx-18, vy-20, 118, 42, (140, 150, 172))          # sheen deck
    cv.ring(vx, vy+2, 166, 64, 5, (58, 64, 80))                 # rim
    # bumper facing the sock (right side), scuffed
    cv.poly([(vx+120, vy-34), (vx+172, vy+2), (vx+168, vy+44), (vx+112, vy+40)],
            (44, 48, 60))
    cv.line(vx+150, vy-16, vx+164, vy+20, 5, (200, 206, 220), 0.7)
    # lidar turret with one glaring eye
    cv.ellipse(vx-52, vy-52, 52, 26, (58, 64, 80))
    cv.ellipse(vx-52, vy-64, 48, 24, (96, 106, 128))
    cv.circle(vx-38, vy-66, 13, (30, 32, 40))
    cv.circle(vx-38, vy-66, 7, (255, 84, 60))                   # red glare
    cv.circle(vx-41, vy-69, 2.5, (255, 230, 220))
    cv.line(vx-62, vy-84, vx-14, vy-78, 8, (38, 40, 50))        # angry brow
    # buttons + status lights
    cv.circle(vx+52, vy-34, 15, (66, 72, 90))
    cv.circle(vx+52, vy-34, 8, (150, 220, 190))
    cv.circle(vx+96, vy-16, 9, (66, 72, 90))
    cv.circle(vx+96, vy-16, 4.5, (255, 190, 80))
    # side brush spinning toward sock, kicking dust
    for k in range(5):
        a = math.radians(-30 + k*36)
        cv.line(vx+158, vy+58, vx+158+58*math.cos(a), vy+58+26*math.sin(a),
                7, (240, 200, 90))
    for (x, y, r) in [(500, 800, 20), (536, 822, 26), (492, 842, 16), (560, 796, 13)]:
        cv.circle(x, y, r, (226, 196, 152), 0.55)
    # determined second eye-light on the front edge
    cv.circle(vx+128, vy+6, 9, (30, 32, 40))
    cv.circle(vx+128, vy+6, 4.5, (255, 84, 60))

    # ================= THE SOCK (right duelist, standing tall) =================
    # upright sock: cuff at top, leg down, heel bulge, toe pointing left at vacuum
    sock = [(716, 452), (806, 452), (812, 640), (852, 700), (856, 768),
            (820, 812), (700, 812), (648, 796), (640, 752), (676, 716),
            (716, 700), (712, 560)]
    cv.ellipse(762, 826, 118, 22, (70, 34, 32), 0.45)
    cv.poly(sock, (240, 238, 232))
    # shading on right side + heel/toe patches
    cv.poly([(776, 452), (806, 452), (812, 640), (852, 700), (856, 768),
             (820, 812), (770, 812)], (214, 210, 204))
    cv.poly([(640, 752), (700, 812), (648, 796)], (206, 200, 196))
    cv.ellipse(838, 742, 26, 44, (222, 216, 208))               # heel
    # bold stripes (cuff + leg) so it reads instantly as a sock
    cv.rect(714, 452, 808, 492, (206, 62, 58))
    cv.rect(714, 492, 808, 514, (240, 176, 64))
    cv.rect(713, 514, 809, 540, (62, 110, 168))
    for x in range(724, 800, 12):                               # ribbing
        cv.line(x, 456, x, 488, 4, (170, 44, 42), 0.8)
    cv.poly([(712, 616), (811, 616), (812, 648), (713, 648)], (206, 62, 58))
    cv.poly([(713, 648), (812, 648), (813, 668), (714, 668)], (240, 176, 64))
    # outline
    for i in range(len(sock)):
        x0, y0 = sock[i]; x1, y1 = sock[(i+1) % len(sock)]
        cv.line(x0, y0, x1, y1, 6, (120, 112, 108))
    # defiant face on the leg: narrowed eyes + flat mouth, leaning in
    cv.circle(744, 578, 9, (40, 38, 40)); cv.circle(782, 578, 9, (40, 38, 40))
    cv.circle(741, 575, 3, (255, 255, 255)); cv.circle(779, 575, 3, (255, 255, 255))
    cv.line(728, 560, 758, 570, 8, (40, 38, 40))                 # brows angled down-in
    cv.line(798, 560, 768, 570, 8, (40, 38, 40))
    cv.line(748, 606, 780, 606, 7, (40, 38, 40))                 # grim mouth
    cv.circle(722, 596, 11, (244, 170, 150), 0.7)                # cheeks
    cv.circle(802, 596, 11, (244, 170, 150), 0.7)
    # little lint balls + a loose thread trailing like a fuse
    for (x, y) in [(676, 838), (700, 852), (872, 830)]:
        cv.circle(x, y, 9, (226, 220, 212))
    cv.curve([(856, 700), (896, 726), (884, 766), (918, 792)], 5, (206, 62, 58))
    # sweat drop of bravado
    cv.poly([(826, 500), (842, 532), (810, 532)], (140, 200, 240))
    cv.circle(826, 532, 16, (140, 200, 240))
    # dust puffs at sock's "feet" (it shuffled into place)
    for (x, y, r) in [(636, 824, 18), (606, 842, 13), (880, 820, 15)]:
        cv.circle(x, y, r, (226, 196, 152), 0.5)
    # cowboy hats: the sock wears one tilted, the vacuum's sits by its turret
    cv.ellipse(762, 448, 86, 20, (146, 94, 52))
    cv.poly([(716, 448), (724, 398), (800, 398), (808, 448)], (168, 112, 62))
    cv.rect(720, 428, 804, 448, (110, 66, 36))
    cv.ellipse(762, 400, 42, 12, (186, 128, 74))
    cv.ellipse(vx+66, vy-58, 58, 15, (146, 94, 52))
    cv.poly([(vx+34, vy-58), (vx+40, vy-94), (vx+92, vy-94), (vx+98, vy-58)],
            (168, 112, 62))
    cv.rect(vx+37, vy-72, vx+95, vy-58, (110, 66, 36))
    # stare-down tension ticks between them
    for (x, y) in [(560, 560), (512, 520), (596, 606)]:
        cv.line(x-14, y, x+14, y, 6, (120, 70, 44), 0.8)
        cv.line(x, y-14, x, y+14, 6, (120, 70, 44), 0.8)
    return cv

if __name__ == "__main__":
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    draw().save(out)
    print("wrote", out)
