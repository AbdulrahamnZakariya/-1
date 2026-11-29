"""Smart-map real-estate reel (9:16, ~61s) rendered procedurally.
Usage: python3 render.py <fonts_dir> <out_dir>
"""
import sys, math, random, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H, FPS, DUR = 1080, 1920, 24, 61.6
ACC = (0, 201, 190)          # turquoise accent
WHITE = (255, 255, 255)
F = lambda w, s: ImageFont.truetype(f"{FONTS}/c{w}.ttf", s)

# ---------------- property data (edit for each listing) ----------------
INFO = dict(
    kind="عقار سكني للبيع", area="الحارثية · بغداد",
    length=26, front=15.75, size="409.5",
    floors="طابقين",
    ground=["صالتين + مطبخ", "غرفة ضيوف + حمام"],
    upper=["4 غرف نوم", "2 ماستر"],
    feats=["مسبح خاص", "مصعد داخلي", "سطح بجلسة خارجية", "حديقة خاصة"],
    pois=[("شارع الحارثية الرئيسي", "1 دقيقة"), ("مول بغداد", "5 دقائق"),
          ("حي المنصور", "8 دقائق"), ("مطار بغداد الدولي", "20 دقيقة")],
    name="اسم المكتب العقاري", slogan="بيتك القادم يبدأ من هنا",
    phones=["0770 000 0000", "0780 000 0000"], social="@your.account",
)

# ---------------- world map ----------------
WW, WH, PX = 4000, 6000, 10          # 10 px per metre
random.seed(7)
world = Image.new("RGB", (WW, WH), (92, 106, 122))
d = ImageDraw.Draw(world)
BASE = (92, 106, 122); ROAD = (70, 80, 94); MAIN = (60, 69, 82)
# blocks
for by in range(0, WH, 340):
    for bx in range(0, WW, 470):
        d.rectangle([bx + 30, by + 30, bx + 440, by + 310], fill=(104, 118, 134))
        for hx in range(bx + 40, bx + 430, 140):
            for hy in (by + 40, by + 175):
                w_, h_ = random.randint(105, 130), random.randint(110, 128)
                c = random.randint(118, 140)
                d.rectangle([hx, hy, hx + w_, hy + h_], fill=(c - 12, c, c + 14))
                d.rectangle([hx + 8, hy + 8, hx + w_ - 8, hy + h_ - 8], outline=(c + 10, c + 20, c + 32), width=3)
                tx, ty = hx + random.randint(15, w_ - 35), hy + random.randint(15, h_ - 35)
                d.ellipse([tx, ty, tx + 16, ty + 16], fill=(170, 180, 192))  # water tank
                if random.random() < .5:
                    px_, py_ = hx + random.randint(0, w_), hy + h_ - 5
                    d.ellipse([px_ - 18, py_ - 18, px_ + 18, py_ + 18], fill=(84, 104, 110))
# main boulevard with palm median
for x0 in (1270, 2730):
    d.rectangle([x0, 0, x0 + 110, WH], fill=MAIN)
    d.rectangle([x0 + 48, 0, x0 + 62, WH], fill=(88, 108, 104))
    for y in range(20, WH, 70):
        d.ellipse([x0 + 43, y, x0 + 67, y + 24], fill=(78, 104, 100))
d.rectangle([0, 1650, WW, 1760], fill=MAIN)
# parks
for (x, y) in [(1500, 3700), (2200, 2050), (900, 4300)]:
    d.rounded_rectangle([x, y, x + 400, y + 260], 30, fill=(86, 110, 108))
    for _ in range(25):
        a, b = x + random.randint(20, 380), y + random.randint(20, 240)
        d.ellipse([a - 14, b - 14, a + 14, b + 14], fill=(78, 102, 98))
# river (Tigris) at the far edge
pts = [(3500 + 250 * math.sin(t / 600), t) for t in range(0, WH, 40)]
d.line(pts, fill=(74, 96, 122), width=260)
world = world.filter(ImageFilter.GaussianBlur(0.6))
d = ImageDraw.Draw(world)

# subject plot (in colour) — centre of the map
PCX, PCY = 2000, 3000
pw, ph = int(INFO["front"] * PX), int(INFO["length"] * PX)
PL = [PCX - pw // 2, PCY - ph // 2, PCX + pw // 2, PCY + ph // 2]
d.rectangle(PL, fill=(96, 158, 82))                                   # lawn
d.rectangle([PL[0], PL[1], PL[2], PL[1] + 6], fill=(230, 222, 205))   # walls
HOUSE = [PL[0] + 12, PL[1] + 70, PL[2] - 12, PL[3] - 55]
d.rectangle(HOUSE, fill=(214, 190, 150))
d.rectangle([HOUSE[0] + 8, HOUSE[1] + 8, HOUSE[2] - 8, HOUSE[3] - 8], outline=(245, 240, 228), width=5)
d.ellipse([HOUSE[0] + 25, HOUSE[1] + 25, HOUSE[0] + 45, HOUSE[1] + 45], fill=(240, 240, 240))
d.rectangle([HOUSE[2] - 60, HOUSE[1] + 30, HOUSE[2] - 20, HOUSE[1] + 70], fill=(40, 60, 90))   # solar
POOL = [PL[0] + 20, PL[3] - 48, PL[0] + 95, PL[3] - 12]
d.rounded_rectangle(POOL, 6, fill=(60, 190, 220))
for (x, y) in [(PL[0] + 22, PL[1] + 30), (PL[2] - 25, PL[1] + 35), (PL[2] - 30, PL[3] - 30)]:
    for a in range(0, 360, 45):
        r = math.radians(a)
        d.line([(x, y), (x + 22 * math.cos(r), y + 22 * math.sin(r))], fill=(40, 120, 60), width=7)
d.rectangle([PCX - 25, PL[1] - 2, PCX + 25, PL[1] + 4], fill=(20, 20, 20))       # gate
POIS = [(1325, 2850), (2300, 1700), (1000, 1500), (3150, 1000)]

# ---------------- helpers ----------------
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def seg(t, a, b): return ease((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k

KEYS = [  # time, cx, cy, zoom
    (0, PCX, PCY + 250, .55), (6.7, PCX, PCY, .9), (10.2, PCX, PCY, 2.6), (13.6, PCX, PCY, 2.7),
    (18.8, PCX, PCY, 2.8), (21.6, PCX, PCY + 60, 2.6), (31.4, PCX, PCY + 60, 2.7),
    (33.0, POOL[0] + 40, POOL[1], 4.2), (35.8, PCX, PCY - 40, 3.6), (40.5, PCX, PCY, 3.0),
    (44, PCX - 250, PCY - 300, .55), (56.2, PCX + 300, 2900, .4), (61.6, PCX + 300, 2900, .38)]

def cam(t):
    for (t0, *a), (t1, *b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            k = ease((t - t0) / (t1 - t0)); return [lerp(x, y, k) for x, y in zip(a, b)]
    return KEYS[-1][1:]

def to_s(p, c):
    cx, cy, z = c; return (W / 2 + (p[0] - cx) * z, H / 2 + (p[1] - cy) * z)

def frame_bg(c):
    cx, cy, z = c
    sw, sh = W / z, H / z
    box = (cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2)
    return world.transform((W, H), Image.EXTENT, box, Image.BILINEAR)

def text(dr, xy, s, size, w=700, fill=WHITE, anchor="mm", alpha=1, shadow=True):
    if alpha <= 0: return
    f = F(w, size); a = int(255 * alpha)
    if shadow: dr.text((xy[0] + 3, xy[1] + 4), s, font=f, fill=(0, 0, 0, int(a * .55)), anchor=anchor, direction="rtl")
    dr.text(xy, s, font=f, fill=fill[:3] + (a,), anchor=anchor, direction="rtl")

def pill(dr, xy, s, size=44, alpha=1, col=ACC):
    if alpha <= 0: return
    f = F(700, size); bb = dr.textbbox((0, 0), s, font=f, anchor="mm", direction="rtl")
    hw = (bb[2] - bb[0]) / 2 + 50; xy = (min(max(xy[0], hw), W - hw), xy[1])
    l, t_, r, b = dr.textbbox(xy, s, font=f, anchor="mm", direction="rtl")
    a = int(255 * alpha)
    dr.rounded_rectangle([l - 30, t_ - 16, r + 30, b + 16], 40, fill=(255, 255, 255, int(a * .95)))
    dr.text(xy, s, font=f, fill=(30, 40, 52, a), anchor="mm", direction="rtl")
    dr.rounded_rectangle([r + 8, t_ - 6, r + 18, b + 6], 5, fill=col + (a,))

def partial_poly(pts, k):
    """points of a closed polyline drawn to fraction k"""
    pts = pts + [pts[0]]; L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; tot = sum(L) * k
    out = [pts[0]]
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if tot >= l: out.append(b); tot -= l
        else: out.append((lerp(a[0], b[0], tot / l), lerp(a[1], b[1], tot / l))); break
    return out

def glow_line(ov, pts, k_glow, width=7):
    g = Image.new("RGBA", (W, H)); gd = ImageDraw.Draw(g)
    gd.line(pts, fill=(255, 255, 255, int(160 * k_glow)), width=width * 4, joint="curve")
    g = g.filter(ImageFilter.GaussianBlur(14)); ov.alpha_composite(g)
    ImageDraw.Draw(ov).line(pts, fill=(255, 255, 255, 255), width=width, joint="curve")

def measure(dr, a, b, label, k, side):
    if k <= 0: return
    e = (lerp(a[0], b[0], k), lerp(a[1], b[1], k))
    dr.line([a, e], fill=ACC + (255,), width=6)
    for p in (a, e):
        nx, ny = side
        dr.line([(p[0] - nx * 22, p[1] - ny * 22), (p[0] + nx * 22, p[1] + ny * 22)], fill=ACC + (255,), width=6)
    if k > .6:
        m = ((a[0] + b[0]) / 2 + side[0] * 95, (a[1] + b[1]) / 2 + side[1] * 95)
        pill(dr, m, label, 52, alpha=(k - .6) / .4)

def curved_arrow(dr, start, end, k, bend=-120):
    if k <= 0: return
    mx, my = (start[0] + end[0]) / 2, (start[1] + end[1]) / 2 + bend
    pts = [((1 - u) ** 2 * start[0] + 2 * (1 - u) * u * mx + u * u * end[0],
            (1 - u) ** 2 * start[1] + 2 * (1 - u) * u * my + u * u * end[1]) for u in np.linspace(0, k, 40)]
    dr.line(pts, fill=(255, 255, 255, 255), width=5, joint="curve")
    dr.ellipse([start[0] - 10, start[1] - 10, start[0] + 10, start[1] + 10], fill=ACC + (255,))
    return pts[-1]

# ---------------- frame composer ----------------
def render(t):
    c = cam(t)
    img = frame_bg(c).convert("RGBA")
    ov = Image.new("RGBA", (W, H)); dr = ImageDraw.Draw(ov)
    plot = [to_s((PL[0], PL[1]), c), to_s((PL[2], PL[1]), c), to_s((PL[2], PL[3]), c), to_s((PL[0], PL[3]), c)]
    # glowing outline
    k_out = seg(t, .8, 4.5); pulse = .6 + .4 * math.sin(t * 3)
    if t < 40.5 or t > 44:
        if k_out > 0: glow_line(ov, partial_poly(plot, k_out), pulse)
    # S1 title
    a1 = seg(t, 1.5, 2.3) * (1 - seg(t, 6.0, 6.7))
    text(dr, (W / 2, 300), INFO["kind"], 92, 900, alpha=a1)
    text(dr, (W / 2, 410), INFO["area"], 54, 700, fill=ACC, alpha=a1)
    # S2 length / S3 frontage
    kL = seg(t, 7.0, 8.6) * (1 - seg(t, 13.2, 13.6))
    measure(dr, (plot[1][0] + 45, plot[1][1]), (plot[2][0] + 45, plot[2][1]), f"{INFO['length']} م", kL, (1, 0))
    kF = seg(t, 10.5, 12.0) * (1 - seg(t, 13.2, 13.6))
    measure(dr, (plot[0][0], plot[0][1] - 45), (plot[1][0], plot[1][1] - 45), f"{INFO['front']} م", kF, (0, -1))
    # S4 area fill
    kA = seg(t, 13.8, 15.0) * (1 - seg(t, 18.3, 18.8))
    if kA > 0:
        dr.polygon(plot, fill=ACC + (int(150 * kA),))
        text(dr, (W / 2, plot[0][1] - 170), f"{INFO['size']} م²", 120, 900, alpha=kA)
        text(dr, (W / 2, plot[0][1] - 75), "مساحة الأرض", 46, 700, alpha=kA)
    # S5-S6 floors (extruded blocks)
    kE = seg(t, 18.9, 20.2) * (1 - seg(t, 31.0, 31.4))
    if kE > 0:
        hs = [to_s((HOUSE[0], HOUSE[1]), c), to_s((HOUSE[2], HOUSE[3]), c)]
        fh = 210 * kE
        for i, (lab_on, col) in enumerate([(seg(t, 21.8, 22.6) * (1 - seg(t, 26.4, 26.8)), ACC),
                                            (seg(t, 26.6, 27.4), ACC)]):
            y0 = hs[0][1] - fh * i; dx = 70 * kE * (i + 1)
            base = (214, 190, 150)
            fc = tuple(int(lerp(b_, c_, lab_on)) for b_, c_ in zip(base, col))
            front = [(hs[0][0], hs[1][1] - fh * i), (hs[1][0], hs[1][1] - fh * i),
                     (hs[1][0], hs[1][1] - fh * (i + 1)), (hs[0][0], hs[1][1] - fh * (i + 1))]
            dr.polygon(front, fill=fc + (235,), outline=(255, 255, 255, 255))
            for wx in np.linspace(hs[0][0] + 40, hs[1][0] - 80, 4):
                wy = hs[1][1] - fh * (i + 1) + fh * .25
                dr.rectangle([wx, wy, wx + 45, wy + fh * .45], fill=(40, 50, 62, 230))
        top = hs[1][1] - fh * 2
        dr.polygon([(hs[0][0], top), (hs[1][0], top), (hs[1][0], top - (hs[1][1] - hs[0][1]) * .25 * kE),
                    (hs[0][0], top - (hs[1][1] - hs[0][1]) * .25 * kE)], fill=(236, 220, 190, 235), outline=WHITE + (255,))
        a5 = seg(t, 19.4, 20.2) * (1 - seg(t, 21.2, 21.6))
        text(dr, (W / 2, 330), INFO["floors"], 110, 900, alpha=a5)
        for j, lab in enumerate(INFO["ground"]):
            k = seg(t, 22.6 + j * 1.6, 23.6 + j * 1.6) * (1 - seg(t, 26.4, 26.8))
            st = ((hs[0][0] + hs[1][0]) / 2 + (j * 2 - 1) * 120, hs[1][1] - fh * .5)
            e = curved_arrow(dr, st, (W / 2 + (j * 2 - 1) * 230, 1640 + j * 110), k, 120)
            if e and k > .8: pill(dr, (W / 2 + (j * 2 - 1) * 230, 1660 + j * 110), lab, 46, (k - .8) / .2)
        for j, lab in enumerate(INFO["upper"]):
            k = seg(t, 27.6 + j * 1.5, 28.6 + j * 1.5)
            st = ((hs[0][0] + hs[1][0]) / 2 + (j * 2 - 1) * 120, hs[1][1] - fh * 1.5)
            e = curved_arrow(dr, st, (W / 2 + (j * 2 - 1) * 230, 330 + j * 120), k, -140)
            if e and k > .8: pill(dr, (W / 2 + (j * 2 - 1) * 230, 310 + j * 120), lab, 50, (k - .8) / .2)
        text(dr, (W / 2, 1830), "الطابق الأرضي" if t < 26.8 else "الطابق الأول", 44, 700, fill=ACC,
             alpha=seg(t, 21.8, 22.4))
    # S7 pool / elevator, S8 roof / garden
    for i, (a, b, anchor, pos) in enumerate([(31.6, 33.6, (POOL[0] + 40, POOL[1] + 15), (W / 2, 600)),
                                              (33.8, 35.6, (PCX + 30, PCY), (W / 2, 520)),
                                              (36.0, 38.2, (HOUSE[0] + 60, HOUSE[1] + 60), (W / 2, 470)),
                                              (38.2, 40.4, (PL[2] - 30, PL[1] + 35), (W / 2, 1500))]):
        k = seg(t, a, a + .8) * (1 - seg(t, b - .3, b))
        if k > 0:
            s = to_s(anchor, c)
            curved_arrow(dr, s, (pos[0], pos[1] + 50), k, -100 if pos[1] < s[1] else 100)
            pill(dr, pos, INFO["feats"][i], 58, k)
    # S9 nearby places
    hc = to_s((PCX, PCY), c)
    if t > 42:
        dr.ellipse([hc[0] - 18, hc[1] - 18, hc[0] + 18, hc[1] + 18], fill=ACC + (255,), outline=WHITE + (255,), width=5)
    for i, (p, (nm, dist)) in enumerate(zip(POIS, INFO["pois"])):
        a = 44.5 + i * 2.8
        k = seg(t, a, a + 1.4) * (1 - seg(t, 55.7, 56.2))
        if k > 0:
            s = to_s(p, c)
            e = curved_arrow(dr, hc, s, k, -160)
            if k > .9:
                dr.ellipse([s[0] - 14, s[1] - 14, s[0] + 14, s[1] + 14], fill=WHITE + (255,))
                pill(dr, (s[0], s[1] - 80), f"{nm} · {dist}", 40, (k - .9) / .1)
    a9 = seg(t, 42.5, 43.5) * (1 - seg(t, 55.7, 56.2))
    text(dr, (W / 2, 1760), "مواقع قريبة", 80, 900, alpha=a9)
    img.alpha_composite(ov)
    # S10 end card
    k = seg(t, 56.2, 57.2)
    if k > 0:
        dark = Image.new("RGBA", (W, H), (20, 28, 38, int(150 * k))); img.alpha_composite(dark)
        card = Image.new("RGBA", (W, H)); cd = ImageDraw.Draw(card)
        y = lerp(120, 0, k)
        sh = Image.new("RGBA", (W, H)); ImageDraw.Draw(sh).rounded_rectangle([110, 520 + y + 20, 970, 1420 + y + 20], 50, fill=(0, 0, 0, int(120 * k)))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(25)))
        cd.rounded_rectangle([110, 520 + y, 970, 1420 + y], 50, fill=(255, 255, 255, int(250 * k)))
        cd.ellipse([440, 590 + y, 640, 790 + y], fill=ACC + (int(255 * k),))
        text(cd, (540, 690 + y), "شعار", 54, 900, alpha=k, shadow=False)
        text(cd, (540, 880 + y), INFO["name"], 70, 900, fill=(30, 40, 52), alpha=k, shadow=False)
        text(cd, (540, 970 + y), INFO["slogan"], 44, 400, fill=(90, 100, 112), alpha=k, shadow=False)
        for j, p in enumerate(INFO["phones"]):
            cd.text((540, 1100 + y + j * 80), p, font=F(700, 56), fill=ACC + (int(255 * k),), anchor="mm")
        cd.text((540, 1330 + y), INFO["social"], font=F(700, 46), fill=(30, 40, 52, int(255 * k)), anchor="mm")
        img.alpha_composite(card)
    return img.convert("RGB")

# ---------------- audio: ambient pad + whooshes ----------------
def audio(path):
    sr = 44100; n = int(DUR * sr); tt = np.arange(n) / sr; out = np.zeros(n)
    chords = [[220, 277.2, 329.6], [196, 246.9, 293.7], [174.6, 220, 261.6], [196, 246.9, 329.6]]
    for i in range(int(DUR / 4) + 1):
        s0 = int(i * 4 * sr); seg_ = slice(s0, min(n, s0 + int(4.4 * sr)))
        ts = tt[seg_] - i * 4; env = np.minimum(1, ts / 1.2) * np.exp(-ts / 5)
        for f_ in chords[i % 4]:
            out[seg_] += .06 * env * (np.sin(2 * np.pi * f_ * ts) + .3 * np.sin(2 * np.pi * f_ * 2 * ts))
    rng = np.random.default_rng(1)
    for t0 in [k[0] for k in KEYS[1:-1]] + [56.2]:
        s0 = int((t0 - .35) * sr); L = int(.7 * sr)
        if s0 < 0 or s0 + L > n: continue
        noise = rng.standard_normal(L); noise = np.convolve(noise, np.ones(30) / 30, "same")
        out[s0:s0 + L] += .5 * noise * np.hanning(L)
    beat = (np.sin(2 * np.pi * 55 * tt) * np.exp(-((tt % 1.0) * 9))) * .12
    out += beat * np.minimum(1, tt / 3)
    out *= np.minimum(1, (DUR - tt) / 2.5)
    out = np.int16(np.clip(out / np.max(np.abs(out)) * .8, -1, 1) * 32767)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.tobytes())

if __name__ == "__main__":
    if len(sys.argv) > 3:   # preview stills
        for s in map(float, sys.argv[3].split(",")):
            render(s).save(f"{OUT}/still_{s:05.1f}.jpg", quality=88)
        sys.exit()
    audio(f"{OUT}/music.wav")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", f"{OUT}/music.wav",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
                           f"{OUT}/smartmap_reel.mp4"], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        ff.stdin.write(render(i / FPS).tobytes())
        if i % 240 == 0: print("frame", i, flush=True)
    ff.stdin.close(); ff.wait()
