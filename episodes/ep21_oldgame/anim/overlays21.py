# 21本目（昔のゲームの小ささ）：3D の上に重ねる 2D（札・題・01-03 の 3 つの絵・05-04 の階段の図・小窓・数の札）
#   20本目の overlays20.py の作りを写した。一覧 EVENTS：(始め, 終わり, 種類, 中身)。時刻は声の時刻（言葉に合わせる所は wp。plan21.py と同じ時刻）
#   決まり：札の答えは、その言葉を言う瞬間に出す。字幕の帯（y 560 より下）に置かない。下の字幕と同じことを上に書かない（単語・数字・ラベルだけ）
#   字の大きさ：数字は 56 以上、ほかは 44〜48（1280×720）。3D の中に字を書かないので、字は全部ここ
#   色（最後まで同じ）：つぶ・データの札は青緑の地に白い字／数は黄色の地／ふつうの名前は白い地に紺の字
import os, sys, math
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "ep04_robot", "look"))
import design as D
import timing as T
import plan21 as PL
s, e, w, wp = T.s, T.e, T.w, T.wp
YEL = (255, 201, 40); NAVY = D.NAVY; WHITE = (255, 255, 255); TEAL = (33, 168, 160); LGREY = (214, 219, 226); ORANGE = D.ORANGE
SUB_TOP = 560
TEX21 = os.environ.get("TEX21") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex21")
_cache = {}
EVENTS = None


def sepia(im): return im


# ---------------------------------------------------------------- 一覧
def ev_list():
    E = []
    add = lambda *a: E.append(a)
    # ---- 冒頭：部屋
    add(PL.T_DATA3[0] - 0.05, PL.T_DATA_IN + 0.6, "data3", {})
    add(PL.T_DATA_IN + 0.5, e("01-04") + 0.4, "tag", dict(text="データ", obj="a_data", dy=-30, size=56, bg=TEAL, fg=WHITE))
    add(wp("01-06", "アルファベット") - 0.1, e("01-06") + 0.4, "tag", dict(text="1 つぶ ＝ アルファベット 1 文字分のデータ", pos=(640, 96), size=46, bg=TEAL, fg=WHITE))
    add(PL.T_DROP1 + 0.05, e("01-06") + 0.4, "ring", dict(obj="grain1", r=34))
    add(s("02-06") + 0.3, e("02-06") + 0.4, "tag", dict(text="今のゲーム 1 本", pos=(640, 96), size=56, bg=YEL))
    add(wp("03-02", "40年") - 0.1, e("03-02") + 0.4, "tag", dict(text="40 年ほど前のゲーム", obj="tv_top", dy=-36, size=48))
    add(wp("03-05", "8つ") - 0.1, e("03-05") + 0.4, "tag", dict(text="世界は 8 つ", pos=(250, 96), size=56, bg=YEL))
    add(PL.T_TITLE0, PL.T_TITLE1, "title", {})
    add(s("03-08") + 0.2, e("03-08") + 0.3, "bubble", dict(obj="console_top", icon="?"))
    # ---- 1章：つぶの物さし
    add(PL.T_GRAIN + 0.05, e("04-03") + 0.4, "ring", dict(obj="grain", r=46))
    add(PL.T_GRAIN + 0.05, e("04-03") + 0.4, "tag", dict(text="1 つぶ", obj="grain", dy=-110, size=56, bg=TEAL, fg=WHITE))
    add(wp("04-04", "1ミリ") - 0.1, e("04-04") + 0.4, "tag", dict(text="1 ミリ", obj="grain", dy=-110, size=60, bg=YEL))
    add(wp("05-01", "1,000つぶ") - 0.1, wp("05-01", "1センチ") - 0.1, "tag", dict(text="1,000 つぶ", obj="cube1cm", dy=-120, size=56, bg=TEAL, fg=WHITE))
    add(wp("05-01", "1センチ") - 0.1, e("05-01") + 0.4, "tag", dict(text="1 センチ", obj="cube1cm", dy=-120, size=60, bg=YEL))
    add(wp("05-02", "1キロバイト") - 0.1, e("05-02") + 0.4, "tag", dict(text="1,000 つぶ ＝ 1 キロバイト", pos=(640, 96), size=52, bg=TEAL, fg=WHITE))
    add(wp("05-03", "キロは") - 0.1, e("05-03") + 0.4, "tag", dict(text="キロ ＝ 1,000", pos=(640, 96), size=60, bg=YEL))
    add(PL.T_STAIRS[0] - 0.05, s("05-05") + 0.2, "stairs", {})   # 下書き v1 の点検：05-05 で空に集まるつぶ（10 億）を階段の図がかくした → 05-05 の頭で消す
    add(wp("05-05", "10億") - 0.1, e("05-05") + 0.3, "tag", dict(text="10 億つぶ", pos=(250, 96), size=60, bg=TEAL, fg=WHITE))
    add(s("05-07") - 0.05, e("05-07") + 0.4, "tag", dict(text="1 ギガ ＝ 1m のサイコロ", obj="cube1m_top", dy=-60, size=52, bg=YEL))
    add(PL.T_BOARD + 0.2, e("05-08") + 0.4, "tag", dict(text="1 メートル", obj="board_top", dy=-50, size=52))
    add(wp("06-01", "約100ギガ") - 0.1, e("06-01") + 0.4, "tag", dict(text="今のゲーム 1 本 約 100 ギガ（例）", pos=(560, 96), size=46, bg=YEL))
    add(s("06-01") + 0.1, e("06-01") + 0.4, "pip", dict(clip="A02e", t=PL.T_RAIN1 - 0.2, pos=(1090, 250), w=300))
    add(PL.T_CLASS + 0.1, e("06-02") + 0.4, "tag", dict(text="教室（35 人くらい）", obj="cls", dy=-40, size=52))   # v1 のコメント「何人分ほどの教室なのか」：声に加えて札にも
    add(PL.T_D1 - 0.05, e("06-08") + 0.4, "counter", {})
    add(wp("06-06", "教室の半分") - 0.1, e("06-06") + 0.4, "tag", dict(text="教室の半分", obj="cls", dy=-40, size=56, bg=YEL, miny=200))
    add(wp("06-07", "1,000億") - 0.1, e("06-07") + 0.4, "tag", dict(text="1,000 億つぶ", pos=(440, 96), size=60, bg=TEAL, fg=WHITE))
    add(s("06-08") - 0.05, e("06-08") + 0.4, "tag", dict(text="今のゲーム 1 本", obj="cubes_top", dy=-60, size=52, bg=YEL))
    # ---- 2章：写真・動画・昔のゲーム
    add(wp("07-02", "写真1枚") - 0.1, e("07-03") + 0.4, "tag", dict(text="写真 1 枚 約 3 メガ（例）", pos=(640, 96), size=48))
    add(wp("07-02", "写真1枚") - 0.1, e("07-02") + 0.4, "icon", dict(kind="photo", pos=(1080, 250)))
    add(wp("07-03", "300万") - 0.1, s("07-06") - 0.05, "tag", dict(text="300 万つぶ", obj="photo", dy=-80, size=52, bg=TEAL, fg=WHITE, miny=200))
    add(PL.T_BOT + 0.3, wp("07-05", "3リットル") - 0.15, "tag", dict(text="1.5 リットル × 2", obj="bottles", dy=-70, size=48))   # v1 のコメント「何リットルのペットボトルなのか」：出てから「3リットル」の札まで
    add(wp("07-05", "3リットル") - 0.1, s("07-06") - 0.05, "tag", dict(text="3 リットル", obj="bottles", dy=-70, size=52, bg=YEL))
    add(wp("08-01", "動画") - 0.1, e("08-02") + 0.4, "tag", dict(text="動画 1 分 約 170 メガ（例）", pos=(640, 96), size=48))
    add(wp("08-02", "1秒に30枚") - 0.1, e("08-02") + 0.4, "flip30", dict(pos=(270, 340)))   # まるロボ（画面のまん中）にかからないよう左へ（右へ寄せると、まるロボの体の右にかかった）
    add(s("08-04") + 0.5, e("08-04") + 0.4, "tag", dict(text="約 170 リットル", obj="tub", dy=-60, size=52, bg=YEL))
    add(wp("09-02", "40年") - 0.1, e("09-02") + 0.4, "pip", dict(img="game_still.png", pos=(1060, 210), w=330))
    add(wp("09-02", "40年") - 0.1, e("09-02") + 0.4, "tag", dict(text="40 年ほど前のゲーム", pos=(1060, 96), size=44))
    add(s("09-04") + 0.1, e("09-04") + 0.3, "bubble", dict(obj="maru_top", icon="?"))
    add(e("09-07") - 0.1, e("09-07") + 1.5, "bubble", dict(obj="maru_top", icon="!"))
    add(wp("09-10", "約40キロバイト") - 0.1, e("09-11") + 0.4, "tag", dict(text="約 40 キロバイト", pos=(640, 96), size=60, bg=YEL))
    add(wp("09-11", "約4万つぶ") - 0.1, e("09-12") + 0.4, "tag", dict(text="約 4 万つぶ", obj="old_top", dy=-70, size=52, bg=TEAL, fg=WHITE, miny=200))
    add(PL.T_SUCK8 - 0.05, PL.T_SUCK8 + 1.6, "suck8", {})
    add(wp("10-01", "昔のゲーム") - 0.1, e("10-01") + 0.4, "arrowtag2", dict(text="昔のゲーム", obj="old", pos=(300, 260), size=56, bg=ORANGE))   # v1 のコメント「矢印の向きズレてる」→ 山そのもの（old）を指す   # 下書き v1 の見直し：山の上に置くと、まるロボの体にかぶった → 左に置いて矢印で山を指す
    add(wp("10-02", "写真1枚") - 0.1, e("10-03") + 0.4, "tag", dict(text="写真 1 枚", obj="photo", dy=-70, size=48))
    add(wp("10-03", "75本") - 0.1, e("10-03") + 0.5, "tag", dict(text="昔のゲーム 75 本", obj="g75", dy=-90, size=56, bg=YEL))
    add(wp("10-06", "約250万倍") - 0.05, e("10-07") + 0.4, "tag", dict(text="約 250 万倍", pos=(640, 100), size=84, bg=YEL))
    add(wp("10-06", "約250万倍") + 0.4, e("10-07") + 0.4, "ring", dict(obj="old", r=22))   # 下書き v1 の見直し：遠くて山が見えず、矢印がおふろを指して見えた → 山の所を丸で囲む
    add(wp("10-06", "約250万倍") + 0.4, e("10-07") + 0.4, "arrowtag2", dict(text="昔のゲーム 1 本", obj="old", pos=(330, 250), size=44, bg=ORANGE))
    add(wp("10-06", "約250万倍") + 0.4, e("10-07") + 0.4, "tag", dict(text="今のゲーム 1 本", obj="cubes_top", dy=-50, size=44, bg=YEL))
    add(wp("10-08", "どうして") - 0.1, e("10-08") + 0.4, "bubble", dict(obj="maru_top", icon="?"))
    # ---- 3章（絵コンテ表 3章）
    add(PL.T_CONT + 0.2, e("11-02") + 0.4, "tag", dict(text="入れ物 ＝ 4 万つぶ（約 40 キロバイト）", pos=(640, 96), size=48, bg=TEAL, fg=WHITE))
    add(wp("11-03", "カセット") - 0.1, e("11-03") + 0.4, "chip", dict(pos=(1010, 250), obj="cont_c", tip=92))   # v3 のコメント（5:51「矢印の向きズレてる」）：入れ物の上 1 cm の点を指し、その手前で止めていたので、奥の白い箱を指して見えた → 入れ物のまん中へ向け、箱の右の面の外（まん中から 92 px）で止める
    add(wp("12-03", "方眼紙") + 0.2, e("12-03") + 0.4, "tag", dict(text="点 ＝ マス", pos=(640, 96), size=56, bg=WHITE))
    add(wp("12-04", "256") - 0.1, e("12-04") + 0.4, "tag", dict(text="横 256 マス", obj="sh_top", dy=-60, size=52, bg=YEL))
    add(wp("12-04", "240") - 0.1, e("12-04") + 0.4, "tag", dict(text="たて 240 マス", obj="sh_left", dy=0, dx=-40, size=52, bg=YEL))
    add(wp("12-05", "4本") - 0.1, e("12-05") + 0.4, "tag", dict(text="4 色", obj="pencils", dy=-110, size=56, bg=YEL))
    add(wp("12-07", "4マス") - 0.1, e("12-07") + 0.4, "ring", dict(obj="cells4", r=150))
    add(wp("12-07", "4マス") - 0.1, e("12-07") + 0.4, "tag", dict(text="4 マス ＝ 1 つぶ", pos=(430, 96), size=56, bg=TEAL, fg=WHITE))
    add(PL.T_HOPS[3] + 0.4, e("13-06") + 0.4, "gauge", {})   # 13-07 の「？」（まるロボの頭の右上）と重なったので、13-06 で消す   # 右上（x 860〜1270）。この間の、まん中に置く札は x 430 に寄せて重ねない
    add(PL.T_FF0, PL.T_FF1, "tag", dict(text="▶▶ 早送り", pos=(170, 60), size=44, bg=NAVY, fg=WHITE))
    add(PL.T_S2_0, PL.T_S3_1, "tag", dict(text="▶▶ 早送り", pos=(170, 60), size=44, bg=NAVY, fg=WHITE))
    add(wp("12-09", "約1万5千") - 0.1, e("12-09") + 0.4, "tag", dict(text="1 画面 ＝ 約 1 万 5 千つぶ", pos=(430, 110), size=56, bg=YEL))
    add(wp("12-10", "3分の1") - 0.1, e("12-10") + 0.4, "tag", dict(text="3 分の 1 をこえた", pos=(430, 110), size=52, bg=YEL))   # 入れ物の上に置くと、右上の入れ物の札にかかった
    add(s("13-01") - 0.1, e("13-01") + 0.6, "tag", dict(text="2 画面目", obj="sheet1", dy=-40, size=56, bg=WHITE))
    add(s("13-02") - 0.1, e("13-02") + 0.5, "tag", dict(text="3 画面目", obj="sheet2", dy=-40, size=56, bg=WHITE))
    add(wp("13-05", "3画面も") - 0.1, e("13-05") + 0.4, "tag", dict(text="3 画面も入らない", pos=(430, 110), size=64, bg=YEL))
    add(wp("13-06", "8つの世界") - 0.1, e("13-06") + 0.4, "worlds8", dict(pos=(360, 230)))   # まるロボの頭にかからないよう左上へ
    add(wp("13-07", "どうした") - 0.1, e("13-07") + 0.4, "bubble", dict(obj="maru_top", icon="?"))
    # ---- 4章（絵コンテ表 4章）
    add(wp("14-03", "たて") - 0.1, e("14-03") + 0.4, "tag", dict(text="たて 8 × 横 8 マス", pos=(640, 96), size=56, bg=YEL))
    add(wp("15-01", "はんこ") - 0.1, e("15-01") + 0.4, "tag", dict(text="四角い絵 ＝ はんこ", pos=(640, 96), size=56, bg=TEAL, fg=WHITE))
    add(s("15-02") + 0.15, e("15-02") + 0.4, "flowers", dict(pos=(300, 250)))   # カットが変わってから出す（0.1 秒前だと、前の絵の上に一瞬出た：flash_check）
    for i_, nm_ in enumerate(("空", "地面", "石のブロック", "雲")):   # はんこの名前：上と下に交互に置いて、となりと重ねない
        add(PL.T_STAMP_IN[i_] + 0.05, e("15-04") + 0.3, "tag", dict(text=nm_, obj="st%d" % i_, dy=(-95 if i_ % 2 == 0 else 85), miny=170, size=44, bg=WHITE))
    add(wp("15-04", "1つずつ") - 0.1, e("15-04") + 0.4, "tag", dict(text="はんこは 1 つずつ", pos=(640, 96), size=56, bg=YEL))
    add(PL.T_FF40, PL.T_FF41, "tag", dict(text="▶▶ 早送り", pos=(170, 60), size=44, bg=NAVY, fg=WHITE))
    # ---- 5章（絵コンテ表 5章）。どれもカットが変わってから出し、次のカットの頭で消す（消すのがカットの 0.2 秒前だと、何もない絵が一瞬はさまった・あとだと次の絵に残った）
    add(s("17-01") - 0.5, s("17-03"), "pip", dict(img="game_still.png", pos=(1060, 230), w=330))   # 冒頭の例のゲームの画面（雲が見える。03-09 の寄りの絵は空ばかりで、何か分からなかった）
    add(s("17-01") - 0.5, s("17-03"), "tag", dict(text="冒頭のヒント", pos=(1060, 96), size=44))
    add(s("17-03"), s("17-05"), "inkflowers", dict(pos=(300, 250)))   # カットと同時に出す（0.15 秒あとだと、出る前の 0.12 秒が「一瞬だけ映る絵」になった）
    add(s("17-05"), s("17-06") - 0.8, "shapecolor", dict(pos=(330, 250)))
    add(wp("17-06", "インク台") - 0.1, s("17-07"), "tag", dict(text="インク台 ＝ 4 色の組み合わせ", pos=(640, 96), size=52, bg=YEL))
    add(s("17-13") + 1.9, s("17-14"), "compare", dict(pos=(640, 300)))
    add(PL.T_SAME, s("17-14"), "tag", dict(text="形は同じ", pos=(640, 96), size=60, bg=YEL))
    add(wp("17-15", "インク台の数") - 0.2, s("17-16"), "ink3", dict(pos=(520, 330)))   # まるロボの頭（右上）にかからない所（640, 270 ではかかった）
    add(wp("17-16", "2つ目") - 0.1, e("17-16") + 0.6, "tag", dict(text="くふう ②：形と色を別々に", pos=(640, 96), size=56, bg=TEAL, fg=WHITE))
    # ---- 6章（絵コンテ表 6章）。カットが変わってから出し、次のカットの頭で消す
    add(s("18-01") + 0.1, s("18-02") - 0.05, "tag", dict(text="くふう ③：キャラクターの向き", pos=(640, 96), size=56, bg=TEAL, fg=WHITE))
    add(s("18-02") - 0.05, s("18-03"), "herowalk", dict(pos=(250, 230)))   # まるロボの頭にふれない所（330 ではふれた）
    add(wp("18-03", "2枚") - 0.1, s("18-04") - 0.1, "tag", dict(text="右向き・左向き ＝ 2 枚", pos=(640, 96), size=56, bg=YEL))
    add(wp("18-05", "右と左") - 0.1, s("18-06"), "tag", dict(text="右向き", obj="maru_top", dy=-70, size=44, bg=WHITE))
    add(wp("18-05", "右と左") - 0.1, s("18-06"), "tag", dict(text="左向き", obj="mir_img", dy=-60, size=44, bg=WHITE))
    add(wp("18-06", "左右") - 0.1, s("18-07"), "tag", dict(text="絵を左右ひっくり返す", pos=(640, 96), size=56, bg=YEL))
    add(wp("18-08", "ひっくり返す") - 0.1, s("18-09"), "tag", dict(text="1 枚をひっくり返す", pos=(640, 96), size=56, bg=YEL))
    add(s("18-09"), s("18-10"), "twoone", dict(pos=(640, 330)))
    add(wp("18-09", "半分") - 0.1, s("18-10"), "tag", dict(text="しまう絵は半分", pos=(640, 96), size=56, bg=YEL))
    add(s("18-11"), s("18-12"), "bird", dict(pos=(250, 280)))   # まるロボの頭にふれない所（330 ではふれた）
    add(wp("18-12", "3つ目") - 0.1, e("18-12") + 0.6, "tag", dict(text="くふう ③：左右ひっくり返す", pos=(640, 96), size=56, bg=TEAL, fg=WHITE))
    # ---- 7章（絵コンテ表 7章）。カットが変わってから出し、次のカットの頭で消す
    RED = (204, 54, 46)
    add(s("19-01") + 0.1, s("19-02") - 0.05, "icon", dict(kind="music", pos=(1090, 220)))
    add(PL.T_C7_IN + 0.05, s("19-03") - 0.1, "tag", dict(text="入れ物", obj="cont7", dy=-60, size=48, bg=WHITE))   # 3.45 cm の箱は引きの絵では小さいので、名前を付ける
    add(wp("19-04", "10メガ") - 0.1, s("19-05"), "tag", dict(text="録音した曲 1 分 ＝ 約 10 メガ", pos=(800, 96), size=56, bg=YEL))   # まるロボの頭（左）にかからない所
    add(wp("19-05", "バケツ") - 0.1, s("19-06") - 0.1, "tag", dict(text="約 10 リットル", obj="bucket", dy=-80, size=48, bg=WHITE))
    add(wp("19-06", "250個") - 0.1, s("19-07") - 0.3, "tag", dict(text="入れ物 250 個分", pos=(640, 96), size=60, bg=YEL))
    add(wp("19-08", "4分の1秒") - 0.1, s("20-01") - 0.05, "tag", dict(text="入るのは 4 分の 1 秒分", pos=(640, 96), size=56, bg=YEL))
    add(s("20-01") - 0.05, s("20-03") - 0.5, "pianorec", dict(pos=(305, 150)))   # まるロボの頭にかからない所（330, 240 ではかかった）
    add(wp("20-03", "楽譜") - 0.1, s("20-04"), "tag", dict(text="楽譜", obj="score", dy=-110, size=52, bg=WHITE))
    add(wp("20-04", "高さ") - 0.1, s("20-05"), "tag", dict(text="音の高さ・長さ", pos=(640, 96), size=56, bg=YEL))
    add(wp("21-01", "1人") - 0.1, s("21-02"), "tag", dict(text="鳴らす係は 1 人ではない", pos=(640, 96), size=56, bg=YEL))
    add(s("21-02"), s("21-04"), "ensemble", dict(pos=(330, 250)))
    add(wp("21-05", "5人") - 0.1, s("21-06"), "tag", dict(text="5 人の小さなバンド", pos=(540, 96), size=56, bg=TEAL, fg=WHITE))   # まるロボの頭（右）にかからない所
    for i_, nm_ in enumerate(PL.INST_NAME):
        if i_ == 1: continue                                  # 笛 2 本は 1 つの札「メロディ × 2」（2 つ並べると重なった）
        add(max(PL.T_GLOW[i_], s("21-06")), s("21-11"), "tag", dict(text=("メロディ × 2" if i_ == 0 else nm_), obj=("fl1", "fl2", "fl3", "drum7", "tape7")[i_], dx=(45 if i_ == 0 else 0), dy=(-60 if i_ % 2 == 0 else -130), size=44, bg=WHITE))
    add(wp("21-11", "5人") - 0.1, s("21-12"), "tag", dict(text="同時に鳴るのは 5 つだけ", pos=(500, 96), size=56, bg=YEL))
    add(PL.T_F6_X, s("21-13"), "tag", dict(text="× 鳴らない", obj="fl6", dx=-150, dy=-40, size=48, bg=RED, fg=WHITE))   # 笛の左へ（上では、まるロボの帽子にかかった）
    add(s("22-02"), s("22-04"), "repeat", dict(pos=(640, 330)))
    add(wp("22-03", "くり返しの印") - 0.1, s("22-04"), "tag", dict(text="くり返しの印", pos=(640, 96), size=56, bg=YEL))
    add(s("22-04"), s("22-05"), "gamerep", dict(pos=(640, 320)))
    add(wp("22-07", "40つぶ") - 0.1, s("22-08"), "tag", dict(text="くり返しの曲 ＝ 40 つぶ", pos=(640, 96), size=56, bg=YEL))
    add(wp("22-08", "40つぶ") - 0.1, s("23-01") - 0.3, "tag", dict(text="録音なら 0.0002 秒", pos=(640, 96), size=56, bg=YEL))
    add(wp("23-02", "クイズ") - 0.1, s("23-03"), "tag", dict(text="クイズ", pos=(640, 96), size=60, bg=ORANGE, fg=WHITE))
    add(s("23-06"), s("23-07"), "samesnd", dict(pos=(640, 320)))
    add(wp("23-06", "同じ音") - 0.1, s("23-07"), "tag", dict(text="同じ音", pos=(640, 96), size=60, bg=YEL))
    add(wp("23-09", "4つ目") - 0.1, e("23-09") + 0.6, "tag", dict(text="くふう ④：音楽は楽譜で", pos=(640, 96), size=56, bg=TEAL, fg=WHITE))
    return E


def sfx_list():
    """札・図に合わせて鳴らす音：(時刻, 種類, 大きさ)。3D の物が鳴らす音（ぽとん・ドスン・コトッ）は scenes21.py の記録から"""
    L = []
    for t_ in PL.T_DATA3: L.append((t_, "pop", 0.22))
    L.append((PL.T_DATA_IN, "shimmer", 0.2)); L.append((wp("01-06", "アルファベット") - 0.1, "pop", 0.2))
    L.append((s("02-06") + 0.3, "pop", 0.2)); L.append((wp("03-05", "8つ") - 0.1, "pop", 0.22)); L.append((PL.T_TITLE0, "jaan", 0.28))
    L.append((PL.T_GRAIN + 0.05, "pop", 0.18)); L.append((wp("04-04", "1ミリ") - 0.1, "pi", 0.2))
    L.append((wp("05-01", "1センチ") - 0.1, "pi", 0.2)); L.append((wp("05-02", "1キロバイト") - 0.1, "pop", 0.2))
    for t_ in PL.T_STAIRS: L.append((t_, "pop", 0.2))
    L.append((s("05-07") - 0.05, "pop", 0.2)); L.append((wp("06-01", "約100ギガ") - 0.1, "pop", 0.2))
    L.append((wp("06-06", "教室の半分") - 0.1, "pi", 0.22)); L.append((wp("06-07", "1,000億") - 0.1, "pop", 0.2))
    L.append((wp("07-02", "写真1枚") - 0.1, "pop", 0.2)); L.append((wp("07-05", "3リットル") - 0.1, "pi", 0.2))
    L.append((wp("08-01", "動画") - 0.1, "pop", 0.2)); L.append((wp("08-02", "1秒に30枚") - 0.1, "paper", 0.18))
    L.append((s("08-04") + 0.5, "pop", 0.2)); L.append((wp("09-02", "40年") - 0.1, "pop_ui", 0.2))
    L.append((wp("09-10", "約40キロバイト") - 0.1, "pi", 0.22)); L.append((wp("09-11", "約4万つぶ") - 0.1, "pop", 0.2))
    L.append((PL.T_SUCK8, "suck", 0.2)); L.append((wp("10-01", "昔のゲーム") - 0.1, "pop", 0.2))
    L.append((wp("10-03", "75本") - 0.1, "pi", 0.22)); L.append((wp("10-06", "約250万倍") - 0.05, "jaan", 0.25))
    # 3章
    L.append((PL.T_CONT + 0.2, "pop", 0.2)); L.append((wp("11-03", "カセット") - 0.1, "pop", 0.2)); L.append((wp("12-03", "方眼紙") + 0.2, "pop", 0.2))
    L.append((wp("12-04", "256") - 0.1, "pop", 0.2)); L.append((wp("12-04", "240") - 0.1, "pop", 0.2)); L.append((wp("12-07", "4マス") - 0.1, "pi", 0.2))
    L.append((wp("12-09", "約1万5千") - 0.1, "pi", 0.22)); L.append((wp("12-10", "3分の1") - 0.1, "pop", 0.2))
    L.append((wp("13-05", "3画面も") - 0.1, "pi", 0.22)); L.append((wp("13-06", "8つの世界") - 0.1, "bubu", 0.15))
    # 4章
    L.append((wp("14-03", "たて") - 0.1, "pop", 0.2)); L.append((wp("15-01", "はんこ") - 0.1, "pop", 0.2)); L.append((wp("15-04", "1つずつ") - 0.1, "pop", 0.2))
    for t_ in PL.T_FLOWER: L.append((t_, "stamp", 0.18))   # 2D の花のはんこ（押した時刻）
    # 5章
    L.append((s("17-01") - 0.5, "pop", 0.2)); L.append((s("17-05"), "shimmer", 0.2)); L.append((wp("17-06", "インク台") - 0.1, "pop", 0.2))
    for t_ in PL.T_INKFL: L.append((t_, "stamp", 0.18))
    L.append((PL.T_SAME, "shimmer", 0.2)); L.append((wp("17-15", "インク台の数") - 0.2, "pop", 0.2)); L.append((wp("17-16", "2つ目") - 0.1, "pop", 0.22))
    # 6章
    L.append((s("18-01") + 0.1, "pop", 0.22)); L.append((wp("18-03", "2枚") - 0.1, "pop", 0.2)); L.append((wp("18-05", "右と左") - 0.1, "pop", 0.18))
    L.append((wp("18-06", "左右") - 0.1, "pop", 0.2)); L.append((wp("18-08", "ひっくり返す") - 0.1, "pop", 0.2))
    L.append((PL.T_HALF, "pi", 0.22)); L.append((wp("18-09", "半分") - 0.1, "pop", 0.2))
    L.append((PL.T_BIRD[1], "paper", 0.25)); L.append((wp("18-12", "3つ目") - 0.1, "pop", 0.22))
    # 7章
    for t_ in (s("19-01") + 0.1, wp("19-04", "10メガ") - 0.1, wp("19-06", "250個") - 0.1, wp("19-08", "4分の1秒") - 0.1, s("20-01") - 0.05, wp("20-04", "高さ") - 0.1,
               wp("21-01", "1人") - 0.1, wp("21-05", "5人") - 0.1, wp("21-11", "5人") - 0.1, wp("22-03", "くり返しの印") - 0.1, wp("22-07", "40つぶ") - 0.1,
               wp("22-08", "40つぶ") - 0.1, wp("23-02", "クイズ") - 0.1, wp("23-06", "同じ音") - 0.1, wp("23-09", "4つ目") - 0.1):
        L.append((t_, "pop", 0.2))
    for w_ in ("リコーダー", "大きな楽器", "太鼓"): L.append((wp("21-03", w_) - 0.1, "pop", 0.18))
    L.append((PL.T_TONE[0], "mel", 0.6)); L.append((PL.T_BAND0, "band", 0.9))   # 曲：映っているかにかかわらず鳴らす
    for t_ in (PL.T_PUSH[0] + 0.15, PL.T_PUSH[1] + 0.15, PL.T_F6_PUSH + 0.15): L.append((t_, "push", 0.3))   # 体で押す（ぐっ）：絵コンテ表 19-07・21-12
    L.append((PL.T_SIGN, "pop", 0.22))                                                                    # 22-05：くり返しの印が付く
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
            f = D.font(80 * ss); D.ctext(d, (cx, cy), kind, f, NAVY if kind != "!" else D.ORANGE)
        _cache[key] = D.bubble(120, 110, (0, 0), draw=dr, notail=True)
    return _cache[key]


def title_sprite():
    key = ("title",)
    if key not in _cache:
        def dr(d, W_, H_, ss, img):
            f = D.font(60 * ss)
            D.ctext(d, (W_ / 2, H_ * 0.33), "昔のゲームは、なぜ", f, NAVY)
            a_, b_ = "写真 1 枚", "より小さい？"
            fa = D.font(60 * ss); wa, wb = d.textlength(a_, font=fa), d.textlength(b_, font=fa); x0 = W_ / 2 - (wa + wb) / 2
            D.ctext(d, (x0 + wa / 2, H_ * 0.69), a_, fa, (214, 150, 0)); D.ctext(d, (x0 + wa + wb / 2, H_ * 0.69), b_, fa, NAVY)
        _cache[key] = D.card(820, 250, draw=dr)[0]
    return _cache[key]


def icon_sprite(kind, sz=150):
    """字のない小さな絵：picture（額の絵）・music（音符）・rule（矢印と丸の図）・photo（スマホの写真）"""
    key = ("icon", kind, sz)
    if key in _cache: return _cache[key]
    S2 = sz * 2; im = Image.new("RGBA", (S2, S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, S2 - 8, S2 - 8), radius=36, fill=(255, 255, 255, 245), outline=(22, 38, 74, 255), width=6)
    if kind == "picture":
        d.rectangle((50, 60, S2 - 50, S2 - 70), fill=(150, 205, 240)); d.polygon([(50, S2 - 70), (120, 130), (170, 190), (210, 150), (S2 - 50, S2 - 70)], fill=(80, 150, 90))
        d.ellipse((S2 - 110, 80, S2 - 70, 120), fill=(255, 210, 80))
    elif kind == "music":
        for ox in (90, 180):
            d.ellipse((ox - 30, 190, ox + 14, 228), fill=D.ORANGE); d.line((ox + 12, 210, ox + 12, 90), fill=D.ORANGE, width=10)
        d.line((102, 92, 192, 72), fill=D.ORANGE, width=14)
    elif kind == "rule":
        d.ellipse((60, 110, 120, 170), fill=(47, 200, 186)); d.ellipse((S2 - 120, 110, S2 - 60, 170), fill=(255, 201, 40))
        d.line((125, 140, S2 - 130, 140), fill=NAVY, width=10); d.polygon([(S2 - 125, 140), (S2 - 150, 122), (S2 - 150, 158)], fill=NAVY)
        d.rectangle((120, 200, S2 - 120, 220), fill=NAVY)
    elif kind == "photo":
        d.rounded_rectangle((90, 40, S2 - 90, S2 - 40), radius=20, fill=(30, 34, 42))
        d.rectangle((102, 62, S2 - 102, S2 - 62), fill=(150, 205, 240)); d.polygon([(102, S2 - 62), (140, 170), (170, 200), (190, 180), (S2 - 102, S2 - 62)], fill=(80, 150, 90))
    im = im.resize((sz, sz), Image.LANCZOS); _cache[key] = im
    return im


def stairs_sprite(t):
    """05-04：キロ → メガ → ギガ の階段（言う順に 1 段ずつ上がる。「× 1,000」）"""
    W_, H_ = 800, 420; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = D.font(44); fs = D.font(30)
    names = ["キロ", "メガ", "ギガ"]
    for i, nm in enumerate(names):
        if t < PL.T_STAIRS[i] - 0.05: break
        x0, y0 = 20 + i * 300, H_ - 90 - i * 150   # 試しの絵：「× 1,000」が段に重なった → 段の間をあけ、札は段と段の間（同じ高さ）に置く
        d.rounded_rectangle((x0, y0, x0 + 155, y0 + 74), radius=16, fill=(255, 255, 255, 245), outline=NAVY + (255,), width=4)
        D.ctext(d, (x0 + 77, y0 + 37), nm, f, NAVY)
        if i:   # 試しの絵：細いだいだいの字が下の段に重なって読めなかった → 黄色の札にして、段と段の間（左下）に置く
            sp_, _o = tag_sprite("× 1,000", 44, YEL); im.alpha_composite(sp_, (int(x0 - 92 - sp_.width / 2), int(y0 + 112 - sp_.height / 2)))   # 幅 390px の点検：26 では読めなかった → 44（決まりの大きさ）。段の左下の間に置く
    return im


def counter_sprite(n):
    key = ("cnt", n)
    if key not in _cache: _cache[key] = D.pill("1m のサイコロ  %d 個" % n, 46, fg=NAVY, bg=YEL)[0]
    return _cache[key]


def _card_1x(w, h, draw1):
    """D.card は 2 倍の大きさで描く（draw(d, W_, H_, ss, img)）。1 倍の座標で描ける形にする：1 倍で描いた透明な絵を、2 倍にして貼る"""
    def dr(d, W_, H_, ss, img):
        lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); draw1(ImageDraw.Draw(lay), w, h)
        img.alpha_composite(lay.resize((W_, H_), Image.LANCZOS))
    return D.card(w, h, draw=dr)[0]


def gauge_sprite(t):
    """3章：入れ物の札（右上）。入れ物の絵・たまった線（4 万つぶで いっぱい）・数。あふれたら赤く「あふれた！」"""
    n = PL.grains(t); over = t >= PL.T_SPILL; fr = min(1.0, n / PL.CONT_N)
    key = ("gauge", n // 64, over)
    if key in _cache: return _cache[key]
    RED = (204, 54, 46)
    def dr(d, W_, H_):
        x0, y0, bw, bh = 28, 26, 86, 96
        d.rectangle((x0, y0 + bh - int(bh * fr), x0 + bw, y0 + bh), fill=RED if over else TEAL)
        d.rectangle((x0, y0, x0 + bw, y0 + bh), outline=NAVY, width=5)
        if over:
            for k in range(5): d.ellipse((x0 - 18 + k * 30, y0 - 18 + (k % 2) * 8, x0 - 8 + k * 30, y0 - 8 + (k % 2) * 8), fill=RED)
        f = D.font(56); fs = D.font(44)   # 字の決まり：数は 56・ほかは 44 以上
        d.text((x0 + bw + 22, y0 - 8), format(min(n, PL.CONT_N), ","), font=f, fill=RED if over else NAVY)
        d.text((x0 + bw + 22, y0 + 58), "あふれた！" if over else "／ 4 万つぶ", font=fs, fill=RED if over else NAVY)
    _cache[key] = _card_1x(410, 150, dr)
    return _cache[key]


def chip_sprite():
    """11-03：カセットの中の、データをしまう部品（細長い緑の板に黒い四角い部品。字・会社の印なし）"""
    key = ("chip",)
    if key not in _cache:
        def dr(d, W_, H_):
            d.rounded_rectangle((30, 30, 330, 140), radius=10, fill=(52, 140, 86), outline=(30, 90, 55), width=4)
            for k in range(14): d.rectangle((44 + k * 20, 140, 56 + k * 20, 160), fill=(214, 180, 60))
            d.rectangle((120, 52, 240, 118), fill=(36, 38, 46))
            for k in range(7):
                d.line((128 + k * 16, 52, 128 + k * 16, 42), fill=(180, 184, 190), width=3); d.line((128 + k * 16, 118, 128 + k * 16, 128), fill=(180, 184, 190), width=3)
            D.ctext(d, (180, 200), "データをしまう部品", D.font(34), NAVY)
        _cache[key] = _card_1x(360, 240, dr)
    return _cache[key]


def flowers_sprite(t):
    """15-02：はんこ 1 つで、紙に同じ花の絵を 3 回押す（押すたびに花が 1 つ増える）。字なし"""
    W_, H_ = 420, 270
    def dr(d, W_, H_):
        d.rectangle((20, 20, W_ - 20, H_ - 20), fill=(252, 250, 244), outline=(200, 196, 186), width=3)   # 紙
        xs = [95 + 115 * i for i in range(3)]; yb = 190
        def flower(cx, cy, r=26):
            for k in range(5):
                a_ = 2 * math.pi * k / 5 - math.pi / 2; px, py = cx + r * 0.75 * math.cos(a_), cy + r * 0.75 * math.sin(a_)
                d.ellipse((px - r * 0.5, py - r * 0.5, px + r * 0.5, py + r * 0.5), fill=(226, 84, 112))
            d.ellipse((cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35), fill=(250, 206, 72))
        n = sum(1 for tt in PL.T_FLOWER if tt <= t)
        for i in range(n): flower(xs[i], yb)
        # はんこ：次に押す所の上で下がって押し、上がって次へ
        j = min(n, 2) if n < 3 else 2
        tp = PL.T_FLOWER[min(n, 2)] if n < 3 else PL.T_FLOWER[2]
        dt = t - tp
        x = xs[j] if n < 3 else xs[2]
        if n < 3 and n > 0:
            x = xs[n - 1] + (xs[n] - xs[n - 1]) * max(0.0, min(1.0, (t - PL.T_FLOWER[n - 1] - 0.1) / 0.25))
        lift = 0.0 if abs(dt) < 0.06 else min(1.0, abs(dt) / 0.15)
        if n >= 3: lift = min(1.0, max(0.0, (t - PL.T_FLOWER[2]) / 0.2))
        ybot = yb - 30 - 60 * lift
        d.rectangle((x - 40, ybot - 26, x + 40, ybot), fill=(215, 176, 122), outline=(150, 112, 70), width=3)   # 板
        d.rectangle((x - 26, ybot - 52, x + 26, ybot - 26), fill=(185, 135, 79), outline=(150, 112, 70), width=3)   # 持ち手
    return _card_1x(W_, H_, dr)


def _h2(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def _flower(d, cx, cy, col, r=26):
    for k in range(5):
        a_ = 2 * math.pi * k / 5 - math.pi / 2; px, py = cx + r * 0.75 * math.cos(a_), cy + r * 0.75 * math.sin(a_)
        d.ellipse((px - r * 0.5, py - r * 0.5, px + r * 0.5, py + r * 0.5), fill=col)
    d.ellipse((cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35), fill=(250, 206, 72))


def _puff(d, x0, y0, cell, c1, c2=None, outline=False):
    """4章・5章の雲の形（8 × 8 マス）を描く。c2：下の 3 段の色（影）。outline：点線のふちだけ"""
    _PUFF = PL.PUFF
    for y in range(8):
        for x in range(8):
            if _PUFF[y][x] != "W": continue
            if outline:
                for (dx, dy) in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < 8 and 0 <= ny < 8) or _PUFF[ny][nx] != "W":
                        X0, Y0 = x0 + x * cell, y0 + y * cell
                        seg = {(0, -1): (X0, Y0, X0 + cell, Y0), (0, 1): (X0, Y0 + cell, X0 + cell, Y0 + cell), (-1, 0): (X0, Y0, X0, Y0 + cell), (1, 0): (X0 + cell, Y0, X0 + cell, Y0 + cell)}[(dx, dy)]
                        n = 4
                        for k in range(0, n, 2):
                            a0 = k / n; a1 = (k + 1) / n
                            d.line((seg[0] + (seg[2] - seg[0]) * a0, seg[1] + (seg[3] - seg[1]) * a0, seg[0] + (seg[2] - seg[0]) * a1, seg[1] + (seg[3] - seg[1]) * a1), fill=(30, 40, 70), width=4)
            else:
                d.rectangle((x0 + x * cell, y0 + y * cell, x0 + (x + 1) * cell - 1, y0 + (y + 1) * cell - 1), fill=(c2 if (c2 and y >= 5) else c1))


def inkflowers_sprite(t):
    """17-03〜17-04：同じ花のはんこを、赤いインク・青いインクで押す（字なし）"""
    def dr(d, W_, H_):
        d.rectangle((20, 20, W_ - 20, H_ - 20), fill=(252, 250, 244), outline=(200, 196, 186), width=3)
        for i, col in enumerate(((220, 60, 70), (60, 110, 220))):                     # インクのふた付きの小さな台（赤・青）
            d.rounded_rectangle((40 + i * 90, 36, 110 + i * 90, 66), radius=8, fill=(120, 90, 60)); d.rectangle((48 + i * 90, 42, 102 + i * 90, 60), fill=col)
        xs = (150, 290); yb = 200; cols = ((220, 60, 70), (60, 110, 220))
        n = sum(1 for tt in PL.T_INKFL if tt <= t)
        for i in range(n): _flower(d, xs[i], yb, cols[i])
        j = min(n, 1); tp = PL.T_INKFL[j]
        lift = 0.0 if abs(t - tp) < 0.06 else min(1.0, abs(t - tp) / 0.15)
        if n >= 2: lift = min(1.0, max(0.0, (t - PL.T_INKFL[1]) / 0.2))
        x = xs[j]; ybot = yb - 30 - 60 * lift
        d.rectangle((x - 40, ybot - 26, x + 40, ybot), fill=(215, 176, 122), outline=(150, 112, 70), width=3)
        d.rectangle((x - 26, ybot - 52, x + 26, ybot - 26), fill=(185, 135, 79), outline=(150, 112, 70), width=3)
        d.rectangle((x - 36, ybot - 4, x + 36, ybot), fill=cols[j])                    # はんこの面についたインク
    return _card_1x(420, 270, dr)


def shapecolor_sprite():
    """17-05：雲の四角が「形」（白黒のマス）と「色」（4 色のます）に分かれる"""
    key = ("shapecolor",)
    if key not in _cache:
        def dr(d, W_, H_):
            _puff(d, 30, 40, 20, (40, 44, 56))
            d.rectangle((30, 40, 190, 200), outline=(150, 156, 170), width=2)
            D.ctext(d, (110, 228), "形", D.font(40), NAVY)
            for i, c in enumerate(PL.INK_CLOUD):
                d.rectangle((240 + (i % 2) * 70, 60 + (i // 2) * 70, 300 + (i % 2) * 70, 120 + (i // 2) * 70), fill=_h2(c), outline=(120, 126, 140), width=2)
            D.ctext(d, (305, 228), "色", D.font(40), NAVY)
        _cache[key] = _card_1x(400, 260, dr)
    return _cache[key]


def compare_sprite(t):
    """17-13：雲と草むらの四角を並べ、雲の形の点線を草むらに重ねる（同じ形）"""
    def dr(d, W_, H_):
        c = 22; y0 = 30
        for i, (c1, c2) in enumerate(((PL.INK_CLOUD[0], PL.INK_CLOUD[1]), (PL.INK_BUSH[0], PL.INK_BUSH[1]))):
            x0 = 40 + i * 240
            d.rectangle((x0, y0, x0 + 8 * c, y0 + 8 * c), fill=(126, 200, 240))
            _puff(d, x0, y0, c, _h2(c1), _h2(c2))
        u = max(0.0, min(1.0, (t - PL.T_SAME) / 0.8)); u = u * u * (3 - 2 * u)
        _puff(d, 40 + 240 * u, y0, c, None, outline=True)                               # 点線の形が、雲から草むらへ動いて重なる
    return _card_1x(500, 240, dr)


def ink3_sprite(t):
    """17-15：雲の形 × インク台 3 組 → 雲・草むら・茶の岩（順に出る）"""
    def dr(d, W_, H_):
        c = 14; sets = ((PL.INK_CLOUD[0], PL.INK_CLOUD[1]), (PL.INK_BUSH[0], PL.INK_BUSH[1]), ("#B98A5E", "#7A5536"))
        d.rectangle((24, 50, 24 + 8 * c, 50 + 8 * c), fill=(235, 238, 244)); _puff(d, 24, 50, c, (40, 44, 56))
        D.ctext(d, (152, 104), "×", D.font(44), NAVY)
        for i, (c1, c2) in enumerate(sets):
            if t < PL.T_INK3[i]: continue
            x0 = 190 + i * 130
            d.rectangle((x0, 50, x0 + 8 * c, 50 + 8 * c), fill=(126, 200, 240)); _puff(d, x0, 50, c, _h2(c1), _h2(c2))
            for k in range(4):
                cc = (PL.INK_CLOUD, PL.INK_BUSH, ["#B98A5E", "#7A5536", "#C9B79A", "#7EC8F0"])[i][k]
                d.rectangle((x0 + k * 28, 180, x0 + k * 28 + 24, 200), fill=_h2(cc))
    return _card_1x(580, 230, dr)


def _hero_px(d, x0, y0, c, flip=False, rows=None):
    """主人公（plan21.HERO8）を 1 マス c 点で描く。flip：左右を返す（左向き）"""
    cols = {"W": (248, 248, 248), "T": (38, 186, 176), "A": (200, 204, 210), "D": (40, 44, 56), "O": (230, 150, 60), "P": (140, 86, 176)}
    for y, row in enumerate(rows or PL.HERO8):
        n = len(row)
        for x in range(n):
            ch = row[n - 1 - x] if flip else row[x]
            if ch in cols: d.rectangle((x0 + x * c, y0 + y * c, x0 + (x + 1) * c - 1, y0 + (y + 1) * c - 1), fill=cols[ch])


def herowalk_sprite(t):
    """18-02：冒頭のゲームの画面のように、主人公が右へ歩き、くるっと左を向いて歩く。字なし"""
    def dr(d, W_, H_):
        d.rectangle((20, 20, W_ - 20, H_ - 20), fill=(126, 200, 240))
        d.rectangle((20, H_ - 70, W_ - 20, H_ - 20), fill=(79, 168, 74)); d.rectangle((20, H_ - 70, W_ - 20, H_ - 62), fill=(120, 200, 100))
        t0, tm, t1 = s("18-02") - 0.05, wp("18-02", "左にも") - 0.1, s("18-03")
        xl, xr = 40, W_ - 40 - 8 * 9
        if t < tm: x = xl + (xr - xl) * min(1.0, (t - t0) / max(0.1, tm - t0 - 0.2)); flip = False
        else: x = xr - (xr - xl) * min(1.0, (t - tm - 0.25) / max(0.1, t1 - tm - 0.5)) if t > tm + 0.25 else xr; flip = True
        bob = 3 if int(t * 8) % 2 else 0
        _hero_px(d, int(x), H_ - 70 - 8 * 9 - bob, 9, flip)
    return _card_1x(420, 250, dr)


def twoone_sprite(t):
    """18-09：はんこの絵 2 枚（右向き・左向き）→ 左向きに × がついて、1 枚で済む"""
    def dr(d, W_, H_):
        c = 14
        for i in range(2):
            x0 = 40 + i * 170
            d.rectangle((x0, 30, x0 + 8 * c, 30 + 8 * c), fill=(126, 200, 240)); _hero_px(d, x0, 30, c, flip=(i == 1))
        if t >= PL.T_HALF:
            x0 = 210; d.line((x0 - 6, 24, x0 + 8 * c + 6, 36 + 8 * c), fill=(204, 54, 46), width=10); d.line((x0 + 8 * c + 6, 24, x0 - 6, 36 + 8 * c), fill=(204, 54, 46), width=10)
            D.ctext(d, (W_ // 2, 190), "2 枚 → 1 枚", D.font(48), NAVY)
        else:
            D.ctext(d, (W_ // 2, 190), "2 枚", D.font(48), NAVY)
    return _card_1x(380, 240, dr)


def bird_sprite(t):
    """18-11：羽を広げた鳥の左半分 → 左右を返した右半分が、ぱたんと足されて全体になる"""
    def dr(d, W_, H_):
        c = 26; x0 = W_ // 2 - 4 * c; y0 = 40
        d.rectangle((x0 - 10, y0 - 10, x0 + 8 * c + 10, y0 + 8 * c + 10), fill=(126, 200, 240))
        _hero_px(d, x0, y0, c, rows=PL.BIRD_L)
        u = max(0.0, min(1.0, (t - PL.T_BIRD[1]) / 0.35))
        if t >= PL.T_BIRD[0]:
            d.line((x0 + 4 * c, y0 - 14, x0 + 4 * c, y0 + 8 * c + 14), fill=(22, 38, 74), width=4)   # まん中の線（ここで返す）
        if u > 0:
            lay = Image.new("RGBA", (4 * c, 8 * c), (0, 0, 0, 0)); _hero_px(ImageDraw.Draw(lay), 0, 0, c, flip=True, rows=PL.BIRD_L)
            w = max(1, int(4 * c * u)); lay = lay.resize((w, 8 * c), Image.NEAREST)
            d._image.paste(lay, (x0 + 4 * c, y0), lay)
    return _card_1x(420, 300, dr)


def pianorec_sprite(t):
    """20-01〜20-02：ピアノ（白と黒のけん盤）と、録音する機械（リール 2 つ・赤い点）。20-02 で、その横に「？」の四角"""
    q = t >= s("20-02")
    def dr(d, W_, H_):
        x0, y0 = 30, 50
        for k in range(10): d.rectangle((x0 + k * 22, y0, x0 + k * 22 + 20, y0 + 110), fill=(250, 250, 250), outline=(60, 60, 70), width=2)
        for k in (0, 1, 3, 4, 5, 7, 8):
            d.rectangle((x0 + k * 22 + 14, y0, x0 + k * 22 + 28, y0 + 66), fill=(30, 32, 40))
        d.rectangle((x0 - 6, y0 - 26, x0 + 226, y0), fill=(40, 40, 52))
        bx = 290; d.rounded_rectangle((bx, 60, bx + 150, 160), radius=12, fill=(90, 96, 110))
        for cx in (bx + 42, bx + 108):
            d.ellipse((cx - 26, 84, cx + 26, 136), fill=(235, 238, 244)); d.ellipse((cx - 8, 102, cx + 8, 118), fill=(90, 96, 110))
        d.ellipse((bx + 66, 140, bx + 84, 156), fill=(214, 54, 46))
        if q:
            d.rounded_rectangle((470, 60, 560, 160), radius=12, outline=NAVY, width=6, fill=(255, 255, 255))
            D.ctext(d, (515, 108), "？", D.font(64), NAVY)
    return _card_1x(590 if q else 470, 200, dr)


def ensemble_sprite(t):
    """21-02〜21-03：学校の合奏（人の顔は出さない。楽器だけ）：リコーダー・大きな木琴・太鼓が、言う順に出る"""
    ts_ = [wp("21-03", w_) - 0.1 for w_ in ("リコーダー", "大きな楽器", "太鼓")]
    G = (214, 219, 226)                                       # 21-02：3 つとも うすい灰色の形で出し、21-03 の言葉の時刻に色が付く（試しの一覧：何もない白い札が出ていた）
    def dr(d, W_, H_):
        on = [t >= x for x in ts_]
        d.rounded_rectangle((60, 40, 82, 200), radius=10, fill=(250, 246, 236) if on[0] else G, outline=(120, 110, 90) if on[0] else G, width=3)
        for j in range(5): d.ellipse((66, 80 + j * 22, 76, 90 + j * 22), fill=(60, 60, 70) if on[0] else (190, 196, 204))
        for j in range(6):
            h = 150 - j * 18; d.rectangle((130 + j * 34, 120 - h // 2, 156 + j * 34, 120 + h // 2), fill=(176, 120, 70) if on[1] else G, outline=(120, 80, 40) if on[1] else (190, 196, 204), width=2)
        d.rectangle((120, 196, 340, 206), fill=(90, 60, 40) if on[1] else (190, 196, 204))
        d.rectangle((370, 110, 470, 190), fill=(214, 54, 46) if on[2] else G); d.ellipse((370, 92, 470, 128), fill=(244, 239, 230) if on[2] else (230, 233, 238), outline=(150, 140, 120) if on[2] else (190, 196, 204), width=3)
        if on[2]:
            for k in range(4): d.line((376 + k * 25, 128, 388 + k * 25, 190), fill=(250, 220, 120), width=3)
    return _card_1x(510, 240, dr)


def _staff(d, x0, y0, w, notes, sign=False, glow=0.0):
    for k in range(5): d.line((x0, y0 + k * 16, x0 + w, y0 + k * 16), fill=(60, 64, 76), width=3)
    pts = []
    for fx, lv in notes:
        cx, cy = x0 + fx * w, y0 + 64 - lv * 8
        d.ellipse((cx - 10, cy - 8, cx + 10, cy + 8), fill=(40, 44, 56)); d.line((cx + 9, cy, cx + 9, cy - 44), fill=(40, 44, 56), width=3)
        pts.append((cx, cy))
    if sign:
        col = (255, 180, 30) if glow > 0 else (40, 44, 56)
        xs = x0 + w - 6
        if glow > 0: d.rounded_rectangle((xs - 40, y0 - 14, xs + 14, y0 + 78), radius=10, fill=(255, 236, 160))
        d.rectangle((xs - 6, y0, xs + 4, y0 + 64), fill=col); d.rectangle((xs - 18, y0, xs - 14, y0 + 64), fill=col)
        for yy in (y0 + 22, y0 + 42): d.ellipse((xs - 34, yy - 6, xs - 22, yy + 6), fill=col)
    return pts


def repeat_sprite(t):
    """22-02〜22-03：歌の楽譜（線と玉。字なし）の右はしに、くり返しの印が光る。22-03 で、光の玉が右はしまで来ると左はしへもどって、もう一度流れる"""
    notes = [(0.08, 2), (0.2, 4), (0.32, 3), (0.44, 5), (0.56, 4), (0.68, 2), (0.8, 3)]
    def dr(d, W_, H_):
        pts = _staff(d, 40, 70, 600, notes, sign=True, glow=1.0 if t >= s("22-02") + 1.2 else 0.0)
        t0 = s("22-03") + 0.3
        if t >= t0:
            per = 2.4; u = ((t - t0) % per) / per; lap = int((t - t0) // per)
            if lap < 2:
                x = 40 + u * 600; d.ellipse((x - 14, 30, x + 14, 58), fill=(255, 200, 40), outline=(200, 130, 20), width=3)
                if u > 0.92: d.line((40, 44, x - 20, 44), fill=(255, 200, 40), width=4)
    return _card_1x(700, 190, dr)


def gamerep_sprite(t):
    """22-04：冒頭のゲームの画面で主人公が走り、その下で同じ玉の列（メロディ）が 2 回流れる"""
    def dr(d, W_, H_):
        d.rectangle((30, 20, 470, 170), fill=(126, 200, 240)); d.rectangle((30, 140, 470, 170), fill=(79, 168, 74))
        bob = 3 if int(t * 8) % 2 else 0
        _hero_px(d, 200, 140 - 8 * 7 - bob, 7, False)
        for k in range(6):
            xg = (60 + k * 80 - (t * 120) % 80) ; d.rectangle((xg, 150, xg + 30, 156), fill=(120, 200, 100))
        t0 = s("22-04") + 0.2; per = 2.3
        lap = int(max(0.0, t - t0) // per); u = (max(0.0, t - t0) % per) / per
        for k in range(8):
            x = 50 + k * 52; y = 230 - (2, 4, 3, 5, 4, 2, 3, 1)[k] * 9
            on = t >= t0 and lap < 2 and abs(u * 8 - k - 0.5) < 0.6
            d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 200, 40) if on else (200, 206, 216))
    return _card_1x(500, 260, dr)


def samesnd_sprite(t):
    """23-06：とびらの絵と はしごの絵の下に、同じ形の音の玉（上がる 3 つ）が、同じ色で光る。まん中に「＝」"""
    def dr(d, W_, H_):
        d.rectangle((60, 30, 150, 160), fill=(200, 140, 80), outline=(120, 80, 40), width=4); d.ellipse((128, 92, 140, 104), fill=(217, 178, 74))   # とびら
        for x_ in (330, 400): d.line((x_, 30, x_, 160), fill=(120, 80, 40), width=8)                                                         # はしご
        for j in range(5): d.line((330, 45 + j * 26, 400, 45 + j * 26), fill=(120, 80, 40), width=6)
        on = t >= wp("23-06", "同じ音") - 0.1
        for bx in (70, 340):
            for j in range(3):
                c = (33, 168, 160) if on else (200, 206, 216)
                d.ellipse((bx + j * 26, 210 - j * 14, bx + j * 26 + 20, 230 - j * 14), fill=c)
        D.ctext(d, (245, 200), "＝", D.font(64), NAVY)
    return _card_1x(470, 260, dr)


def worlds8_sprite():
    """13-06：8 つの世界の丸（例のゲームの右上と同じ）。1 つも作れない（中が空）"""
    key = ("w8",)
    if key not in _cache:
        def dr(d, W_, H_):
            for i in range(8):
                x = 40 + i * 74; d.ellipse((x, 30, x + 54, 84), outline=NAVY, width=5, fill=(236, 240, 246))
            D.ctext(d, (W_ / 2, 130), "最初の 1 つも作れない", D.font(44), (204, 54, 46))
        _cache[key] = _card_1x(650, 180, dr)
    return _cache[key]


def _flip_page(k, W_=420, H_=294):
    """ぱらぱら漫画の k 枚目の絵：空と地面、まるロボの形の白い丸が、左から右へ少しずつ跳ねながら進む（1 枚ごとに少しずつちがう絵）"""
    pg = Image.new("RGBA", (W_, H_), (255, 255, 255, 255)); d = ImageDraw.Draw(pg)
    d.rectangle((8, 8, W_ - 8, H_ * 0.68), fill=(150, 205, 240)); d.rectangle((8, H_ * 0.68, W_ - 8, H_ - 8), fill=(120, 185, 100))
    z = H_ / 210.0; u = (k % 30) / 29.0; x = 30 * z + u * (W_ - 90 * z); y = H_ * 0.68 - 34 * z - 46 * z * abs(math.sin(u * math.pi * 2))
    d.ellipse((x, H_ * 0.68 - 6 * z, x + 44 * z, H_ * 0.68 + 4 * z), fill=(90, 150, 80))                          # かげ
    d.ellipse((x, y, x + 44 * z, y + 44 * z), fill=(250, 250, 250), outline=(60, 70, 90), width=3)          # 白い丸（まるロボの形）
    d.ellipse((x + 24 * z, y + 14 * z, x + 38 * z, y + 28 * z), fill=(47, 190, 180), outline=(30, 40, 60), width=2) # 目
    d.rectangle((0, 0, W_ - 1, H_ - 1), outline=(60, 70, 90), width=3)
    return pg


def flip30_sprite(t, t0):
    """08-02：ぱらぱら漫画。1 枚ずつ、少しずつちがう絵（白い丸が跳ねて進む）の紙がめくれ、めくるほど動いて見える＝動画。下に何枚目か（30 枚まで）
    v1 のコメント（4:00「ぱらぱら漫画みたいな見せ方にして動画を伝える時」）：前は同じ写真の絵を 30 枚重ねていただけで、動いて見えなかった"""
    PER = 1.0 / 12                                    # 1 枚の時間（下書きは 1 秒 24 コマなので、2 コマに 1 枚めくる）
    el = max(0.0, t - t0); k = int(el / PER); ph = (el / PER) - k
    n = min(30, k + 1)
    W_, H_ = 420, 294; im = Image.new("RGBA", (W_ + 60, H_ + 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)   # 幅 390px の点検：300 では小さかった → 1.4 倍
    ox, oy = 40, 20
    for q in range(5, 0, -1):                          # 下に重なった紙の厚み（右下にずらして）
        d.rectangle((ox + q * 3, oy + q * 3, ox + W_ + q * 3, oy + H_ + q * 3), fill=(236, 238, 242, 255), outline=(150, 156, 170, 255))
    im.alpha_composite(_flip_page(k + 1, W_, H_), (ox, oy))            # 次の紙（下）
    w2 = max(2, int(W_ * (1.0 - ph)))                                   # めくれている紙：左のとじ目を軸に、右はしが左へたたまれる
    top = _flip_page(k, W_, H_).resize((w2, H_), Image.BILINEAR)
    sh = Image.new("RGBA", top.size, (0, 0, 0, int(70 * ph))); top.alpha_composite(sh)
    im.alpha_composite(top, (ox, oy))
    d.rectangle((ox - 10, oy - 4, ox + 4, oy + H_ + 4), fill=(70, 80, 100, 255))     # とじ目
    spr, off = tag_sprite("%d 枚" % n, 44, YEL)
    im.alpha_composite(spr, (ox + W_ // 2 - spr.width // 2, oy + H_ + 62 - spr.height // 2))
    return im


def pip_sprite(img_or_frame, w_):
    """小窓（白いふち・丸い角）"""
    im = img_or_frame.convert("RGB"); h_ = int(w_ * im.height / im.width); im = im.resize((w_, h_), Image.LANCZOS)
    out = Image.new("RGBA", (w_ + 16, h_ + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, w_ + 15, h_ + 15), radius=18, fill=(255, 255, 255, 255))
    m = Image.new("L", (w_, h_), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w_ - 1, h_ - 1), radius=12, fill=255)
    out.paste(im, (8, 8), m)
    return out


def _img(name):
    if name not in _cache: _cache[name] = Image.open(os.path.join(TEX21, name)).convert("RGB")
    return _cache[name]


# ---------------------------------------------------------------- 描く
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
                cx, cy = q[0] + p.get("dx", 0), min(max(p.get("miny", 70), q[1] + p.get("dy", -120)), SUB_TOP - 60)   # miny：上の札（数・題）に重ねない（下書き v1 の点検で 3 か所重なった）
            spr, off = tag_sprite(p["text"], p.get("size", 48), p.get("bg", WHITE), p.get("fg"))
            cx = min(max(cx, spr.width / 2 + 20), 1260 - spr.width / 2)
            _paste(base, spr, cx + (off[0] + spr.width / 2), cy + (off[1] + spr.height / 2), k, a)
        elif kind == "arrowtag2":                 # 札を決まった所に置き、矢印で物を指す
            q = where(p["obj"], t); (x0, y0) = p["pos"]
            if q is not None:
                d = ImageDraw.Draw(base); ang = math.atan2(q[1] - y0, q[0] - x0); x1, y1 = q[0] - 34 * math.cos(ang), q[1] - 34 * math.sin(ang)
                d.line((x0, y0 + 30, x1, y1), fill=(22, 38, 74, int(255 * a)), width=8)
                d.polygon([(x1 + 30 * math.cos(ang), y1 + 30 * math.sin(ang)), (x1 + 16 * math.cos(ang + 1.9), y1 + 16 * math.sin(ang + 1.9)), (x1 + 16 * math.cos(ang - 1.9), y1 + 16 * math.sin(ang - 1.9))], fill=(22, 38, 74, int(255 * a)))
            spr, off = tag_sprite(p["text"], p.get("size", 48), p.get("bg", ORANGE), WHITE)
            _paste(base, spr, x0 + (off[0] + spr.width / 2), y0 + (off[1] + spr.height / 2), k, a)
        elif kind == "ring":
            q = where(p["obj"], t)
            if q is None: continue
            d = ImageDraw.Draw(base); r = p["r"]
            d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), outline=(255, 255, 255, int(235 * a)), width=6)
        elif kind == "bubble":
            q = p["pos"] if "pos" in p else where(p["obj"], t)
            if q is None or not (-60 <= q[0] <= 1340): continue
            spr, off = bubble_sprite(p["icon"])
            cx = min(max(q[0], spr.width / 2 + 10), 1270 - spr.width / 2); cy = min(max(q[1] - 40 - spr.height / 2, spr.height / 2 + 10), SUB_TOP - spr.height / 2)
            if q[1] - 40 - spr.height / 2 < spr.height / 2 + 10:      # 頭の上が画面の外のときは頭の横（右）へ（20本目の決まり）
                cx = min(q[0] + 170, 1270 - spr.width / 2); cy = max(spr.height / 2 + 10, min(q[1] + 60, SUB_TOP - spr.height / 2))
            _paste(base, spr, cx, cy, k, a)
        elif kind == "title":
            base.alpha_composite(Image.new("RGBA", base.size, (8, 14, 26, int(110 * a))))
            _paste(base, title_sprite(), 640, 150, k, a)
        elif kind == "data3":                     # 01-03：絵・音楽・決まり（言う順に出る）→ 01-04：1 つにまとまってゲーム機へ
            q = where("a_data", t)
            if q is None: continue
            u = min(1.0, max(0.0, (t - PL.T_DATA_IN) / 0.6))
            for i, (kd, nm) in enumerate((("picture", "絵"), ("music", "音楽"), ("rule", "決まり"))):
                if t < PL.T_DATA3[i] - 0.05: continue
                kk, _ = _pop(t, PL.T_DATA3[i] - 0.05, t1)
                bx, by = q[0] + (i - 1) * 190, max(120, q[1] - 90)
                cx, cy = bx + (q[0] - bx) * u, by + (q[1] + 60 - by) * u
                sc = kk * (1.0 - 0.8 * u)
                _paste(base, icon_sprite(kd, 150), cx, cy, sc, a * (1 - 0.6 * u))
                if u < 0.05:
                    spr, off = tag_sprite(nm, 40); _paste(base, spr, bx, by + 100, kk, a)
        elif kind == "stairs":
            _paste(base, stairs_sprite(t), 860, 260, 1.0, a)   # 下書き v1 の見直し：「キロ」がまるロボの頭にかぶった → 幅 800 にして右へ（右はしは 1260）
        elif kind == "gauge":
            spr = gauge_sprite(t); _paste(base, spr, 1270 - spr.width / 2, 10 + spr.height / 2, 1.0, a)
        elif kind == "chip":
            spr = chip_sprite(); _paste(base, spr, p["pos"][0], p["pos"][1], k, a)
            q = where(p.get("obj", "cont_c"), t)
            if q is not None:
                d = ImageDraw.Draw(base); x0, y0 = p["pos"][0] - spr.width / 2 + 10, p["pos"][1] + 20
                tip = p.get("tip", 40); ang = math.atan2(q[1] - y0, q[0] - x0); x1, y1 = q[0] - (tip + 30) * math.cos(ang), q[1] - (tip + 30) * math.sin(ang)   # tip：矢じりの先から物のまん中までの長さ
                d.line((x0, y0, x1, y1), fill=(22, 38, 74, int(255 * a)), width=8)
                d.polygon([(x1 + 30 * math.cos(ang), y1 + 30 * math.sin(ang)), (x1 + 16 * math.cos(ang + 1.9), y1 + 16 * math.sin(ang + 1.9)), (x1 + 16 * math.cos(ang - 1.9), y1 + 16 * math.sin(ang - 1.9))], fill=(22, 38, 74, int(255 * a)))
        elif kind == "inkflowers":
            _paste(base, inkflowers_sprite(t), p["pos"][0], p["pos"][1], k, a)
        elif kind == "shapecolor":
            _paste(base, shapecolor_sprite(), p["pos"][0], p["pos"][1], k, a)
        elif kind == "compare":
            _paste(base, compare_sprite(t), p["pos"][0], p["pos"][1], k, a)
        elif kind == "ink3":
            _paste(base, ink3_sprite(t), p["pos"][0], p["pos"][1], k, a)
        elif kind == "flowers":
            _paste(base, flowers_sprite(t), p["pos"][0], p["pos"][1], k, a)
        elif kind == "herowalk":
            _paste(base, herowalk_sprite(t), p["pos"][0], p["pos"][1], k, a)
        elif kind == "twoone":
            _paste(base, twoone_sprite(t), p["pos"][0], p["pos"][1], k, a)
        elif kind == "bird":
            _paste(base, bird_sprite(t), p["pos"][0], p["pos"][1], k, a)
        elif kind in ("pianorec", "ensemble", "repeat", "gamerep", "samesnd"):
            spr = {"pianorec": pianorec_sprite, "ensemble": ensemble_sprite, "repeat": repeat_sprite, "gamerep": gamerep_sprite, "samesnd": samesnd_sprite}[kind](t)
            _paste(base, spr, p["pos"][0], p["pos"][1], k, a)
        elif kind == "worlds8":
            _paste(base, worlds8_sprite(), p["pos"][0], p["pos"][1], k, a)
        elif kind == "icon":
            _paste(base, icon_sprite(p["kind"], 170), p["pos"][0], p["pos"][1], k, a)
        elif kind == "flip30":
            _paste(base, flip30_sprite(t, t0), p["pos"][0], p["pos"][1], 1.0, a)
        elif kind == "counter":
            n = sum(1 for tt in PL.cube_times() if tt <= t)
            if n:
                cs_ = counter_sprite(n); _paste(base, cs_, min(1040, 1260 - cs_.width / 2), 96, 1.0, a)   # 試しの絵：「100 個」で右はしが切れた
        elif kind == "pip":
            if "img" in p: im = _img(p["img"])
            else:
                im = frame_of(p["clip"], p["t"]) if frame_of else None
                if im is None: continue
            _paste(base, pip_sprite(im, p["w"]), p["pos"][0], p["pos"][1], k, a)
        elif kind == "suck8":                     # 09-12：8 つの丸と音符が、小さな山へ吸いこまれる
            q = where("old", t)
            if q is None: continue
            u = min(1.0, max(0.0, (t - t0) / 1.4)); d = ImageDraw.Draw(base)
            for i in range(9):
                ang = 2 * math.pi * i / 9; R0 = 230 * (1 - u)
                x, y = q[0] + R0 * math.cos(ang), q[1] - 60 * (1 - u) + R0 * 0.55 * math.sin(ang)
                r = 18 * (1 - 0.7 * u)
                col = (255, 214, 72, int(255 * a * (1 - u * 0.5))) if i < 8 else (255, 138, 42, int(255 * a))
                d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=(22, 38, 74, int(200 * a)), width=3)
