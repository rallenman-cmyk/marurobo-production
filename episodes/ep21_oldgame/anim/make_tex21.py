# 21本目（昔のゲームの小ささ）：3D に貼る絵を作る（PIL。字は書かない）
#   python3 make_tex21.py <出力フォルダ>   → ground.png（比べる広場の地面：1m の目盛り）・ruler.png（定規：1mm・5mm・1cm の目もり）
#     ruler_m.png（黒板の 1m の定規：1cm・5cm・10cm の目もり）・tv_now.png（今のゲームの絵：きめ細かい景色）・grain.png（つぶの面の模様）
#     sky_win.png（部屋の窓の外）・game/g_NNNN.png（例のゲームの画面。1 秒 12 コマ。game21.py）
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
rnd = random.Random(21)


def ground():
    """比べる広場の地面：明るい草の緑に、1m ごとのうすい線（1 枚で 1m 四方。くり返して貼る）"""
    S = 512; im = Image.new("RGB", (S, S), (118, 178, 92)); d = ImageDraw.Draw(im)
    for _ in range(9000):   # 細かい草の点（色のむら）
        x, y = rnd.randrange(S), rnd.randrange(S); c = rnd.choice([(108, 168, 84), (126, 186, 98), (112, 172, 88), (132, 190, 104)])
        d.point((x, y), fill=c)
    im = im.filter(ImageFilter.GaussianBlur(0.6)); d = ImageDraw.Draw(im)
    w = 5
    d.rectangle((0, 0, S - 1, w - 1), fill=(222, 238, 206)); d.rectangle((0, 0, w - 1, S - 1), fill=(222, 238, 206))
    im.save(os.path.join(OUT, "ground.png"))


def dirt():
    """ゲームの世界の土（地面のふち・遠くの地面）：茶色に濃いつぶ"""
    S = 256; im = Image.new("RGB", (S, S), (150, 104, 66)); d = ImageDraw.Draw(im)
    for _ in range(3000):
        x, y = rnd.randrange(S), rnd.randrange(S); r = rnd.choice([1, 1, 2])
        c = rnd.choice([(132, 90, 56), (164, 118, 78), (122, 84, 52)]); d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    im.save(os.path.join(OUT, "dirt.png"))


def ruler(name, n_small, every_mid, every_big, W=4096, H=256, col=(226, 190, 130)):
    """定規：木の色に、黒い目もりの線（数字は書かない。3D の中に字を書かない決まり）。横に n_small 本の小さい目もり"""
    im = Image.new("RGB", (W, H), col); d = ImageDraw.Draw(im)
    for _ in range(1800):   # 木目
        y = rnd.randrange(H); x = rnd.randrange(W); L = rnd.randrange(60, 400)
        d.line((x, y, x + L, y + rnd.randrange(-2, 3)), fill=(col[0] - 14, col[1] - 14, col[2] - 12), width=1)
    pad = W * 0.02; step = (W - 2 * pad) / n_small
    for i in range(n_small + 1):
        x = pad + i * step
        h = H * (0.62 if i % every_big == 0 else (0.42 if i % every_mid == 0 else 0.26))
        lw = max(2, int(step * 0.12)) if i % every_big else max(3, int(step * 0.16))   # 試しの絵：太くて黒いかたまりに見えた
        d.rectangle((x - lw / 2, 0, x + lw / 2, h), fill=(40, 34, 30))
    im.save(os.path.join(OUT, name))


def tv_now():
    """今のゲームの絵（01-02）：きめ細かい景色（山・湖・森・夕焼け）。どこの作品とも言えない絵。字なし"""
    W, H = 960, 540; im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):   # 夕焼けの空
        u = y / H; c = (int(250 - 90 * u), int(170 - 40 * u), int(120 + 60 * u)); d.line((0, y, W, y), fill=c)
    d.ellipse((620, 150, 720, 250), fill=(255, 236, 190))
    for k, (base, col) in enumerate([(330, (96, 92, 140)), (370, (70, 82, 120)), (410, (48, 70, 88))]):
        pts = [(0, H)]
        for x in range(0, W + 40, 40):
            pts.append((x, base - 60 * math.sin(x / 120 + k) - 30 * math.sin(x / 47 + 2 * k) - rnd.randrange(0, 18)))
        pts.append((W, H)); d.polygon(pts, fill=col)
    d.rectangle((0, 440, W, H), fill=(60, 110, 140))
    for _ in range(260):   # 湖の光
        x, y = rnd.randrange(W), rnd.randrange(445, H); d.line((x, y, x + rnd.randrange(6, 24), y), fill=(240, 200, 160))
    for _ in range(140):   # 手前の森
        x = rnd.randrange(-20, W); h = rnd.randrange(60, 150); y = rnd.randrange(430, 520)
        d.polygon([(x, y), (x + h * 0.22, y - h), (x + h * 0.44, y)], fill=(rnd.randrange(20, 40), rnd.randrange(50, 80), rnd.randrange(40, 60)))
    im.filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(OUT, "tv_now.png"))


def grain():
    """つぶの面の模様：小さな四角（サイコロ）がぎっしり。白にうすい青緑。くり返して貼る"""
    S = 512; im = Image.new("RGB", (S, S), (120, 172, 182)); d = ImageDraw.Draw(im)   # 試しの絵：白すぎて部屋がまっ白に見えた → 青緑の灰色
    n = 64; c = S / n
    for i in range(n):
        for j in range(n):
            x, y = i * c + rnd.uniform(-1.5, 1.5), j * c + rnd.uniform(-1.5, 1.5); v = rnd.randrange(-18, 14)
            d.rectangle((x + 0.8, y + 0.8, x + c - 0.8, y + c - 0.8), fill=(178 + v, 214 + v // 2, 218 + v // 2))
            d.line((x + 0.8, y + c - 1, x + c - 0.8, y + c - 1), fill=(96, 140, 152))
    im.save(os.path.join(OUT, "grain.png"))


def sky_win():
    W, H = 512, 512; im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        u = y / H; d.line((0, y, W, y), fill=(int(150 + 70 * u), int(200 + 40 * u), 250))
    for _ in range(5):
        x, y = rnd.randrange(W), rnd.randrange(60, 300)
        for k in range(5): d.ellipse((x + k * 26 - 30, y - 18 - (k % 2) * 10, x + k * 26 + 30, y + 22), fill=(250, 252, 255))
    d.rectangle((0, 430, W, H), fill=(120, 170, 110))
    im.save(os.path.join(OUT, "sky_win.png"))


ground(); dirt(); grain(); sky_win(); tv_now()
ruler("ruler.png", 300, 5, 10, W=8192)              # 30cm の定規：1mm ごとの目もり（5mm・1cm で長く）。試しの絵：100 本しかなく 3mm ごとだった
ruler("ruler_m.png", 100, 5, 10, col=(210, 176, 120))  # 1m の定規：1cm ごと（5cm・10cm で長く）
print("ok", OUT)
