# 21本目：例のゲームの画面（S03 のテレビ・09-02 の小窓）。40 年前のゲームのような、横に進むゲームを、この回のために作った絵（点の絵）
#   本物のゲームに似せない（決まり）：主人公はまるロボの体に似せた白い丸（目は青緑の点 1 つ・アンテナ）。敵は顔のない黒い丸い影。
#   石のブロックは角の丸い灰色の四角（レンガの模様・「？」の印なし）。雲・草むらは 5 つのこぶの丸い形（目なし。本物の「3 つのこぶ」にしない）。土管・コインなし
#   画面の右上に、世界の番号を示す丸 8 つ（字は書かない。03-05 で左から順に光る）
#   python3 game21.py <出力フォルダ>   → <出力>/game/g_NNNN.png（1 秒 24 コマ。T_G0 から T_G1 まで）と game_still.png（小窓用）
import os, sys, math
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import timing as T
import plan21 as PL
PW, PH = 256, 144                      # 点の絵の大きさ（16:9。テレビの画面に合わせる）
SCALE = 4                              # 書き出すときに 4 倍（1024×576。点がつぶれないよう、ニアレストで）
SKY = (126, 196, 242); DIRT = (168, 112, 70); DIRT2 = (140, 92, 58); GRASS = (88, 176, 82); GRASS2 = (64, 148, 64)
STONE = (150, 156, 166); STONE2 = (112, 118, 130); WHITE = (250, 252, 255); TEAL = (47, 217, 200); ENEMY = (40, 36, 48)
GROUND_Y = 116                         # 地面の上の線（点）
HERO_X = 70                            # 主人公の画面の場所（横は止まって、世界が左へ流れる）
SPEED = 34.0                           # 1 秒に進む点
T_JUMP1 = PL.T_GAME_JUMP1; T_JUMP2 = PL.T_GAME_JUMP2   # 声の「跳びこえ」「よけて」の時刻に跳ぶ
JDUR = 0.62; JH = 26


def wx(t):
    """世界の進み（点）。T_G0 から進む"""
    return max(0.0, t - PL.T_G0) * SPEED


# ブロック・敵の世界の場所：跳ぶ時刻のまん中で、主人公の真下に来るように置く
BLOCK_X = HERO_X + wx(T_JUMP1 + JDUR / 2)
ENEMY_X0 = HERO_X + wx(T_JUMP2 + JDUR / 2)   # 敵はその場で足ぶみ（歩かせるとブロックに重なって通りぬけた。試しの絵）
CLOUDS = [(40, 22), (150, 34), (260, 18), (380, 30), (500, 24), (640, 36), (760, 20)]
BUSHES = [(20, 0), (210, 0), (430, 0), (600, 0), (820, 0)]
STONES = []   # 飾りの石は置かない（主人公の体を通りぬけた。試しの絵）


def blob(d, cx, cy, w, h, col, col2):
    """5 つのこぶの丸い形（雲・草むらで同じ形。色だけ変える＝5章の話の伏線。本物の 3 つのこぶにしない）"""
    r = h * 0.5
    for k, (dx, dy, rr) in enumerate([(-0.38, 0.15, 0.55), (-0.18, -0.15, 0.7), (0.05, -0.25, 0.8), (0.27, -0.1, 0.7), (0.43, 0.15, 0.52)]):
        x, y, R_ = cx + dx * w, cy + dy * h, rr * r * 1.2
        d.ellipse((x - R_, y - R_ + 1, x + R_, y + R_ + 1), fill=col2)
    for k, (dx, dy, rr) in enumerate([(-0.38, 0.15, 0.55), (-0.18, -0.15, 0.7), (0.05, -0.25, 0.8), (0.27, -0.1, 0.7), (0.43, 0.15, 0.52)]):
        x, y, R_ = cx + dx * w, cy + dy * h, rr * r * 1.2
        d.ellipse((x - R_, y - R_, x + R_, y + R_), fill=col)


def stone(d, x, y, s=14):
    d.rounded_rectangle((x, y, x + s - 1, y + s - 1), radius=3, fill=STONE2)
    d.rounded_rectangle((x, y, x + s - 2, y + s - 2), radius=3, fill=STONE)
    d.line((x + 3, y + 3, x + s - 6, y + 3), fill=(190, 196, 204))


def hero(d, x, y, t):
    """主人公：白い丸（直径 14 点）に青緑の目、短いアンテナ（まるロボの形）。走るとき少しはずむ"""
    bob = 1 if int(t * 8) % 2 else 0
    y = y - bob
    d.line((x + 7, y - 4, x + 7, y), fill=(200, 204, 210)); d.point((x + 7, y - 5), fill=TEAL)
    d.ellipse((x, y, x + 13, y + 13), fill=(196, 202, 212)); d.ellipse((x, y, x + 12, y + 12), fill=WHITE)
    d.ellipse((x + 7, y + 4, x + 11, y + 8), fill=TEAL)


def enemy(d, x, y, t):
    """敵：足のない黒い丸（ぽよぽよはずむ）。顔なし。本物の敵の形（足のある山形）に似せない（試しの絵で似て見えたので直した）"""
    b = int(2 * abs(math.sin(t * 5)))
    d.ellipse((x, y + 2 - b, x + 13, y + 14 - b), fill=ENEMY)
    d.ellipse((x + 3, y + 4 - b, x + 6, y + 7 - b), fill=(90, 84, 104))


def frame(t):
    """時刻 t（動画の秒）の画面（PW×PH）"""
    im = Image.new("RGB", (PW, PH), SKY); d = ImageDraw.Draw(im)
    W = wx(t)
    for (x, y) in CLOUDS:
        X = x - W * 0.5   # 雲は遠いので半分の速さ
        X = (X % 900) - 60
        blob(d, X, y, 34, 14, WHITE, (214, 230, 246))
    for (x, _) in BUSHES:
        X = ((x - W) % 1000) - 60
        blob(d, X, GROUND_Y - 6, 34, 14, GRASS, GRASS2)
    for (x, k) in STONES:
        X = ((x - W) % 1000) - 60; stone(d, int(X), GROUND_Y - 14 * (k + 1))
    # 地面
    d.rectangle((0, GROUND_Y, PW, PH), fill=DIRT)
    off = int(W) % 16
    for x in range(-off, PW, 16):
        d.rectangle((x, GROUND_Y, x + 15, GROUND_Y + 3), fill=GRASS); d.line((x, GROUND_Y + 4, x, PH), fill=DIRT2)
    for y in range(GROUND_Y + 12, PH, 12): d.line((0, y, PW, y), fill=DIRT2)
    # 跳びこえるブロック（2 段）
    bx = int(BLOCK_X - W)
    for k in range(2): stone(d, bx, GROUND_Y - 14 * (k + 1))
    # 敵（左へ歩く）
    ex = ENEMY_X0 - W
    if ex > -20: enemy(d, int(ex), GROUND_Y - 15, t)
    # 主人公（跳ぶ）
    hy = GROUND_Y - 14
    for tj in (T_JUMP1, T_JUMP2):
        if tj <= t <= tj + JDUR:
            u = (t - tj) / JDUR; hy -= JH * 4 * u * (1 - u) * (1.5 if tj == T_JUMP1 else 1.0)
    hero(d, HERO_X, int(hy), t)
    # 世界の番号の丸 8 つ（右上。03-05 で左から順に光る。それまでは 1 つ目だけ）
    lit = 1
    if t >= PL.T_W8_0:
        lit = min(8, 1 + int((t - PL.T_W8_0) / PL.W8_STEP) + 1)
    for i in range(8):
        x = PW - 8 - (8 - i) * 10; y = 6
        d.ellipse((x, y, x + 7, y + 7), fill=(255, 214, 72) if i < lit else (58, 92, 128))
    # 03-06：音符の形の光（ふわふわ流れる。字ではない形）
    if PL.T_NOTES0 <= t <= PL.T_NOTES1:
        for k in range(4):
            u = ((t - PL.T_NOTES0) * 0.35 + k * 0.25) % 1.0
            x = int(30 + k * 52 + 6 * math.sin(t * 3 + k)); y = int(80 - 60 * u)
            d.ellipse((x, y + 6, x + 6, y + 11), fill=(255, 236, 120)); d.line((x + 5, y, x + 5, y + 8), fill=(255, 236, 120), width=2)
    return im


def big(t):
    return frame(t).resize((PW * SCALE, PH * SCALE), Image.NEAREST)


if __name__ == "__main__":
    out = os.path.join(sys.argv[1], "game"); os.makedirs(out, exist_ok=True)
    n = int(round((PL.T_G1 - PL.T_G0) * 24)) + 1
    for k in range(n):
        big(PL.T_G0 + k / 24).save(os.path.join(out, "g_%04d.png" % (k + 1)))
    big(PL.T_G0 + 4.0).save(os.path.join(sys.argv[1], "game_still.png"))
    print("game frames", n, PL.T_G0, PL.T_G1, "block", BLOCK_X, "enemy", ENEMY_X0)
