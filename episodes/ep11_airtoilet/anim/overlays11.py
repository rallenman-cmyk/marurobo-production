# 11本目（飛行機のトイレ）：3D の上に重ねる 2D（札・題・もう一度の絵のふち・もしもの絵のふち・時計の帯・家のトイレの小窓・物さし）
#   20本目の overlays20.py の作りを写した。一覧 EVENTS：(始め, 終わり, 種類, 中身)。時刻は声の時刻（言葉に合わせる所は wp。plan20.py と同じ時刻）
#   決まり：札の答えは、その言葉を言う瞬間に出す。字幕の帯（y 560 より下）に置かない。下の字幕と同じことを上に書かない（単語・数字・ラベルだけ）
#   字の大きさ：数字は 56 以上、ほかは 44〜48（1280×720）。3D の中に字を書かないので、字は全部ここ
#   色（最後まで同じ）：空気の流れ＝白／コンピューターの合図＝青緑（5章から）／もしもの絵＝紫のふち／もう一度の絵＝白いふちと「さっき」
import os, sys, math, random
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep04_robot", "look"))
import design as D
import timing as T
import plan11 as PL
s, e, w, wp = T.s, T.e, T.w, T.wp
YEL = (255, 201, 40); NAVY = D.NAVY; WHITE = (255, 255, 255); RED = (226, 58, 48)
ORANGE = (255, 138, 31); TEAL = (47, 200, 186); GREY = (150, 158, 170); LGREY = (214, 219, 226)
SUB_TOP = 560
TEX11 = os.environ.get("TEX11") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex11")
_cache = {}
EVENTS = None
PURPLE = (150, 96, 210)



# ---------------------------------------------------------------- 一覧（絵コンテ表 ../絵コンテ_v1.md）
R_HOLD = []   # もう一度の絵（白いふち・「さっき」）の時刻の範囲


def ev_list():
    E = []
    add = lambda *a: E.append(a)
    # ---- 冒頭
    add(wp("01-01", "1万メートル") - 0.05, e("01-01") + 0.3, "tag", dict(text="高さ 1万m", pos=(1080, 70), size=48, bg=WHITE))
    add(wp("01-04", "流すボタン") - 0.05, e("01-04") + 0.3, "tag", dict(text="流すボタン", pos=(640, 70), size=48, bg=WHITE))   # 描いた絵：白い四角だけでは、何のボタンか分からない
    add(PL.T_CONF2, e("02-03") + 0.3, "bubble", dict(obj="maru_top", icon="?"))
    add(PL.T_GYO + 0.05, e("03-05") + 0.3, "bubble", dict(obj="maru_w_top", icon="drop", dx=-10))     # 空から雲へ落ちていくウンチの絵（字なし）
    add(wp("03-04", "1万メートル") - 0.05, e("03-04") + 0.3, "tag", dict(text="高さ 1万m", pos=(1080, 70), size=48, bg=WHITE))
    add(s("04-02") - 0.1, e("04-04") + 0.45, "replay", {})                                        # もう一度の絵：白いふちと「さっき」
    add(s("04-03") - 0.05, e("04-03") + 0.3, "home", dict(pos=(1040, 300)))                       # 家のトイレの小窓（たっぷりの水）
    add(wp("04-04", "どうやって") - 0.1, e("04-04") + 0.3, "ring", dict(obj="hole", r=60))
    add(wp("04-04", "どうやって") - 0.1, e("04-04") + 0.3, "qmark", dict(pos=(1160, 110)))
    add(e("04-06") + 0.1, s("05-01") - 0.5, "title", {})   # 一瞬の絵の点検：題が消えきる前に「さっき」の時計の帯が重なった → 題を 0.35 秒早く消す
    # ---- 1章
    add(s("05-01") - 0.3, e("05-07") + 0.45, "replay", {})
    add(s("05-01") - 0.3, e("05-07") + 0.45, "clockbar", dict(t_push=PL.T_R_PUSH, t_water=PL.T_R_WATER, t_open=PL.T_R_OPEN))
    add(wp("05-05", "ふたが") - 0.1, e("05-05") + 0.4, "ring", dict(obj="hole", r=70))
    add(s("06-02") - 0.05, e("06-02") + 0.3, "ifframe", {})
    add(wp("06-04", "底の穴") - 0.1, e("06-04") + 0.3, "ring", dict(obj="hole", r=60))
    add(wp("06-05", "何が") - 0.1, e("06-05") + 0.3, "qmark", dict(pos=(1160, 110)))
    add(wp("06-06", "あの少しの") - 0.1, e("06-06") + 0.4, "clockbar", dict(t_push=None, hi=(0.0, 2.0)))
    add(PL.T_NEWPOO, e("06-07") + 0.3, "tag", dict(text="実験用のウンチ", pos=(880, 80), size=46, bg=WHITE))   # 確認役：流したはずのウンチがまた便器にあり「また？」と迷う → 札で
    # ---- 2章
    add(wp("08-04", "この白い線") - 0.1, e("08-04") + 0.3, "airarrow", dict(obj="hole"))
    add(s("07-04") - 0.05, e("07-04") + 0.3, "tag", dict(text="流すボタン", pos=(640, 70), size=48, bg=WHITE))   # F07c：ボタンの寄り（まるロボがいないので、何のボタンかを札で）
    add(wp("09-02", "後ろの方") - 0.1, e("09-02") + 0.3, "tag", dict(text="前", obj="x_front", dx=60, dy=-90, size=48, bg=WHITE))   # 確認役：透かした機体の前と後ろが分からない
    add(wp("09-02", "後ろの方") - 0.1, e("09-02") + 0.3, "tag", dict(text="後ろ", obj="x_back", dx=-60, dy=-90, size=48, bg=YEL))
    add(PL.T_BIG - 0.05, PL.T_BIG + 0.9, "speed", {})                                              # 確認役：「ビュンッ」で止まった管が映るだけ → 速さの線
    add(wp("09-05", "ゆっくり") - 0.1, s("09-06") - 0.05, "tag", dict(text="ゆっくり", pos=(150, 70), size=48, bg=WHITE))
    add(s("09-06") - 0.05, e("09-07") + 0.3, "tag", dict(text="本当の速さ", pos=(170, 70), size=48, bg=YEL))
    add(wp("09-09", "長さ約60メートル") - 0.1, e("09-10") + 0.4, "ruler", dict(t_2s=wp("09-09", "約2秒") - 0.1, t_pool=wp("09-10", "25メートル") - 0.1))
    add(wp("10-04", "タンク") - 0.1, e("10-05") + 0.3, "tag", dict(text="タンク", pos=(330, 230), size=56, bg=YEL))   # 3 秒ごとの点検：上のまん中では入口の管の口に重なった → 左の壁
    add(PL.T_X_TANK, e("10-06") + 0.3, "ring", dict(obj="x_tank", r=150, col=YEL))
    add(wp("11-06", "ウンチは") - 0.1, e("11-06") + 0.3, "ring", dict(obj="poo", r=70))
    add(wp("11-06", "上の出口") - 0.1, e("11-06") + 0.3, "ring", dict(obj="outlet", r=90))
    # ---- 3章（絵コンテ ../絵コンテ_3to5.md）
    add(PL.T_CONF12, e("12-01") + 0.3, "bubble", dict(obj="maru_top", icon="?"))
    add(s("12-02") - 0.1, s("12-03") - 0.1, "pip", dict(clip="R04b", src=s("04-02") + 2.6, pos=(220, 150), w=384, tag=("さっき", WHITE)))
    add(s("12-03") - 0.1, e("12-03") + 0.4, "pip", dict(clip="F04c", src=s("04-05") + 1.8, pos=(220, 150), w=384, tag=("窓の外", WHITE)))
    add(PL.T_DOTS + 0.3, e("13-02") + 0.3, "tag", dict(text="空気のつぶ", obj="x_cabin", dy=-150, size=48, bg=WHITE))
    add(wp("13-06", "4分の1") - 0.6, e("13-06") + 0.3, "countbox", dict(rows=[("地上", 4), ("高さ 1万m", 1)], note="約 1/4", t_note=wp("13-06", "4分の1") - 0.1))
    add(s("13-07") - 0.05, e("13-07") + 0.3, "livepip", dict(clip="F13m"))
    add(wp("13-08", "空気を") - 0.2, e("13-08") + 0.3, "arrow", dict(a="x_intake", b="x_cabin", label="送りこむ", col=WHITE))
    add(wp("13-09", "4分の3") - 0.6, e("13-09") + 0.3, "countbox", dict(rows=[("地上", 4), ("機内", 3)], note="約 3/4 より濃く", t_note=wp("13-09", "4分の3") - 0.1))
    add(s("14-01") - 0.1, e("14-06") + 0.3, "ifframe", {})
    add(s("14-05") + 0.2, e("14-05") + 0.3, "arrow", dict(a="x_tube", b="x_tube_out", label=None, col=WHITE))
    add(s("14-05") + 0.2, e("14-05") + 0.3, "tag", dict(text="濃い", obj="x_tube", dx=40, dy=-120, size=48, bg=WHITE))
    add(s("14-05") + 0.2, e("14-05") + 0.3, "tag", dict(text="うすい", obj="x_tube_out", dx=-60, dy=-150, size=48, bg=YEL))
    add(wp("14-06", "風船の") - 0.1, e("14-06") + 0.3, "balloon", dict(t_open=wp("14-06", "勢いよく") - 0.3))
    add(PL.T_FLOW15 + 0.2, e("15-04") + 0.3, "tag", dict(text="濃い", obj="x_route_in", dy=-150, size=48, bg=WHITE))
    add(PL.T_FLOW15 + 0.2, e("15-04") + 0.3, "tag", dict(text="うすい", obj="x_route_out", dx=-40, dy=-120, size=48, bg=YEL))
    add(s("15-06") + 0.1, e("15-06") + 0.4, "tag", dict(text="空気が運ぶ", pos=(640, 90), size=56, bg=YEL))
    return E


def sfx_list():
    """札・図に合わせて鳴らす音：(時刻, 種類, 大きさ)。3D の物が鳴らす音（ボタン・ゴォッ・ふた）は scenes11.py の記録から"""
    L = []
    L.append((e("04-06") + 0.1, "jaan", 0.3))                                       # 題の「ジャン」
    L.append((wp("04-03", "ザーッ") - 0.05, "flush_home", 0.18))   # 点検：文の頭では「ザーッ」より 2.6 秒早かった                               # 家のトイレのザーッ（小さく）
    L.append((wp("01-04", "流すボタン") - 0.05, "pop", 0.2)); L.append((s("07-04") - 0.05, "pop", 0.2))   # 「流すボタン」の札
    L.append((PL.T_NEWPOO, "pop", 0.2)); L.append((wp("09-02", "後ろの方") - 0.1, "pop", 0.2))   # 「実験用のウンチ」「前・後ろ」の札
    L.append((wp("09-05", "ゆっくり") - 0.1, "pop", 0.2)); L.append((s("09-06") - 0.05, "pop", 0.2))
    L.append((wp("09-09", "長さ約60メートル") - 0.1, "pop", 0.22)); L.append((wp("09-09", "約2秒") - 0.1, "pi", 0.22)); L.append((wp("09-10", "25メートル") - 0.1, "pop", 0.2))
    L.append((wp("10-04", "タンク") - 0.1, "pop", 0.25))
    L.append((PL.T_DOTS, "twinkle", 0.25)); L.append((PL.T_DOTS + 0.3, "pop", 0.2))                       # 3章：空気のつぶが出る・札
    L.append((wp("13-06", "4分の1") - 0.6, "pop", 0.2)); L.append((wp("13-09", "4分の3") - 0.6, "pop", 0.2))
    L.append((wp("13-08", "空気を") - 0.2, "swish", 0.25))
    L.append((s("14-05") + 0.2, "pop", 0.2)); L.append((wp("14-06", "勢いよく") - 0.3, "pshu", 0.3))
    L.append((PL.T_FLOW15 + 0.2, "pop", 0.2)); L.append((PL.T_FLOW15, "gooo", 0.4)); L.append((s("15-06") + 0.1, "pop", 0.25))
    return L


# ---------------------------------------------------------------- 絵の部品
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
            elif kind == "…":                              # 6章：待っている（点 3 つ）
                for ox in (-26, 0, 26): d.ellipse((cx + (ox - 8) * ss, cy - 8 * ss, cx + (ox + 8) * ss, cy + 8 * ss), fill=NAVY)
            elif kind == "sweat":                          # 暑い（汗のしずく 2 つ）
                for ox, oy, r_ in ((-14, 4, 16), (20, -8, 11)):
                    x_, y_ = cx + ox * ss, cy + oy * ss
                    d.polygon([(x_, y_ - 2.2 * r_ * ss), (x_ - r_ * ss * 0.9, y_ - 0.2 * r_ * ss), (x_ + r_ * ss * 0.9, y_ - 0.2 * r_ * ss)], fill=(70, 150, 230))
                    d.ellipse((x_ - r_ * ss, y_ - r_ * ss, x_ + r_ * ss, y_ + r_ * ss), fill=(70, 150, 230))
            elif kind == "note":                           # うれしい（音符 2 つ）
                for ox, oy in ((-20, 6), (22, -6)):
                    d.ellipse((cx + (ox - 12) * ss, cy + (oy + 8) * ss, cx + (ox + 8) * ss, cy + (oy + 24) * ss), fill=D.ORANGE)
                    d.line((cx + (ox + 6) * ss, cy + (oy + 16) * ss, cx + (ox + 6) * ss, cy + (oy - 26) * ss), fill=D.ORANGE, width=5 * ss)
                    d.line((cx + (ox + 6) * ss, cy + (oy - 26) * ss, cx + (ox + 22) * ss, cy + (oy - 18) * ss), fill=D.ORANGE, width=5 * ss)
        _cache[key] = D.bubble(120, 110, (0, 0), draw=dr, notail=True)
    return _cache[key]




def _q(kind):
    """吹き出しの中の絵（字なし）：drop＝空から雲へ落ちるウンチ"""
    key = ("bubq", kind)
    if key not in _cache:
        def dr(d, cx, cy, ss, img):
            if kind == "drop":   # 試しの絵：小さくて何か分からなかった → 吹き出しいっぱいに
                d.ellipse((cx - 64 * ss, cy + 22 * ss, cx + 64 * ss, cy + 58 * ss), fill=(214, 226, 238))   # 雲
                d.ellipse((cx - 36 * ss, cy + 6 * ss, cx + 30 * ss, cy + 46 * ss), fill=(214, 226, 238))
                for k_, (r_, oy) in enumerate(((20, -4), (15, -20), (10, -33))):
                    d.ellipse((cx - r_ * ss, cy + (oy - r_ * 0.6) * ss, cx + r_ * ss, cy + (oy + r_ * 0.6) * ss), fill=(201, 133, 56))
                for ox in (-30, 30):   # 落ちる線
                    d.line((cx + ox * ss, cy - 50 * ss, cx + ox * ss, cy - 20 * ss), fill=NAVY, width=5 * ss)
        _cache[key] = D.bubble(190, 170, (0, 0), draw=dr, notail=True)
    return _cache[key]


def title_sprite():
    key = ("title",)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f = D.font(62 * ss)
            l1 = "飛行機のトイレは、"; a, b, c = "流すと", "どこへ", "行く？"
            D.ctext(d, (W_ / 2, H_ * 0.33), l1, f, NAVY)
            wa, wb, wc = d.textlength(a, font=f), d.textlength(b, font=f), d.textlength(c, font=f); x0 = W_ / 2 - (wa + wb + wc) / 2
            D.ctext(d, (x0 + wa / 2, H_ * 0.69), a, f, NAVY); D.ctext(d, (x0 + wa + wb / 2, H_ * 0.69), b, f, (214, 150, 0)); D.ctext(d, (x0 + wa + wb + wc / 2, H_ * 0.69), c, f, NAVY)
        _cache[key] = D.card(820, 260, draw=dr)[0]
    return _cache[key]


def home_sprite(t, t0):
    """家のトイレ（たっぷりの水がザーッ）。動く水の線"""
    W_, H_ = 300, 300; im = Image.new("RGBA", (W_ * 2, H_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ss = 2
    d.rounded_rectangle((8 * ss, 8 * ss, (W_ - 8) * ss, (H_ - 8) * ss), radius=24 * ss, fill=(250, 251, 252), outline=NAVY, width=4 * ss)
    d.rounded_rectangle((95 * ss, 40 * ss, 205 * ss, 110 * ss), radius=10 * ss, fill=(226, 232, 238), outline=(160, 170, 182), width=3 * ss)   # タンク
    d.ellipse((60 * ss, 120 * ss, 240 * ss, 230 * ss), fill=(236, 240, 244), outline=(160, 170, 182), width=3 * ss)                          # 便器
    d.ellipse((85 * ss, 140 * ss, 215 * ss, 215 * ss), fill=(120, 190, 240))                                                                # たっぷりの水
    ph = (t - t0) * 6.0
    for k in range(7):
        a = ph + k * 0.9; r = 50 - 5 * k
        d.arc((150 * ss - r * ss, 177 * ss - r * 0.55 * ss, 150 * ss + r * ss, 177 * ss + r * 0.55 * ss), math.degrees(a), math.degrees(a) + 120, fill=(255, 255, 255), width=4 * ss)
    f = D.font(44 * ss); D.ctext(d, (W_ * ss / 2, 262 * ss), "家のトイレ", f, NAVY)   # 390px の点検：30 では読めなかった
    return im.resize((W_, H_), Image.LANCZOS)


def clockbar_sprite(t, p):
    """時計の帯（0〜6 秒）。もう一度の絵では、ボタンを押した時刻から帯の針がゆっくり進む（言葉の時刻に合わせて 1.8 秒・2 秒の印に着く）"""
    W_, H_ = 900, 186; im = Image.new("RGBA", (W_ * 2, H_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ss = 2   # 試しの絵：字が小さかった（1080p で 50px 以上）→ 大きく
    d.rounded_rectangle((4 * ss, 4 * ss, (W_ - 4) * ss, (H_ - 4) * ss), radius=18 * ss, fill=(255, 255, 255, 236), outline=NAVY, width=3 * ss)
    x0, x1, yb = 60, W_ - 60, 92
    X = lambda sec: x0 + (x1 - x0) * sec / 6.0
    if p.get("hi"):
        a_, b_ = p["hi"]; d.rounded_rectangle((X(a_) * ss, (yb - 18) * ss, X(b_) * ss, (yb + 18) * ss), radius=8 * ss, fill=(255, 220, 90))
    d.line((x0 * ss, yb * ss, x1 * ss, yb * ss), fill=NAVY, width=5 * ss)
    f = D.font(30 * ss)
    for sec in range(7):
        d.line((X(sec) * ss, (yb - 12) * ss, X(sec) * ss, (yb + 12) * ss), fill=NAVY, width=3 * ss)
        D.ctext(d, (X(sec) * ss, (yb - 48) * ss), "%d秒" % sec, D.font(44 * ss), NAVY)   # 390px の点検：36 では小さかった
    sec = 0.0
    if p.get("t_push") is not None and t >= p["t_push"]:
        tp, tw, to = p["t_push"], p["t_water"], p["t_open"]
        if t < tw: sec = 1.8 * (t - tp) / max(0.1, tw - tp)
        elif t < to: sec = 1.8 + 0.2 * (t - tw) / max(0.1, to - tw)
        else: sec = min(6.0, 2.0 + 4.0 * (t - to) / 8.0)
        for mk, lab in ((1.8, "水"), (2.0, "ふた")):
            if sec >= mk - 1e-3:
                d.ellipse(((X(mk) - 10) * ss, (yb + 16) * ss, (X(mk) + 10) * ss, (yb + 36) * ss), fill=(47, 200, 186))
                D.ctext(d, ((X(mk) + (-34 if mk < 1.9 else 40)) * ss, (yb + 52) * ss), lab, D.font(44 * ss), (20, 120, 110))   # 390px の点検：34 では読めなかった
    xn = X(sec); d.polygon([((xn - 16) * ss, (yb + 46) * ss), ((xn + 16) * ss, (yb + 46) * ss), (xn * ss, (yb + 14) * ss)], fill=(226, 58, 48))
    return im.resize((W_, H_), Image.LANCZOS)


def countbox_sprite(t, p):
    """同じ大きさの箱を並べ、空気のつぶを数で（地上 4 つ → 1 万 m 1 つ など）。下に答えの札"""
    W_, H_ = 420, 300; im = Image.new("RGBA", (W_ * 2, H_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ss = 2
    d.rounded_rectangle((4 * ss, 4 * ss, (W_ - 4) * ss, (H_ - 4) * ss), radius=18 * ss, fill=(255, 255, 255, 236), outline=NAVY, width=3 * ss)
    rows = p["rows"]
    for i, (lab, n) in enumerate(rows):
        x0 = 30 + i * 195; bx = (x0 * ss, 70 * ss, (x0 + 165) * ss, 220 * ss)
        d.rounded_rectangle(bx, radius=12 * ss, fill=(58, 96, 150), outline=NAVY, width=3 * ss)
        D.ctext(d, ((x0 + 82) * ss, 40 * ss), lab, D.font(36 * ss), NAVY)
        pts = [(0.3, 0.3), (0.7, 0.65), (0.7, 0.3), (0.3, 0.68)][:n] if n <= 4 else []
        for (u, v) in pts:
            cx_, cy_ = x0 + 12 + u * 141, 82 + v * 126; d.ellipse(((cx_ - 15) * ss, (cy_ - 15) * ss, (cx_ + 15) * ss, (cy_ + 15) * ss), fill=(255, 255, 255))
    if t >= p["t_note"]:
        D.ctext(d, (W_ * ss / 2, 262 * ss), p["note"], D.font(40 * ss), (200, 120, 10))
    return im.resize((W_, H_), Image.LANCZOS)


def balloon_sprite(t, t_open):
    """風船（赤）。口が開くと、白い線が勢いよく出て、風船が小さくなる"""
    W_, H_ = 360, 300; im = Image.new("RGBA", (W_ * 2, H_ * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ss = 2
    d.rounded_rectangle((4 * ss, 4 * ss, (W_ - 4) * ss, (H_ - 4) * ss), radius=18 * ss, fill=(255, 255, 255, 236), outline=NAVY, width=3 * ss)
    u = max(0.0, min(1.0, (t - t_open) / 1.6)); r = 95 * (1 - 0.55 * u)
    cx_, cy_ = 150, 140
    d.ellipse(((cx_ - r) * ss, (cy_ - r * 1.12) * ss, (cx_ + r) * ss, (cy_ + r * 1.12) * ss), fill=(232, 72, 72), outline=NAVY, width=3 * ss)
    d.ellipse(((cx_ - r * 0.5) * ss, (cy_ - r * 0.8) * ss, (cx_ - r * 0.2) * ss, (cy_ - r * 0.45) * ss), fill=(255, 190, 190))
    mx_ = cx_ + r * 0.98; d.polygon([(mx_ * ss, (cy_ - 12) * ss), ((mx_ + 22) * ss, (cy_ - 6) * ss), ((mx_ + 22) * ss, (cy_ + 6) * ss), (mx_ * ss, (cy_ + 12) * ss)], fill=(200, 50, 50))
    if t >= t_open:
        for k in range(6):
            ph = ((t - t_open) * 3.0 + k / 6.0) % 1.0; x0 = mx_ + 28 + ph * 110; yy = cy_ + (k - 2.5) * 12 * (0.5 + ph)
            d.line((x0 * ss, yy * ss, (x0 + 26) * ss, yy * ss), fill=(90, 150, 210), width=5 * ss)
    return im.resize((W_, H_), Image.LANCZOS)


def ruler_sprite(t, p, where):
    """09-09〜09-10：透かした機体の長さの物さし（機体の前と後ろの画面の場所から）と、25m のプール 2 つ"""
    return None


# ---------------------------------------------------------------- 描く
def draw(t, base, where, frame_of=None, fontdir=None):
    global EVENTS
    if fontdir and not D.FDIR[0]: D.FDIR[0] = fontdir
    if EVENTS is None: EVENTS = sorted(ev_list(), key=lambda e_: e_[2] not in ("replay", "ifframe"))   # ふちを先に、札をその上に
    for t0, t1, kind, p in EVENTS:
        if not (t0 <= t < t1): continue
        k, a = _pop(t, t0, t1)
        d = ImageDraw.Draw(base)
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
            q = (q[0] + p.get("dx", 0), q[1])
            spr, off = (bubble_sprite(p["icon"]) if p["icon"] in ("?", "!") else _q(p["icon"]))
            cx = min(max(q[0], spr.width / 2 + 10), 1270 - spr.width / 2); cy = min(max(q[1] - 40 - spr.height / 2, spr.height / 2 + 10), SUB_TOP - spr.height / 2)
            if q[1] - 40 - spr.height / 2 < spr.height / 2 + 10:      # 頭の上が画面の外：頭の横（右）へ
                cx = min(q[0] + 170, 1270 - spr.width / 2); cy = max(spr.height / 2 + 10, min(q[1] + 60, SUB_TOP - spr.height / 2))
            _paste(base, spr, cx, cy, k, a)
        elif kind == "qmark":                     # 語り手の問いの「？」は画面のすみ（人物の頭に付けない）
            spr, off = bubble_sprite("?"); _paste(base, spr, p["pos"][0], p["pos"][1], k, a)
        elif kind == "speed":                     # ビュンッ：まん中から外へ走る白い線（コマごとに場所を変える）
            rnd = random.Random(int(t * 24))
            for _ in range(34):
                ang = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(150, 330); r1 = r0 + rnd.uniform(180, 420)
                x0_, y0_ = 640 + r0 * math.cos(ang), 330 + r0 * math.sin(ang) * 0.7; x1_, y1_ = 640 + r1 * math.cos(ang), 330 + r1 * math.sin(ang) * 0.7
                d.line((x0_, y0_, x1_, y1_), fill=(255, 255, 255, int(220 * a)), width=rnd.choice((3, 4, 6)))
        elif kind == "pip":                       # 前の場面の小窓（その場面の 3D の絵を止めて）。20本目から写した
            fr = frame_of(p["clip"], p["src"]) if frame_of else Image.new("RGB", (480, 270), (90, 90, 90))
            if fr is None: continue
            sc_ = p.get("w", 384) / fr.size[0]
            im = fr.convert("RGBA").resize((int(fr.size[0] * sc_), int(fr.size[1] * sc_)), Image.LANCZOS)
            card = Image.new("RGBA", (im.width + 12, im.height + 12), (255, 255, 255, 255)); card.alpha_composite(im, (6, 6))
            _paste(base, card, p["pos"][0], p["pos"][1], k, a)
            if "tag" in p:
                spr, off = tag_sprite(p["tag"][0], 44, p["tag"][1]); _paste(base, spr, p["pos"][0], p["pos"][1] + card.height / 2 + 28, k, a)
        elif kind == "livepip":                   # 右下の小窓：別に描いたカット（そのときの絵）
            fr = frame_of(p["clip"], t) if frame_of else Image.new("RGB", (480, 270), (90, 90, 90))
            if fr is None: continue
            sc_ = 220 / fr.size[1]; im = fr.convert("RGBA").resize((int(fr.size[0] * sc_), int(fr.size[1] * sc_)), Image.LANCZOS)
            card = Image.new("RGBA", (im.width + 12, im.height + 12), (255, 255, 255, 255)); card.alpha_composite(im, (6, 6))
            _paste(base, card, 1270 - card.width / 2, SUB_TOP - 16 - card.height / 2, k, a)
        elif kind == "countbox":                  # 13-06・13-09：数える箱（同じ大きさの箱に、空気のつぶを数で）
            _paste(base, countbox_sprite(t, p), 1020, 190, k, a)
        elif kind == "arrow":                     # 物から物への矢印（白・紺のふち）と札
            qa, qb = where(p["a"], t), where(p["b"], t)
            if qa is None or qb is None: continue
            u = min(1.0, (t - t0) / 0.6); x1, y1 = qa[0] + (qb[0] - qa[0]) * u, qa[1] + (qb[1] - qa[1]) * u
            for wdt, col in ((18, (22, 38, 74, int(255 * a))), (10, p.get("col", WHITE) + (int(255 * a),))):
                d.line((qa[0], qa[1], x1, y1), fill=col, width=wdt)
            ang = math.atan2(y1 - qa[1], x1 - qa[0])
            d.polygon([(x1 + 22 * math.cos(ang), y1 + 22 * math.sin(ang)), (x1 + 26 * math.cos(ang + 2.4), y1 + 26 * math.sin(ang + 2.4)), (x1 + 26 * math.cos(ang - 2.4), y1 + 26 * math.sin(ang - 2.4))],
                      fill=p.get("col", WHITE) + (int(255 * a),), outline=(22, 38, 74, int(255 * a)))
            if p.get("label"):
                spr, off = tag_sprite(p["label"], 48, WHITE); _paste(base, spr, (qa[0] + qb[0]) / 2, min(qa[1], qb[1]) - 60, k, a)
        elif kind == "balloon":                   # 14-06：風船の口を開けると空気が出てしぼむ
            _paste(base, balloon_sprite(t, p["t_open"]), 1070, 190, k, a)
        elif kind == "ring":
            q = where(p["obj"], t)
            if q is None: continue
            r = p["r"]; c_ = p.get("col", (255, 255, 255))
            d.ellipse((q[0] - r, q[1] - r * 0.62, q[0] + r, q[1] + r * 0.62), outline=c_ + (int(235 * a),), width=7)
        elif kind == "replay":                    # もう一度の絵：白いふち・左上に「さっき」
            fa = min(1.0, (t - t0) / 0.3, (t1 - t) / 0.3)
            ov = Image.new("RGBA", base.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(ov)
            dd.rectangle((0, 0, 1279, 719), outline=(255, 255, 255, int(230 * fa)), width=18)
            base.alpha_composite(ov)
            spr, off = tag_sprite("さっき", 44, WHITE); _paste(base, spr, 110, 64, 1.0, fa)
        elif kind == "ifframe":                   # もしもの絵：紫のふち
            fa = min(1.0, (t - t0) / 0.3, (t1 - t) / 0.3)
            ov = Image.new("RGBA", base.size, (PURPLE[0], PURPLE[1], PURPLE[2], int(40 * fa))); dd = ImageDraw.Draw(ov)
            dd.rectangle((0, 0, 1279, 719), outline=PURPLE + (int(235 * fa),), width=18)
            base.alpha_composite(ov)
            spr, off = tag_sprite("もしも", 44, PURPLE, WHITE); _paste(base, spr, 110, 64, 1.0, fa)
        elif kind == "home":
            _paste(base, home_sprite(t, t0), p["pos"][0], p["pos"][1], k, a)
        elif kind == "clockbar":
            _paste(base, clockbar_sprite(t, p), 715, 115, 1.0 if p.get("t_push") is not None else k, a)   # 左上の「さっき」の札に重ねない
        elif kind == "airarrow":                  # 白い線（空気）を指す矢印（紺のふち）
            q = where(p["obj"], t)
            if q is None: continue
            x0, y0 = q[0] - 260, q[1] - 170
            for wdt, col in ((16, (22, 38, 74, int(255 * a))), (8, (255, 255, 255, int(255 * a)))):
                d.line((x0, y0, q[0] - 60, q[1] - 40), fill=col, width=wdt)
            ang = math.atan2(130, 200); x1, y1 = q[0] - 40, q[1] - 27
            d.polygon([(x1, y1), (x1 - 30 * math.cos(ang - 0.5), y1 - 30 * math.sin(ang - 0.5)), (x1 - 30 * math.cos(ang + 0.5), y1 - 30 * math.sin(ang + 0.5))], fill=(255, 255, 255, int(255 * a)), outline=(22, 38, 74, int(255 * a)))
            spr, off = tag_sprite("空気の流れ", 46, WHITE); _paste(base, spr, x0, y0 - 36, k, a)
        elif kind == "ruler":
            qa, qb = where("x_nose", t), where("x_tail", t)
            if qa is None or qb is None: continue
            y = min(qa[1], qb[1]) - 150; y = max(120, y)
            for wdt, col in ((12, (22, 38, 74, int(255 * a))), (6, (255, 201, 40, int(255 * a)))):
                d.line((qa[0], y, qb[0], y), fill=col, width=wdt)
                d.line((qa[0], y - 20, qa[0], y + 20), fill=col, width=wdt); d.line((qb[0], y - 20, qb[0], y + 20), fill=col, width=wdt)
            spr, off = tag_sprite("約 60m", 56, YEL); _paste(base, spr, (qa[0] + qb[0]) / 2, y - 50, k, a)
            if t >= p["t_2s"]:
                spr, off = tag_sprite("約 2 秒", 56, WHITE); _paste(base, spr, (qa[0] + qb[0]) / 2, y + 60, 1.0, a)
            if t >= p["t_pool"]:
                L_ = qb[0] - qa[0]; pw = L_ * 25.0 / 60.0; yy = min(SUB_TOP - 70, max(qa[1], qb[1]) + 80)
                for j in range(2):
                    xa = qa[0] + j * pw
                    d.rectangle((xa + 3, yy - 26, xa + pw - 3, yy + 26), fill=(90, 170, 230, int(230 * a)), outline=(22, 38, 74, int(255 * a)), width=4)
                    for ln in range(1, 4): d.line((xa + 6, yy - 26 + 13 * ln, xa + pw - 6, yy - 26 + 13 * ln), fill=(255, 255, 255, int(200 * a)), width=2)
                spr, off = tag_sprite("25m × 2", 48, WHITE); _paste(base, spr, qa[0] + pw, yy - 60, 1.0, a)
        elif kind == "title":
            base.alpha_composite(Image.new("RGBA", base.size, (8, 14, 26, int(110 * a))))
            _paste(base, title_sprite(), 640, 150, k, a)
