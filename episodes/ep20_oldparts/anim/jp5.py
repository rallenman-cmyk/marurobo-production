# 20本目 5章（S14）の 2D：想像の場面 E（日本の夜の地図）の絵と、5章の札の部品。絵コンテ表：../絵コンテ_5章.md
#   地図の素材は japan_map.py が tex20 に作る（jp_base.png・jp_land.png・jp_lights.json。国土地理院ベクトルタイルから。字は描かない）
#   frame(t)：E14 の場面の 1 枚（1280×720 RGB）。組み立て（assemble.py）が 3D の絵の代わりに使う（E14 は 3D を描かない）
#   町の明かり：点を「消える順」で 48 の組に分け、組ごとの光の絵を先に作っておく（毎コマは組を足すだけ）
import os, sys, math, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import timing as T
import plan20 as PL
s, e, wp = T.s, T.e, T.wp
TEX20 = os.environ.get("TEX20") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex20")
NB = 48
LIGHT = np.array((255, 214, 120), np.float32)
_J = {}


def _ss(a, b, t):
    u = min(1.0, max(0.0, (t - a) / max(1e-6, b - a))); return u * u * (3 - 2 * u)


def _load():
    if _J: return _J
    base = Image.open(os.path.join(TEX20, "jp_base.png")).convert("RGB")
    land = Image.open(os.path.join(TEX20, "jp_land.png")).convert("L")
    J = json.load(open(os.path.join(TEX20, "jp_lights.json")))
    _J["base2"] = base; _J["land2"] = land; _J["tokyo"] = tuple(J["tokyo"])
    _J["base"] = np.asarray(base.resize((1280, 720), Image.LANCZOS), np.float32)
    _J["land"] = np.asarray(land.resize((1280, 720), Image.BILINEAR), np.float32)[..., None] / 255.0
    bins = [[] for _ in range(NB)]
    for x, y, br, o in J["pts"]: bins[min(NB - 1, int(o * NB))].append((x, y, br))
    L = []
    for pts in bins:
        im = Image.new("L", (1280, 720), 0); d = ImageDraw.Draw(im)
        for x, y, br in pts: d.ellipse((x - 0.8, y - 0.8, x + 0.8, y + 0.8), fill=int(255 * br))
        g = np.asarray(im.filter(ImageFilter.GaussianBlur(2.5)), np.float32) + np.asarray(im, np.float32) * 0.6
        L.append(g / 255.0 * 0.7)          # 試しの絵：点が重なって白くつぶれた → 弱く
    _J["bins"] = np.stack(L, 0)                          # (48, 720, 1280)
    yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32)
    r = np.sqrt(((xx - 640) / 700) ** 2 + ((yy - 360) / 420) ** 2)
    _J["vig"] = (1.0 - 0.55 * np.clip((r - 0.55) / 0.6, 0, 1) ** 1.5)[..., None]   # 想像の場面：ふちを暗く
    _J["sq"] = _tokyo_sq(); _J["oki"] = J["oki_box"]
    return _J


def _tokyo_sq():
    """東京の真ん中の機械（109 万台）：橙に光る小さな四角（本当の大きさ 13.5 km は地図で約 4 px。見えるように 14 px と光のにじみ）"""
    im = Image.new("L", (1280, 720), 0); d = ImageDraw.Draw(im); x, y = _J["tokyo"]
    d.rectangle((x - 7, y - 7, x + 7, y + 7), fill=255)                  # 確認役：9 px では 390px で 2〜3px の点 → 14 px と、広いにじみ
    a = np.asarray(im, np.float32) / 255.0; g = np.asarray(im.filter(ImageFilter.GaussianBlur(12)), np.float32) / 255.0 * 2.2
    return a, g


# ---------------------------------------------------------------- 時刻ごとの決まり
def lights_level(t):
    """組ごとの明るさ（0〜1）。14-04「次々に」で日本のはし（組 0）から東京（組 47）へ消える。
    14-16 の小窓では、東京から外へもどる"""
    k = np.arange(NB, dtype=np.float32) / (NB - 1)
    if t < PL.T_DARK0: return np.ones(NB, np.float32)
    toff = PL.T_DARK0 + k * (PL.T_DARK1 - PL.T_DARK0)
    return np.clip(1.0 - (t - toff) / 0.25, 0, 1)   # 確認役：14-14 で一度つけ直すと「なぜ今ついた？」になる → 消えたまま


def land_glow(t):
    """14-11：日本の陸が黄色くうすく光る（この夏いちばん電気を使っていた時間）"""
    return 0.6 * _ss(wp("14-11", "日本中") - 0.1, wp("14-11", "日本中") + 0.5, t) * (1 - _ss(s("14-12") + 0.2, s("14-12") + 0.8, t))


def dim(t):
    """札・図を重ねる間、地図をうすく（0〜1 の暗さ）"""
    d0 = _ss(s("14-06") - 0.2, s("14-06") + 0.3, t) * (1 - _ss(s("14-07") - 0.1, s("14-07") + 0.4, t))
    d1 = _ss(s("14-08") - 0.1, s("14-08") + 0.4, t) * (1 - _ss(s("14-11") - 0.1, s("14-11") + 0.4, t))
    d2 = _ss(s("14-12") - 0.1, s("14-12") + 0.4, t) * (1 - _ss(s("14-14") - 0.1, s("14-14") + 0.4, t))
    return 0.5 * max(d0, d1, d2)


def tokyo_glow(t):
    """東京の橙の四角の明るさ。14-07「109万台」でぱっと明るく、14-05 はゆっくり明るくなったり暗くなったり"""
    g = 1.0
    if s("14-05") <= t < s("14-06"): g = 0.75 + 0.35 * math.sin((t - s("14-05")) * 2 * math.pi / 1.6)
    tp = wp("14-07", "109万台") - 0.05
    if tp <= t < tp + 1.2: g = 1.0 + 1.2 * (1 - (t - tp) / 1.2)
    return g


VIEW = None


def view(t):
    """ゆっくり寄る：(倍率, 画面のまん中にする地図の場所)。日本全体 → 14-05 で東京へ → 14-08 から日本全体へもどる"""
    global VIEW
    if VIEW is None:
        # 確認役：右上の数の札が北海道を隠した → 0.85 倍で、日本を左へ（北海道の東のはしが x 700 より左・上下は字幕の帯の上）
        tk = _load()["tokyo"]; c0 = (904.0, 380.0); ck = (tk[0], tk[1] - 20); Z0 = 0.85
        VIEW = [(PL.T_E0, Z0, c0), (s("14-05"), Z0 * 1.04, c0), (e("14-05") + 0.3, 1.5, ck), (e("14-07") + 0.3, 1.6, ck),
                (s("14-08") + 1.5, Z0, c0), (s("14-10"), Z0 * 1.02, c0), (s("14-13"), Z0 * 1.05, c0), (s("14-14"), Z0 * 1.06, c0), (PL.T_E1 + 0.7, Z0, c0)]
    for (ta, za, ca), (tb, zb, cb) in zip(VIEW, VIEW[1:]):
        if t < tb:
            u = _ss(ta, tb, t); return za + (zb - za) * u, (ca[0] + (cb[0] - ca[0]) * u, ca[1] + (cb[1] - ca[1]) * u)
    return VIEW[-1][1], VIEW[-1][2]


def to_screen(t, p):
    """地図の場所（1280×720 の地図の上）→ いまの画面の場所（寄っているので動く）"""
    z, c = view(t)
    return (640 + (p[0] - c[0]) * z, 360 + (p[1] - c[1]) * z)


def compose(t, lv=None, tg=None, lg=0.0, dm=0.0):
    J = _load()
    lv = lights_level(t) if lv is None else lv
    li = np.minimum(1.3, np.tensordot(lv, J["bins"], axes=1))[..., None]
    img = J["base"] + li * LIGHT
    img = img * (1 - J["land"] * lg) + J["land"] * lg * np.array((255, 214, 90), np.float32)   # 確認役：足すと青と混ざって泥の色になった → 陸を黄色に置きかえる
    a, g = J["sq"]; tg = tokyo_glow(t) if tg is None else tg
    img = img + (a[..., None] * np.array((255, 150, 50), np.float32) + g[..., None] * np.array((255, 120, 30), np.float32) * 1.6) * tg
    img = img * (1 - dm)
    return img


def frame(t):
    """E14 の 1 枚：地図＋町の明かり＋東京の四角。ゆっくり寄る。ふちを暗く（想像の場面）"""
    J = _load()
    img = compose(t, lg=land_glow(t))
    z, c = view(t)
    ko = 1.0 - _ss(0.95, 1.15, z)                        # 確認役：寄ると、沖縄の枠の角だけが L の字の線で見えた → 寄る間は枠ごと消す
    if ko < 1.0:
        bx, by, bw, bh = J["oki"]
        x0, y0, x1, y1 = int(bx - 4), int(by - 4), int(bx + bw + 5), int(by + bh + 5)
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * ko + np.array((8, 14, 34), np.float32) * (1 - ko)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    if abs(z - 1.0) > 1e-3 or abs(c[0] - 640) > 0.5 or abs(c[1] - 360) > 0.5:
        w_, h_ = 1280 / z, 720 / z
        im = im.transform((1280, 720), Image.EXTENT, (c[0] - w_ / 2, c[1] - h_ / 2, c[0] + w_ / 2, c[1] + h_ / 2), Image.BICUBIC, fillcolor=(8, 14, 34))
    out = np.asarray(im, np.float32)
    im_ = imag(t)                                        # 確認役：本物の夜の写真に見え、どこまでが「もしも」か分からない → もしもの間だけ紫に寄せ、ふちを濃く
    if im_ > 0: out = out * (1 - 0.3 * im_) + np.array((70, 30, 120), np.float32) * 0.3 * im_
    vg = 1 - (1 - J["vig"]) * (1 + 0.8 * im_)
    dm_ = dim(t)
    if dm_ > 0:                                          # 2 回目の確認役：暗くすると東京の四角まで茶色くくすんだ → 四角のにじみの所は暗くしない
        a_, g_ = J["sq"]; mk = Image.fromarray(np.clip((a_ + g_ * 0.6) * 255, 0, 255).astype(np.uint8))
        if abs(z - 1.0) > 1e-3 or abs(c[0] - 640) > 0.5 or abs(c[1] - 360) > 0.5:
            w_, h_ = 1280 / z, 720 / z
            mk = mk.transform((1280, 720), Image.EXTENT, (c[0] - w_ / 2, c[1] - h_ / 2, c[0] + w_ / 2, c[1] + h_ / 2), Image.BILINEAR)
        m_ = np.clip(np.asarray(mk, np.float32)[..., None] / 255.0, 0, 1)
        out = out * (1 - dm_ * (1 - m_))
    out = out * vg                                       # 地図を小さくしたので、外側も同じように暗くする（地図の中だけ暗くすると四角が見えた）
    rg = ring(t)
    if rg > 0:                                           # 東京の四角のまわりに、光る輪（14-05・14-07・14-13）
        q = to_screen(t, J["tokyo"]); pim = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(pim, "RGBA")
        r = 26 + 6 * math.sin(t * 2 * math.pi / 1.2)
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), outline=(255, 150, 50, int(230 * rg)), width=5)
        return pim
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def imag(t):
    """もしもの場面（明かりが消える・足りなくなる）の強さ。本当の数字（14-06〜14-13）の間は 0"""
    a_ = _ss(PL.T_E0, PL.T_E0 + 0.6, t) * (1 - _ss(s("14-06") - 0.3, s("14-06") + 0.3, t))
    b_ = _ss(s("14-14") - 0.3, s("14-14") + 0.3, t)
    return max(a_, b_)


def ring(t):
    """東京の四角の輪：言う時に出す"""
    r = 0.0
    for a_, b_ in ((s("14-05") + 0.3, e("14-05") + 0.3), (wp("14-07", "109万台"), e("14-07") + 0.3), (s("14-13"), wp("14-13", "1日中") - 0.1), (wp("14-14", "スマホ1台") + 0.8, e("14-14") + 0.3)):
        r = max(r, _ss(a_, a_ + 0.3, t) * (1 - _ss(b_ - 0.2, b_, t)))
    return r


def pip(t):
    """14-16 の小窓：日本の夜の地図で、東京から外へ明かりがもどる（2 秒）"""
    k = np.arange(NB, dtype=np.float32) / (NB - 1)
    ton = PL.T_BACK5 + (1 - k) * 2.0
    lv = np.clip((t - ton) / 0.3, 0, 1)
    img = np.clip(compose(t, lv=lv, tg=1.0 - _ss(PL.T_OFF5, PL.T_OFF5 + 0.5, t)), 0, 255).astype(np.uint8)
    im = Image.fromarray(img).crop((200, 10, 1010, 600))          # 日本の本州〜北海道・九州と、左上の沖縄の枠が入る所
    return im
