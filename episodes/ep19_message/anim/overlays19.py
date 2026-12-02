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
import wave19 as WV
import ft19 as FTM
_wvp = lambda: WV.plan(s, e, wp)                 # 6章の包みの動き（3D と同じ計画）
# 18-07：写真に線が入る時刻（2 → 4 → 8 → 16 のます目。文の頭から「細かく」まで）と、ます目が橙の包みになる時刻（「運ぶ」）
SLICE_TS = [s("18-07") + 0.4 + k * (wp("18-07", "細かく") - s("18-07") - 0.4) / 3 for k in range(4)]
SLICE_BOX = wp("18-07", "運ぶ") - 0.2
FTT = FTM.town(s, e, wp)                          # 7章の青緑の包みの道すじ（3D と同じ計画）
FTP = FTM.phone(s, e, wp)                         # 7章の写真の包み 16 個（3D と同じ計画）
T8 = e("23-03") + 0.75                             # 8章の部屋のカットの始まり（scenes19.py の O24 と同じ）
T8_SEND = wp("24-02", "押して") + 0.1              # 送信を押す時刻（scenes19.py の b_room2 と同じ）
import map19 as MPM
MPR = {b: t1 - 0.05 for (a, b), (t0, t1) in MPM.reveal(s, e, wp).items()}   # 線がその所に着く時刻（3D と同じ計画）
# 17-01 の小窓の 4 つの物が出る時刻（音も同じ時刻）。声の間に置く：「ところで、」のあと（「旅」の前）に 3 つ、「途中には、」のあと（「たくさん」の前）に 1 つ
MACH_TS = [wp("17-01", "旅") - 0.82, wp("17-01", "旅") - 0.50, wp("17-01", "旅") - 0.18, wp("17-01", "たくさん") - 0.30]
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
         (s("09-01") + 0.3, 0.030), (e("09-04"), 0.033), (s("10-01") + 0.3, 0.033), (e("10-03"), 0.040), (s("11-01") + 0.2, 0.040), (e("11-03"), 0.045),
         # 4章：分かれ道（→0.055）→ ルーターの説明は止める → のぞきながら進む（→0.062）→ 止める → 渡していく（→0.068）→ 行列で待つ（→0.080）→ 止める
         (s("12-01") + 0.2, 0.045), (e("12-06"), 0.055), (s("13-01"), 0.055), (e("13-05"), 0.062), (s("13-09"), 0.062), (e("13-09"), 0.068),
         (s("14-01"), 0.068), (e("14-05"), 0.080),
         # 5章：乗りついで建物まで（→0.090）→ 説明は止める → 札を付けかえて送り出す（→0.095）→ 16・17 は止める（たとえ・のぞく）
         (s("15-01") + 0.2, 0.080), (e("15-01"), 0.090), (s("15-07"), 0.090), (e("15-08"), 0.095),
         # 6章：うしろから追いつかれる（→0.100）→ 写真の大きさの説明は止める → もみくちゃ（→0.105）→ 分かれ道・行列・門（→0.120）→ 順番の説明は止める
         (s("18-01") + 0.2, 0.095), (e("18-02"), 0.100), (s("18-10"), 0.100), (e("18-10"), 0.105), (s("19-01"), 0.105), (e("19-04"), 0.120),
         # 7章：光の線 → 友だちの町の建物 → 塔（→0.150）→ 場所の説明は止める → 電波で窓へ（→0.185）→ スマホの中でスタンプにもどる（→0.200）→ 止める
         (s("20-01") + 0.2, 0.120), (e("20-02"), 0.150), (s("20-05") + 0.2, 0.150), (FTT["t_in"], 0.185),
         (s("21-01"), 0.185), (wp("21-03", "ネジのスタンプ") - 0.25, 0.200),
         # 8章：部屋にもどったら 0.000 にもどし、送信を押した瞬間から本当の速さ（0.2 秒）で 0.200 へ
         (T8 - 0.01, 0.200), (T8 + 0.01, 0.0), (T8_SEND, 0.0), (T8_SEND + 0.2, 0.200)]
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
    add(s("03-04") - 0.05, e("24-07") + 0.4, "clock", {})                  # まとめ（S25）では時計を出さない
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
    add(s("09-02") - 0.05, T8, "minimap", {})                              # 8章の部屋から先は「いまここ」の地図を出さない（8章は地図そのものを見せる）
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
    # 4章（S12〜S14）
    add(s("12-03") + 0.2, s("12-03") + 1.8, "bubble", dict(obj="maru_top", icon="?"))
    add(s("12-05") - 0.05, e("12-05") + 0.4, "pip", dict(f="sign", t0=s("12-05")))
    add(wp("12-09", "ルーター") - 0.1, e("12-09") + 0.4, "tag", dict(text="ルーター", pos=(640, 92), size=56, bg=YEL))
    add(s("12-10") - 0.05, e("12-10") + 0.4, "pip", dict(f="wifibox", t0=s("12-10")))
    add(wp("13-03", "あれ") - 0.1, wp("13-03", "地図には") - 0.18, "bubble", dict(obj="maru_top", icon="?"))   # v4 の点検：地図の寄り（まるロボが映らない）に入ると、すみに出た → 寄りの前で消す
    add(wp("13-04", "やっぱり") + 0.1, wp("13-04", "やっぱり") + 1.7, "bubble", dict(obj="maru_top", icon="?"))
    add(wp("13-03", "地図には") - 0.1, e("13-03") + 0.4, "pip", dict(f="nearonly", t0=wp("13-03", "地図には")))   # v4 のコメント「隣の道の表現わかりにくい」「13-07 の矢印みたいなのをここに」
    add(s("13-05") - 0.05, e("13-05") + 0.4, "pip", dict(f="maps3", t0=s("13-05")))
    add(s("13-06") + 0.3, s("13-06") + 1.9, "bubble", dict(pos=(800, 300), icon="!"))   # v4 の点検：寄りで頭の上に場所がなく、頭に重なった → 頭の右
    add(s("13-07") - 0.05, e("13-07") + 0.4, "pip", dict(f="nextarrow", t_a=wp("13-07", "となりのあの機械") - 0.1))
    add(s("13-08") - 0.05, e("13-08") + 0.4, "pip", dict(f="bucket", t0=wp("13-08", "バケツリレー") + 0.3, t1=e("13-08") - 0.2))
    add(s("14-06") + 0.3, s("14-06") + 1.9, "bubble", dict(obj="maru_top", icon="?"))
    add(s("14-07") - 0.05, e("14-10") + 0.4, "pip", dict(f="japan", t_line=wp("14-08", "走っても") - 0.1))
    add(wp("14-08", "0.0025秒") - 0.1, e("14-10") + 0.4, "tag", dict(text="光の線だけなら 約 0.0025 秒", pos=(640, 420), size=48))
    add(wp("14-09", "0.2秒") - 0.1, e("14-10") + 0.4, "tag", dict(text="メッセージの旅：0.2 秒ほど", pos=(640, 496), size=48, bg=YEL))
    add(s("14-11") + 0.3, s("14-11") + 1.9, "bubble", dict(obj="maru_top", icon="?"))
    add(s("14-12") - 0.05, e("14-14") + 0.5, "chartscene", dict(t_l=wp("14-13", "光の線") - 0.1, t_w=wp("14-14", "電波") - 0.1,
                                                      t_q=wp("14-14", "機械の前で待つ") - 0.1, t_c=wp("14-14", "機械の中で調べる") - 0.1))   # v4 のコメント「表に合わせて、シーンだとどこかを右側で」
    add(s("14-12") - 0.05, e("14-14") + 0.5, "chart", dict(t_l=wp("14-13", "光の線") - 0.1, t_w=wp("14-14", "電波") - 0.1,
                                                      t_q=wp("14-14", "機械の前で待つ") - 0.1, t_c=wp("14-14", "機械の中で調べる") - 0.1))
    add(s("14-15") - 0.05, e("14-15") + 0.4, "pip", dict(f="train", t0=s("14-15"), t_run=wp("14-15", "走っている") - 0.1, t_wait=wp("14-15", "乗りかえ") - 0.1))
    add(s("14-16") + 1.0, s("14-16") + 2.6, "bubble", dict(obj="maru_top", icon="!"))
    # 5章（S15〜S17）
    add(wp("15-02", "アプリの会社") - 0.1, e("15-02") + 0.4, "tag", dict(text="メッセージのアプリの会社", pos=(540, 92), size=52, bg=YEL))
    add(s("15-03") - 0.05, e("15-03") + 0.4, "pip", dict(f="tagdest", t_hl=wp("15-03", "この建物") - 0.1))
    add(s("15-04") + 0.3, s("15-04") + 1.9, "bubble", dict(obj="maru_top", icon="?"))
    add(s("15-06") - 0.05, e("15-06") + 0.4, "pip", dict(f="approute", t0=s("15-06"), t_road=wp("15-06", "道") - 0.1))
    add(s("16-01") - 0.05, e("16-02") + 0.4, "pip", dict(f="subway", t0=s("16-01"), t_up=wp("16-02", "電波の届く所") - 0.1, t_buzz=wp("16-02", "まとめて届く") - 0.1))
    add(s("16-03") - 0.05, e("16-04") + 0.4, "imagine", {})
    add(s("16-03") + 0.2, e("16-04") + 0.4, "tag", dict(text="つながるまで、箱で待つ", pos=(560, 92), size=48))
    # v6 の 390px の点検：言葉に合わせると 4 つ目が文のあとに出た → 文の頭から 0.6 秒ごと。
    # v6 の音の点検：0.6 秒ごとでは「ぽん」が声に重なり、組み立てが声の間へ 0.3〜0.5 秒ずらして、絵より音があとになった
    # → 出る時刻そのものを声の間（「ところで、」のあとに 3 つ・「途中には、」のあとに 1 つ）に置き、音も同じ時刻で鳴らす
    add(s("17-01") - 0.05, e("17-01") + 0.4, "pip", dict(f="machines", ts=MACH_TS))
    add(s("17-04") + 0.1, e("17-05") + 0.4, "bubble", dict(obj="packet", icon="lock"))
    add(s("17-06") - 0.05, e("17-06") + 0.4, "pip", dict(f="readtag", t0=s("17-06"), t_b=wp("17-06", "外の札") - 0.1))
    add(s("17-07") - 0.05, e("17-07") + 0.5, "pip", dict(f="lockpaths", t0=s("17-07")))
    # 6章（S18〜S19）
    add(wp("18-02", "橙色") + 0.4, wp("18-02", "橙色") + 2.0, "bubble", dict(obj="maru_top", icon="!"))
    add(s("18-03") - 0.05, e("18-03") + 0.4, "pip", dict(f="photosent", t0=s("18-03"), t_ph=s("18-03") + 0.6))
    add(s("18-04") + 0.3, s("18-04") + 1.9, "bubble", dict(obj="maru_top", icon="?"))
    add(s("18-05") - 0.05, e("18-05") + 0.4, "pip", dict(f="size3m", t_m=wp("18-05", "3メガ") - 0.1, t_c=wp("18-05", "100万文字") - 0.1))
    add(wp("18-05", "3メガ") - 0.1, e("18-05") + 0.4, "tag", dict(text="3 メガ", pos=(160, 380), size=52, bg=YEL))
    add(wp("18-05", "100万文字") - 0.1, e("18-05") + 0.4, "tag", dict(text="約 100 万文字", pos=(480, 380), size=52, bg=YEL))
    add(s("18-06") - 0.05, e("18-06") + 0.4, "pip", dict(f="pk480", t0=s("18-06")))
    add(wp("18-06", "480文字") - 0.1, e("18-06") + 0.4, "tag", dict(text="1 つの包み：約 480 文字", pos=(308, 380), size=48))
    add(s("18-07") - 0.05, e("18-08") + 0.4, "pip", dict(f="slice", ts=SLICE_TS, t_box=SLICE_BOX))
    add(wp("18-08", "2,000個") - 0.1, e("18-08") + 0.4, "tag", dict(text="約 2,000 個", pos=(308, 380), size=56, bg=YEL))
    add(s("18-09") - 0.05, e("18-09") + 0.4, "pip", dict(f="kakera", t_c=wp("18-09", "この包み") - 0.1))
    add(wp("18-10", "もみくちゃ") + 0.3, e("18-10") + 0.6, "bubble", dict(obj="maru_top", icon="dizzy"))
    # v7 のコメント「どっちがこちらで、どっちがあちらか分かるようにして」：真上の絵で、言葉と同じ時刻に札を出す（光る道と同じ）
    add(wp("19-03", "こちら") - 0.1, e("19-03") + 0.4, "tag", dict(text="↑ こちら：空いている道", pos=(650, 215), size=44, bg=YEL))
    add(wp("19-03", "あちら") - 0.1, e("19-03") + 0.4, "tag", dict(text="↓ あちら：混んでいる道", pos=(650, 315), size=44, bg=YEL))
    add(s("19-05") - 0.05, e("19-05") + 0.4, "pip", dict(f="order", t0=s("19-05"), t_sw=wp("19-05", "入れかわる") - 0.1))
    add(s("19-05") + 0.2, e("19-05") + 0.4, "tag", dict(text="送った順 → 着いた順", pos=(308, 380), size=48))
    add(s("19-06") - 0.05, e("19-06") + 0.4, "pip", dict(f="kakeraq", t0=s("19-06")))
    # 19-06 の「？」は小窓の中だけ（v7 の 390px の点検：まるロボの「？」の吹き出しが小窓のはしに重なった）
    # 7章（S20〜S23）
    add(s("20-03") - 0.05, e("20-03") + 0.4, "pip", dict(f="ftants", t_hl=wp("20-03", "どのアンテナ") - 0.1))
    add(s("20-04") - 0.05, e("20-04") + 0.4, "pip", dict(f="ftsig", t0=s("20-04") + 0.5, t_ph=wp("20-04", "知らせて") - 0.4))
    add(wp("20-06", "友だち") - 0.1, e("20-06") + 0.4, "pip", dict(f="ftarrive", t0=wp("20-06", "友だち"), t_arr=wp("20-06", "到着") - 0.1))   # v9 の点検：窓に入ったあと、家だけが 7 秒映った → 家の中のスマホに着く所を小窓で
    add(FTT["tf1"] - 0.6, FTT["tf1"] + 1.0, "bubble", dict(obj="maru_top", icon="!"))
    add(s("20-06") - 0.05, e("20-06") + 0.3, "clockbig", {})
    add(s("21-04") - 0.05, e("21-04") + 0.3, "clockbig", {})
    add(s("22-01") + 1.0, e("22-01") + 0.4, "tag", dict(text="※ 2,000 個を、16 個にして見せています", pos=(640, 470), size=44))
    for n in range(1, 17):
        if n == 11: continue
        add(wp("22-03", "番号") - 0.1, e("22-05") + 0.4, "tag", dict(obj="o%d" % n, text=str(n), size=48, dy=-30, strict=True))
    add(wp("22-06", "すき間") + 0.3, wp("22-06", "すき間") + 1.9, "bubble", dict(obj="maru_top", icon="?"))
    add(wp("22-07", "とんでいる") - 0.1, e("22-07") + 0.4, "tag", dict(text="10 → □ → 12", pos=(640, 470), size=56, bg=YEL))
    add(wp("22-09", "そんな知らせ") - 0.1, e("22-09") + 0.4, "tag", dict(text="11 番を、もう 1 回", pos=(640, 470), size=52, bg=YEL))
    add(s("22-10") + 0.2, e("22-10") + 0.4, "tag", dict(obj="o11", text="11", size=48, dy=-30, strict=True))
    add(wp("22-11", "0.03秒") - 0.1, e("22-11") + 0.4, "tag", dict(text="おくれ：約 0.03 秒", pos=(640, 470), size=52, bg=YEL))
    add(s("22-13") - 0.05, e("22-13") + 0.4, "pip", dict(f="kakeranum", t0=s("22-13"), t_go=wp("22-13", "元どおり") - 0.2))
    # 8章：本当の速さ → 地図の上の道のり。所の名前の札は、線がそこへ着いたら出す（24-06 の終わりまで）
    add(T8_SEND + 0.25, e("24-03") + 0.4, "clockbig", {})
    add(wp("24-03", "届きました") + 0.1, e("24-03") + 0.5, "bubble", dict(obj="maru_top", icon="?"))
    # 札は、線が着いた所に出して、次の所の札が出て 0.5 秒たったら消す（出ているのは 2 枚まで。v10 の点検：引いていくと札が寄り合って重なった）
    LB = [("home_a", "まるロボの家", -110, 0), ("ant_a", "アンテナ", 0, -70), ("tel_a", "携帯の会社", -120, 0), ("rt2", "道案内の機械", -130, 0),
          ("app", "アプリの会社", 0, -55), ("home_b", "友だちの家", 0, -55)]
    T_ = [max(MPR.get(nm, s("24-05")), s("24-05") - 0.05) for nm, _a, _b, _c in LB]
    for k, (nm, tx, dx, dy) in enumerate(LB):
        t_end = T_[k + 1] + 0.5 if k + 1 < len(LB) and nm != "app" else e("24-06") + 0.4
        add(T_[k], t_end, "tag", dict(obj="pt_" + nm, text=tx, size=44, dx=dx, dy=dy, strict=True))
    add(wp("25-03", "最初と最後") - 0.1, e("25-03") + 0.3, "tag", dict(obj="pt_ant_a", text="空：電波", size=44, dy=-60, bg=SKYB, strict=True))
    add(wp("25-03", "最初と最後") - 0.1, e("25-03") + 0.3, "tag", dict(obj="pt_ant_b", text="空：電波", size=44, dy=-60, bg=SKYB, strict=True))
    add(wp("25-03", "地面の下") - 0.1, e("25-03") + 0.3, "tag", dict(obj="pt_rt2", text="地面の下：光の線", size=44, dy=-60, strict=True))   # 東京〜名古屋の線では、大阪の「空：電波」に重なった
    add(wp("25-04", "道案内の機械") - 0.1, e("25-04") + 0.3, "tag", dict(obj="pt_rt2", text="道案内の機械", size=44, dy=-60, strict=True))
    add(s("25-05") - 0.05, e("25-05") + 0.4, "pip", dict(f="kakeranum", t0=s("25-05"), t_go=wp("25-05", "元どおり") - 0.6))
    add(s("25-06") - 0.05, e("25-07") + 0.6, "tag", dict(text="一瞬の裏に、長い旅", pos=(640, 96), size=64, bg=YEL))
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
    # 4章
    L.append((s("12-03") - 0.25, "slide", 0.2))                       # 包みが機械の前で止まる（すっ）
    L.append((s("12-05"), "pop", 0.25)); L.append((wp("12-09", "ルーター") - 0.1, "pi", 0.3)); L.append((s("12-10"), "pop", 0.25))
    L.append((wp("13-03", "地図には") - 0.1, "pop", 0.25)); L.append((s("13-05"), "pop", 0.25)); L.append((wp("13-07", "となりのあの機械") - 0.1, "swish", 0.2))   # v4 の点検：「ぴっ」は声をよけて 0.38 秒前へずれ、矢印より先に鳴った → ずらさない「すっ」に
    L.append((s("13-08"), "pop", 0.25))
    L.append((s("14-07"), "pop", 0.25)); L.append((wp("14-08", "走っても") - 0.1, "zoom", 0.25)); L.append((wp("14-08", "0.0025秒") - 0.1, "pi", 0.3))
    L.append((wp("14-09", "0.2秒") - 0.1, "pop", 0.3)); L.append((s("14-12"), "pop", 0.25))
    for k_ in ("14-13:光の線", "14-14:電波", "14-14:機械の前で待つ", "14-14:機械の中で調べる"):
        i_, w_ = k_.split(":"); L.append((wp(i_, w_) - 0.1, "pop", 0.2))
    L.append((s("14-15"), "pop", 0.25))
    # 5章
    L.append((wp("15-02", "アプリの会社") - 0.1, "pi", 0.3)); L.append((s("15-03"), "paper", 0.3)); L.append((wp("15-03", "この建物") - 0.1, "pop", 0.25))
    L.append((s("15-05") + 0.8, "pop", 0.2)); L.append((e("15-05") - 0.5, "slide", 0.25)); L.append((s("15-06"), "pop", 0.25)); L.append((s("15-08") + 0.4, "slide", 0.25))
    L.append((s("16-01"), "pop", 0.25))
    for k in range(3): L.append((wp("16-02", "まとめて届く") - 0.1 + k * 0.5, "buzz", 0.2))
    L.append((s("16-04") + 0.4, "slide", 0.25))
    for t_ in MACH_TS: L.append((t_, "pop", 0.18))
    L.append((s("17-06"), "pop", 0.25)); L.append((wp("17-06", "外の札") - 0.1, "pi", 0.25)); L.append((s("17-07"), "pop", 0.25))
    # 6章
    L.append((s("18-03"), "pop", 0.25)); L.append((wp("18-05", "3メガ") - 0.1, "pop", 0.25)); L.append((wp("18-05", "100万文字") - 0.1, "pop", 0.25))
    L.append((wp("18-06", "480文字") - 0.1, "pop", 0.25))
    for t_ in SLICE_TS: L.append((t_, "slide", 0.15))
    L.append((wp("18-08", "2,000個") - 0.1, "pop", 0.25)); L.append((wp("18-09", "この包み") - 0.1, "shimmer", 0.25))
    L.append((wp("19-03", "こちら") - 0.1, "pi", 0.2)); L.append((wp("19-03", "あちら") - 0.1, "pi", 0.2))     # 道が光る（3D）
    L.append((s("20-03"), "pop", 0.25)); L.append((wp("20-03", "どのアンテナ") - 0.1, "pi", 0.2))
    for k in range(2): L.append((s("20-04") + 0.5 + k * 1.4 + 0.9, "pop", 0.18))
    L.append((wp("22-07", "とんでいる") - 0.1, "pop", 0.25)); L.append((wp("22-09", "そんな知らせ") - 0.1, "pop", 0.25)); L.append((wp("22-11", "0.03秒") - 0.1, "pop", 0.25))
    L.append((s("22-13"), "pop", 0.25)); L.append((wp("22-03", "番号") - 0.1, "pi", 0.2))
    L.append((wp("20-06", "友だち") - 0.1, "pop", 0.25)); L.append((wp("20-06", "到着") - 0.1, "shimmer", 0.25))   # 家の中のスマホに着く小窓
    L.append((T8 + 0.3, "rewind", 0.25)); L.append((wp("24-03", "届きました") + 0.1, "pop", 0.2))
    L.append((wp("25-03", "最初と最後") - 0.1, "pi", 0.2)); L.append((wp("25-03", "地面の下") - 0.1, "pi", 0.2))
    L.append((s("25-05"), "pop", 0.25)); L.append((s("25-06"), "pop", 0.3))
    L.append((s("19-05"), "pop", 0.25)); L.append((wp("19-05", "入れかわる") - 0.1, "pi", 0.25)); L.append((s("19-06"), "pop", 0.25))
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
            elif kind == "lock":                           # 鍵の印（17-04：包みの中身には鍵がかかっている）
                d.rounded_rectangle((cx - 26 * ss, cy - 4 * ss, cx + 26 * ss, cy + 34 * ss), radius=6 * ss, fill=D.ORANGE)
                d.arc((cx - 18 * ss, cy - 32 * ss, cx + 18 * ss, cy + 4 * ss), 180, 360, fill=NAVY, width=8 * ss)
                d.line((cx - 18 * ss, cy - 14 * ss, cx - 18 * ss, cy - 2 * ss), fill=NAVY, width=8 * ss); d.line((cx + 18 * ss, cy - 14 * ss, cx + 18 * ss, cy - 2 * ss), fill=NAVY, width=8 * ss)
                d.ellipse((cx - 6 * ss, cy + 8 * ss, cx + 6 * ss, cy + 20 * ss), fill=NAVY)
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
                if p.get("strict") and (q[1] + p.get("dy", -120) < 40 or (cx > 900 and cy < 320)): continue   # 物に付ける番号の札（v9 の点検）：物が画面の上に出たとき、はしに寄せて出すと別の物の札に見えた・時計や地図に重なった → 出さない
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
        elif kind == "imagine":    # 16-03〜16-04：たとえの場面（「つながらないとき」）は、画面に少し青みを足す（2D の想像の小窓と同じ色）
            u = (t - t0) / max(1e-6, t1 - t0); al = int(60 * min(1.0, (t - t0) / 0.3, (t1 - t) / 0.3))
            base.alpha_composite(Image.new("RGBA", base.size, (70, 110, 210, max(0, al))))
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
        elif kind == "chartscene":   # 帯グラフの右：いま足した帯が、旅のどこの時間かを、道すじの絵で光らせる（時計・地図（y 291 まで）の下）
            _paste(base, chartscene_sprite(t, p), 1080, 418, k, a)
        elif kind == "chart":      # 14-12〜14-14：帯グラフ（字が多いので小窓より大きく。左上。時計・地図（x 935 より右）に重ねない）
            _paste(base, chart_sprite(t, p), 30 + 430, 25 + 225, k, a)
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
    """右上の時計の下の、小さな「いまここ」の地図（09-02 から出したまま。4章からは、建物から先の「機械が並ぶ道」の地図）"""
    net = t >= s("12-01") - 0.05; app = t >= e("14-16") + 0.75; wv = t >= e("17-07") + 0.75; ft = t >= e("19-06") + 0.75
    if ft:
        if t < FTT["K"][0][0]: v = (-170.0, 0.0)
        elif t >= FTT["t_in"]: v = (FTM.FT_HOUSE[0], FTM.FT_HOUSE[1])
        else: q = FTM.town_pos(FTT, t); v = (round(q[0] * 2) / 2, round(q[1], 1))
        key = ("mini", "ft", v)
        if key not in _cache:
            im = Image.new("RGB", (1088, 612)); d = ImageDraw.Draw(im); _ftmap(d, v)
            sm = im.resize((300, 169), Image.LANCZOS); fr = Image.new("RGBA", (308, 177), (255, 255, 255, 255)); fr.paste(sm, (4, 4)); _cache[key] = fr
        return _cache[key]
    if wv:
        xy_ = WV.pos(_wvp(), _wvp()["teal"], t); v = (round(xy_[0] * 2) / 2, round(xy_[1], 1))
    else: v = round(app_x(t) * 2) / 2 if app else (round(net_x(t) * 2) / 2 if net else round(clock_val(t), 3))
    key = ("mini", net, app, wv, v)
    if key not in _cache:
        im = Image.new("RGB", (1088, 612)); d = ImageDraw.Draw(im)
        if wv: _wavemap(d, v)
        elif app: _appmap(d, v)
        elif net: _netmap(d, v)
        else: _route(d, dot=_route_dot(v))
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





# ---------------------------------------------------------------- 4章（S12〜S14）
RX = [12, 40, 64, 88, 108, 130]; QN = 6       # scenes19.py の b_route と同じ（機械の x・行列の数）


def net_x(t):
    """包み（まるロボ）の x。scenes19.py の b_route の K と同じ道すじ（右上の地図の赤い点に使う）"""
    STOP = [RX[0] - 3.0] + [x - 1.5 for x in RX[1:4]]; QX0 = RX[5] - 1.6 - 1.6 * QN; TQ = [s("14-03") + 0.3 + 2.4 * k for k in range(QN)]
    K = [(s("12-01") - 1.0, -6.0), (s("12-03"), STOP[0]), (e("12-06") - 0.3, STOP[0]), (s("13-01") - 0.4, STOP[1]),
         (s("13-04") + 0.2, STOP[1]), (wp("13-04", "もう一度") - 0.4, STOP[2]), (s("13-05") - 0.1, STOP[2]), (s("13-05") + 1.0, STOP[3]),
         (s("13-09") + 0.3, STOP[3]), (e("13-09") + 0.4, QX0 - 6.0), (s("14-01") + 1.6, QX0)]
    for k in range(QN): K += [(TQ[k], QX0 + 1.6 * k), (TQ[k] + 0.6, QX0 + 1.6 * (k + 1))]
    if t <= K[0][0]: return K[0][1]
    for (ta, xa), (tb, xb) in zip(K, K[1:]):
        if t <= tb: u = (t - ta) / max(1e-6, tb - ta); u = u * u * (3 - 2 * u); return xa + (xb - xa) * u
    return K[-1][1]


def _netmap(d, x):
    """「いまここ」の地図（4章）：左に携帯の会社の建物、そこから光の線が右へ。分かれ道ごとに灰色の箱の機械。赤い点＝包み"""
    d.rectangle((0, 0, 1088, 612), fill=(26, 42, 64))
    X = lambda wx: 200 + (wx + 6) / 142 * 840
    y = 330
    d.line((X(-6) - 60, y, 1088, y), fill=(63, 217, 200), width=26)   # v4 の点検（縮めた地図）：機械が点に見えた → 箱と線を太く、分かれ道は上へ 1 本だけ
    for k, rx in enumerate(RX):
        d.line((X(rx), y, X(rx) + 70, y - 150), fill=(40, 140, 130), width=20)
        d.rectangle((X(rx) - 50, y + 46, X(rx) + 50, y + 146), fill=(170, 180, 198), outline=(230, 236, 246), width=6)
    _bldg_icon(d, 110, y + 100, 150, 210)
    px_ = X(x); d.ellipse((px_ - 30, y - 30, px_ + 30, y + 30), fill=RED, outline=WHITE, width=8)


def _router_icon(d, x, y, sc=1.0, lamp=(120, 255, 200)):
    d.rounded_rectangle((x - 70 * sc, y - 40 * sc, x + 70 * sc, y + 40 * sc), radius=10 * sc, fill=(150, 160, 178), outline=(90, 98, 110), width=max(2, int(5 * sc)))
    d.ellipse((x - 50 * sc, y - 12 * sc, x - 26 * sc, y + 12 * sc), fill=lamp)


def _arrow(d, a, b, col, w_=14, head=34):
    (x0, y0), (x1, y1) = a, b; ang = math.atan2(y1 - y0, x1 - x0)
    ex, ey = x1 - head * 0.8 * math.cos(ang), y1 - head * 0.8 * math.sin(ang)
    d.line((x0, y0, ex, ey), fill=col, width=w_)
    d.polygon([(x1, y1), (ex + head * 0.6 * math.cos(ang + math.pi / 2), ey + head * 0.6 * math.sin(ang + math.pi / 2)),
               (ex + head * 0.6 * math.cos(ang - math.pi / 2), ey + head * 0.6 * math.sin(ang - math.pi / 2))], fill=col)


def pip_sign(t, p):
    """12-05：道の分かれ目に立つ、行き先の看板（字なし。矢印の板が 3 枚、別々の向き）"""
    im, d = _cv(SKYB)
    d.rectangle((0, 470, 1088, 612), fill=(150, 160, 150))
    d.polygon([(544, 470), (300, 612), (420, 612)], fill=(200, 200, 190)); d.polygon([(544, 470), (520, 612), (640, 612)], fill=(200, 200, 190)); d.polygon([(544, 470), (760, 612), (880, 612)], fill=(200, 200, 190))
    d.rectangle((530, 120, 558, 500), fill=(120, 100, 80))
    for (yy, dirn, col) in ((150, 1, (47, 160, 120)), (250, -1, (52, 120, 230)), (350, 1, (226, 140, 40))):
        x0, x1 = (544, 830) if dirn > 0 else (258, 544)
        tip = x1 + 50 if dirn > 0 else x0 - 50
        if dirn > 0: d.polygon([(x0, yy), (x1, yy), (tip, yy + 36), (x1, yy + 72), (x0, yy + 72)], fill=col, outline=WHITE)
        else: d.polygon([(x1, yy), (x0, yy), (tip, yy + 36), (x0, yy + 72), (x1, yy + 72)], fill=col, outline=WHITE)
    return _done(im)


def pip_wifibox(t, p):
    """12-10：家の棚の上の Wi-Fi の箱（アンテナ 2 本・ランプが点滅）"""
    im, d = _cv((250, 238, 214))
    d.rectangle((0, 0, 1088, 612), fill=(246, 232, 206)); d.rectangle((140, 430, 948, 470), fill=(170, 120, 80)); d.rectangle((180, 470, 210, 612), fill=(150, 100, 70)); d.rectangle((878, 470, 908, 612), fill=(150, 100, 70))
    d.rounded_rectangle((344, 300, 744, 430), radius=24, fill=(250, 250, 250), outline=NAVY, width=8)
    for x0, dx in ((390, -40), (698, 40)): d.line((x0, 300, x0 + dx, 120), fill=NAVY, width=16)
    on = int((t - p["t0"]) * 3) % 2 == 0
    for k in range(4): d.ellipse((410 + k * 70, 352, 440 + k * 70, 382), fill=(60, 220, 140) if (on or k % 2) else (150, 200, 170))
    _waves(d, 544, 260, (90, 150, 210), col=(90, 180, 230), a0=-140, a1=-40, w=10)
    return _done(im)


def pip_maps3(t, p):
    """13-05：次の機械・その次の機械の地図も、13-03 と同じ形（となりまでの線だけ）。3 枚を並べる"""
    im, d = _cv((236, 244, 250))
    for k in range(3):
        d.rounded_rectangle((20 + k * 356, 140, 352 + k * 356, 470), radius=18, fill=WHITE, outline=(190, 198, 210), width=4)
        _near_map(d, 30 + k * 356, 140, 0.30, town=False)
    return _done(im)


def _img_path(fp):
    if fp not in _cache: _cache[fp] = Image.open(fp).convert("RGB")
    return _cache[fp]


def _near_map(d, ox=0.0, oy=0.0, sc=1.0, town=True):
    """機械が知っている地図（13-03・13-05・13-07 で同じ絵）：まん中の機械（黄色のわく＝この機械）と、となりの機械 3 台への線だけ。
    その先の友だちの町は、うすい点線と「？」（描いてない）。座標は 1088×612 の中、ox/oy/sc で小さく並べられる"""
    P_ = lambda x, y: (ox + x * sc, oy + y * sc)
    c = P_(500, 330); nb = [P_(200, 150), P_(220, 510), P_(800, 330)]
    for q in nb: d.line((c[0], c[1], q[0], q[1]), fill=(150, 160, 178), width=max(4, int(12 * sc)))
    if town:
        tw = P_(990, 190)
        for j in range(5):                                             # となりの先は、うすい点線で消えていく
            x_ = nb[2][0] + (tw[0] - nb[2][0]) * (0.25 + j * 0.13); y_ = nb[2][1] + (tw[1] - nb[2][1]) * (0.25 + j * 0.13)
            d.ellipse((x_ - 7, y_ - 7, x_ + 7, y_ + 7), fill=(205, 212, 222))
        _house_icon(d, tw[0], tw[1] + 90 * sc, 1.5 * sc)                 # v5 の試し：家と「？」が小さく、友だちの町と分からない → 大きく
        d.text((tw[0] + 2, tw[1] - 100 * sc), "？", font=D.font(int(130 * sc)), fill=RED, anchor="mm")
    for q in nb: _router_icon(d, q[0], q[1], 0.8 * sc)
    _router_icon(d, c[0], c[1], 1.1 * sc)
    d.rounded_rectangle((c[0] - 92 * sc, c[1] - 60 * sc, c[0] + 92 * sc, c[1] + 60 * sc), radius=16 * sc, outline=YEL, width=max(4, int(12 * sc)))
    return c, nb


def pip_nearonly(t, p):
    """13-03：機械の地図に描いてあるのは、となりの機械までの道だけ。友だちの町への道は描いてない（「？」）"""
    im, d = _cv((236, 244, 250))
    _near_map(d)
    return _done(im)


def pip_nextarrow(t, p):
    """13-07：13-03 と同じ地図。「となりのあの機械」で、1 台へだけ黄色の矢印"""
    im, d = _cv((236, 244, 250))
    c, nb = _near_map(d)
    if t >= p["t_a"]: _arrow(d, (c[0] + 100, c[1] - 30), (nb[2][0] - 80, nb[2][1] - 30), ORANGE, 22, 60)
    return _done(im)


def _person(d, x, yb, col):
    d.ellipse((x - 30, yb - 230, x + 30, yb - 170), fill=(250, 214, 180)); d.rounded_rectangle((x - 40, yb - 170, x + 40, yb - 40), radius=20, fill=col)
    d.rectangle((x - 34, yb - 40, x - 10, yb), fill=NAVY); d.rectangle((x + 10, yb - 40, x + 34, yb), fill=NAVY)


def pip_bucket(t, p):
    """13-08：人が 1 列に並び、バケツをとなりへ手わたしていく（左はしから右はしへ。1 人ずつ）"""
    im, d = _cv(SKYB)
    d.rectangle((0, 520, 1088, 612), fill=GRASS)
    xs = [130 + k * 207 for k in range(5)]; cols = [(230, 120, 90), (90, 150, 230), (240, 190, 60), (120, 190, 120), (190, 120, 200)]
    for x, c in zip(xs, cols): _person(d, x, 520, c)
    u = max(0.0, min(1.0, (t - p["t0"]) / max(0.1, p["t1"] - p["t0"]))) * (len(xs) - 1)
    i = int(min(u, len(xs) - 1.001)); f = u - i; f = f * f * (3 - 2 * f)
    bx = xs[i] + 60 + (xs[min(i + 1, 4)] - xs[i]) * f; by = 340 - 40 * math.sin(math.pi * f)
    d.polygon([(bx - 40, by - 40), (bx + 40, by - 40), (bx + 30, by + 30), (bx - 30, by + 30)], fill=(52, 120, 230), outline=NAVY)
    d.arc((bx - 40, by - 80, bx + 40, by - 10), 180, 360, fill=NAVY, width=6)
    return _done(im)


_JP = [
    [(140.0, 41.5), (140.4, 42.5), (139.8, 42.6), (141.0, 43.2), (141.6, 45.4), (142.0, 45.5), (143.0, 44.5), (144.5, 44.0), (145.3, 43.3), (145.8, 43.4), (145.0, 42.9), (143.3, 42.0), (141.8, 42.6), (140.9, 41.8)],
    [(141.4, 41.4), (141.5, 40.6), (142.0, 39.6), (141.6, 38.4), (141.0, 38.3), (140.9, 37.0), (140.6, 36.0), (140.9, 35.7), (140.4, 35.2), (139.8, 35.0), (139.6, 35.3), (139.1, 35.2), (138.8, 34.7), (138.2, 34.6), (137.5, 34.7), (136.9, 34.6), (136.8, 34.3), (136.3, 34.1), (135.8, 33.5), (135.1, 33.9), (135.2, 34.6), (134.0, 34.6), (133.0, 34.4), (132.0, 33.9), (131.0, 34.0), (130.9, 34.4), (131.5, 34.7), (132.6, 35.4), (133.4, 35.5), (134.5, 35.6), (135.4, 35.7), (136.0, 35.9), (136.7, 36.9), (137.3, 36.8), (137.4, 37.4), (138.5, 37.4), (139.4, 38.2), (139.9, 39.0), (140.0, 40.0), (139.9, 40.6), (140.3, 41.2)],
    [(132.4, 33.3), (132.9, 34.1), (134.0, 34.4), (134.7, 34.2), (134.7, 33.8), (134.2, 33.3), (133.6, 33.5), (133.0, 32.8)],
    [(129.8, 33.5), (130.9, 33.9), (131.0, 33.6), (131.7, 33.3), (131.9, 32.5), (131.4, 31.4), (130.7, 31.1), (130.2, 31.3), (130.4, 32.0), (130.1, 32.6), (129.7, 32.8)]]


def _jxy(lon, lat):
    return 544 + (lon - 137.0) * 44 * 0.81, 306 - (lat - 37.6) * 44


def pip_japan(t, p):
    """14-07〜14-10：日本の地図（形だけ）に東京と大阪の点（字なし）。「走っても」で東京 → 大阪の線が一瞬で伸びる"""
    im, d = _cv((200, 226, 246))
    for poly in _JP: d.polygon([_jxy(*q) for q in poly], fill=(120, 186, 110), outline=(70, 130, 70))
    tk, os_ = _jxy(139.7, 35.7), _jxy(135.5, 34.7)
    if t >= p["t_line"]:
        f = min(1.0, (t - p["t_line"]) / 0.2)
        d.line((tk[0], tk[1], tk[0] + (os_[0] - tk[0]) * f, tk[1] + (os_[1] - tk[1]) * f), fill=(255, 180, 20), width=14)
    for q in (tk, os_): d.ellipse((q[0] - 18, q[1] - 18, q[0] + 18, q[1] + 18), fill=RED, outline=WHITE, width=6)
    return _done(im)


def pip_train(t, p):
    """14-15：電車のたとえ。「走っている時間は短く」＝電車が短い線路をすっと走って駅に止まる（すぐ着く）。
    「乗りかえで待つ時間が長い」＝電車は止まったまま、人が降りてホームの列に並び、時計の針がぐるぐる回る（v4 のコメント「ずっと電車動いてる。乗り換えの話の時は乗り換えの動きに」）"""
    im, d = _cv((236, 244, 250))
    d.line((0, 470, 1088, 470), fill=(120, 110, 100), width=12)
    d.rectangle((600, 410, 1060, 464), fill=(170, 176, 186)); d.rectangle((620, 230, 1040, 248), fill=(150, 156, 166))
    for x in (640, 1020): d.rectangle((x - 6, 248, x + 6, 410), fill=(150, 156, 166))
    u = 0.0 if t < p["t_run"] else min(1.0, (t - p["t_run"]) / 1.2); u = 1 - (1 - u) ** 3     # 1.2 秒で駅まで走って止まる
    tx = 20 + (390 - 20) * u
    d.rounded_rectangle((tx, 360, tx + 200, 458), radius=40, fill=WHITE, outline=BLUE, width=8)
    for k in range(3): d.rectangle((tx + 30 + k * 50, 380, tx + 64 + k * 50, 412), fill=(170, 210, 240))
    d.rectangle((tx, 426, tx + 200, 436), fill=BLUE)
    if p["t_run"] <= t < p["t_run"] + 1.2:                             # 走っている間だけ、うしろに速さの線
        for k in range(3): d.line((tx - 120, 380 + k * 24, tx - 20, 380 + k * 24), fill=(150, 190, 230), width=8)
    cols = ((230, 120, 90), (90, 150, 230), (240, 190, 60))
    for k, c in enumerate(cols):                                         # 乗りかえ：電車から降りて、ホームの列へ歩いて並ぶ
        v = 0.0 if t < p["t_wait"] else min(1.0, (t - p["t_wait"] - k * 0.25) / 1.0)
        if v <= 0.0: continue
        x0, x1 = 560, 720 + k * 110; x = x0 + (x1 - x0) * v; yb = 410
        d.ellipse((x - 22, yb - 170, x + 22, yb - 126), fill=(250, 214, 180)); d.rounded_rectangle((x - 30, yb - 126, x + 30, yb - 30), radius=14, fill=c); d.rectangle((x - 24, yb - 30, x + 24, yb), fill=NAVY)
    if t >= p["t_wait"]:                                                 # 時計：針がぐるぐる回る（待つ時間が長い）
        ang = (t - p["t_wait"]) * 360 / 1.6
        d.ellipse((780, 40, 920, 180), fill=WHITE, outline=NAVY, width=8)
        d.line((850, 110, 850 + 52 * math.sin(math.radians(ang)), 110 - 52 * math.cos(math.radians(ang))), fill=RED, width=8)
        d.line((850, 110, 850 + 30 * math.sin(math.radians(ang / 12)), 110 - 30 * math.cos(math.radians(ang / 12))), fill=NAVY, width=10)
    return _done(im)


def chart_sprite(t, p):
    """14-12〜14-14：帯グラフ「0.2 秒の使い道（目安）」。言葉に合わせて 1 本ずつ足す（光の線は細い帯）"""
    rows = [("光の線を走る", 0.01, (47, 201, 184), p["t_l"]), ("電波のやりとり", 0.06, ORANGE, p["t_w"]),
            ("機械の前で待つ", 0.07, (90, 130, 220), p["t_q"]), ("機械の中で調べる", 0.06, (150, 110, 200), p["t_c"])]
    n = sum(1 for r in rows if t >= r[3])
    key = ("chart", n)
    if key not in _cache:
        W_, H_ = 820, 430; ss = 2
        im = Image.new("RGB", (W_ * ss, H_ * ss), WHITE); d = ImageDraw.Draw(im)
        f = D.font(44 * ss)
        d.text((W_ * ss / 2, 46 * ss), "0.2 秒の使い道（目安）", font=f, fill=NAVY, anchor="mm")
        for k, (lb, v, c, _) in enumerate(rows[:n]):
            y = (118 + k * 80) * ss
            d.text((30 * ss, y), lb, font=f, fill=NAVY, anchor="lm")
            bw = max(10, v / 0.07 * 380) * ss
            d.rounded_rectangle((410 * ss, y - 26 * ss, 410 * ss + bw, y + 26 * ss), radius=8 * ss, fill=c)
        im = im.resize((W_, H_), Image.LANCZOS)
        fr = Image.new("RGBA", (W_ + 12, H_ + 12), (255, 255, 255, 255)); fr.paste(im, (6, 6)); ImageDraw.Draw(fr).rectangle((0, 0, W_ + 11, H_ + 11), outline=(200, 206, 214), width=2)
        _cache[key] = fr
    return _cache[key]



def chartscene_sprite(t, p):
    """14-12〜14-14：帯グラフの右の小さな道すじの絵（スマホ →電波→ アンテナ →光の線→ 機械（前に包みの行列・中を調べる虫めがね））。
    いま足した帯と同じ色で、旅のその所だけを光らせる（ほかはうすい灰色）。字は入れない（44 より小さくなるため。色で左の帯とつなぐ）"""
    keys = [("l", p["t_l"]), ("w", p["t_w"]), ("q", p["t_q"]), ("c", p["t_c"])]
    on = None
    for nm, tt in keys:
        if t >= tt: on = nm
    key = ("chartscene", on)
    if key not in _cache:
        W_, H_ = 360, 230; ss = 3
        im = Image.new("RGB", (W_ * ss, H_ * ss), WHITE); d = ImageDraw.Draw(im)
        g = (205, 210, 218)
        col = lambda nm, c: c if on == nm else g
        y = 150 * ss
        _phone(d, 34 * ss, y - 10 * ss, 70 * ss)
        cw = col("w", ORANGE)
        for k in range(3): d.arc((40 * ss - (18 + 16 * k) * ss, y - 40 * ss - (18 + 16 * k) * ss, 40 * ss + (18 + 16 * k) * ss, y - 40 * ss + (18 + 16 * k) * ss), -50, 10, fill=cw, width=7 * ss)
        _antenna(d, 120 * ss, y + 40 * ss, 110 * ss)
        cl = col("l", (47, 201, 184))
        d.line((120 * ss, y + 40 * ss, 250 * ss, y + 40 * ss), fill=cl, width=12 * ss)
        cq = col("q", (90, 130, 220))
        for k in range(3): d.rounded_rectangle(((206 - k * 26) * ss, y + 4 * ss, (226 - k * 26) * ss, y + 24 * ss), radius=3 * ss, fill=cq)
        cc = col("c", (150, 110, 200))
        d.rounded_rectangle((240 * ss, y - 14 * ss, 340 * ss, y + 40 * ss), radius=8 * ss, fill=(150, 160, 178) if on != "c" else (200, 180, 230), outline=(90, 98, 110), width=3 * ss)
        d.ellipse((296 * ss, y - 66 * ss, 336 * ss, y - 26 * ss), outline=cc, width=7 * ss); d.line((300 * ss, y - 30 * ss, 282 * ss, y - 10 * ss), fill=cc, width=8 * ss)
        im = im.resize((W_, H_), Image.LANCZOS)
        fr = Image.new("RGBA", (W_ + 12, H_ + 12), (255, 255, 255, 255)); fr.paste(im, (6, 6)); ImageDraw.Draw(fr).rectangle((0, 0, W_ + 11, H_ + 11), outline=(200, 206, 214), width=2)
        _cache[key] = fr
    return _cache[key]


# ---------------------------------------------------------------- 5章（S15〜S17）
AX_IN, AX_OUT, SH_FX = 0.0, 60.0, 31.0                     # scenes19.py の b_app と同じ


def app_x(t):
    """包みの x（5章）。scenes19.py の app_keys と同じ道すじ（右上の地図の赤い点に使う。箱の中へ入る y の動きは地図に出さない）"""
    K = [(e("14-16") + 0.75, -46.0), (e("15-01") - 0.3, AX_IN + 2.0), (s("15-02") + 1.2, 10.0), (s("15-05") + 0.3, 10.0),
         (wp("15-05", "相手あての箱") - 0.3, SH_FX), (s("15-08") + 1.3, SH_FX),
         (s("16-01") + 0.2, AX_OUT + 4.0), (s("16-03") - 0.06, AX_OUT + 4.0), (s("16-03") - 0.05, SH_FX),
         (s("16-04") + 1.3, SH_FX), (s("16-05") + 0.8, AX_OUT + 2.0), (e("17-07") + 3.0, AX_OUT + 36.0)]
    if t <= K[0][0]: return K[0][1]
    for (ta, xa), (tb, xb) in zip(K, K[1:]):
        if t <= tb: u = (t - ta) / max(1e-6, tb - ta); u = u * u * (3 - 2 * u); return xa + (xb - xa) * u
    return K[-1][1]


def _appmap(d, x):
    """「いまここ」の地図（5章）：左から光の線と機械、まん中にアプリの会社の大きな建物、右へ出口の線。赤い点＝包み"""
    d.rectangle((0, 0, 1088, 612), fill=(26, 42, 64))
    X = lambda wx: 120 + (wx + 46) / 142 * 900
    y = 330
    d.line((0, y, 1088, y), fill=(63, 217, 200), width=26)
    for wx in (-34, -24, -14):
        d.line((X(wx), y, X(wx) + 70, y - 150), fill=(40, 140, 130), width=20)
        d.rectangle((X(wx) - 40, y + 46, X(wx) + 40, y + 126), fill=(170, 180, 198), outline=(230, 236, 246), width=6)
    d.rectangle((X(AX_IN), y - 190, X(AX_OUT), y + 190), fill=(150, 160, 178), outline=(230, 236, 246), width=8)   # アプリの会社の建物
    d.rectangle((X(26.0), y - 150, X(36.0), y - 40), outline=(255, 143, 176), width=10)                          # 中の棚（道の横）
    d.line((X(AX_IN), y, X(AX_OUT), y), fill=(63, 217, 200), width=18)
    px_ = X(x); d.ellipse((px_ - 30, y - 30, px_ + 30, y + 30), fill=RED, outline=WHITE, width=8)


def _tag_card(d, x, y, w_, h, kind):
    """札の絵（3D の札と同じ。kind=dest：建物と赤い印・friend：スマホにハート）"""
    d.rounded_rectangle((x - w_ / 2, y - h / 2, x + w_ / 2, y + h / 2), radius=16, fill=(250, 250, 247), outline=(200, 206, 214), width=5)
    if kind == "dest":
        _bldg_icon(d, x, y + h * 0.38, w_ * 0.5, h * 0.48); d.ellipse((x - 20, y - h * 0.38, x + 20, y - h * 0.38 + 40), fill=RED)
    else:
        d.rounded_rectangle((x - w_ * 0.25, y - h * 0.38, x + w_ * 0.25, y + h * 0.38), radius=14, fill=NAVY)
        d.rounded_rectangle((x - w_ * 0.2, y - h * 0.3, x + w_ * 0.2, y + h * 0.3), radius=6, fill=(255, 226, 232))
        r = w_ * 0.07; d.ellipse((x - 2 * r, y - r, x, y + r), fill=(230, 70, 110)); d.ellipse((x, y - r, x + 2 * r, y + r), fill=(230, 70, 110))
        d.polygon([(x - 2 * r + 3, y + 6), (x + 2 * r - 3, y + 6), (x, y + 2.3 * r)], fill=(230, 70, 110))


def pip_tagdest(t, p):
    """15-03：1 枚目の札（建物の絵）→「この建物」で、となりのこの建物（同じ形）が光る"""
    im, d = _cv((236, 244, 250))
    _tag_card(d, 260, 306, 260, 340, "dest")
    hl = t >= p["t_hl"]
    if hl: d.rounded_rectangle((640, 90, 1000, 530), radius=20, fill=(255, 240, 180))
    _bldg_icon(d, 820, 500, 260, 340)
    _arrow(d, (420, 306), (620, 306), ORANGE if hl else (190, 198, 210), 18, 50)
    return _done(im)


def pip_approute(t, p):
    """15-06：この建物 → 友だちのスマホへ、点線の道がいつもつながっている（点線の上を小さな光が行き来する）"""
    im, d = _cv((236, 244, 250))
    _bldg_icon(d, 210, 470, 260, 320)
    _tag_card(d, 880, 300, 200, 280, "friend")
    for k in range(9): d.ellipse((380 + k * 44 - 8, 300 - 8, 380 + k * 44 + 8, 300 + 8), fill=(150, 160, 178))
    u = ((t - p["t0"]) * 0.6) % 1.0; xx = 380 + 352 * u
    d.ellipse((xx - 18, 282, xx + 18, 318), fill=(63, 217, 200))
    xx2 = 380 + 352 * ((u + 0.5) % 1.0); d.ellipse((xx2 - 14, 286, xx2 + 14, 314), fill=(255, 190, 60))
    return _done(im)


def pip_subway(t, p):
    """16-01〜16-02（たとえ。青みの色）：地下鉄の中の友だち（電波の印が ×）→「電波の届く所」で地上へ出る → 電波の印がもどり、「まとめて届く」でスマホがぶるっと 3 回（知らせが 3 つ重なる）"""
    up = t >= p["t_up"]
    im, d = _cv((200, 214, 240) if not up else (196, 226, 250))
    if not up:
        d.rectangle((0, 0, 1088, 612), fill=(150, 160, 190)); d.rectangle((60, 120, 1028, 470), fill=(214, 222, 236), outline=(110, 120, 150), width=8)
        for k in range(4): d.rectangle((110 + k * 230, 160, 280 + k * 230, 280), fill=(70, 80, 110))   # 暗い窓（トンネル）
        _person(d, 560, 470, (230, 120, 90)); _phone(d, 650, 330, 110)
        d.line((720, 240, 790, 310), fill=RED, width=14); d.line((720, 310, 790, 240), fill=RED, width=14)
    else:
        d.rectangle((0, 420, 1088, 612), fill=(170, 176, 186))
        for k in range(5): d.rectangle((80 + k * 60, 520 - k * 30, 140 + k * 60, 612), fill=(140, 146, 156))   # 地上への階段
        _person(d, 560, 470, (230, 120, 90))
        sh = 0
        if t >= p["t_buzz"]:
            n = min(3, int((t - p["t_buzz"]) / 0.5) + 1); sh = 8 if int((t - p["t_buzz"]) * 16) % 2 == 0 and t - p["t_buzz"] < 1.6 else 0
            for k in range(n): d.rounded_rectangle((720, 120 + k * 64, 960, 172 + k * 64), radius=12, fill=WHITE, outline=(63, 217, 200), width=5)
        _phone(d, 650 + sh, 330, 110, bars=4)
    fr = _done(im)
    tint = Image.new("RGBA", fr.size, (70, 110, 210, 40)); fr.alpha_composite(tint)
    return fr


def pip_machines(t, p):
    """17-01：通ってきた機械を左から順に（アンテナ・携帯の会社の建物・道案内の機械・この建物）。1 つずつ出る"""
    im, d = _cv((236, 244, 250))
    n = sum(t >= t_ for t_ in p["ts"])
    d.line((60, 470, 1028, 470), fill=(63, 217, 200), width=12)
    if n >= 1: _antenna(d, 140, 470, 220)
    if n >= 2: _bldg_icon(d, 380, 470, 170, 230)
    if n >= 3:
        for k in range(3): _router_icon(d, 580 + k * 110, 420, 0.6)
    if n >= 4:
        d.rectangle((870, 220, 1020, 470), fill=(150, 160, 178), outline=(100, 108, 120), width=5)
    return _done(im)


def pip_readtag(t, p):
    """17-06：12-04 と同じ絵。機械のランプの光は、包みの外の札だけを照らす（中身は照らさない）"""
    im, d = _cv((26, 42, 64))
    _router_icon(d, 220, 330, 1.6)
    d.rounded_rectangle((560, 200, 900, 520), radius=18, fill=(47, 201, 184), outline=(28, 150, 138), width=6)
    for k in range(3): d.rounded_rectangle((600 + k * 100, 300, 670 + k * 100, 400), radius=8, fill=(244, 244, 240))
    if t >= p["t_b"]:
        d.polygon([(150, 330), (600, 300), (600, 400)], fill=(190, 255, 224))
        d.rounded_rectangle((596, 296, 674, 404), radius=8, outline=YEL, width=8)
    return _done(im)


def pip_lockpaths(t, p):
    """17-07：鍵のかけ方（字なし）。上＝送る人のスマホから友だちのスマホまで、1 つの鍵がずっと。下＝建物の所で鍵が 2 つに分かれ、建物では開いている"""
    im, d = _cv((236, 244, 250))
    def lock(x, y, op=False, c=ORANGE):
        d.rounded_rectangle((x - 30, y - 6, x + 30, y + 40), radius=6, fill=c)
        if op: d.arc((x - 6, y - 44, x + 38, y), 180, 360, fill=NAVY, width=9)
        else: d.arc((x - 22, y - 40, x + 22, y + 4), 180, 360, fill=NAVY, width=9)
    for row, y in ((0, 170), (1, 440)):
        _phone(d, 90, y, 120); _phone(d, 1000, y, 120); _bldg_icon(d, 545, y + 70, 120, 150)
        if row == 0:
            d.rounded_rectangle((150, y - 22, 940, y + 22), radius=20, fill=(255, 214, 150)); lock(545, y - 100)
        else:
            d.rounded_rectangle((150, y - 22, 470, y + 22), radius=20, fill=(255, 214, 150)); d.rounded_rectangle((620, y - 22, 940, y + 22), radius=20, fill=(255, 214, 150))
            lock(310, y - 100); lock(780, y - 100); lock(545, y - 150, op=True, c=(190, 198, 210))
    return _done(im)


# ---------------------------------------------------------------- 6章（S18〜S19）
ORG = (242, 155, 56); ORG_D = (200, 110, 30)


def _obox(d, x, y, w_, col=ORG, num=None, hi=False):
    """橙の包みの絵（上から少し見た箱。札 3 枚は白い四角）。num：中の数（19-05）"""
    d.rounded_rectangle((x - w_ / 2, y - w_ / 2, x + w_ / 2, y + w_ / 2), radius=w_ * 0.12, fill=col, outline=(255, 255, 255) if hi else ORG_D, width=int(w_ * (0.10 if hi else 0.05)))
    if num is None:
        for k in range(3): d.rectangle((x - w_ * 0.36 + k * w_ * 0.26, y + w_ * 0.08, x - w_ * 0.18 + k * w_ * 0.26, y + w_ * 0.32), fill=(246, 246, 240))
    else:
        D.ctext(d, (x, y), str(num), D.font(int(w_ * 0.8)), WHITE)


def _photo_at(im, x, y, sz):
    ph = _img("photo_maru.png").convert("RGB").resize((sz, sz)); im.paste(ph, (int(x - sz / 2), int(y - sz / 2)))


def pip_photosent(t, p):
    """18-03：冒頭のスマホの画面（写真を選ぶ所。01-03 と同じ絵）→ 選んだまるロボの写真 → 橙の包みの列"""
    im, d = _cv((236, 244, 250))
    sc = _img("ph_photo.png").convert("RGB").resize((236, 472))
    d.rounded_rectangle((92, 60, 92 + 256, 60 + 492), radius=30, fill=NAVY); im.paste(sc, (102, 70))
    if t >= p["t_ph"]:
        u = min(1.0, (t - p["t_ph"]) / 0.4)
        d.rounded_rectangle((102 + 76, 70 + 226, 102 + 160, 70 + 316), outline=(255, 120, 30), width=int(4 + 6 * u))
        d.line((380, 306, 470, 306), fill=NAVY, width=10); d.polygon([(470, 286), (500, 306), (470, 326)], fill=NAVY)
        _photo_at(im, 610, 306, 180)
        n = int(max(0.0, t - p["t_ph"] - 0.4) / 0.15)
        for k in range(min(n, 8)):
            _obox(d, 760 + (k % 4) * 80, 250 + (k // 4) * 110, 64)
    return _done(im)


def pip_size3m(t, p):
    """18-05：まるロボの写真（3 メガ）＝ 原稿用紙の山（約 100 万文字）。字は札で重ねる"""
    im, d = _cv((236, 244, 250))
    _photo_at(im, 260, 290, 300)
    if t >= p["t_c"]:
        D.ctext(d, (545, 290), "=", D.font(120), NAVY)
        u = min(1.0, (t - p["t_c"]) / 0.8)
        for k in range(int(3 + 13 * u)):                   # 原稿用紙の山（重なって高くなる。小窓の上ではみ出さない高さまで）
            x0, y0 = 700 + (k % 2) * 10, 540 - k * 16
            d.rectangle((x0, y0 - 150, x0 + 260, y0), fill=WHITE, outline=(200, 120, 110), width=3)
            for c in range(10): d.line((x0 + 12 + c * 24, y0 - 140, x0 + 12 + c * 24, y0 - 10), fill=(230, 170, 160), width=2)
    return _done(im)


def pip_pk480(t, p):
    """18-06：包み 1 つ（1章の青緑の包み）に、原稿用紙 1 枚ぶん。札「約 480 文字」は下に重ねる"""
    im, d = _cv((236, 244, 250))
    u = min(1.0, max(0.0, (t - p["t0"] - 0.4) / 0.6))
    x0 = 260 - 60 * (1 - u)                                 # 原稿用紙 1 枚（左）→ 包み 1 つ（右）に入る
    d.rectangle((x0, 150, x0 + 200, 410), fill=WHITE, outline=(200, 120, 110), width=4)
    for r in range(10):
        for c in range(8): d.rectangle((x0 + 12 + c * 23, 162 + r * 24, x0 + 30 + c * 23, 180 + r * 24), outline=(220, 150, 140), width=1)
    d.line((500, 280, 580, 280), fill=NAVY, width=10); d.polygon([(580, 260), (610, 280), (580, 300)], fill=NAVY)
    d.rounded_rectangle((650, 150, 910, 410), radius=24, fill=(47, 201, 184), outline=(28, 150, 138), width=8)
    for k in range(3): d.rectangle((680 + k * 72, 330, 730 + k * 72, 390), fill=(246, 246, 240))
    return _done(im)


def pip_slice(t, p):
    """18-07〜18-08：写真に線が入り、ます目が細かくなる（2 → 4 → 8 → 16）→ ます目が 1 つずつ橙の包みになる"""
    im, d = _cv((236, 244, 250))
    S_ = 440; x0, y0 = 544 - S_ // 2, 306 - S_ // 2
    _photo_at(im, 544, 306, S_)
    n = 1
    for k, t_ in enumerate(p["ts"]):
        if t >= t_: n = 2 ** (k + 1)
    cs = S_ / n
    if t >= p["t_box"]:                                    # ます目が、左上から 1 つずつ橙の包みの色になる（1.5 秒で全部）
        m = int(min(1.0, (t - p["t_box"]) / 1.5) * n * n)
        for i in range(m):
            r, c = divmod(i, n)
            d.rectangle((x0 + c * cs + 1, y0 + r * cs + 1, x0 + (c + 1) * cs - 1, y0 + (r + 1) * cs - 1), fill=ORG, outline=ORG_D)
    for k in range(1, n):
        d.line((x0 + k * cs, y0, x0 + k * cs, y0 + S_), fill=WHITE, width=3); d.line((x0, y0 + k * cs, x0 + S_, y0 + k * cs), fill=WHITE, width=3)
    return _done(im)


def pip_kakera(t, p):
    """18-09：冒頭 02-05 のかけらの絵（写真が 10×10 に割れて散った）→ かけら 1 つずつに橙の包みのふち"""
    im, d = _cv((236, 244, 250))
    import random
    ph = _img("photo_maru.png").convert("RGB").resize((400, 400)); rnd = random.Random(5); n = 10; cs = 40
    for i in range(n):
        for j in range(n):
            dx = (i - n / 2 + 0.5) * 16 + rnd.uniform(-22, 22); dy = (j - n / 2 + 0.5) * 8 + rnd.uniform(-14, 14)      # 写真と分かる散り方（v7 の試し：散りすぎて写真に見えなかった）
            x, y = int(544 - 200 + i * cs + dx), int(306 - 200 + j * cs + dy)
            im.paste(ph.crop((i * cs, j * cs, (i + 1) * cs, (j + 1) * cs)), (x, y))
            if t >= p["t_c"] + (i * n + j) * 0.008:
                d.rectangle((x - 3, y - 3, x + cs + 2, y + cs + 2), outline=ORG, width=6)
    return _done(im)


def pip_order(t, p):
    """19-05：送った順に 1・2・3・4（左）→ 2 本の道 → 着いた順は 1・3・2・4（右）。入れかわった 2 と 3 を光らせる"""
    im, d = _cv((236, 244, 250))
    for k in range(4): _obox(d, 150, 100 + k * 137, 124, num=k + 1)                 # 数は仕上がりで 48px 以上（v8 までは 30px で、表と合っていなかった）
    d.line((240, 306, 360, 306), fill=(63, 217, 200), width=14)
    d.line((360, 306, 460, 150), fill=(63, 217, 200), width=14); d.line((460, 150, 640, 150), fill=(63, 217, 200), width=14); d.line((640, 150, 740, 306), fill=(63, 217, 200), width=14)
    d.line((360, 306, 740, 306), fill=(63, 217, 200), width=14); d.line((740, 306, 830, 306), fill=(63, 217, 200), width=14)
    d.rectangle((520, 340, 600, 400), fill=(125, 134, 145)); _obox(d, 470, 306, 56); _obox(d, 410, 306, 56)   # まっすぐの道の機械の前の行列
    arr = [1, 3, 2, 4]
    n = int(max(0.0, t - p["t0"] - 0.6) / 0.5) + (1 if t >= p["t0"] + 0.6 else 0)
    for k in range(min(4, n)):
        hi = t >= p["t_sw"] and arr[k] in (2, 3)
        _obox(d, 940, 100 + k * 137, 124, num=arr[k], hi=hi)
    return _done(im)


def pip_kakeraq(t, p):
    """19-06：ばらばらのかけら（02-05 と同じ）と、大きな「？」"""
    im, d = _cv((236, 244, 250))
    import random
    ph = _img("photo_maru.png").convert("RGB").resize((300, 300)); rnd = random.Random(7); n = 6; cs = 50
    for i in range(n):
        for j in range(n):
            x, y = int(140 + rnd.uniform(0, 560)), int(80 + rnd.uniform(0, 420))
            im.paste(ph.crop((i * cs, j * cs, (i + 1) * cs, (j + 1) * cs)), (x, y))
    D.ctext(d, (900, 306), "?", D.font(300), NAVY)
    return _done(im)


def _wavemap(d, v):
    """「いまここ」の地図（6章）：左から光の線、分かれ道（上へ横の道）、まっすぐの道の機械、2 本をまたぐ門。赤い点＝青緑の包み"""
    (x, y) = v
    d.rectangle((0, 0, 1088, 612), fill=(26, 42, 64))
    X = lambda wx: 90 + (wx + 10) / 170 * 920
    Y = lambda wy: 400 - wy * 26
    d.line((0, Y(0), 1088, Y(0)), fill=(63, 217, 200), width=24)
    pts = [(X(WV.XF), Y(1.3))] + [(X(WV.XF + k), Y(1.3 + 4.1 * (k / 6) ** 2 * (3 - 2 * k / 6))) for k in range(1, 7)] + [(1088, Y(5.4))]
    d.line(pts, fill=(63, 217, 200), width=20); d.line((X(WV.XF - 1), Y(0), X(WV.XF), Y(1.3)), fill=(63, 217, 200), width=20)
    d.rectangle((X(WV.XR) - 26, Y(-2.7) - 22, X(WV.XR) + 26, Y(-2.7) + 22), fill=(170, 180, 198), outline=(230, 236, 246), width=5)
    d.line((X(WV.XM), Y(-1.6), X(WV.XM), Y(8.0)), fill=(255, 233, 168), width=12)
    px_ = X(x); py_ = Y(y); d.ellipse((px_ - 28, py_ - 28, px_ + 28, py_ + 28), fill=RED, outline=WHITE, width=8)


# ---------------------------------------------------------------- 7章（S20〜S23）
def _antenna_icon(d, x, y, hi=False):
    """アンテナの絵（こい色・大きめ。試しの絵：うすい灰色で小さく、地図の上で見えなかった）"""
    d.line((x, y + 70, x, y - 70), fill=NAVY, width=16)
    for dx in (-30, 0, 30): d.rectangle((x + dx - 11, y - 95, x + dx + 11, y - 45), fill=(90, 110, 140), outline=NAVY, width=4)
    if hi:
        for r in (95, 130): d.ellipse((x - r, y - r - 10, x + r, y + r - 10), outline=(255, 201, 40), width=12)


FT_ANTS = [(170, 190), (520, 160), (880, 200), (230, 460), (600, 450), (930, 470)]   # 町の地図のアンテナ（4 つ目の近くに友だち）


def _ftmap_base(d):
    d.rectangle((0, 0, 1088, 612), fill=(222, 232, 214))
    for k in range(0, 1088, 136): d.line((k, 0, k, 612), fill=(250, 250, 250), width=8)
    for k in range(0, 612, 136): d.line((0, k, 1088, k), fill=(250, 250, 250), width=8)
    for k, (x, y) in enumerate(FT_ANTS): _antenna_icon(d, x, y)


def pip_ftants(t, p):
    """20-03：友だちの町の地図。アンテナ 6 本。友だちのスマホ（ハート）は 4 つ目の近く。「どのアンテナ」でそのアンテナが光る"""
    im, d = _cv((222, 232, 214)); _ftmap_base(d)
    fx, fy = 360, 520; _phone(d, fx, fy, 130)
    r = 22; d.ellipse((fx - 2 * r + 4, fy - r - 8, fx + 4, fy + r - 8), fill=(230, 70, 110)); d.ellipse((fx - 4, fy - r - 8, fx + 2 * r - 4, fy + r - 8), fill=(230, 70, 110))
    if t >= p["t_hl"]: _antenna_icon(d, FT_ANTS[3][0], FT_ANTS[3][1], hi=True)
    return _done(im)


def pip_ftsig(t, p):
    """20-04：スマホから小さな輪が出て、近くのアンテナへ届く（2 回）→ アンテナが光る（場所を知らせている）"""
    im, d = _cv((222, 232, 214)); _ftmap_base(d)
    fx, fy = 360, 520; _phone(d, fx, fy, 130)
    ax, ay = FT_ANTS[3]
    lit = False
    for k in range(2):
        u = (t - p["t0"] - k * 1.4) / 0.9
        if 0 <= u <= 1:
            cx, cy = fx + (ax - fx) * u, fy + (ay - fy) * u
            for rr in (28, 50): d.arc((cx - rr, cy - rr, cx + rr, cy + rr), 200, 340, fill=(40, 140, 220), width=10)
        if 1 < u < 1.6: lit = True
    _antenna_icon(d, ax, ay, hi=lit or t >= p["t_ph"])
    return _done(im)


def pip_kakeranum(t, p):
    """22-13：冒頭 02-05 のかけら（ここでは 4×4）に番号。番号の順に並んで、写真にもどる"""
    im, d = _cv((236, 244, 250))
    cs = 130; ph = _img("photo_maru.png").convert("RGB").resize((4 * cs, 4 * cs))
    import random
    rnd = random.Random(13)
    u = 0.0 if t < p["t_go"] else min(1.0, (t - p["t_go"]) / 1.6); us = u * u * (3 - 2 * u)
    f = D.font(92)
    sl = [(i, j) for j in range(3) for i in range(6)]; rnd.shuffle(sl)                # ばらばらの場所：6×3 のます（重ならない。試しの絵：重なってごちゃごちゃした）
    for n in range(1, 17):
        r, c = divmod(n - 1, 4)
        x1, y1 = 544 - 2 * cs + c * cs, 306 - 2 * cs + r * cs                          # 元どおりの場所
        i_, j_ = sl[n - 1]; x0, y0 = 40 + i_ * 172 + rnd.uniform(-12, 12), 30 + j_ * 190 + rnd.uniform(-12, 12)
        x, y = x0 + (x1 - x0) * us, y0 + (y1 - y0) * us
        im.paste(ph.crop((c * cs, r * cs, (c + 1) * cs, (r + 1) * cs)), (int(x), int(y)))
        d.rectangle((x, y, x + cs - 1, y + cs - 1), outline=ORG, width=5)          # 番号はそろったあとも出す（「この番号でした」で番号を見せる）
        D.ctext(d, (x + cs / 2, y + cs / 2), str(n), f, NAVY)
    return _done(im)


def pip_ftarrive(t, p):
    """20-06：家の中。窓から入った青緑の包みが、机の上の友だちのスマホに入り、画面が光る"""
    im, d = _cv((236, 244, 250))
    d.polygon([(90, 200), (544, 30), (998, 200)], fill=(196, 84, 70))                      # 屋根
    d.rectangle((130, 200, 958, 580), fill=(250, 238, 214), outline=(170, 140, 110), width=8)   # 家の中（切って見せる）
    d.rectangle((130, 280, 150, 440), fill=(190, 228, 246))                                 # 左の壁の窓
    d.rectangle((560, 470, 900, 490), fill=(150, 110, 80)); d.rectangle((590, 490, 610, 580), fill=(150, 110, 80)); d.rectangle((850, 490, 870, 580), fill=(150, 110, 80))   # 机
    px, py = 730, 380
    u = min(1.0, max(0.0, (t - p["t0"]) / max(0.3, p["t_arr"] - p["t0"]))); us = u * u * (3 - 2 * u)
    lit = t >= p["t_arr"]
    w_, h_ = 100, 180
    d.rounded_rectangle((px - w_ / 2, py - h_ / 2, px + w_ / 2, py + h_ / 2), radius=18, fill=NAVY)
    d.rounded_rectangle((px - w_ / 2 + 8, py - h_ / 2 + 14, px + w_ / 2 - 8, py + h_ / 2 - 14), radius=6, fill=(255, 255, 255) if lit else (90, 100, 120))
    if lit:
        r0 = 70 + min(1.0, (t - p["t_arr"]) / 0.5) * 60
        d.ellipse((px - r0, py - r0, px + r0, py + r0), outline=(63, 217, 200), width=8)
        st = _img("stamp_screw.png").resize((72, 72)); im.paste(st, (px - 36, py - 36), st)
    else:
        qx = 60 + (px - 60) * us; qy = 360 + (py - 360) * us - 80 * math.sin(math.pi * us)
        d.rectangle((qx - 26, qy - 26, qx + 26, qy + 26), fill=(63, 200, 185), outline=NAVY, width=4)   # 青緑の包み
    return _done(im)


def _ftmap(d, v):
    """「いまここ」の地図（7章）：光の線 → 携帯の会社の建物 → 塔 → 友だちの家。赤い点＝青緑の包み"""
    x, y = v
    d.rectangle((0, 0, 1088, 612), fill=(222, 232, 214))
    X = lambda wx: 60 + (wx + 170) / 300 * 960
    Y = lambda wy: 420 - wy * 6
    d.line((0, Y(0), X(40), Y(0)), fill=(63, 217, 200), width=24)
    d.rectangle((X(FTM.FT_B0), Y(10), X(FTM.FT_B1), Y(-10)), fill=(150, 160, 178), outline=(90, 100, 118), width=6)
    tx = X(FTM.FT_T[0]); d.line((tx, Y(0) - 70, tx, Y(0)), fill=(120, 128, 140), width=12); d.ellipse((tx - 20, Y(0) - 90, tx + 20, Y(0) - 50), fill=(220, 224, 230))
    hx, hy = X(FTM.FT_HOUSE[0]), Y(FTM.FT_HOUSE[1])
    d.polygon([(hx - 50, hy - 10), (hx, hy - 60), (hx + 50, hy - 10)], fill=(184, 87, 74)); d.rectangle((hx - 40, hy - 10, hx + 40, hy + 50), fill=(242, 230, 200))
    px_, py_ = X(x), Y(y); d.ellipse((px_ - 28, py_ - 28, px_ + 28, py_ + 28), fill=RED, outline=WHITE, width=8)


PIPS = dict(ftarrive=pip_ftarrive, ftants=pip_ftants, ftsig=pip_ftsig, kakeranum=pip_kakeranum, photosent=pip_photosent, size3m=pip_size3m, pk480=pip_pk480, slice=pip_slice, kakera=pip_kakera, order=pip_order, kakeraq=pip_kakeraq, tagdest=pip_tagdest, approute=pip_approute, subway=pip_subway, machines=pip_machines, readtag=pip_readtag, lockpaths=pip_lockpaths, nearonly=pip_nearonly, wifi=pip_wifi, fade=pip_fade, fiber=pip_fiber, phonewave=pip_phonewave, route=pip_route, tir=pip_tir, earth=pip_earth, summary=pip_summary,
            sign=pip_sign, wifibox=pip_wifibox, maps3=pip_maps3, nextarrow=pip_nextarrow, bucket=pip_bucket, japan=pip_japan, train=pip_train)
