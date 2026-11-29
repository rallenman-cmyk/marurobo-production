# 19本目（メッセージの旅）：3D の上に重ねる 2D（札・吹き出し・題名・時計・小窓の絵）。17本目の overlays.py の作りを写した
#   一覧 EVENTS：(始め, 終わり, 種類, 中身)。時刻は声の時刻（timing.py。言葉に合わせる所は wp）。絵コンテ表：../絵コンテ_v1.md
#   決まり：札の答えは、その言葉を言う瞬間に出す。字幕の帯（y 560 より下）に置かない。下の字幕と同じことを上に書かない（単語・数字・ラベルだけ）
#   字の大きさ：数字は 56 以上、ほかは 44〜48（1280×720）。3D の中に字を書かないので、字は全部ここ
#   色：まるロボの包み＝青緑。注目・だめ＝赤
import os, sys, math
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep04_robot", "look"))
import design as D
import timing as T
s, e, w, wp = T.s, T.e, T.w, T.wp
YEL = (255, 201, 40); NAVY = D.NAVY; WHITE = (255, 255, 255); RED = (226, 58, 48)
ORANGE = (255, 138, 31); TEAL = D.TEAL; BLUE = (52, 120, 230); GREY = (190, 198, 210)
SUB_TOP = 560
TEX19 = os.environ.get("TEX19") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex19")
_cache = {}
EVENTS = None


# ---------------------------------------------------------------- 時計（03-04 から出したまま。動く所だけ進め、説明のあいだは止める）
def clock_keys():
    K = [(0.0, 0.0), (s("03-07") + 0.3, 0.0), (e("03-07") + 0.6, 0.001),
         (wp("04-02", "ネジ") + 0.4, 0.001), (wp("04-02", "ネジ") + 2.6, 0.004),
         (s("05-02") + 0.1, 0.004), (s("05-02") + 2.4, 0.008),
         (s("08-01") + 0.2, 0.008), (s("08-02") + 0.3, 0.010), (wp("08-06", "着いて") - 0.1, 0.030),
         # 2章・3章：下りる・地面の下（0.030→0.033）→ 説明は止める → 光の線の中（→0.040）→ 止める → 建物を通りぬける（→0.045。11-07）
         (s("09-01") + 0.3, 0.030), (e("09-04"), 0.033), (s("10-01") + 0.3, 0.033), (e("10-03"), 0.040), (s("11-01") + 0.2, 0.040), (e("11-03"), 0.045)]
    return K


def clock_val(t):
    K = clock_keys(); v = K[0][1]
    for (ta, va), (tb, vb) in zip(K, K[1:]):
        if t <= ta: return va
        if t <= tb: return va + (vb - va) * (t - ta) / max(1e-6, tb - ta)
        v = vb
    return v


def clock_sprite(v, big=False):
    key = ("clock", round(v, 3), big)
    if key not in _cache:
        sz = 64 if big else 50
        def dr(d, W_, H_, ss, img):
            f = D.font(sz * ss); fs = D.font(int(sz * 0.62) * ss)
            tx = "%.3f" % v; wt = d.textlength(tx, font=f); ws = d.textlength(" 秒", font=fs)
            x0 = W_ / 2 - (wt + ws) / 2
            d.ellipse((x0 - 52 * ss, H_ / 2 - 20 * ss, x0 - 12 * ss, H_ / 2 + 20 * ss), outline=NAVY, width=5 * ss)   # 時計の丸（針 2 本）
            d.line((x0 - 32 * ss, H_ / 2, x0 - 32 * ss, H_ / 2 - 13 * ss), fill=NAVY, width=4 * ss); d.line((x0 - 32 * ss, H_ / 2, x0 - 22 * ss, H_ / 2 + 4 * ss), fill=NAVY, width=4 * ss)
            d.text((x0, H_ / 2), tx, font=f, fill=NAVY, anchor="lm"); d.text((x0 + wt, H_ / 2 + 4 * ss), " 秒", font=fs, fill=NAVY, anchor="lm")
        spr, off = D.card(330 if not big else 420, 86 if not big else 108, draw=dr)
        _cache[key] = spr
    return _cache[key]


# ---------------------------------------------------------------- 一覧
def ev_list():
    E = []
    add = lambda *a: E.append(a)
    # 冒頭
    add(wp("01-02", "お気に入り") - 0.1, e("01-02") + 0.3, "bubble", dict(obj="maru_top", icon="heart"))
    add(wp("01-06", "印") + 0.3, e("01-06") + 0.4, "bubble", dict(obj="maru_top", icon="?"))
    add(s("02-01") - 0.05, e("02-01") + 0.3, "tag", dict(text="送信 → 届く：0.2 秒ほど", pos=(640, 92), size=52))
    add(s("02-04") + 0.5, s("02-04") + 2.1, "bubble", dict(obj="maru_top", icon="?"))
    add(s("02-05") - 0.05, e("02-07") + 0.4, "shatter", dict(t_split=wp("02-05", "かけら") - 0.1, t_more=s("02-06") + 0.1, t_join=wp("02-07", "元どおり") - 0.4))
    add(wp("02-06", "2,000個") - 0.1, e("02-06") + 0.3, "tag", dict(text="約 2,000 個", pos=(308, 395), size=56, bg=YEL))
    add(s("03-01") - 0.05, e("03-01") + 0.5, "title", {})
    add(s("03-03") + 0.1, s("03-03") + 2.0, "slow", {})
    add(s("03-04") - 0.05, 1e9, "clock", {})
    add(s("03-05") - 0.05, e("03-05") + 0.3, "tag", dict(text="0.2 秒で届く場合の目安", pos=(1060, 142), size=44))
    # 1章
    add(s("04-03") + 0.3, s("04-03") + 1.9, "bubble", dict(obj="maru_top", icon="?"))
    add(wp("04-06", "あ") - 0.1, e("04-07") + 0.4, "charnum", dict(t2=wp("04-07", "い") - 0.1, t_num=wp("04-06", "12354") - 0.1))
    add(s("04-08") - 0.05, e("04-09") + 0.4, "pixel", dict(t_zoom=s("04-09") + 0.1))
    add(s("04-11") + 0.1, e("04-11") + 0.3, "conv", dict(t_w=wp("04-11", "電波") - 0.1, t_l=wp("04-11", "光") - 0.1))
    add(wp("05-04", "パケット") - 0.1, e("05-04") + 0.4, "tag", dict(text="パケット", obj="packet", dy=-170, size=56, bg=YEL))
    for k_, (lid, wd, tx) in enumerate((("06-02", "あて先", "あて先"), ("06-06", "送り主", "送り主"), ("06-09", "番号", "番号"))):
        add(wp(lid, wd) - 0.1, e("06-12") + 0.3, "tag", dict(text=tx, pos=(1140, 160 + 76 * k_), size=48, bg=TEAL, fg=WHITE))   # 時計（右上）の下へ（下の 2D の点検：時計に重なった）
    add(wp("06-05", "大きな建物") - 0.3, e("06-12") + 0.3, "bldg", dict(pos=(985, 160)))
    add(s("06-03") - 0.05, e("06-04") + 0.4, "envelope", dict(side="front", t_x=wp("06-04", "ありません") - 0.2))
    add(s("06-07") - 0.05, e("06-08") + 0.4, "envelope", dict(side="back", t_ret=wp("06-08", "送り主") - 0.4))
    add(s("06-10") + 0.3, s("06-10") + 1.9, "bubble", dict(obj="maru_top", icon="?"))
    add(wp("07-02", "480文字") - 0.2, e("07-04") + 0.3, "tag", dict(text="1 つの包み：日本語で約 480 文字まで", pos=(640, 470), size=48))   # 小窓と時計に重なった → 小窓の下（字幕の帯の上）
    add(s("07-03") - 0.05, e("07-03") + 0.4, "genkou", {})
    add(s("08-07") - 0.05, e("08-07") + 0.4, "map", {})
    add(s("08-08") - 0.05, e("08-08") + 0.3, "clockbig", {})
    add(s("08-10") + 0.9, s("08-10") + 2.5, "bubble", dict(obj="maru_top", icon="?"))
    # 2章（S09）
    add(s("09-02") - 0.05, 1e9, "minimap", {})
    add(wp("09-08", "光ファイバー") - 0.1, e("09-08") + 0.4, "tag", dict(text="光ファイバー", pos=(640, 92), size=56, bg=YEL))
    add(s("09-09") + 0.4, s("09-09") + 2.0, "bubble", dict(obj="maru_top", icon="?"))
    add(s("09-10") - 0.05, e("09-10") + 0.4, "pip", dict(f="wifi", t_far=wp("09-10", "遠い部屋") - 0.1))
    add(s("09-11") - 0.05, e("09-12") + 0.4, "pip", dict(f="fade", t0=s("09-11"), t_pk=s("09-12") + 0.1, t_x=wp("09-12", "得意") - 0.2))
    add(s("09-13") - 0.05, e("09-13") + 0.4, "pip", dict(f="fiber", t0=s("09-13")))
    add(s("09-14") - 0.05, e("09-14") + 0.4, "pip", dict(f="phonewave", t0=s("09-14")))
    add(s("09-15") - 0.05, e("09-15") + 0.5, "pip", dict(f="route", t_w=wp("09-15", "最初の少し") - 0.1, t_f=wp("09-15", "ほとんど") - 0.1))
    # 3章（S10〜S11）
    add(s("10-03") + 0.2, e("10-03") + 0.3, "bubble", dict(obj="maru_top", icon="dizzy"))
    add(s("10-04") + 0.3, s("10-04") + 1.9, "bubble", dict(obj="maru_top", icon="?"))
    add(s("10-05") - 0.05, e("10-06") + 0.4, "pip", dict(f="tir", t0=s("10-05") + 0.3, t_bend=s("10-06") + 0.1))
    add(wp("10-08", "20万km") - 0.1, e("10-09") + 0.4, "tag", dict(text="1 秒に 約 20 万 km", pos=(640, 470), size=56, bg=YEL))
    add(s("10-09") - 0.05, e("10-09") + 0.5, "pip", dict(f="earth", t0=wp("10-09", "地球") + 0.2, t1=e("10-09") - 0.1))
    add(wp("10-10", "空気の中の光") - 0.1, e("10-10") + 0.4, "tag", dict(text="空気の中の光の 約 3 分の 2", pos=(640, 470), size=48))
    add(s("10-11") + 0.3, s("10-11") + 1.9, "bubble", dict(pos=(330, 260), icon="!"))   # v3 の点検：寄りのカットで頭の上が画面の外になり、左上のすみに出た → 頭の右上に置く
    add(wp("11-02", "携帯の会社") - 0.1, e("11-02") + 0.4, "tag", dict(text="携帯の会社の建物", pos=(640, 92), size=52))
    add(s("11-03") + 0.6, s("11-03") + 2.2, "bubble", dict(obj="maru_top", icon="!"))
    add(s("11-04") - 0.05, e("11-06") + 0.5, "pip", dict(f="summary", t1=s("11-05") - 0.05, t2=s("11-06") - 0.05))
    add(s("11-07") - 0.05, e("11-07") + 0.4, "clockbig", {})
    return E


def sfx_list():
    """札・図に合わせて鳴らす音：(時刻, 種類, 大きさ)"""
    L = []
    L.append((s("02-01"), "pop", 0.3))
    L.append((wp("02-05", "かけら") - 0.1, "paper", 0.3)); L.append((wp("02-07", "元どおり") - 0.4, "shimmer", 0.3))
    L.append((s("03-01"), "pop", 0.35)); L.append((s("03-03") + 0.1, "rewind", 0.3)); L.append((s("03-04"), "pi", 0.3))
    L.append((wp("04-06", "12354") - 0.1, "pi", 0.3)); L.append((wp("04-07", "い") - 0.1, "pi", 0.3)); L.append((s("04-09") + 0.1, "pi", 0.3))
    L.append((wp("05-04", "パケット") - 0.1, "pop", 0.3))
    L.append((s("06-03"), "paper", 0.3)); L.append((wp("06-04", "ありません") - 0.2, "x_mark", 0.3)); L.append((s("06-07"), "paper", 0.3))
    L.append((wp("06-05", "大きな建物") - 0.3, "pop", 0.25))
    L.append((wp("07-02", "480文字") - 0.2, "pop", 0.3)); L.append((s("07-03"), "paper", 0.3))
    L.append((s("08-07"), "swish", 0.25)); L.append((s("08-08"), "pi", 0.3))
    L.append((wp("09-08", "光ファイバー") - 0.1, "pi", 0.3)); L.append((wp("09-12", "得意") - 0.2, "x_mark", 0.25))
    L.append((wp("10-08", "20万km") - 0.1, "pi", 0.3))
    for k in range(5): L.append((wp("10-09", "地球") + 0.2 + (e("10-09") - 0.3 - wp("10-09", "地球")) * (k + 1) / 5, "pi", 0.18))
    L.append((s("11-05") - 0.05, "pop", 0.25)); L.append((s("11-06") - 0.05, "pop", 0.25)); L.append((s("11-07"), "pi", 0.3))
    return L


# ---------------------------------------------------------------- 絵
def _pop(t, t0, t1):
    k = D.ease_out_back((t - t0) / 0.3) if t - t0 < 0.3 else 1.0
    a = 1.0 if t1 - t > 0.2 else max(0.0, (t1 - t) / 0.2)
    return max(0.05, k), a


def _paste(base, spr, cx, cy, k=1.0, a=1.0):
    if k != 1.0:
        spr = spr.resize((max(1, int(spr.width * k)), max(1, int(spr.height * k))), Image.LANCZOS)
    if a < 1.0:
        al = spr.getchannel("A").point(lambda v: int(v * a)); spr = spr.copy(); spr.putalpha(al)
    base.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))


def tag_sprite(text, size=48, bg=WHITE, fg=None):
    key = ("tag", text, size, bg, fg)
    if key not in _cache: _cache[key] = D.pill(text, size, fg=fg or NAVY, bg=bg)
    return _cache[key]


def bubble_sprite(kind):
    key = ("bub", kind)
    if key not in _cache:
        def dr(d, cx, cy, ss, img):
            f = D.font(80 * ss)
            if kind in ("?", "!"): D.ctext(d, (cx, cy), kind, f, NAVY if kind != "!" else D.ORANGE)
            elif kind == "dizzy":                          # 目が回る：うずまき 2 つ
                for ox in (-24, 24):
                    pts = [(cx + ox * ss + math.cos(u * 0.35) * u * 0.9 * ss, cy + math.sin(u * 0.35) * u * 0.9 * ss) for u in range(0, 22)]
                    d.line(pts, fill=NAVY, width=5 * ss)
            elif kind == "heart":
                r_ = 26 * ss
                d.ellipse((cx - r_, cy - r_ * 0.8, cx, cy + r_ * 0.2), fill=RED); d.ellipse((cx, cy - r_ * 0.8, cx + r_, cy + r_ * 0.2), fill=RED)
                d.polygon([(cx - r_ * 0.97, cy - r_ * 0.15), (cx + r_ * 0.97, cy - r_ * 0.15), (cx, cy + r_)], fill=RED)
        _cache[key] = D.bubble(120, 110, (0, 0), draw=dr)
    return _cache[key]


def title_sprite():
    key = ("title",)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f = D.font(64 * ss); y_, n_ = "メッセージ", "に乗ったら？"
            wy, wn = d.textlength(y_, font=f), d.textlength(n_, font=f); x0 = W_ / 2 - (wy + wn) / 2
            D.ctext(d, (x0 + wy / 2, H_ / 2), y_, f, (214, 150, 0)); D.ctext(d, (x0 + wy + wn / 2, H_ / 2), n_, f, NAVY)
        _cache[key] = D.card(1000, 230, draw=dr)[0]
    return _cache[key]


def _frame(im):
    """小窓の白いわく（556×318。字のない絵を入れる）"""
    fr = Image.new("RGBA", (556, 318), (255, 255, 255, 255)); fr.paste(im.convert("RGB").resize((544, 306), Image.LANCZOS), (6, 6))
    return fr


def _img(name):
    if name not in _cache: _cache[name] = Image.open(os.path.join(TEX19, name)).convert("RGBA")
    return _cache[name]


def shatter_sprite(t, p):
    """02-05〜02-07：写真が四角いかけらに割れる → さらに細かく → 集まって元どおり"""
    W_, H_ = 544, 306
    im = Image.new("RGB", (W_, H_), (236, 244, 250)); ph = _img("photo_maru.png").convert("RGB").resize((240, 240))
    n = 1
    if t >= p["t_split"]: n = 4
    if t >= p["t_more"]: n = 10
    if t >= p["t_join"]: n = 1
    spread = 0.0
    if p["t_split"] <= t < p["t_join"]: spread = min(1.0, (t - p["t_split"]) / 0.5)
    if t >= p["t_join"] - 0.0 and t < p["t_join"] + 0.6: spread = max(0.0, 1.0 - (t - p["t_join"]) / 0.6); n = 10
    if t >= p["t_join"] + 0.6: n = 1; spread = 0.0
    cs = 240 // n
    import random
    rnd = random.Random(5)
    for i in range(n):
        for j in range(n):
            piece = ph.crop((i * cs, j * cs, (i + 1) * cs, (j + 1) * cs))
            dx = (i - n / 2 + 0.5) * 18 * spread + rnd.uniform(-40, 40) * spread; dy = (j - n / 2 + 0.5) * 12 * spread + rnd.uniform(-25, 25) * spread
            im.paste(piece, (int(W_ / 2 - 120 + i * cs + dx), int(H_ / 2 - 120 + j * cs + dy)))
            if n > 1 and spread > 0.05:
                ImageDraw.Draw(im).rectangle((int(W_ / 2 - 120 + i * cs + dx), int(H_ / 2 - 120 + j * cs + dy), int(W_ / 2 - 120 + (i + 1) * cs + dx) - 1, int(H_ / 2 - 120 + (j + 1) * cs + dy) - 1), outline=(255, 255, 255), width=1)
    return _frame(im)


def charnum_sprite(t, p):
    """04-06・04-07：「あ」→ 12354、「い」→ 12356（カード）"""
    def dr(d, W_, H_, ss, img):
        fb = D.font(96 * ss); fn = D.font(64 * ss)
        rows = [("あ", "12354", t >= p["t_num"])]
        if t >= p["t2"]: rows.append(("い", "12356", True))
        for r, (ch, num, show) in enumerate(rows):
            y = (H_ / 2) if len(rows) == 1 else (H_ * (0.3 + 0.42 * r))
            D.ctext(d, (W_ * 0.24, y), ch, fb, NAVY)
            if show:
                d.line((W_ * 0.38 * 1, y, W_ * 0.52, y), fill=TEAL, width=8 * ss)
                d.polygon([(W_ * 0.52, y - 16 * ss), (W_ * 0.56, y), (W_ * 0.52, y + 16 * ss)], fill=TEAL)
                D.ctext(d, (W_ * 0.76, y), num, fn, (214, 120, 0))
    return D.card(620, 300 if t >= p["t2"] else 200, draw=dr)[0]


def pixel_sprite(t, p):
    """04-08・04-09：スタンプの絵に細かいます目 → 1 つのますに寄って「色 → 数字」"""
    W_, H_ = 544, 306
    im = Image.new("RGB", (W_, H_), (236, 244, 250)); st = _img("stamp_screw.png").convert("RGB").resize((240, 240))
    im.paste(st, (40, 33)); d = ImageDraw.Draw(im)
    for k in range(0, 241, 20):
        d.line((40 + k, 33, 40 + k, 273), fill=(120, 130, 150), width=1); d.line((40, 33 + k, 280, 33 + k), fill=(120, 130, 150), width=1)
    if t >= p["t_zoom"]:
        cx, cy = 40 + 120, 33 + 100
        col = st.getpixel((125, 105))
        d.rectangle((cx - 10, cy - 10, cx + 10, cy + 10), outline=RED, width=3)
        d.line((cx + 10, cy, 330, 150), fill=RED, width=3)
        d.rectangle((330, 100, 430, 200), fill=col, outline=NAVY, width=3)
    fr = _frame(im)
    if t >= p["t_zoom"]:
        spr, off = tag_sprite("色 → 数字", 44, YEL); fr.alpha_composite(spr, (fr.width - spr.width - 16, 24))
    return fr


def conv_sprite(t, p):
    """04-11：数字の粒の列 → 電波の輪／光の筋（小さな図）"""
    def dr(d, W_, H_, ss, img):
        y = H_ / 2
        for k in range(8): d.ellipse((30 * ss + k * 26 * ss, y - 9 * ss, 48 * ss + k * 26 * ss, y + 9 * ss), fill=TEAL if k % 2 else (40, 110, 120))
        d.polygon([(255 * ss, y - 14 * ss), (285 * ss, y), (255 * ss, y + 14 * ss)], fill=NAVY)
        if t >= p["t_w"]:
            for r in (20, 36, 52): d.arc((340 * ss - r * ss, y - r * ss, 340 * ss + r * ss, y + r * ss), -50, 50, fill=(90, 180, 230), width=6 * ss)
        if t >= p["t_l"]:
            d.line((430 * ss, y - 26 * ss, 560 * ss, y - 26 * ss), fill=(250, 200, 60), width=8 * ss)
            d.line((430 * ss, y - 26 * ss, 456 * ss, y - 34 * ss), fill=(250, 200, 60), width=8 * ss)
    return D.card(620, 140, draw=dr)[0]


def envelope_sprite(t, p):
    """06-03〜06-08：封筒の表（住所の所は線だけ）・うら・もどる矢印。字なし"""
    W_, H_ = 544, 306
    im = Image.new("RGB", (W_, H_), (236, 244, 250)); d = ImageDraw.Draw(im)
    d.rectangle((92, 50, 452, 256), fill=(255, 250, 236), outline=(200, 180, 140), width=4)
    if p["side"] == "front":
        for k in range(3): d.rectangle((150, 110 + k * 34, 390 - k * 50, 124 + k * 34), fill=(120, 130, 150))
        d.rectangle((396, 64, 436, 112), fill=(230, 120, 120))      # 切手
        if t >= p["t_x"]:
            d.rounded_rectangle((230, 92, 300, 210), radius=10, fill=(40, 44, 52)); d.rectangle((238, 104, 292, 196), fill=(150, 196, 230))
            d.line((210, 80, 320, 222), fill=RED, width=12); d.line((320, 80, 210, 222), fill=RED, width=12)
    else:
        d.polygon([(92, 50), (272, 150), (452, 50)], outline=(200, 180, 140), fill=(250, 242, 222))
        for k in range(2): d.rectangle((300, 190 + k * 26, 430 - k * 40, 202 + k * 26), fill=(120, 130, 150))
        # 送り主の家（左のすみ）。06-08：封筒から家へ、大きな矢印でもどる（通しの点検：前の小さな矢印では、どこへ返るか分からなかった）
        d.polygon([(14, 236), (52, 204), (90, 236)], fill=(184, 87, 74)); d.rectangle((22, 236, 82, 286), fill=(242, 217, 181)); d.rectangle((44, 254, 60, 286), fill=(150, 110, 80))
        if t >= p["t_ret"]:
            u = min(1.0, (t - p["t_ret"]) / 0.8); xe = 300 - (300 - 104) * u
            d.line((300, 262, xe, 262), fill=TEAL, width=14)
            d.polygon([(xe - 26, 262), (xe, 244), (xe, 280)], fill=TEAL)
    return _frame(im)


def bldg_sprite():
    """06-05：遠くの大きな建物（屋根と窓のある高いビル。通しの点検：前の形は、ます目の模様にしか見えなかった）"""
    key = ("bldg",)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            x0, x1, y0, y1 = W_ / 2 - 26 * ss, W_ / 2 + 26 * ss, H_ / 2 - 30 * ss, H_ / 2 + 40 * ss
            d.polygon([(x0 - 6 * ss, y0), (W_ / 2, y0 - 20 * ss), (x1 + 6 * ss, y0)], fill=(70, 120, 200))
            d.rectangle((x0, y0, x1, y1), fill=(150, 160, 178))
            for i in range(3):
                for j in range(4): d.rectangle((x0 + 7 * ss + i * 14 * ss, y0 + 8 * ss + j * 15 * ss, x0 + 15 * ss + i * 14 * ss, y0 + 16 * ss + j * 15 * ss), fill=(255, 238, 170))
            d.rectangle((W_ / 2 - 6 * ss, y1 - 14 * ss, W_ / 2 + 6 * ss, y1), fill=(90, 96, 110))
        _cache[key] = D.card(110, 120, draw=dr)[0]
    return _cache[key]


def genkou_sprite():
    """07-03：原稿用紙 1 枚と、その 2 割ほど（ます目だけ）"""
    W_, H_ = 544, 306
    im = Image.new("RGB", (W_, H_), (236, 244, 250)); d = ImageDraw.Draw(im)
    def sheet(x0, cols):
        d.rectangle((x0, 30, x0 + cols * 12 + 8, 276), fill=WHITE, outline=(200, 120, 110), width=3)
        for c in range(cols):
            for r in range(20): d.rectangle((x0 + 4 + c * 12, 36 + r * 12, x0 + 14 + c * 12, 46 + r * 12), outline=(220, 150, 140), width=1)
    sheet(70, 20); sheet(340, 4)
    return _frame(im)


def map_sprite():
    """08-07：上から見た町の小さな地図。まるロボの家とアンテナを、短い線で"""
    W_, H_ = 544, 306
    im = Image.new("RGB", (W_, H_), (222, 232, 214)); d = ImageDraw.Draw(im)
    for k in range(0, W_, 68): d.line((k, 0, k, H_), fill=(250, 250, 250), width=6)
    for k in range(0, H_, 68): d.line((0, k, W_, k), fill=(250, 250, 250), width=6)
    hx, hy, ax, ay = 150, 200, 380, 110
    d.line((hx, hy, ax, ay), fill=TEAL, width=8)
    d.polygon([(hx - 22, hy), (hx, hy - 22), (hx + 22, hy)], fill=(184, 87, 74)); d.rectangle((hx - 16, hy, hx + 16, hy + 22), fill=(242, 217, 181))
    d.line((ax, ay + 26, ax, ay - 26), fill=(120, 128, 140), width=6); d.rectangle((ax - 14, ay - 30, ax + 14, ay - 10), fill=(220, 224, 230))
    fr = _frame(im)
    spr, off = tag_sprite("数百 m〜数 km", 44, YEL); fr.alpha_composite(spr, (int(fr.width / 2 - spr.width / 2), 196))
    return fr


def draw(t, base, where, frame_of=None, fontdir=None):
    global EVENTS
    if fontdir and not D.FDIR[0]: D.FDIR[0] = fontdir
    if EVENTS is None: EVENTS = ev_list()
    for t0, t1, kind, p in EVENTS:
        if not (t0 <= t < t1): continue
        k, a = _pop(t, t0, t1)
        if kind == "tag":
            if "pos" in p: cx, cy = p["pos"]
            else:
                q = where(p["obj"], t)
                if q is None or not (-20 <= q[0] <= 1300 and -20 <= q[1] <= 740): continue
                cx, cy = q[0] + p.get("dx", 0), min(max(70, q[1] + p.get("dy", -120)), SUB_TOP - 60)
            spr, off = tag_sprite(p["text"], p.get("size", 48), p.get("bg", WHITE), p.get("fg"))
            cx = min(max(cx, spr.width / 2 + 20), 1260 - spr.width / 2)
            _paste(base, spr, cx + (off[0] + spr.width / 2), cy + (off[1] + spr.height / 2), k, a)
        elif kind == "bubble":
            q = p["pos"] if "pos" in p else where(p["obj"], t)
            if q is None or not (-60 <= q[0] <= 1340): continue
            spr, off = bubble_sprite(p["icon"])
            cx = min(max(q[0], spr.width / 2 + 10), 1270 - spr.width / 2); cy = min(max(q[1] - 40 - spr.height / 2, spr.height / 2 + 10), SUB_TOP - spr.height / 2)
            if cx + spr.width / 2 > 930 and cy - spr.height / 2 < 108 and t >= s("03-04") - 0.05:   # 右上の時計に重ねない（通しの点検：08-10 の「？」が時計に重なった）
                cy = 108 + spr.height / 2 + 4
            if cx + spr.width / 2 > 940 and cy - spr.height / 2 < 296 and t >= s("09-02") - 0.05:   # 2章から：時計の下の「いまここ」の地図（y 113〜291）にも重ねない → 左へよける
                cx = min(cx, 940 - spr.width / 2)
            _paste(base, spr, cx, cy, k, a)
        elif kind == "title":
            base.alpha_composite(Image.new("RGBA", base.size, (8, 14, 26, int(110 * a))))
            _paste(base, title_sprite(), 640, 290, k, a)
        elif kind == "slow":       # ゆっくりの世界に入る：画面が少し青くなって、もどる
            u = (t - t0) / max(1e-6, t1 - t0); al = int(70 * math.sin(math.pi * min(1.0, u)))
            base.alpha_composite(Image.new("RGBA", base.size, (60, 110, 200, al)))
        elif kind == "clock":
            if any(a_ <= t < b_ for a_, b_, k_, _ in EVENTS if k_ == "clockbig"): continue
            _paste(base, clock_sprite(clock_val(t)), 1100, 58, 1.0, 1.0)
        elif kind == "clockbig":
            _paste(base, clock_sprite(clock_val(t), big=True), 1040, 70, 1.0, 1.0)
        elif kind == "shatter":
            _paste(base, shatter_sprite(t, p), 30 + 278, 25 + 159, k, a)
        elif kind == "charnum":
            _paste(base, charnum_sprite(t, p), 640, 210, k, a)
        elif kind == "pixel":
            _paste(base, pixel_sprite(t, p), 30 + 278, 25 + 159, k, a)
        elif kind == "conv":
            _paste(base, conv_sprite(t, p), 640, 120, k, a)
        elif kind == "envelope":
            _paste(base, envelope_sprite(t, p), 30 + 278, 25 + 159, k, a)
        elif kind == "bldg":
            _paste(base, bldg_sprite(), p["pos"][0], p["pos"][1], k, a)
        elif kind == "genkou":
            _paste(base, genkou_sprite(), 30 + 278, 25 + 159, k, a)
        elif kind == "map":
            _paste(base, map_sprite(), 30 + 278, 25 + 159, k, a)
        elif kind == "pip":
            _paste(base, PIPS[p["f"]](t, p), 30 + 278, 25 + 159, k, a)
        elif kind == "minimap":
            if any(a_ <= t < b_ for a_, b_, k_, _ in EVENTS if k_ == "clockbig"): continue   # v3 の点検（390px）：大きな時計が地図の上に 10px 重なった → 大きな時計の間はかくす
            _paste(base, minimap_sprite(t), 1100, 202, 1.0, 1.0)   # 時計（y 15〜101）の下
    return base



# ---------------------------------------------------------------- 2章・3章の小窓（字なし。544×306 に描いて、白いわくに入れる）
SKYB = (214, 232, 248); SOIL = (176, 132, 92); GRASS = (120, 186, 110); ORW = (255, 150, 40)


def _cv(bg=(236, 244, 250)):
    im = Image.new("RGB", (544 * 2, 306 * 2), bg); return im, ImageDraw.Draw(im)


def _done(im):
    return _frame(im.resize((544, 306), Image.LANCZOS))


def _phone(d, x, y, h=70, bars=None):
    w_ = h * 0.55
    d.rounded_rectangle((x - w_ / 2, y - h / 2, x + w_ / 2, y + h / 2), radius=h * 0.12, fill=NAVY)
    d.rounded_rectangle((x - w_ / 2 + 5, y - h / 2 + 8, x + w_ / 2 - 5, y + h / 2 - 8), radius=4, fill=(170, 210, 240))
    if bars is not None:                                   # 電波の印（4 本のうち bars 本が濃い）
        u_ = h / 90.0                                       # 電波の印の大きさは、スマホの大きさに合わせる
        for k in range(4):
            bh = (12 + k * 12) * u_; bx = x + w_ / 2 + 10 * u_ + k * 17 * u_
            d.rectangle((bx, y - h / 2 + 52 * u_ - bh, bx + 12 * u_, y - h / 2 + 52 * u_), fill=NAVY if k < bars else (200, 206, 214))


def _antenna(d, x, yb, h=120):
    d.line((x, yb, x, yb - h), fill=(120, 128, 140), width=10)
    for k in (-1, 1): d.line((x, yb - h * 0.8, x + k * 22, yb - h), fill=(120, 128, 140), width=8)
    d.rectangle((x - 14, yb - h - 10, x + 14, yb - h + 12), fill=(230, 234, 238), outline=(120, 128, 140), width=4)


def _house_icon(d, x, yb, s_=1.0):
    d.polygon([(x - 50 * s_, yb - 60 * s_), (x, yb - 100 * s_), (x + 50 * s_, yb - 60 * s_)], fill=(196, 84, 70))
    d.rectangle((x - 40 * s_, yb - 60 * s_, x + 40 * s_, yb), fill=(242, 217, 181))


def _bldg_icon(d, x, yb, w_=110, h=120):
    d.rectangle((x - w_ / 2, yb - h, x + w_ / 2, yb), fill=(150, 160, 178), outline=(100, 108, 120), width=4)
    for i in range(3):
        for j in range(3): d.rectangle((x - w_ / 2 + 14 + i * 32, yb - h + 16 + j * 34, x - w_ / 2 + 34 + i * 32, yb - h + 36 + j * 34), fill=(90, 98, 110))


def _waves(d, x, y, rs, col=(90, 180, 230), a0=-50, a1=50, alpha=None, w=6):
    for k, r in enumerate(rs):
        c = col if alpha is None else tuple(int(255 - (255 - c_) * alpha[k]) for c_ in col)
        d.arc((x - r, y - r, x + r, y + r), a0, a1, fill=c, width=w)


def pip_wifi(t, p):
    """09-10：家の断面。左の部屋に Wi-Fi の箱、右はしの部屋にスマホ。「遠い部屋」で電波の印が 3 本 → 1 本"""
    im, d = _cv((236, 244, 250))
    d.polygon([(60, 230), (544, 70), (1028, 230)], fill=(196, 84, 70)); d.rectangle((90, 230, 998, 560), fill=(250, 238, 214), outline=(150, 100, 70), width=6)
    for x in (390, 700): d.line((x, 230, x, 560), fill=(150, 100, 70), width=8)
    d.rounded_rectangle((180, 440, 300, 500), radius=10, fill=(245, 245, 245), outline=NAVY, width=5)        # Wi-Fi の箱
    for k in (-1, 1): d.line((200 + 80 * (k > 0), 440, 200 + 80 * (k > 0) + 10 * k, 395), fill=NAVY, width=6)
    _waves(d, 240, 430, (70, 140, 210, 300, 400, 520, 640, 760), alpha=[0.6, 0.5, 0.42, 0.34, 0.27, 0.2, 0.14, 0.08], a0=-70, a1=10)
    _phone(d, 500, 420, 170, bars=4)                                   # となりの部屋（4 本）
    _phone(d, 760, 420, 170, bars=(1 if t >= p["t_far"] else 3))      # 遠い部屋（「遠い部屋」で 3 本 → 1 本）
    return _done(im)


def pip_fade(t, p):
    """09-11〜09-12：アンテナから輪が広がり、遠いほどうすい。09-12 でたくさんの包みと、遠くに赤い ×"""
    im, d = _cv(SKYB)
    d.rectangle((0, 520, 1088, 612), fill=GRASS)
    _antenna(d, 140, 520, 200)
    ph = ((t - p["t0"]) * 220) % 220
    rs = [ph + 220 * k for k in range(5)]
    _waves(d, 140, 330, rs, col=(40, 140, 220), alpha=[max(0.0, 1.0 - r / 950) for r in rs], a0=-40, a1=40, w=9)
    if t >= p["t_pk"]:
        n = min(12, int((t - p["t_pk"]) / 0.12) + 1)
        for k in range(n):
            bx, by = 210 + (k % 4) * 46, 470 - (k // 4) * 46
            d.rounded_rectangle((bx, by, bx + 40, by + 40), radius=5, fill=(47, 201, 184), outline=(28, 150, 138), width=3)
    if t >= p["t_x"]:
        cx, cy = 930, 330
        d.line((cx - 50, cy - 50, cx + 50, cy + 50), fill=RED, width=18); d.line((cx - 50, cy + 50, cx + 50, cy - 50), fill=RED, width=18)
    return _done(im)


def pip_fiber(t, p):
    """09-13：1 本の光の線の中を、白い包みがびっしり右へ流れる"""
    im, d = _cv((20, 40, 64))
    y = 306
    d.rounded_rectangle((20, y - 70, 1068, y + 70), radius=70, fill=(70, 170, 190))
    d.rounded_rectangle((20, y - 40, 1068, y + 40), radius=40, fill=(200, 250, 255))
    off = ((t - p["t0"]) * 260) % 60
    for k in range(-1, 19):
        x = 30 + k * 60 + off
        if 30 < x < 1040: d.rounded_rectangle((x, y - 22, x + 40, y + 22), radius=6, fill=WHITE, outline=(47, 201, 184), width=4)
    return _done(im)


def pip_phonewave(t, p):
    """09-14：スマホから電波の輪（「電波でつながっている」と思いがち）"""
    im, d = _cv((236, 244, 250))
    _phone(d, 380, 330, 220)
    ph = ((t - p["t0"]) * 120) % 90
    _waves(d, 460, 300, [80 + ph + 90 * k for k in range(4)], col=(40, 140, 220), a0=-45, a1=45, w=12, alpha=[1.0, 0.8, 0.55, 0.3])
    return _done(im)


def _route(d, hl_w=0.0, hl_f=0.0, dot=None, small=False):
    """道のりの断面：スマホ →（電波）→ アンテナ →（地面の下の光の線）→ 携帯の会社の建物。座標は 1088×612"""
    gy = 300
    d.rectangle((0, 0, 1088, gy), fill=SKYB); d.rectangle((0, gy, 1088, 612), fill=SOIL); d.rectangle((0, gy - 12, 1088, gy), fill=GRASS)
    _phone(d, 90, gy - 70, 100)
    _antenna(d, 300, gy, 190)
    _bldg_icon(d, 950, gy, 190, 200)
    # 電波（スマホ → アンテナ）：短いオレンジの点線
    cw = ORW if hl_w > 0 else (240, 190, 140)
    for k in range(5): d.line((140 + k * 30, gy - 110 - k * 14, 158 + k * 30, gy - 117 - k * 14), fill=cw, width=12 + int(8 * hl_w))
    # 光の線（アンテナの根元 → 地面の下 → 建物の下）
    cf = (47, 201, 184) if hl_f > 0 else (120, 170, 165)
    wf = 14 + int(10 * hl_f)
    d.line((300, gy, 300, 470), fill=cf, width=wf); d.line((300, 470, 950, 470), fill=cf, width=wf); d.line((950, 470, 950, gy), fill=cf, width=wf)
    if dot is not None:
        x, y = dot; d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=RED, outline=WHITE, width=6)


def pip_route(t, p):
    """09-15：電波は最初の少し（オレンジが光る）、ほとんどは地面の下の光の線（青緑が光る）。赤い点＝いまここ"""
    im, d = _cv()
    _route(d, hl_w=1.0 if t >= p["t_w"] else 0.0, hl_f=1.0 if t >= p["t_f"] else 0.0, dot=(300, 470))
    return _done(im)


def _route_dot(v):
    """時計の値 → 「いまここ」の赤い点の場所（アンテナ 0.030 → 根元 → 地面の下 0.033 → 建物 0.045）"""
    gy = 300
    if v <= 0.030: return (300, gy - 190)
    if v <= 0.033:
        u = (v - 0.030) / 0.003; return (300, gy - 190 + (470 - gy + 190) * u)
    u = min(1.0, (v - 0.033) / 0.012); return (300 + 650 * u, 470)


def minimap_sprite(t):
    """右上の時計の下の、小さな「いまここ」の地図（09-02 から出したまま）"""
    v = round(clock_val(t), 3)
    key = ("mini", v)
    if key not in _cache:
        im = Image.new("RGB", (1088, 612)); d = ImageDraw.Draw(im)
        _route(d, dot=_route_dot(v))
        sm = im.resize((300, 169), Image.LANCZOS)
        fr = Image.new("RGBA", (308, 177), (255, 255, 255, 255)); fr.paste(sm, (4, 4)); _cache[key] = fr
    return _cache[key]


def pip_tir(t, p):
    """10-05〜10-06：横から見た管。中の光の線が、かべの手前でかならずはね返る（ゆっくり 2 回）→ 管が曲がっても、はね返りながらついていく"""
    im, d = _cv((236, 244, 250))
    A = 0.0 if t < p["t_bend"] else min(1.0, (t - p["t_bend"]) / 1.2) * 110
    R = 70
    xs = list(range(40, 1060, 6))
    c = lambda x: 306 + A * math.sin((x - 40) / 1020 * math.pi * 1.6)
    up = [(x, c(x) - R) for x in xs]; dn = [(x, c(x) + R) for x in xs]
    d.polygon(up + dn[::-1], fill=(200, 236, 244))
    d.line(up, fill=(70, 150, 170), width=10); d.line(dn, fill=(70, 150, 170), width=10)
    # 光：はね返り点を、かべの手前（R−10）で交互に
    pts = []; x = 40; side = 1
    while x <= 1060:
        pts.append((x, c(x) + side * (R - 12))); x += 170; side = -side
    prog = max(0.0, (t - p["t0"]) / 2.6)                     # 2.6 秒で右はしまで（はね返り 2 回が目で追える速さ）
    if t >= p["t_bend"]: prog = 1.0 + 0.0
    L_ = prog * (len(pts) - 1)
    for i in range(len(pts) - 1):
        if i >= L_: break
        f = min(1.0, L_ - i); (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        d.line((x0, y0, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f), fill=(255, 190, 30), width=10)
        if f >= 1.0 and i + 1 < len(pts) - 1: d.ellipse((x1 - 14, y1 - 14, x1 + 14, y1 + 14), outline=(255, 120, 30), width=5)
    return _done(im)


def pip_earth(t, p):
    """10-09：地球のまわりを、光の線が 1 周ずつ 5 周（数えるのが分かる速さ）"""
    im, d = _cv((16, 26, 48))
    cx, cy, r = 544, 306, 200
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(60, 120, 210))
    for (ox, oy, rr) in ((-60, -40, 70), (70, 50, 60), (-20, 90, 40)): d.ellipse((cx + ox - rr, cy + oy - rr * 0.7, cx + ox + rr, cy + oy + rr * 0.7), fill=(90, 170, 100))
    u = max(0.0, min(5.0, (t - p["t0"]) / max(0.1, p["t1"] - p["t0"]) * 5.0))
    n = int(u); fpart = u - n
    for k in range(n): d.ellipse((cx - r - 18 - k * 10, cy - r - 18 - k * 10, cx + r + 18 + k * 10, cy + r + 18 + k * 10), outline=(255, 210, 90), width=4)
    if n < 5:
        rr = r + 18 + n * 10
        d.arc((cx - rr, cy - rr, cx + rr, cy + rr), -90, -90 + 360 * fpart, fill=(255, 230, 120), width=10)
    fr = _done(im)
    cnt = min(5, n + (1 if fpart > 0.02 else 0))
    if cnt:
        spr, off = tag_sprite("%d 周" % cnt, 56, YEL); fr.alpha_composite(spr, (int(fr.width - spr.width - 14), 14))
    return fr


def pip_summary(t, p):
    """11-04〜11-06：スマホ →（電波）→ アンテナ →（光の線）→ 携帯の会社の建物。言葉に合わせて 1 つずつ光る（出したまま）"""
    im, d = _cv((236, 244, 250))
    y = 300
    _phone(d, 120, y - 10, 200)
    _antenna(d, 520, y + 110, 260)
    _bldg_icon(d, 930, y + 110, 240, 280)
    a1 = t >= p["t1"]; a2 = t >= p["t2"]
    cw = ORW if a1 else (220, 220, 220); cf = (47, 201, 184) if a2 else (220, 220, 220)
    for k in range(5): d.line((210 + k * 50, y - 60, 240 + k * 50, y - 60), fill=cw, width=16)
    d.polygon([(450, y - 80), (480, y - 60), (450, y - 40)], fill=cw)
    d.line((580, y - 60, 790, y - 60), fill=cf, width=20); d.polygon([(790, y - 84), (826, y - 60), (790, y - 36)], fill=cf)
    fr = _done(im)
    if a1:
        spr, off = tag_sprite("電波", 44, (255, 230, 200)); fr.alpha_composite(spr, (int(165 - spr.width / 2), 208))
    if a2:
        spr, off = tag_sprite("光の線", 44, (200, 244, 238)); fr.alpha_composite(spr, (int(400 - spr.width / 2), 208))
    return fr


PIPS = dict(wifi=pip_wifi, fade=pip_fade, fiber=pip_fiber, phonewave=pip_phonewave, route=pip_route, tir=pip_tir, earth=pip_earth, summary=pip_summary)
