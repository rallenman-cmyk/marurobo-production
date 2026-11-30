# 20本目（80 年前の部品でスマホ）：3D に貼る絵。スマホの画面（字なし）・基板・頭脳の上の細かい模様・光の点・白い床の目盛り
#   決まり：3D の中に字を書かない。本物のスマホ・アプリの見た目をまねしない（色・形は架空）
# python3 make_tex20.py <出力フォルダ>
import os, sys, random
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
SS = 2
NAVY = (24, 38, 74); TEAL = (47, 217, 200); WHITE = (255, 255, 255)


def S(*v): return tuple(int(x * SS) for x in v)


def maru_face(d, cx, cy, r):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(248, 250, 252), outline=(200, 210, 220), width=int(r * 0.04))
    d.ellipse((cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42), fill=(40, 60, 80))
    d.ellipse((cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3), fill=TEAL)


def home():
    """01-01：ふだんの画面（字なし）。色の四角（アプリの印）がならぶ"""
    W_, H_ = 512, 1024
    im = Image.new("RGB", (W_ * SS, H_ * SS), (60, 110, 190)); d = ImageDraw.Draw(im)
    for y in range(H_ * SS):
        c = int(60 + 80 * y / (H_ * SS)); d.line((0, y, W_ * SS, y), fill=(c, 110 + c // 4, 200))
    cols = [(240, 120, 90), (90, 200, 140), (250, 200, 70), (120, 150, 240), (230, 110, 170), (80, 200, 220), (250, 160, 80), (170, 120, 230)]
    for k in range(16):
        x = 40 + (k % 4) * 116; y = 140 + (k // 4) * 140
        d.rounded_rectangle(S(x, y, x + 84, y + 84), radius=20 * SS, fill=cols[k % len(cols)])
    d.rounded_rectangle(S(30, 880, 482, 990), radius=40 * SS, fill=(255, 255, 255, 60))
    for k in range(4):
        x = 52 + k * 112; d.rounded_rectangle(S(x, 893, x + 84, 977), radius=20 * SS, fill=cols[(k * 3) % len(cols)])
    im.resize((W_, H_), Image.LANCZOS).save(os.path.join(OUT, "ph_home.png"))


def photo():
    """01-02「写真をとったり」：写真を見ている画面（空・山・まるロボ。字なし）"""
    W_, H_ = 512, 1024
    im = Image.new("RGB", (W_ * SS, H_ * SS), (16, 18, 22)); d = ImageDraw.Draw(im)
    d.rectangle(S(0, 220, W_, 800), fill=(170, 214, 244))
    d.polygon(S(0, 640, 170, 430, 300, 600, 400, 470, W_, 620, W_, 800, 0, 800), fill=(110, 160, 120))
    d.rectangle(S(0, 700, W_, 800), fill=(140, 190, 120))
    d.ellipse(S(380, 270, 460, 350), fill=(255, 220, 110))
    maru_face(d, 230 * SS, 640 * SS, 90 * SS)
    d.ellipse(S(226, 880, 286, 940), fill=WHITE)
    im.resize((W_, H_), Image.LANCZOS).save(os.path.join(OUT, "ph_photo.png"))


def message():
    """01-02「メッセージを送ったり」：やりとりの画面（吹き出し。字のかわりに線）"""
    W_, H_ = 512, 1024
    im = Image.new("RGB", (W_ * SS, H_ * SS), (236, 244, 250)); d = ImageDraw.Draw(im)
    d.rectangle(S(0, 0, W_, 120), fill=(70, 120, 200)); d.ellipse(S(28, 26, 96, 94), fill=(255, 214, 170))
    for k, (side, w_, h_) in enumerate((("L", 300, 80), ("R", 260, 80), ("L", 220, 60), ("R", 320, 110), ("L", 260, 80))):
        y = 170 + k * 140
        if side == "L":
            d.rounded_rectangle(S(24, y, 24 + w_, y + h_), radius=30 * SS, fill=WHITE); x0 = 50
        else:
            d.rounded_rectangle(S(W_ - 24 - w_, y, W_ - 24, y + h_), radius=30 * SS, fill=(150, 225, 215)); x0 = W_ - w_
        for j in range(max(1, h_ // 40)):
            d.rounded_rectangle(S(x0, y + 22 + j * 30, x0 + w_ - 70 - j * 40, y + 36 + j * 30), radius=7 * SS, fill=(205, 212, 222) if side == "L" else (90, 180, 170))
    d.rectangle(S(0, 900, W_, H_), fill=(250, 252, 255))
    d.rounded_rectangle(S(30, 930, 400, 990), radius=30 * SS, fill=(232, 238, 246)); d.ellipse(S(420, 916, 500, 996), fill=TEAL)
    im.resize((W_, H_), Image.LANCZOS).save(os.path.join(OUT, "ph_msg.png"))


def pcb():
    """基板の模様（19本目と同じ作り）"""
    N = 2048; random.seed(19)
    im = Image.new("RGB", (N, N), (22, 92, 60)); d = ImageDraw.Draw(im)
    for k in range(60):
        x, y = random.randint(0, N), random.randint(0, N)
        for _ in range(random.randint(2, 4)):
            if random.random() < 0.5: x2, y2 = x + random.choice((-1, 1)) * random.randint(80, 500), y
            else: x2, y2 = x, y + random.choice((-1, 1)) * random.randint(80, 500)
            d.line((x, y, x2, y2), fill=(196, 160, 70), width=random.choice((4, 6, 8)))
            x, y = x2, y2
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(214, 182, 96))
    for k in range(300):
        x, y = random.randint(0, N), random.randint(0, N)
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(200, 170, 90))
    im.save(os.path.join(OUT, "pcb.png"))


def grid():
    """頭脳の上の細かい模様（くり返す。濃い灰の地に明るい線）"""
    N = 256; im = Image.new("RGB", (N, N), (38, 42, 50)); d = ImageDraw.Draw(im)
    for k in range(0, N, 32):
        d.line((k, 0, k, N), fill=(120, 130, 145), width=3); d.line((0, k, N, k), fill=(120, 130, 145), width=3)
    for k in range(16, N, 32):
        d.line((k, 0, k, N), fill=(80, 88, 100), width=1)
    im.save(os.path.join(OUT, "grid.png"))


def dots():
    """光の点（今のスイッチの場所）：くり返す 32×32 のます目に点。on は明るい青緑、off は暗い。オン・オフの並びを 4 通り"""
    N = 1024; n = 32; cell = N // n
    for v in range(4):
        rnd = random.Random(100 + v)
        im = Image.new("RGB", (N, N), (0, 0, 0)); d = ImageDraw.Draw(im)
        for i in range(n):
            for j in range(n):
                on = rnd.random() < 0.5
                cx, cy = i * cell + cell // 2, j * cell + cell // 2; r = cell * 0.26
                col = TEAL if on else (10, 52, 50)
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
        im.save(os.path.join(OUT, "dots_%d.png" % v))
    im = Image.new("RGB", (N, N), (0, 0, 0)); d = ImageDraw.Draw(im)            # 全部 on（浮かんだばかり）
    for i in range(n):
        for j in range(n):
            cx, cy = i * cell + cell // 2, j * cell + cell // 2; r = cell * 0.26
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=TEAL)
    im.save(os.path.join(OUT, "dots_all.png"))


def floor():
    """白い床：1 m ごとの細い目盛りの線（1 枚＝1 m。くり返す）"""
    N = 512; im = Image.new("RGB", (N, N), (236, 238, 240)); d = ImageDraw.Draw(im)
    d.line((0, 0, N, 0), fill=(196, 202, 210), width=4); d.line((0, 0, 0, N), fill=(196, 202, 210), width=4)
    for k in range(1, 10):
        x = k * N // 10; d.line((x, 0, x, 10), fill=(214, 218, 224), width=2); d.line((0, x, 10, x), fill=(214, 218, 224), width=2)
    im.save(os.path.join(OUT, "floor_m.png"))


home(); photo(); message(); pcb(); grid(); dots(); floor()
print("ok", sorted(os.listdir(OUT)))
