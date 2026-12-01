# 19本目（メッセージの旅）：3D に貼る絵。スマホの画面（字なし）・ネジのスタンプ・まるロボの写真・基板の模様
#   決まり：3D の中に字を書かない。アプリの本物の画面の見た目をまねしない（色・形は架空）。既読の印は目の形の絵
# python3 make_tex19.py <出力フォルダ>
import os, sys, math, random
from PIL import Image, ImageDraw
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from icons17 import icon, icon5
NAVY = (24, 38, 74); WHITE = (255, 255, 255); TEAL = (47, 217, 200); SKY = (214, 236, 250); GREY = (196, 204, 214)
SS = 2
# 画面の上の決まった場所（0〜1。左上が 0,0）。scenes19.py の SEND・STAMP の位置と同じ
SEND = (0.86, 0.935); STAMP_BTN = (0.14, 0.935); STAMP_PICK = (0.22, 0.70); PHOTO_PICK = (0.50, 0.62)


def screw(d, cx, cy, r):
    """ネジ（横から）：丸い頭と、ななめの線のあるじく"""
    d.rounded_rectangle((cx - r * 0.9, cy - r * 1.05, cx + r * 0.9, cy - r * 0.55), radius=int(r * 0.22), fill=(150, 160, 172), outline=(90, 98, 110), width=max(2, int(r * 0.06)))
    d.rectangle((cx - r * 0.08, cy - r * 1.05, cx + r * 0.08, cy - r * 0.75), fill=(90, 98, 110))
    d.polygon([(cx - r * 0.38, cy - r * 0.55), (cx + r * 0.38, cy - r * 0.55), (cx + r * 0.30, cy + r * 0.95), (cx, cy + r * 1.2), (cx - r * 0.30, cy + r * 0.95)], fill=(176, 184, 196), outline=(90, 98, 110))
    for k in range(6):
        y = cy - r * 0.45 + k * r * 0.24
        d.line((cx - r * 0.36, y + r * 0.12, cx + r * 0.36, y - r * 0.02), fill=(100, 108, 120), width=max(2, int(r * 0.07)))


def maru_face(d, cx, cy, r):
    """まるロボの顔（白い球・青緑の目・アンテナ）"""
    d.line((cx + r * 0.2, cy - r * 0.95, cx + r * 0.45, cy - r * 1.45), fill=(120, 128, 140), width=max(2, int(r * 0.08)))
    d.ellipse((cx + r * 0.33, cy - r * 1.6, cx + r * 0.6, cy - r * 1.33), fill=TEAL)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 250, 252), outline=(190, 198, 208), width=max(2, int(r * 0.05)))
    d.ellipse((cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42), fill=(30, 40, 52))
    d.ellipse((cx - r * 0.28, cy - r * 0.28, cx + r * 0.28, cy + r * 0.28), fill=TEAL)
    d.ellipse((cx - r * 0.12, cy - r * 0.2, cx + r * 0.02, cy - r * 0.06), fill=WHITE)


def stamp_img():
    im = Image.new("RGBA", (512 * SS, 512 * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20 * SS, 20 * SS, 492 * SS, 492 * SS), radius=80 * SS, fill=(255, 246, 214), outline=(240, 190, 80), width=10 * SS)
    screw(d, 256 * SS, 250 * SS, 170 * SS)
    im.resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, "stamp_screw.png"))


def photo_img():
    im = Image.new("RGB", (512 * SS, 512 * SS), (178, 218, 244)); d = ImageDraw.Draw(im)
    d.rectangle((0, 380 * SS, 512 * SS, 512 * SS), fill=(150, 200, 140))
    d.ellipse((380 * SS, 40 * SS, 470 * SS, 130 * SS), fill=(255, 220, 110))
    maru_face(d, 250 * SS, 270 * SS, 150 * SS)
    im.resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, "photo_maru.png"))


def screen(name, kind):
    """スマホの画面（縦 512×1024）。字は書かない。上の帯（相手の顔の丸）・話の所・下の帯（スタンプのボタン・送信の矢印）"""
    W_, H_ = 512, 1024
    S = lambda *v: tuple(int(x * SS) for x in v)
    im = Image.new("RGB", (W_ * SS, H_ * SS), (236, 244, 250)); d = ImageDraw.Draw(im)
    d.rectangle(S(0, 0, W_, 120), fill=(70, 120, 200))                          # 上の帯（架空の色）
    d.ellipse(S(28, 26, 96, 94), fill=(255, 214, 170)); d.ellipse(S(44, 40, 80, 76), fill=(120, 80, 60))   # 相手（友だち）の顔の丸
    d.rounded_rectangle(S(112, 48, 300, 72), radius=12 * SS, fill=(150, 185, 230))   # 名前の所（字なし。線だけ）
    d.rectangle(S(0, 900, W_, H_), fill=(250, 252, 255)); d.line(S(0, 900, W_, 900), fill=GREY, width=2 * SS)
    # 下の帯：スタンプのボタン（にこにこの丸）・入力の所（線）・送信の矢印
    cx, cy = STAMP_BTN[0] * W_, STAMP_BTN[1] * H_
    d.ellipse(S(cx - 34, cy - 34, cx + 34, cy + 34), fill=(255, 205, 80)); d.arc(S(cx - 18, cy - 10, cx + 18, cy + 20), 20, 160, fill=NAVY, width=5 * SS)
    d.ellipse(S(cx - 14, cy - 14, cx - 6, cy - 6), fill=NAVY); d.ellipse(S(cx + 6, cy - 14, cx + 14, cy - 6), fill=NAVY)
    d.rounded_rectangle(S(110, cy - 30, 380, cy + 30), radius=30 * SS, fill=(232, 238, 246))
    sx, sy = SEND[0] * W_, SEND[1] * H_
    d.ellipse(S(sx - 44, sy - 44, sx + 44, sy + 44), fill=TEAL if kind != "home" else (150, 210, 205))
    d.polygon(S(sx - 20, sy - 24, sx + 26, sy, sx - 20, sy + 24, sx - 10, sy), fill=WHITE)
    # 話の所：相手のこれまでの吹き出し（左・字なしの線）
    d.rounded_rectangle(S(24, 170, 330, 250), radius=30 * SS, fill=WHITE)
    for k in range(2): d.rounded_rectangle(S(50, 192 + k * 30, 290 - k * 80, 206 + k * 30), radius=7 * SS, fill=(205, 212, 222))
    if kind == "stamp":          # スタンプを選ぶ板（下の半分）。ネジに丸い光
        d.rectangle(S(0, 560, W_, 900), fill=(248, 240, 222))
        stamps = ["screw", "star", "flower", "cup", "sun", "apple"]
        for k, st in enumerate(stamps):
            x = 90 + (k % 3) * 166; y = 650 + (k // 3) * 150
            if st == "screw":
                d.ellipse(S(x - 66, y - 66, x + 66, y + 66), outline=TEAL, width=10 * SS)
                screw(d, x * SS, y * SS, 52 * SS)
            else:
                icon5(d, st, x * SS, y * SS, 44 * SS)
    if kind == "photo":          # 写真を選ぶ板（ます目の写真）。まるロボの写真に丸い光
        d.rectangle(S(0, 480, W_, 900), fill=(232, 236, 242))
        for k in range(6):
            x = 14 + (k % 3) * 166; y = 494 + (k // 3) * 200
            col = [(170, 200, 230), (200, 180, 150), (160, 200, 160), (220, 200, 170), (190, 190, 220), (210, 170, 170)][k]
            d.rectangle(S(x, y, x + 152, y + 186), fill=col)
            if k == 1:
                pi = Image.open(os.path.join(OUT, "photo_maru.png")).resize((152 * SS, 186 * SS)); im.paste(pi, S(x, y))
                d.rectangle(S(x - 5, y - 5, x + 157, y + 191), outline=TEAL, width=10 * SS)
    if kind in ("sent", "read"):  # 右に、送ったスタンプと写真
        screw(d, 380 * SS, 380 * SS, 70 * SS)
        pi = Image.open(os.path.join(OUT, "photo_maru.png")).resize((210 * SS, 210 * SS)); im.paste(pi, S(270, 500))
        d.rounded_rectangle(S(266, 496, 484, 714), radius=14 * SS, outline=WHITE, width=6 * SS)
        if kind == "read":        # 既読の印：小さな目の形（字なし）
            for (ex, ey) in ((228, 440), (228, 690)):
                d.ellipse(S(ex - 26, ey - 14, ex + 26, ey + 14), fill=WHITE, outline=(70, 120, 200), width=4 * SS)
                d.ellipse(S(ex - 9, ey - 9, ex + 9, ey + 9), fill=(70, 120, 200))
    im.resize((W_, H_), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))


def pcb():
    """基板の模様（緑の地に、金色の細い線と丸い点）。上から見て、町の道のように"""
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


def tag_imgs():
    """包みの札 3 枚（v1 のコメント「札それぞれにもイメージできるもの書いて、今の真っ白な状態じゃなくてね」）。字・数字は書かない（SKILL：3D に字を書かない）
       あて先＝赤い印の立つ大きな建物（06-05 で向かう先）・送り主＝まるロボの家（赤い屋根）・番号＝並んだ包みの中の「この 1 つ」"""
    W_, H_ = 440 * SS, 560 * SS
    def base():
        im = Image.new("RGB", (W_, H_), (250, 250, 247)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((14 * SS, 14 * SS, W_ - 14 * SS, H_ - 14 * SS), radius=30 * SS, outline=(200, 206, 214), width=6 * SS)
        return im, d
    # あて先
    im, d = base(); cx = W_ / 2
    x0, x1, y0, y1 = cx - 110 * SS, cx + 110 * SS, 210 * SS, 500 * SS
    d.polygon([(x0 - 20 * SS, y0), (cx, y0 - 60 * SS), (x1 + 20 * SS, y0)], fill=(70, 120, 200))
    d.rectangle((x0, y0, x1, y1), fill=(150, 160, 178))
    for i in range(3):
        for j in range(4): d.rectangle((x0 + 28 * SS + i * 62 * SS, y0 + 26 * SS + j * 58 * SS, x0 + 62 * SS + i * 62 * SS, y0 + 60 * SS + j * 58 * SS), fill=(255, 238, 170))
    # 赤い印（地図のピン）
    px, py = cx, 95 * SS
    d.ellipse((px - 52 * SS, py - 52 * SS, px + 52 * SS, py + 52 * SS), fill=(226, 64, 60))
    d.polygon([(px - 40 * SS, py + 32 * SS), (px + 40 * SS, py + 32 * SS), (px, py + 110 * SS)], fill=(226, 64, 60))
    d.ellipse((px - 20 * SS, py - 20 * SS, px + 20 * SS, py + 20 * SS), fill=WHITE)
    im.resize((440, 560), Image.LANCZOS).save(os.path.join(OUT, "tag_dest.png"))
    # 送り主：まるロボの家（赤い屋根・窓にまるロボの顔）
    im, d = base()
    x0, x1, y0, y1 = cx - 140 * SS, cx + 140 * SS, 250 * SS, 500 * SS
    d.polygon([(x0 - 40 * SS, y0 + 6 * SS), (cx, 80 * SS), (x1 + 40 * SS, y0 + 6 * SS)], fill=(196, 84, 70))
    d.rectangle((x0, y0, x1, y1), fill=(242, 217, 181))
    d.rectangle((cx + 30 * SS, y0 + 80 * SS, cx + 100 * SS, y1), fill=(150, 100, 70))
    d.rectangle((x0 + 30 * SS, y0 + 50 * SS, x0 + 140 * SS, y0 + 150 * SS), fill=(255, 242, 208), outline=(150, 100, 70), width=6 * SS)
    maru_face(d, x0 + 85 * SS, y0 + 108 * SS, 34 * SS)
    im.resize((440, 560), Image.LANCZOS).save(os.path.join(OUT, "tag_from.png"))
    # 番号：1 列に並んだ包み 3 つのうち、1 つだけ黄色の輪と矢印（「何番目の包みか」）
    im, d = base()
    bw = 110 * SS
    bw = 112 * SS
    pos = [(cx - 1.5 * bw - 18 * SS, 300 * SS), (cx - 0.5 * bw, 300 * SS), (cx + 0.5 * bw + 18 * SS, 300 * SS)]   # 1 列に 3 つ。まん中が「この包み」
    for k, (bx, by) in enumerate(pos):
        d.rounded_rectangle((bx, by, bx + bw, by + bw), radius=10 * SS, fill=(47, 201, 184), outline=(28, 150, 138), width=5 * SS)
        for q in range(3): d.rectangle((bx + 14 * SS + q * 30 * SS, by + 52 * SS, bx + 34 * SS + q * 30 * SS, by + 80 * SS), fill=WHITE)
    bx, by = pos[1]
    d.rounded_rectangle((bx - 14 * SS, by - 14 * SS, bx + bw + 14 * SS, by + bw + 14 * SS), radius=18 * SS, outline=(245, 190, 40), width=12 * SS)
    d.polygon([(bx + bw / 2 - 50 * SS, 190 * SS), (bx + bw / 2 + 50 * SS, 190 * SS), (bx + bw / 2, 262 * SS)], fill=(245, 190, 40))
    d.rectangle((bx + bw / 2 - 18 * SS, 110 * SS, bx + bw / 2 + 18 * SS, 194 * SS), fill=(245, 190, 40))
    im.resize((440, 560), Image.LANCZOS).save(os.path.join(OUT, "tag_num.png"))


def router_maps():
    """4章：機械の上の面の地図（字なし）。まん中に自分の印、となりへの短い線 3 本と、となりの機械の小さな印だけ。その先は白い（13-03「となりの道しか描いてない」）"""
    N = 512 * SS
    for k, angs in enumerate(((0, 120, 230), (20, 150, 260), (350, 100, 200))):
        im = Image.new("RGB", (N, N), (246, 246, 240)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((10 * SS, 10 * SS, N - 10 * SS, N - 10 * SS), radius=30 * SS, outline=(190, 196, 204), width=8 * SS)
        c = N / 2
        for a_ in angs:
            x1 = c + math.cos(math.radians(a_)) * 150 * SS; y1 = c - math.sin(math.radians(a_)) * 150 * SS
            d.line((c, c, x1, y1), fill=(47, 201, 184), width=22 * SS)
            d.rounded_rectangle((x1 - 26 * SS, y1 - 26 * SS, x1 + 26 * SS, y1 + 26 * SS), radius=6 * SS, fill=(150, 158, 170))
            # その先は点線で消えていく（知らない）
            for j in range(3):
                xa = c + math.cos(math.radians(a_)) * (190 + j * 26) * SS; ya = c - math.sin(math.radians(a_)) * (190 + j * 26) * SS
                d.ellipse((xa - 5 * SS, ya - 5 * SS, xa + 5 * SS, ya + 5 * SS), fill=(205, 210, 216))
        d.rounded_rectangle((c - 44 * SS, c - 44 * SS, c + 44 * SS, c + 44 * SS), radius=10 * SS, fill=(80, 88, 100))
        d.ellipse((c - 14 * SS, c - 14 * SS, c + 14 * SS, c + 14 * SS), fill=(80, 230, 140))
        d.rounded_rectangle((c - 62 * SS, c - 62 * SS, c + 62 * SS, c + 62 * SS), radius=14 * SS, outline=(255, 201, 40), width=12 * SS)   # v4 のコメント「隣の道の表現わかりにくい」→ 2D の小窓（_near_map）と同じ黄色のわく＝この機械
        im.resize((512, 512), Image.LANCZOS).save(os.path.join(OUT, "router_map%d.png" % k))



def app_imgs():
    """5章：付けかえたあとの札（友だちのスマホ＝スマホの画面にハート）と、引き出しのかべの印（いろいろな人。字なし）"""
    W_, H_ = 440 * SS, 560 * SS
    im = Image.new("RGB", (W_, H_), (250, 250, 247)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((14 * SS, 14 * SS, W_ - 14 * SS, H_ - 14 * SS), radius=30 * SS, outline=(200, 206, 214), width=6 * SS)
    cx = W_ / 2
    d.rounded_rectangle((cx - 110 * SS, 70 * SS, cx + 110 * SS, 500 * SS), radius=34 * SS, fill=NAVY)
    d.rounded_rectangle((cx - 90 * SS, 110 * SS, cx + 90 * SS, 450 * SS), radius=12 * SS, fill=(255, 226, 232))
    hx, hy, r = cx, 260 * SS, 36 * SS                                    # ハート（友だちの印）
    d.ellipse((hx - 2 * r, hy - r, hx, hy + r), fill=(230, 70, 110)); d.ellipse((hx, hy - r, hx + 2 * r, hy + r), fill=(230, 70, 110))
    d.polygon([(hx - 2 * r + 4 * SS, hy + 14 * SS), (hx + 2 * r - 4 * SS, hy + 14 * SS), (hx, hy + 2.3 * r)], fill=(230, 70, 110))
    im.resize((440, 560), Image.LANCZOS).save(os.path.join(OUT, "tag_friend.png"))
    cols = [(90, 150, 230), (240, 190, 60), (120, 190, 120), (190, 120, 200), (230, 120, 90), (80, 190, 200)]
    for k, c in enumerate(cols):                                          # 引き出しの前の印：いろいろな人（顔の丸と体）
        im = Image.new("RGB", (256 * SS, 256 * SS), (236, 240, 246)); d = ImageDraw.Draw(im)
        d.ellipse((96 * SS, 40 * SS, 160 * SS, 104 * SS), fill=c); d.rounded_rectangle((70 * SS, 116 * SS, 186 * SS, 220 * SS), radius=40 * SS, fill=c)
        im.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT, "drawer_%d.png" % k))
    im = Image.open(os.path.join(OUT, "tag_friend.png")).convert("RGB").resize((200, 254), Image.LANCZOS)
    bg = Image.new("RGB", (256, 256), (255, 236, 240)); bg.paste(im, (28, 1)); bg.save(os.path.join(OUT, "drawer_friend.png"))


def friend_imgs():
    """23-01〜23-03：画面の内側から見上げた友だちの顔（ふつう・にっこり）。16-01 の小窓の友だちと同じ色（はだ・オレンジの服・こい紺）。字なし"""
    for kind in ("n", "s"):
        W_ = 1024 * SS; im = Image.new("RGB", (W_, W_), (232, 226, 214)); d = ImageDraw.Draw(im)
        cx, cy, r = W_ / 2, W_ * 0.47, W_ * 0.30
        d.rounded_rectangle((cx - r * 1.25, cy + r * 0.85, cx + r * 1.25, W_ + 40 * SS), radius=int(r * 0.5), fill=(230, 120, 90))   # 服（16-01 と同じ色）
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 214, 180))                                                         # 顔
        d.chord((cx - r * 1.04, cy - r * 1.08, cx + r * 1.04, cy + r * 0.55), 180, 360, fill=(70, 48, 40))                      # かみ
        d.ellipse((cx - r * 1.02, cy - r * 0.45, cx - r * 0.82, cy + r * 0.05), fill=(70, 48, 40)); d.ellipse((cx + r * 0.82, cy - r * 0.45, cx + r * 1.02, cy + r * 0.05), fill=(70, 48, 40))
        ex, ey = r * 0.38, cy + r * 0.08
        if kind == "n":
            for sx in (-1, 1): d.ellipse((cx + sx * ex - 22 * SS, ey - 26 * SS, cx + sx * ex + 22 * SS, ey + 26 * SS), fill=NAVY)
            d.line((cx - 50 * SS, cy + r * 0.55, cx + 50 * SS, cy + r * 0.55), fill=(170, 80, 70), width=12 * SS)
        else:
            for sx in (-1, 1): d.arc((cx + sx * ex - 40 * SS, ey - 30 * SS, cx + sx * ex + 40 * SS, ey + 40 * SS), 200, 340, fill=NAVY, width=14 * SS)   # 目を細めて笑う
            d.chord((cx - 120 * SS, cy + r * 0.25, cx + 120 * SS, cy + r * 0.78), 0, 180, fill=(190, 70, 70))
            for sx in (-1, 1): d.ellipse((cx + sx * r * 0.62 - 50 * SS, cy + r * 0.32 - 28 * SS, cx + sx * r * 0.62 + 50 * SS, cy + r * 0.32 + 28 * SS), fill=(250, 170, 160))   # ほお
        im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(OUT, "friend_%s.png" % kind))


def japan_map():
    """24-04〜25-07：日本の地図の板（形だけ。字なし）。海はうすい水色、陸は緑。形は overlays19.py の _JP（14-07 の小窓と同じ）を角を丸めて使う"""
    import re, map19 as MP
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "overlays19.py"), encoding="utf-8").read()
    i0 = src.index("\n_JP = [") + 7; dep = 0
    for i1 in range(i0, len(src)):
        dep += {"[": 1, "]": -1}.get(src[i1], 0)
        if dep == 0: break
    JP = eval(src[i0:i1 + 1])
    W_ = 2400; Hm = int(W_ * (MP.LAT_B - MP.LAT_A) * MP.KY / ((MP.LON_B - MP.LON_A) * MP.KX))
    im = Image.new("RGB", (W_, Hm), (176, 214, 238)); d = ImageDraw.Draw(im)
    def px(lo, la): return ((lo - MP.LON_A) / (MP.LON_B - MP.LON_A) * W_, (MP.LAT_B - la) / (MP.LAT_B - MP.LAT_A) * Hm)
    def smooth(pts, n=3):
        for _ in range(n):
            q = []
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
            pts = q
        return pts
    for poly in JP:
        pp = [px(*q) for q in smooth(poly)]
        d.polygon(pp, fill=(232, 238, 226), outline=None)                     # 海べ（うすい砂の色のふち）
        d.line(pp + [pp[0]], fill=(214, 226, 206), width=18)
    for poly in JP:
        d.polygon([px(*q) for q in smooth(poly)], fill=(150, 196, 128))
    im.save(os.path.join(OUT, "japan_map.png")); print("japan_map", im.size)


router_maps()
friend_imgs()
japan_map()
app_imgs()
tag_imgs()
stamp_img(); photo_img()
for nm, kd in (("ph_home", "home"), ("ph_stamp", "stamp"), ("ph_photo", "photo"), ("ph_sent", "sent"), ("ph_read", "read")):
    screen(nm, kd)
pcb()
print("ok", sorted(os.listdir(OUT)))
