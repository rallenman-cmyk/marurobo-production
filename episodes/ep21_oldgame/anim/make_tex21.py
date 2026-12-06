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


def screen4():
    """3章の方眼紙にぬる、例のゲームの 1 画面（横 256 × たて 240。色は 4 色だけ：空色・白・緑・茶）。字・本物のゲームの形なし"""
    SKY, WH, GR, BR = (126, 200, 240), (248, 248, 248), (79, 168, 74), (168, 114, 74)
    W, H = 256, 240; im = Image.new("RGB", (W, H), SKY); d = ImageDraw.Draw(im)
    def puff(cx, cy, w, h, col):   # 5 つのこぶの形（雲・草むら。例のゲームと同じ形）
        for dx, dy, rr in ((-0.38, 0.15, 0.55), (-0.18, -0.15, 0.7), (0.05, -0.25, 0.8), (0.27, -0.1, 0.7), (0.43, 0.15, 0.52)):
            x, y, R_ = cx + dx * w, cy + dy * h, rr * h * 0.6
            d.ellipse((x - R_, y - R_, x + R_, y + R_), fill=col)
    for cx, cy in ((48, 40), (150, 28), (220, 56)): puff(cx, cy, 44, 18, WH)
    gy = 200
    d.rectangle((0, gy, W, H), fill=BR)
    for x in range(0, W, 16): d.line((x, gy + 4, x, H), fill=(150, 100, 64) if False else BR)
    d.rectangle((0, gy, W, gy + 4), fill=GR)
    for cx in (30, 180): puff(cx, gy - 8, 44, 18, GR)
    for k in range(3): d.rectangle((112 + k * 16, 136, 112 + k * 16 + 14, 150), fill=BR)   # 宙に浮いた茶色の四角（足場）
    d.rectangle((112, 136, 160, 137), fill=WH)
    d.ellipse((72, gy - 16, 86, gy - 2), fill=WH)          # 主人公（白い丸）。目は空色
    d.ellipse((81, gy - 12, 85, gy - 8), fill=SKY)     # 目は右へ寄せる（まるロボの横顔。まん中だと輪に見えた）
    im.save(os.path.join(OUT, "screen4.png"))


screen4()
print("ok screen4")


# ---------------------------------------------------------------- 4章：四角（8 × 8 マス）の絵・四角の画面・押して作る世界
SKY4, WH4, GR4, BR4 = (126, 200, 240), (248, 248, 248), (79, 168, 74), (168, 114, 74)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan21 as _P21
_PUFF = _P21.PUFF                  # 雲・草むらの形（8 × 8。plan21 に置いて、2D の絵（overlays21）と同じ形を使う）


def tile8(k):
    """四角 1 つの絵（8 × 8 マス。色は 4 色だけ）。雲と草むらは同じ形（5章：インクの色を変える）"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import plan21 as P
    im = Image.new("RGB", (8, 8), SKY4); px = im.load()
    if k in (P.K_CLOUD, P.K_BUSH):
        col = WH4 if k == P.K_CLOUD else GR4
        for y in range(8):
            for x in range(8):
                if _PUFF[y][x] == "W": px[x, y] = col
    elif k == P.K_BLOCK:                        # 石のブロック：白い石に、茶の影（下と右）とひび（レンガ・茶の四角は、実在のゲームに似るので使わない）
        for y in range(8):
            for x in range(8): px[x, y] = WH4
        for i in range(8): px[i, 7] = BR4; px[7, i] = BR4
        px[2, 2] = BR4; px[3, 3] = BR4; px[3, 4] = BR4
    elif k == P.K_GROUND:                       # 地面：茶に、白い小石の点（レンガの線は、実在のゲームに似るので使わない）
        for y in range(8):
            for x in range(8): px[x, y] = BR4
        for (x, y) in ((1, 1), (5, 2), (2, 5), (6, 6)): px[x, y] = WH4
    return im


def tiles4():
    import plan21 as P
    for nm, mp in (("ts", P.ts_map()), ("st", P.st_map())):
        H, W = len(mp), len(mp[0])
        pic = Image.new("RGB", (W * 8, H * 8)); kind = Image.new("L", (W, H))
        for r in range(H):
            for c in range(W):
                pic.paste(tile8(mp[r][c]), (c * 8, r * 8)); kind.putpixel((c, r), mp[r][c] * 40)
        pic.save(os.path.join(OUT, "tiles_%s.png" % nm)); kind.save(os.path.join(OUT, "tiles_%s_kind.png" % nm))
    # 押して作る世界：四角ごとに絵が出る時刻（16 ビット。REV_T0〜REV_T1 を 0〜65535 に）
    rv = Image.new("I;16", (P.ST_W, P.ST_H))
    for r in range(P.ST_H):
        for c in range(P.ST_W):
            u = (P.st_reveal(c, r) - REV_T0) / (REV_T1 - REV_T0); rv.putpixel((c, r), int(max(0, min(1, u)) * 65535))
    rv.save(os.path.join(OUT, "tiles_st_rev.png"))
    for k in range(5): tile8(k).resize((64, 64), Image.NEAREST).save(os.path.join(OUT, "tile_%d.png" % k))   # はんこの絵（1 つずつ）


REV_T0, REV_T1 = 480.0, 510.0                    # 絵が出る時刻の表の幅（秒。シェーダーと同じ）
tiles4()
print("ok tiles4")


def tiles5():
    """5章：インクをつけて押した雲（白・水色）と草むら（緑・こい緑）。形は 4章の雲の四角と同じ（_PUFF）。下の 2 段を影の色に。押す紙（空 4 段・地面 1 段）"""
    import plan21 as P
    def ink_tile(c1, c2):
        im = Image.new("RGB", (8, 8), SKY4); px = im.load()
        for y in range(8):
            for x in range(8):
                if _PUFF[y][x] == "W": px[x, y] = c2 if y >= 5 else c1
        return im
    h2 = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    ink_tile(h2(P.INK_CLOUD[0]), h2(P.INK_CLOUD[1])).resize((64, 64), Image.NEAREST).save(os.path.join(OUT, "tile5_cloud.png"))
    ink_tile(h2(P.INK_BUSH[0]), h2(P.INK_BUSH[1])).resize((64, 64), Image.NEAREST).save(os.path.join(OUT, "tile5_bush.png"))
    pic = Image.new("RGB", (P.P5_W * 8, P.P5_H * 8))
    for r in range(P.P5_H):
        for c in range(P.P5_W): pic.paste(tile8(P.K_GROUND if r == P.P5_H - 1 else P.K_SKY), (c * 8, r * 8))
    pic.save(os.path.join(OUT, "tiles_p5.png"))


tiles5()
print("ok tiles5")


def tiles6():
    """6章：主人公のはんこの絵（右向き・左向き）と、小さな押す紙（空の色）"""
    import plan21 as P
    def hero(flip):
        im = Image.new("RGB", (8, 8), SKY4); px = im.load()
        for y in range(8):
            for x in range(8):
                ch = P.HERO8[y][7 - x if flip else x]
                if ch == "W": px[x, y] = WH4
                elif ch == "T": px[x, y] = (38, 186, 176)
                elif ch == "A": px[x, y] = (200, 204, 210)
        return im
    hero(False).resize((64, 64), Image.NEAREST).save(os.path.join(OUT, "tile6_hero_r.png"))
    hero(True).resize((64, 64), Image.NEAREST).save(os.path.join(OUT, "tile6_hero_l.png"))
    pic = Image.new("RGB", (P.P6_W * 8, P.P6_H * 8))
    for r in range(P.P6_H):
        for c in range(P.P6_W): pic.paste(tile8(P.K_SKY), (c * 8, r * 8))
    pic.save(os.path.join(OUT, "tiles_p6.png"))


tiles6()
print("ok tiles6")
