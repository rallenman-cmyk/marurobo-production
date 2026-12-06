# 18本目（AI が人間より賢くなったら）：3D の上に重ねる 2D（札・題・小さな説明の絵・小窓・研究の速さの札）。21本目の overlays21.py の作りを写した
#   20本目の overlays20.py の作りを写した。一覧 EVENTS：(始め, 終わり, 種類, 中身)。時刻は声の時刻（言葉に合わせる所は wp。plan18.py と同じ時刻）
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
import plan18 as PL
s, e, w, wp = T.s, T.e, T.w, T.wp
YEL = (255, 201, 40); NAVY = D.NAVY; WHITE = (255, 255, 255); TEAL = (33, 168, 160); LGREY = (214, 219, 226); ORANGE = D.ORANGE
SUB_TOP = 560
TEX18 = os.environ.get("TEX18") or os.path.join(os.environ.get("MARU_WORK", ""), "stage", "tex18")
_cache = {}
EVENTS = None
ALL_EV = [None]   # 点検の道具が札を 1 つずつ描くときの、全部の一覧（6章の「板が出ている間は年・旗の札を隠す」を同じに決めるため）
MODE = ["all"]   # 点検の道具が使う：all＝全部／events＝出来事の札だけ／speed＝研究の速さの札だけ


def sepia(im): return im

# ---------------------------------------------------------------- 一覧
YR = dict(pos=(150, 70), size=48, bg=ORANGE, fg=WHITE)          # 左上の年の札（橙）
SPD_TAGS = [(1, "dai_base", PL.T_TAG_X), (2, "t2_base", PL.T_TAG[2]), (3, "t3_base", PL.T_TAG[3]), (4, "t4_base", PL.T_TAG[4]), (5, "t5_base", PL.T_TAG[5]),
            (6, "t6_base", PL.T_TAG[6]), (7, "t7_base", PL.T_TAG[7])]
SPD_VAL = {1: "×1", 2: "×1.5", 3: "×3", 4: "×4", 5: "×10", 6: "×25", 7: "×50"}
B_END = s("11-01") - 0.1    # 原っぱの札（速さ・年・高さはイメージです）の終わり。3章から 11-01（黒い箱へ下りるカット）の頭まで（2章までの絵は前と同じ：前は e("09-11")＋2.5）
X_FIRST = (3, 6, 7)         # 「札は……」のため：建ったら「×」だけ、数字は言う瞬間に
T_GLOW50 = wp("10-08", "ここ") - 0.05
# 3章（下書き v4 の自分の点検）：遠くの塔の札が、空や広場・黒い箱の前に浮いて、どの塔の札か分からなかった → 3章のカットは、出す札を決める
CH3_SPD = {"B10": set(), "B10b": {5, 6}, "B10e3": set(), "B10c": {6}, "B10c2": set(), "B10d": {6, 7}, "B10e2": set(), "B10f": {7}, "B10g": set(),
           "B10h": set(), "B10i": set(), "B10j": set(), "B10k": set(), "B10l": set(), "B11": set()}


def ev_list():
    E = []
    add = lambda *a: E.append(a)
    # ---- 冒頭 S01：スマホ
    add(PL.T_Q, s("01-02") + 0.2, "chat", {})
    add(PL.T_ICONS[0] - 0.05, s("01-03") + 0.1, "icons3", {})
    add(PL.T_RESEARCH[0] - 0.05, e("01-03a") + 0.3, "research2", {})
    # v1 のコメント「ここ分かりにくい」（01-04〜01-05）：2D の絵で「AI → 次の AI → その次の AI」を矢印でつなぎ、言う順に 1 体ずつ光らせる（3D の工場はうしろに残す。ユーザーの選択）
    add(s("01-04") - 0.05, e("01-05") + 0.3, "chain", dict(ts=[s("01-04"), wp("01-04", "次の"), wp("01-04", "手伝い"), wp("01-05", "何が")]))
    add(PL.T_CARD_BACK, e("01-08") + 0.3, "card", {})
    add(PL.T_TITLE0, PL.T_TITLE1, "title", {})
    add(PL.T_PAPER, e("03-03") + 0.4, "paper", {})
    add(PL.T_RULE, e("03-03") + 0.4, "tag", dict(text="ある研究者たちが書いた筋書き（2025年）", pos=(640, 80), size=46, bg=ORANGE, fg=WHITE))
    add(s("03-04") + 0.6, e("03-04") + 0.4, "bubble", dict(obj="maru_top", icon="!"))
    # ---- 1章：原っぱ
    add(PL.T_DAI_GLOW - 0.05, e("04-05") + 0.3, "tag", dict(text="2025年", obj="dai_top", dy=-70, size=48, bg=ORANGE, fg=WHITE))
    add(s("04-05") + 0.1, B_END, "image_note", {})
    add(wp("04-08", "人だけで") - 0.1, e("04-08") + 0.4, "pic", dict(kind="human1", pos=(260, 260)))
    add(s("04-09") + 0.3, e("04-09") + 0.4, "bubble", dict(obj="maru_top", icon="?"))
    add(PL.T_RING0, e("05-04") + 0.4, "cycle", dict(t_laps=PL.T_RING_LAPS))
    add(s("05-01") + 0.1, e("05-01") + 0.3, "pipmov", dict(clip="E01c_pip", src0=PL.T_BUILD + 0.2, pos=(1080, 200), w=300))
    add(PL.T_RING2, PL.T_RING_OFF, "cycle", dict(t_laps=[PL.T_RING2 + 0.3 + 0.35 * k for k in range(12)], glow=True, pos=(640, 215)))   # 下書き v1g：左では 05-07 のまるロボの頭にかかった → 右
    add(wp("05-08", "速さそのもの") - 0.1, e("05-08") + 0.4, "tag", dict(text="速さそのものが上がる", pos=(260, 450), size=52, bg=YEL))   # 試しの画面：輪の図に重なった → 下へ。確認役（v1e）：下ではまるロボの頭にかかった → 輪の右
    # ---- 2章
    for a_, b_, tx in ((s("06-01"), s("07-01") - 0.05, "2025年"), (s("07-01"), s("08-01") - 0.05, "2026年のはじめ"), (s("08-01"), s("08-07") - 0.05, "2027年1月"),
                       (s("08-07"), s("09-01") - 0.05, "2027年3月"), (s("09-01"), wp("10-02", "8月") - 0.05, "2027年6月"),
                       (wp("10-02", "8月") - 0.05, wp("10-05", "9月") - 0.05, "2027年8月"), (wp("10-05", "9月") - 0.05, B_END, "2027年9月")):
        add(a_, b_, "tag", dict(text=tx, **YR))
    add(wp("06-04", "ネットで") - 0.1, e("06-04") + 0.4, "pic", dict(kind="order", pos=(270, 270)))
    add(PL.T_DROP + 0.15, e("06-05") + 0.6, "bubble", dict(obj="maru_top", icon="!"))
    add(wp("06-07", "おつかい") - 0.1, e("06-07") + 0.4, "pic", dict(kind="memo", pos=(270, 270), t_swap=wp("06-07", "まちがえる")))
    add(s("06-02") + 0.3, e("06-02") + 0.4, "bubble", dict(obj="maru_top", icon="?"))
    add(s("07-02") + 0.3, e("07-02") + 0.4, "bubble", dict(obj="maru_top", icon="?"))
    add(wp("07-05", "3日") - 0.1, e("07-05") + 1.0, "cal", dict(n0=3, n1=2, unit="日", t_sh=wp("07-05", "2日"), pos=(1000, 240)))
    add(wp("08-04", "1.5倍") - 0.1, e("08-04") + 1.0, "eq", dict(a="×1.5", b="× 2", c="×3", ts=[wp("08-04", "1.5倍") - 0.1, wp("08-04", "2倍") - 0.1, wp("08-04", "2倍") + 0.4], pos=(640, 160)))
    add(wp("08-04", "3日") - 0.1, e("08-04") + 1.0, "cal", dict(n0=3, n1=1, unit="日", t_sh=wp("08-04", "1日"), pos=(1000, 300)))
    # v1 のコメント「分かりにくい」（08-05a〜08-06）：2D の比べの絵。左「前：人が机で作業」、右「いま：料理長の帽子の人が指をさし、ロボたちが作業」（ユーザーの選択）
    add(s("08-05a") + 0.05, e("08-06") + 0.4, "compare", dict(t_now=wp("08-05a", "AI"), t_hat=PL.T_CHEF - 0.1))
    add(s("08-09") + 0.1, e("08-09") + 0.4, "timeline", {})
    add(wp("08-11", "20万体") - 0.1, e("08-11") + 1.0, "tag", dict(text="20万体", pos=(640, 110), size=72, bg=ORANGE, fg=WHITE))
    add(s("08-12") + 0.1, e("08-12") + 0.4, "pic", dict(kind="copies", pos=(640, 330)))   # v2：「20万体」を 1 秒残すので、ふちが重ならないよう下へ
    add(wp("08-13", "名人") - 0.1, e("08-13") + 0.4, "pic", dict(kind="meijin", pos=(640, 300), t_split=wp("08-13", "分身")))
    add(s("08-10") + 0.4, e("08-10") + 0.4, "bubble", dict(obj="maru_top", icon="!"))
    add(s("09-02") + 0.3, e("09-02") + 0.4, "bubble", dict(obj="maru_top", icon="?"))
    add(s("09-04") + 0.1, e("09-04") + 0.3, "pipmov", dict(clip="B09b_pip", src0=PL.T_NEXT1, pos=(1080, 200), w=300))
    # v1 のコメント「×4×2.5 みたいなのが一瞬しか映んない」：式の札を言う間ずっと出し、言い終わってから 1 秒残す。下のカレンダーとは場所を分ける（式は上・カレンダーは下）。
    #   次の紙の絵（09-08）は、式とカレンダーが消えてから出す（同じ所に重ねない）
    add(wp("09-07", "3月の4倍") - 0.1, e("09-07") + 1.0, "eq", dict(a="×4", b="× 2.5", c="×10", ts=[wp("09-07", "3月の4倍") - 0.1, wp("09-07", "2倍以上") - 0.1, wp("09-07", "2倍以上") + 0.5], pos=(640, 160)))   # 試し：y 130 では右上の「高さはイメージです」にふれた
    add(wp("09-07", "1年かかる") - 0.1, e("09-07") + 1.0, "cal", dict(n0=12, n1=1, unit="か月", t_sh=wp("09-07", "1か月"), pos=(640, 345), plus=True))
    add(e("09-07") + 1.0, e("09-08") + 0.4, "paper2", {})   # 確認役（v1e）：表の「2D の紙の絵（筋書き）」がなかった → 冒頭と同じ紙（付せん・はんこつき）
    add(wp("09-09", "研究者が") - 0.1, e("09-09") + 0.4, "tag", dict(text="「寝て、起きると、1週間分の研究が進んでいる」", pos=(640, 150), size=44, bg=WHITE))   # 組み立ての点検：40 は決まりの 44 より小さかった
    add(wp("09-09", "研究者が") - 0.1, e("09-09") + 0.4, "window", dict(t_morning=wp("09-09", "朝起きると"), pos=(640, 360)))
    add(s("09-01") + 0.6, e("09-01") + 0.3, "bubble", dict(obj="maru_top", icon="?"))
    # ---- 3章 S10（絵コンテ_v2.md の 3章の表）
    # 下書き v4 の自分の点検：塔が建った時の「！」は、すぐ次のカット（まるロボの映らない寄り）にかかり、塔の前に浮いた → 出さない（跳ねて驚く動きと音だけ）
    # v4 のコメント（0:02.8「地面だけボフボフなってるの意味わかんない」）：土ぼこりをやめ、塔が建った時期の時間の線（ユーザーの選択）
    add(s("10-01") + 0.05, s("10-02") - 0.15, "tl3", dict(phase=1, t_dots=[s("10-01") + 0.15 + 0.35 * j for j in range(4)], t_ghost=wp("10-01", "どんどん") - 0.1))
    # 試しの絵：10-05 の頭では、前の文の式とカレンダー（言い終わりから 1 秒残す）とまだ重なった → それが消えてから
    add(e("10-04") + 1.05, e("10-05") + 0.1, "tl3", dict(phase=2, t_1m=wp("10-05", "1か月") - 0.1, t_9=wp("10-05", "9月") - 0.1))
    add(wp("10-04", "10倍") - 0.1, e("10-04") + 1.0, "eq", dict(a="×10", b="× 2.5", c="×25", ts=[wp("10-04", "10倍") - 0.1, wp("10-04", "2倍半") - 0.1, wp("10-04", "2倍半") + 0.5], pos=(640, 160)))
    add(wp("10-04", "1年かかる") - 0.1, e("10-04") + 1.0, "cal", dict(n0=12, n1=0, frac=0.5, lab0="1年", lab1="2週間ほど", unit="か月", t_sh=wp("10-04", "2週間"), pos=(640, 345)))
    add(wp("10-07", "8月") - 0.1, e("10-07") + 1.0, "eq", dict(a="×25", b="× 2", c="×50", ts=[wp("10-07", "8月") - 0.1, wp("10-07", "2倍") - 0.1, wp("10-07", "2倍") + 0.5], pos=(640, 160)))
    add(e("10-07") + 1.0, e("10-08") + 0.5, "card2", dict(pos=(470, 330)))
    add(T_GLOW50 - 0.05, e("10-08") + 0.5, "arrow", dict(p0=(915, 325), p1=(972, 356)))   # 確認役：札と「×50」をつなぐ物がなく「ここ」がどこか分かりにくい → 矢印     # 冒頭（01-07）と同じ形・同じ色の比べの札。自分の点検：0.62 倍では字が 31 点（決まりは 44 以上）・前の式と重なった → 元の大きさで、式が消えてから
    add(wp("10-09", "1年は") - 0.1, e("10-09") + 1.0, "weeks", dict(t52=wp("10-09", "52週") - 0.1, t1w=wp("10-09", "1週間") - 0.05))
    # v4 のコメント（0:57「単語だけただ並べてるだけなので何が見せたいのか分かんない。3月より急激な速度で増えてることを示したいならそういう表現に」）：
    #   単語の札（30万体・20万体・＋10万体、×1.5 → ×50 の板）をやめ、棒グラフにした（ユーザーの選択）。数はロボの印の列、速さは塔ごとの棒
    add(wp("10-11", "30万体") - 0.1, e("10-12") + 1.0, "count", dict(t30=wp("10-11", "30万体") - 0.1, t20=wp("10-12", "20万体") - 0.1, t10=wp("10-12", "10万体") - 0.1))
    # 一瞬の絵の点検：数のグラフが消えていく所に速さの棒グラフが出て、2 枚が重なった → 数のグラフが消えてから
    add(e("10-12") + 1.05, e("10-12b") + 1.0, "speedbar", dict(ts=[wp("10-12a", "2026年") - 0.1, wp("10-12a", "2027年") - 0.1, wp("10-12a", "50倍") - 0.1, wp("10-12b", "1年半") - 0.1, wp("10-12b", "30倍以上") - 0.1, wp("10-12a", "1.5倍", end=True) + 0.05]))
    add(e("10-12b") + 1.05, e("10-12c") + 0.3, "pipmov", dict(clip="E02b_pip", src0=PL.T_FAST0 + 0.3, pos=(1010, 270), w=440))   # 確認役：小さくて冒頭の工場と分からず、前の板と重なった → 大きく、板が消えてから
    add(wp("10-12c", "速さそのもの") - 0.1, e("10-12c") + 0.4, "tag", dict(text="速さそのものが上がる", pos=(420, 200), size=52, bg=YEL))
    add(wp("10-13", "点のように") - 0.1, s("11-01") - 0.15, "ring", dict(obj="maru_c"))   # 確認役：走り出すのが分からなかった → カットの終わりまで点を輪で追う
    # ---- 3章 S11
    add(wp("11-06", "知らない") - 0.1, e("11-06") + 0.3, "bubble", dict(obj="maru_top", icon="?"))
    add(s("11-06a") + 0.05, s("11-08") - 0.05, "think", dict(t_rows=wp("11-06a", "考えた道すじ") - 0.05, t_person=s("11-06b") + 0.05, t_read=wp("11-06b", "読んで") - 0.05,
                                                          t_nod=wp("11-06b", "知る") - 0.05, t_blur=wp("11-07", "だんだん") - 0.05, t_q=wp("11-07", "読めなく") - 0.05))
    add(s("11-08") - 0.05, e("11-09") + 0.4, "signal", dict(t_b=wp("11-08", "AI どうし") - 0.1, t_x=wp("11-08", "考えの言葉") - 0.05, t_sig=wp("11-09", "合図") - 0.05, t_out=wp("11-09", "外の人") - 0.05, t_q=wp("11-09", "何のこと") - 0.05))
    # ---- 4章 S12〜S13（絵コンテ_v2.md の 4章の表）
    # 一瞬の絵の点検：比べの図は枠だけが約 1 秒、空のまま出ていた → 枠も「言ったつもりの事」と言う時から
    add(wp("12-02", "部屋を") - 0.1, e("12-02") + 0.5, "bubble12", dict(pos=(1280 - 430, 82)))
    add(wp("13-01", "言ったつもり") - 0.1, s("13-02"), "cmp4", dict(kind="room", t_l=wp("13-01", "言ったつもり") - 0.1, t_r=wp("13-01", "伝わった") - 0.1, t_ne=wp("13-01", "ずれ") - 0.1))
    add(s("13-03") + 0.05, e("13-04") + 0.5, "wish", dict(t_say=wp("13-03", "言葉に") - 0.1, t_x=wp("13-04", "すてないで") - 0.1, t_back=wp("13-04", "元の場所へ") - 0.1))
    add(s("13-05") + 0.05, e("13-05") + 0.5, "wait", dict(t_clock=wp("13-05", "何分") - 0.1, t_q=wp("13-05", "困った") - 0.1))
    add(s("13-06") + 0.05, e("13-06") + 0.5, "ice", dict(t_rev=wp("13-06", "かくれて") - 0.1))
    # v6 のコメント（13-06a〜「分かりにくい」「この見せ方分かんない」）：記号の図をやめ、部屋の 3D で演じる（ユーザーの選択）。2D は物に付く小さな印と、13-08c の比べの絵だけ
    # v7 の点検：青い丸いロボが AI だと、初めて見る人には分からない → 「AI にも」から 13-08 の終わりまで、頭の上に「AI」の札（星が出る 13-08a のカットの変わり目で消す）
    add(s("13-06a") - 0.05, s("13-08a"), "lab", dict(obj="ai_top", text="AI"))
    add(wp("13-06a", "言葉で") - 0.1, e("13-06a") + 0.4, "say", dict(obj="person_top", text="こうしてね"))
    add(wp("13-08a", "ほめられる") + 0.45, e("13-08b") + 0.4, "stars", dict(obj="ai_top", ts=[wp("13-08a", w_) + 0.45 for w_ in ("ほめられる", "ごほうび", "練習")], t_glow=wp("13-08b", "でも")))
    add(wp("13-07", "同じずれ") - 0.1, wp("13-07", "同じずれ") + 1.3, "ring", dict(obj="a_toss"))   # 飛ぶコップを輪で追う（scenes18 の T_ 1.25 秒）
    add(wp("13-08", "AI が") + 0.42, wp("13-08", "AI が") + 0.92, "burst", dict(obj="break", t0=wp("13-08", "AI が") + 0.42))   # 割れた瞬間（scenes18 の t_drop + 0.32）
    add(wp("13-08b", "正しい答え") - 0.1, e("13-08b") + 0.4, "mark", dict(obj="pieces"))
    # v7 の一瞬の絵の点検：比べの図が次のカットの 0.3 秒前に消え、何もない部屋が一瞬はさまった → 次の文（カットの変わり目）まで出す
    add(wp("13-08c", "言ったつもり") - 0.1, s("13-09"), "cmp4", dict(kind="robot", t_l=wp("13-08c", "言ったつもり") - 0.1, t_r=wp("13-08c", "伝わった") - 0.1, t_ne=wp("13-08c", "ずれ") - 0.1))
    add(s("13-10") + 0.1, wp("13-10", "本当に") - 0.15, "xs", dict(obj="ai_top", t_less=wp("13-10", "減っても") - 0.1))
    add(wp("13-11", "外から") - 0.1, e("13-11") + 0.6, "bubble", dict(obj="person_top", icon="?"))
    # ---- 折り返し S15・5章 S16〜S17（絵コンテ_v2.md の 5章の表。5章の下書き v8）
    add(s("15-01") + 0.1, e("15-01") + 0.4, "bubble", dict(obj="maru_top", icon="!"))
    add(wp("15-02", "冒頭") - 0.1, e("15-02") + 0.3, "pipmov", dict(clip="E02b_pip", src0=PL.T_FAST0 - 0.1, pos=(1060, 170), w=300))
    add(wp("15-02", "本当に") - 0.05, e("15-02") + 0.4, "bubble", dict(obj="maru_top", icon="?"))
    add(wp("16-02", "1枚1枚") - 0.1, s("16-05") - 0.05, "dombadge", {})
    add(PL.T_REW0, PL.T_REW0 + PL.T_REW_D + 0.3, "tag", dict(text="◀◀", pos=(120, 80), size=52, bg=NAVY, fg=WHITE))
    add(s("17-02") + 0.05, s("17-03") - 0.05, "quote", dict(text="「1つでも起きなければ、\n筋書き全体がくずれる」", pos=(400, 115)))   # 点検：まん中では、右へ歩くまるロボの頭にかかった → 左へ
    # v8 のコメント（1:07.4「黄色の丸いらない」）：17-06 の止まった所の黄色の輪をやめた。同じ種類の 17-03（抜く板を追う輪）もやめた
    add(PL.T_PUSH2 + 0.9, PL.T_PUSH2 + 2.2, "bubble", dict(obj="maru_top", icon="!"))
    add(s("17-07") + 0.05, e("17-07") + 0.4, "trip", dict(t_late=wp("17-07", "1本") - 0.1, t_shift=wp("17-07", "あとの予定") - 0.1))
    add(wp("17-08", "予想") - 0.1, e("17-11") + 0.4, "quote", dict(text="予想としては、\nまだ弱い", pos=(330, 125)))
    add(wp("17-10", "危ない") - 0.1, e("17-11") + 0.4, "quote", dict(text="危ない道にいるのは\n変わらない", pos=(950, 125)))
    add(s("17-10a") + 0.1, s("17-11") - 0.05, "smooth", dict(t0=s("17-10a") + 0.1, t_bump=wp("17-10a", "つまずき") - 0.1))
    # ---- 6章 S18〜S19（絵コンテ_v2.md の 6章の表。6章の下書き v10）：年の物さし（3D）の札と、2D の説明の絵
    END6 = e("19-13") + 0.4
    add(s("18-01") + 0.6, e("18-01") + 0.4, "bubble", dict(obj="maru_top", icon="?"))
    for (yr_, tx_), t_ in zip(((2025, "今"), (2030, "2030"), (2040, "2040"), (2050, "2050"), (2060, "2060")), PL.T_YLAB):
        add(t_, END6, "tag", dict(text=tx_, obj="ylab_%d" % yr_, dy=28, size=44, bg=WHITE, fg=NAVY))
    add(PL.T_PIN27 + 0.05, END6, "tag", dict(text="筋書き　2027年", obj="pin27_top", dy=-34, size=44, bg=ORANGE, fg=WHITE))
    add(wp("18-04", "冒頭") - 0.1, s("18-05") + 0.3, "paper18", {})
    add(s("18-05") + 0.1, e("18-07") + 0.4, "sticky18", dict(pos=(420, 178), t1=wp("18-06", "2027年") - 0.1, t2=wp("18-06", "真ん中") - 0.1, t_ne=wp("18-07", "少しちがい") - 0.1))
    add(s("18-08") + 0.05, e("18-10") + 0.4, "bus18", dict(pos=(640, 182), t0=wp("18-08", "いちばん多い") - 0.1, t_most=wp("18-08", "いちばん多い") - 0.1,
                                                         t_late=wp("18-09", "おくれる日") - 0.1, t_early=wp("18-09", "早く来る日") - 0.1, t_mid=wp("18-10", "真ん中") - 0.1))
    add(s("19-02") + 0.05, e("19-02") + 0.4, "survey19", dict(pos=(640, 172), t_a=s("19-02") + 0.05, t_b=wp("19-02", "AI の研究者") - 0.1))
    add(s("19-03") + 0.05, e("19-04") + 0.4, "q19", dict(pos=(640, 180), t_c=wp("19-04", "人の助け") - 0.1, t_a=wp("19-04", "どんな作業も") - 0.1, t_b=wp("19-04", "人より") - 0.1))
    add(PL.T_PIN47 + 0.05, END6, "tag", dict(text="調査の真ん中　2047年", obj="pin47_top", dy=-34, size=44, bg=BLUE, fg=WHITE))
    add(PL.T_ARROW20 + 0.3, s("19-07") - 0.1, "tag", dict(text="20年", obj="arrow20", dy=44, size=52, bg=YEL, fg=NAVY))
    add(PL.T_PIN60 + 0.05, PL.T_SLIDE60 + PL.SLIDE60_D, "tag", dict(text="前の調査　2060年", obj="pin60_top", dy=-118, size=44, bg=GREY6, fg=WHITE))
    add(PL.T_SLIDE60 + PL.SLIDE60_D, PL.T_PIN60_OFF, "tag", dict(text="13年早まった", obj="pin60_top", dy=-118, size=44, bg=RED6, fg=WHITE))
    add(s("19-09") + 0.05, e("19-10") + 0.4, "two19", dict(pos=(640, 172), t_l=s("19-09") + 0.05, t_la=wp("19-09", "17年後") - 0.05, t_r=s("19-10") + 0.05, t_ra=wp("19-10", "34年後") - 0.05))
    add(s("19-10a") + 0.05, e("19-10a") + 0.4, "hw19", dict(pos=(640, 172), t_a=wp("19-10a", "宿題") - 0.1, t_b=wp("19-10a", "明日までに") - 0.1))
    add(s("19-11") + 0.05, e("19-11") + 0.4, "bars19", dict(pos=(640, 160), t0=s("19-11") + 0.1, t2=wp("19-11", "2倍") - 0.05))
    add(wp("19-12", "どちらの") - 0.1, e("19-12") + 0.4, "quote", dict(text="「どちらの聞き方が正しいかは、\n分からない」", pos=(640, 115)))
    # 点検（下書き v1d の一瞬の絵の点検）：言葉の 0.1 秒前に出す絵が、場面の切れ目の 1〜2 コマ前に前の場面で出かかった（2:42 の輪・3:57 の注文の絵）
    #   → 出始めのあと 0.35 秒以内に場面が切りかわるなら、出始めを切りかわりに合わせる（全部の札・絵）
    import json as _j
    cuts_ = sorted(v[2] for k_, v in _j.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips.json"))).items() if k_ not in PL.PIP_ONLY)
    E2 = []
    for t0_, t1_, k_, p_ in E:
        c_ = [c for c in cuts_ if t0_ < c <= t0_ + 0.35]
        E2.append((c_[0] if c_ else t0_, t1_, k_, p_))
    return E2


def sfx_list():
    """札・図に合わせて鳴らす音：(時刻, 種類, 大きさ)。3D の物が鳴らす音（ドン・カチ・ぽろっ）は scenes18.py の記録から"""
    L = []
    for t_ in PL.T_ICONS: L.append((t_, "pop", 0.2))
    for t_ in PL.T_RESEARCH: L.append((t_, "pop", 0.2))
    L.append((PL.T_CARD_BACK, "float", 0.2)); L.append((PL.T_CARD_FLIP, "dosun", 0.35)); L.append((PL.T_YEAR27, "pop", 0.2))
    L.append((PL.T_TITLE0, "jaan", 0.22)); L.append((PL.T_STICKY, "paper", 0.25))
    for t_ in PL.T_MONTHS[::3]: L.append((t_, "paper", 0.12))
    L.append((PL.T_STAMP, "thud", 0.3)); L.append((PL.T_RULE, "pop", 0.18))
    for k_, o_, t_ in SPD_TAGS: L.append((t_, "pop", 0.2))
    L.append((PL.T_TAG_1, "pi", 0.2))
    for t_ in PL.T_RING_LAPS: L.append((t_, "pop", 0.15))
    L.append((wp("05-08", "速さそのもの") - 0.1, "shimmer", 0.2))
    L.append((wp("07-05", "2日"), "pi", 0.18)); L.append((wp("08-04", "1日"), "pi", 0.18)); L.append((wp("09-07", "1か月"), "pi", 0.18))
    L.append((wp("08-11", "20万体") - 0.1, "pop", 0.22))
    for t_ in PL.T_GLOW4: L.append((t_, "pi", 0.15))
    L.append((wp("09-09", "朝起きると"), "paper", 0.2))
    # 3章
    L.append((s("10-01") + 0.15, "pop", 0.15)); L.append((wp("10-01", "どんどん") - 0.1, "pop", 0.12))   # 時間の線（v4 のコメントで、土ぼこりのドンの代わり）
    L.append((wp("10-05", "1か月") - 0.1, "pi", 0.15)); L.append((wp("10-05", "9月") - 0.1, "pop", 0.18))
    L.append((wp("10-04", "2週間"), "pi", 0.18)); L.append((T_GLOW50, "pi", 0.2)); L.append((wp("10-09", "1週間"), "suck", 0.2))
    L.append((wp("10-11", "30万体") - 0.1, "pop", 0.22)); L.append((wp("10-12", "20万体") - 0.1, "pop", 0.15)); L.append((wp("10-12", "10万体") - 0.1, "pop", 0.15))
    L.append((wp("10-12a", "2026年") - 0.1, "pop", 0.18)); L.append((wp("10-12a", "2027年") - 0.1, "pop", 0.18)); L.append((wp("10-12b", "30倍以上") - 0.1, "pi", 0.18))
    # 4章
    L.append((wp("12-02", "部屋を") - 0.1, "pop", 0.18))
    for i_, w_ in (("13-01", "ずれ"), ("13-08c", "ずれ")): L.append((wp(i_, w_) - 0.1, "pi", 0.16))
    L.append((wp("13-03", "言葉に") - 0.1, "pop", 0.15)); L.append((wp("13-04", "すてないで") - 0.1, "x_mark", 0.15)); L.append((wp("13-04", "元の場所へ") - 0.1, "pop", 0.13))
    L.append((wp("13-05", "何分") - 0.1, "dial", 0.12)); L.append((wp("13-06a", "言葉で") - 0.1, "pop", 0.15))
    for w_ in ("ほめられる", "ごほうび", "練習"): L.append((wp("13-08a", w_) + 0.45, "pi", 0.12))   # 星が出る時
    L.append((wp("13-08b", "正しい答え") - 0.1, "pi", 0.13))   # ✓ が出る時（13-08b のロボの動き・13-09 の押し上げの音は 3D の側で鳴らす）
    L.append((s("11-01") + 0.05, "zoom", 0.22))
    # 5章
    L.append((wp("15-02", "冒頭") - 0.1, "pop", 0.18))
    for i_ in range(6): L.append((wp("16-02", "1枚1枚") - 0.1 + 0.25 * i_, "pop", 0.10))
    for i_, t_ in PL.DOM_GLOW: L.append((t_, "pi", 0.15))
    L.append((PL.T_ALLGLOW, "shimmer", 0.2)); L.append((PL.T_REW0, "rewind", 0.2))
    L.append((s("17-02") + 0.05, "pop", 0.15)); L.append((wp("17-08", "予想") - 0.1, "pop", 0.15)); L.append((wp("17-10", "危ない") - 0.1, "pop", 0.15))
    L.append((s("17-07") + 0.05, "pop", 0.15))
    for j_ in range(3): L.append((wp("17-07", "あとの予定") - 0.1 + 0.35 * j_, "slip", 0.12))
    L.append((s("17-10a") + 0.1, "pop", 0.15))
    # 6章
    for t_ in PL.T_YLAB: L.append((t_, "pop", 0.08))
    L.append((wp("18-04", "冒頭") - 0.1, "paper", 0.2)); L.append((s("18-05") + 0.1, "paper", 0.14))
    L.append((wp("18-06", "2027年") - 0.1, "pop", 0.13)); L.append((wp("18-06", "真ん中") - 0.1, "pop", 0.13)); L.append((wp("18-07", "少しちがい") - 0.1, "pi", 0.15))
    L.append((s("18-08") + 0.05, "pop", 0.15)); L.append((wp("18-08", "いちばん多い") - 0.1, "pop_many", 0.15))
    L.append((wp("18-09", "おくれる日") - 0.1, "pop_many", 0.13)); L.append((wp("18-09", "早く来る日") - 0.1, "pop", 0.12)); L.append((wp("18-10", "真ん中") - 0.1, "pi", 0.16))
    L.append((s("19-02") + 0.05, "pop", 0.15)); L.append((wp("19-02", "AI の研究者") - 0.1, "pop_many", 0.15))
    L.append((s("19-03") + 0.05, "pop", 0.15))
    for w_ in ("人の助け", "どんな作業も", "人より"): L.append((wp("19-04", w_) - 0.1, "pop", 0.11))
    L.append((PL.T_PAN0, "zoom_in", 0.14)); L.append((PL.T_ARROW20 + 0.3, "pi", 0.16)); L.append((PL.T_SLIDE60 + PL.SLIDE60_D, "pi", 0.16))
    L.append((s("19-09") + 0.05, "pop", 0.14)); L.append((wp("19-09", "17年後") - 0.05, "pi", 0.16))
    L.append((s("19-10") + 0.05, "pop", 0.14)); L.append((wp("19-10", "34年後") - 0.05, "pi", 0.16))
    L.append((wp("19-10a", "宿題") - 0.1, "pop", 0.13)); L.append((wp("19-10a", "明日までに") - 0.1, "pop", 0.13))
    L.append((s("19-11") + 0.05, "pop", 0.14)); L.append((wp("19-11", "2倍") - 0.05, "pi", 0.18))
    L.append((wp("19-12", "どちらの") - 0.1, "pop", 0.15))
    return L


# ---------------------------------------------------------------- 絵の部品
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
            f = D.font(56 * ss)
            a_, b_, c_ = "もしも、AIが", "人間より賢く", "なったら？"
            wa, wb, wc = (d.textlength(x, font=f) for x in (a_, b_, c_)); x0 = W_ / 2 - (wa + wb + wc) / 2
            D.ctext(d, (x0 + wa / 2, H_ / 2), a_, f, NAVY); D.ctext(d, (x0 + wa + wb / 2, H_ / 2), b_, f, (214, 150, 0)); D.ctext(d, (x0 + wa + wb + wc / 2, H_ / 2), c_, f, NAVY)
        _cache[key] = D.card(1180, 170, draw=dr)[0]   # 試しの画面：幅 1000 では字がはみ出した
    return _cache[key]


def _box(sz, fill=(255, 255, 255, 245)):
    S2 = sz * 2; im = Image.new("RGBA", (S2, S2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, S2 - 8, S2 - 8), radius=36, fill=fill, outline=NAVY + (255,), width=6)
    return im, d, S2


def icon_sprite(kind, sz=150):
    """字のない小さな絵：text（文章の行）・paint（筆と絵）・code（</> の記号）・program（プログラムの画面）・tube（試験管）"""
    key = ("icon", kind, sz)
    if key in _cache: return _cache[key]
    im, d, S2 = _box(sz)
    if kind == "text":
        for k in range(5): d.rounded_rectangle((60, 70 + k * 36, S2 - 60 - (60 if k == 4 else 0), 84 + k * 36), radius=7, fill=NAVY)
    elif kind == "paint":
        d.ellipse((50, 60, 200, 210), fill=(150, 205, 240)); d.ellipse((90, 100, 130, 140), fill=(255, 201, 40)); d.ellipse((140, 140, 180, 180), fill=(226, 76, 66))
        d.line((170, 240, 250, 90), fill=(140, 100, 60), width=16); d.polygon([(250, 90), (238, 70), (264, 66)], fill=NAVY)
    elif kind == "code":
        f = D.font(110); D.ctext(d, (S2 / 2, S2 / 2), "</>", f, (33, 168, 160))
    elif kind == "program":
        d.rounded_rectangle((40, 50, S2 - 40, S2 - 60), radius=14, fill=(30, 40, 70))
        for k, w_ in enumerate((140, 90, 170, 110, 60)): d.rounded_rectangle((64 + (20 if k in (1, 2) else 0), 76 + k * 30, 64 + w_, 88 + k * 30), radius=5, fill=(120, 230, 200) if k % 2 else (150, 200, 255))
    elif kind == "tube":
        d.rounded_rectangle((120, 50, 180, 240), radius=28, fill=(235, 240, 248), outline=NAVY, width=6); d.rounded_rectangle((126, 150, 174, 234), radius=22, fill=(52, 178, 102))
        d.rectangle((108, 44, 192, 60), fill=NAVY)
        for k, (x, y) in enumerate(((150, 120), (140, 100), (160, 80))): d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(52, 178, 102))
    elif kind == "robot":
        d.ellipse((60, 60, S2 - 60, S2 - 60), fill=(111, 155, 214)); d.rounded_rectangle((105, 130, S2 - 105, 150), radius=8, fill=(255, 255, 255))
    im = im.resize((sz, sz), Image.LANCZOS); _cache[key] = im
    return im


def _robot_small(d, cx, cy, r, a=255):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(111, 155, 214, a), outline=NAVY + (a,), width=3)
    d.rounded_rectangle((cx - r * 0.5, cy - r * 0.15, cx + r * 0.5, cy + r * 0.05), radius=3, fill=(255, 255, 255, a))


def _person(d, cx, cy, h, col=(143, 149, 158), a=255, band=False):
    r = h * 0.16
    d.ellipse((cx - r, cy - h / 2, cx + r, cy - h / 2 + 2 * r), fill=col + (a,))
    d.rounded_rectangle((cx - h * 0.2, cy - h / 2 + 2.1 * r, cx + h * 0.2, cy + h / 2), radius=int(h * 0.12), fill=col + (a,))
    if band: d.rectangle((cx - r, cy - h / 2 + r * 0.55, cx + r, cy - h / 2 + r * 0.95), fill=(226, 76, 66, a))


def pic_sprite(kind, t, p):
    """1 枚の小さな説明の絵（2D・字は最小限）"""
    W_, H_ = 420, 300
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=28, fill=(255, 255, 255, 240), outline=NAVY + (255,), width=5)
    if kind == "human1":
        _person(d, 130, 160, 170); d.rounded_rectangle((200, 170, 330, 200), radius=6, fill=(140, 106, 78)); d.rectangle((215, 140, 315, 170), fill=(47, 95, 168))
        sp, _o = tag_sprite("1倍", 44, ORANGE, WHITE); im.alpha_composite(sp, (W_ - sp.width - 24, 22))
    elif kind == "order":
        d.rounded_rectangle((40, 30, 170, 270), radius=18, fill=(30, 34, 42)); d.rectangle((52, 52, 158, 248), fill=(220, 236, 250))
        d.rounded_rectangle((66, 190, 144, 226), radius=14, fill=ORANGE); d.rounded_rectangle((74, 70, 144, 84), radius=5, fill=NAVY); d.rounded_rectangle((74, 96, 124, 108), radius=5, fill=NAVY)
        d.polygon([(220, 150), (242, 150), (262, 140), (282, 150)], fill=NAVY)
        d.line((190, 150, 225, 150), fill=NAVY, width=8); d.polygon([(235, 150), (222, 138), (222, 162)], fill=NAVY)
        d.rounded_rectangle((250, 120, 370, 260), radius=14, fill=(214, 176, 120), outline=NAVY, width=4); d.arc((280, 92, 340, 150), 180, 360, fill=NAVY, width=6)
    elif kind == "memo":
        d.rounded_rectangle((30, 40, 180, 260), radius=10, fill=(255, 250, 220), outline=NAVY, width=4)
        d.ellipse((70, 110, 140, 180), fill=(226, 76, 66)); d.line((105, 112, 112, 92), fill=(90, 70, 40), width=6)        # りんご
        d.line((200, 150, 236, 150), fill=NAVY, width=8); d.polygon([(246, 150), (232, 138), (232, 162)], fill=NAVY)
        d.rounded_rectangle((256, 110, 390, 260), radius=14, fill=(214, 176, 120), outline=NAVY, width=4)
        if t >= p.get("t_swap", 1e9):
            d.ellipse((288, 130, 358, 200), fill=(255, 160, 40)); d.ellipse((316, 126, 330, 138), fill=(60, 150, 70))     # みかん
            D_ = ImageDraw.Draw(im); f = D.font(60); D.ctext(D_, (350, 230), "×", f, (226, 76, 66))
    elif kind == "chef":
        W_, H_ = 170, 150; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for cx in (50, 85, 120): d.ellipse((cx - 34, 18, cx + 34, 86), fill=(255, 255, 255), outline=NAVY, width=4)
        d.rounded_rectangle((32, 70, 138, 128), radius=8, fill=(255, 255, 255), outline=NAVY, width=4)
    elif kind == "copies":
        W_, H_ = 760, 300; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=28, fill=(255, 255, 255, 240), outline=NAVY + (255,), width=5)
        u = min(1.0, max(0.0, (t - p["t0"]) / 2.2))
        n = 1 + int(u * 18)
        _robot_small(d, 110, 150, 52)
        for k in range(1, n):
            col, row = (k - 1) % 6, (k - 1) // 6
            _robot_small(d, 250 + col * 82, 75 + row * 75, 30)
        if n > 1:
            d.line((170, 150, 214, 150), fill=NAVY, width=8); d.polygon([(226, 150), (212, 138), (212, 162)], fill=NAVY)
    elif kind == "meijin":
        W_, H_ = 760, 300; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=28, fill=(255, 255, 255, 240), outline=NAVY + (255,), width=5)
        _person(d, 110, 160, 190, col=(120, 128, 140), band=True)
        if t >= p.get("t_split", 1e9):
            u = min(1.0, (t - p["t_split"]) / 1.5); n = 1 + int(u * 21)
            d.line((180, 160, 224, 160), fill=NAVY, width=8); d.polygon([(236, 160), (222, 148), (222, 172)], fill=NAVY)
            for k in range(1, n):
                col, row = (k - 1) % 7, (k - 1) // 7
                _person(d, 270 + col * 66, 70 + row * 82, 72, col=(120, 128, 140), band=True)
    return im


def card_sprite(t):
    """01-06〜01-08：橙の札が裏（字なし）で出て、01-07 で表に返る「同じ研究にかかる時間」。
    v1 のコメント「左に人の研究、右に AI の研究みたいな感じで表現して」→ 札の下に、左「人だけ」・右「AI」の箱を並べる。
    左は机の人と 1 年分のカレンダーの束（「1年」を言う時）、右は小さなロボと 1 週間のカレンダー（「1週間」を言う時）"""
    W_, H_ = 900, 470; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if t < PL.T_CARD_FLIP:
        k = 1.0
    else:
        k = abs(math.cos(min(1.0, (t - PL.T_CARD_FLIP) / 0.35) * math.pi))
    cw = int(560 * max(0.04, k)); x0 = (W_ - cw) // 2
    d.rounded_rectangle((x0, 10, x0 + cw, 120), radius=30, fill=ORANGE + (255,), outline=(190, 90, 20, 255), width=5)
    front = t >= PL.T_CARD_FLIP + 0.17
    if not (front and k > 0.3): return im
    f = D.font(50); D.ctext(d, (W_ / 2, 65), "同じ研究にかかる時間", f, WHITE)
    t_l, t_1y, t_r, t_1w = PL.T_CARD_FLIP + 0.35, wp("01-07", "1年") - 0.05, wp("01-07", "たった") - 0.05, wp("01-07", "1週間") - 0.05
    fl = D.font(44); fb = D.font(60)
    def panel(px, t0_, who, robot):
        if t < t0_: return None
        u = min(1.0, (t - t0_) / 0.3); a_ = int(255 * u)
        d.rounded_rectangle((px, 145, px + 400, 460), radius=26, fill=(255, 255, 255, int(245 * u)), outline=NAVY + (a_,), width=5)
        sp, _o = tag_sprite(who, 44, TEAL if robot else LGREY, WHITE if robot else NAVY)
        if u > 0.5: im.alpha_composite(sp, (int(px + 200 - sp.width / 2), 156))
        if robot: _robot_small(d, px + 90, 320, 52, a_)
        else:
            _person(d, px + 80, 320, 140, a=a_); d.rounded_rectangle((px + 120, 340, px + 170, 362), radius=6, fill=(140, 106, 78, a_))
        return u
    if panel(30, t_l, "人だけ", False) and t >= t_1y:
        # 1 年分のカレンダーの束（12 枚が重なる）と「1年」
        for j in range(11, -1, -1):                       # 幅 390 の試し：束が「人だけ」の札にかかった → 下・右へ
            x_, y_ = 215 + j * 4, 290 - j * 4
            d.rounded_rectangle((x_, y_, x_ + 120, y_ + 80), radius=8, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=3)
            d.rectangle((x_ + 3, y_ + 3, x_ + 117, y_ + 18), fill=ORANGE + (255,))
        D.ctext(d, (330, 420), "1年", fb, NAVY)
    if panel(470, t_r, "AI", True) and t >= t_1w:
        # 1 週間のカレンダー（7 マス）と「1週間」（答えなので橙）
        for j in range(7):
            x_ = 660 + (j % 4) * 46; y_ = 275 + (j // 4) * 50
            d.rounded_rectangle((x_, y_, x_ + 38, y_ + 40), radius=6, fill=(33, 168, 160, 255))
        D.ctext(d, (765, 420), "1週間", fb, D.ORANGE)
    return im


def paper_sprite(t):
    """02-04〜03-03：筋書きの紙（字は線）・あとから貼る付せん（字はぼかし）・月ごとのカレンダー・「予想」のはんこ"""
    W_, H_ = 560, 420; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 20, 360, 400), radius=14, fill=(252, 250, 244, 255), outline=NAVY + (255,), width=5)
    for k in range(9): d.rounded_rectangle((90, 60 + k * 34, 330 - (70 if k % 4 == 3 else 0), 70 + k * 34), radius=5, fill=(120, 130, 150, 255))
    if t >= PL.T_STICKY:
        u = min(1.0, (t - PL.T_STICKY) / 0.25); y = 120 - 40 * (1 - u)
        d.polygon([(250, y), (430, y + 10), (420, y + 150), (240, y + 140)], fill=(255, 226, 110, 255), outline=(200, 160, 40, 255))
        for k in range(3): d.line((262, y + 40 + k * 30, 405, y + 48 + k * 30), fill=(150, 130, 70, 140), width=10)
    if t >= PL.T_STAMP:
        u = min(1.0, (t - PL.T_STAMP) / 0.2); r = 70 + 30 * (1 - u)
        d.ellipse((380 - r, 300 - r, 380 + r, 300 + r), outline=ORANGE + (255,), width=10)
        f = D.font(46); D.ctext(d, (380, 300), "予想", f, ORANGE)
    return im


def months_sprite(t):
    W_, H_ = 360, 290; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)   # 試しの画面：1 列では紙に重なった → 4 列 3 段で紙の右に
    for k, tk in enumerate(PL.T_MONTHS):
        if t < tk: break
        x = 10 + (k % 4) * 88; y0 = 10 + (k // 4) * 92
        d.rounded_rectangle((x, y0, x + 76, y0 + 82), radius=10, fill=(255, 255, 255, 245), outline=NAVY + (255,), width=4)
        d.rectangle((x + 4, y0 + 4, x + 72, y0 + 20), fill=ORANGE + (255,))
        for j in range(6): d.rectangle((x + 12 + (j % 3) * 19, y0 + 32 + (j // 3) * 20, x + 23 + (j % 3) * 19, y0 + 43 + (j // 3) * 20), fill=(150, 160, 180, 255))
    return im


def cycle_sprite(t, laps, glow=False):
    """05-01〜05-04・05-07〜05-08：輪の図（研究 → 新しいAI → 研究…）。小さなロボの絵が 1 周ごとに速く回る"""
    W_, H_ = 520, 380; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy, rx, ry = W_ / 2, H_ / 2 + 10, 190, 120
    col = (255, 214, 72, 255) if glow else (255, 255, 255, 235)
    d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=col, width=14)
    for ang in (0.0, math.pi):
        x, y = cx + rx * math.cos(ang), cy + ry * math.sin(ang); dx, dy = -math.sin(ang), math.cos(ang)
        d.polygon([(x + 26 * dx, y + 26 * dy), (x - 16 * dy, y + 16 * dx), (x + 16 * dy, y - 16 * dx)], fill=col)
    for (txt, x, y) in (("研究", cx, cy - ry), ("新しいAI", cx, cy + ry)):
        sp, _o = tag_sprite(txt, 44, YEL); im.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height / 2)))
    # 小さなロボの絵が回る（1 周ごとに速く）
    done = [x for x in laps if x <= t]
    if done:
        i = len(done) - 1; t0 = laps[i]; dur = (laps[i + 1] - laps[i]) if i + 1 < len(laps) else 0.4
        u = min(1.0, (t - t0) / max(0.15, dur)); ang = 2 * math.pi * u          # 試しの画面：上（「研究」の字）から回ると字に重なった → 右から
        _robot_small(d, cx + rx * math.cos(ang), cy + ry * math.sin(ang), 26)
    return im


def cal_sprite(t, p):
    """カレンダーがちぢむ：n0 マス → n1 マス（言う瞬間に）
    確認役（v1e）：ちぢむ前が見えず「2日」だけに見えた・表の「3日 → 2日」がなかった → 消えたマスはうすい枠で残し、下に「3日 → 2日」"""
    n0, n1 = p["n0"], p["n1"]
    shr = t >= p["t_sh"]
    k = n1 if shr else n0
    cell = 44 if n0 <= 3 else 30
    lab = ("%d%s" % (k, p["unit"])) + ("ちょっと" if (shr and p.get("plus")) else "")
    if shr: lab = "%d%s → " % (n0, p["unit"]) + lab
    if "lab0" in p: lab = p["lab0"] + ((" → " + p["lab1"]) if shr else "")      # 3章 10-04：1年 → 2週間ほど（半分のマス）
    f = D.font(44)
    W_ = int(max(260, 40 + n0 * (cell + 8), f.getlength(lab) + 50)); H_ = 170
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=20, fill=(255, 255, 255, 240), outline=NAVY + (255,), width=5)
    x0 = (W_ - (n0 * (cell + 8) - 8)) / 2
    for j in range(n0):
        x = x0 + j * (cell + 8)
        if j < k: d.rounded_rectangle((x, 30, x + cell, 30 + cell), radius=8, fill=(33, 168, 160, 255))
        else: d.rounded_rectangle((x, 30, x + cell, 30 + cell), radius=8, outline=(170, 200, 200, 255), width=3)
    if shr and p.get("frac"):
        x = x0 + k * (cell + 8); d.rounded_rectangle((x, 30, x + cell * p["frac"], 30 + cell), radius=5, fill=(33, 168, 160, 255))
    if shr and p.get("plus"):
        x = x0 + k * (cell + 8); d.rounded_rectangle((x, 30, x + cell * 0.3, 30 + cell), radius=5, fill=(33, 168, 160, 255))
    D.ctext(d, (W_ / 2, 30 + cell + 46), lab, f, NAVY)
    return im


def eq_sprite(t, p):
    parts = [p["a"]]
    if t >= p["ts"][1]: parts.append(p["b"])
    if t >= p["ts"][2]: parts += ["＝", p["c"]]
    key = ("eq", tuple(parts))
    if key not in _cache: _cache[key] = D.pill("  ".join(parts), 56, fg=WHITE, bg=ORANGE)[0]
    return _cache[key]


def timeline_sprite(t):
    """08-09：時間の線（2026年のはじめ → 2027年1月 → 3月）。間に「1年」「2か月」"""
    W_, H_ = 900, 190; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=24, fill=(255, 255, 255, 235), outline=NAVY + (255,), width=5)
    xs = [150, 640, 820]   # 幅 390 の点検：80 では左の「2026年のはじめ」が枠の外へ切れた
    d.line((xs[0], 80, xs[2], 80), fill=NAVY, width=8)
    f = D.font(34)
    for x, lab in zip(xs, ("2026年のはじめ", "2027年1月", "3月")):
        d.ellipse((x - 14, 66, x + 14, 94), fill=ORANGE); D.ctext(d, (x, 130), lab, f, NAVY)
    f2 = D.font(40)
    D.ctext(d, ((xs[0] + xs[1]) / 2, 44), "1年", f2, NAVY)
    if t >= wp("08-09", "2か月") - 0.1: D.ctext(d, ((xs[1] + xs[2]) / 2, 44), "2か月", f2, (226, 76, 66))
    return im


def window_sprite(t, p):
    """09-09：夜の窓 → 朝の窓。下にカレンダーが 7 枚めくれる"""
    W_, H_ = 560, 330; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=24, fill=(255, 255, 255, 235), outline=NAVY + (255,), width=5)   # 幅 390 の点検：台紙がなく、紺の「1週間分」が夜の塔に重なって読めなかった
    morning = t >= p["t_morning"]
    d.rounded_rectangle((40, 20, 300, 230), radius=14, fill=((150, 205, 240) if morning else (20, 30, 70)), outline=(240, 240, 240), width=10)
    d.line((170, 20, 170, 230), fill=(240, 240, 240), width=8); d.line((40, 125, 300, 125), fill=(240, 240, 240), width=8)
    if morning: d.ellipse((205, 45, 260, 100), fill=(255, 214, 72))
    else: d.ellipse((215, 45, 255, 85), fill=(240, 240, 210)); d.ellipse((228, 40, 266, 78), fill=(20, 30, 70))
    n = 0 if not morning else min(7, 1 + int((t - p["t_morning"]) / 0.18))
    for j in range(7):
        x = 340 + (j % 4) * 52; y = 40 + (j // 4) * 70
        fill = (200, 205, 215, 255) if j < n else (255, 255, 255, 255)
        d.rounded_rectangle((x, y, x + 44, y + 56), radius=6, fill=fill, outline=NAVY, width=3); d.rectangle((x + 3, y + 3, x + 41, y + 13), fill=ORANGE)
    f = D.font(40); D.ctext(d, (450, 270), "1週間分" if n >= 7 else "", f, NAVY)
    return im


def speed_tag(k, glow=0.0):
    key = ("spd", k, round(glow, 1))
    if key not in _cache:
        sp, off = D.pill(SPD_VAL[k], 52, fg=WHITE, bg=ORANGE)
        if glow > 0:
            # 幅 390 の点検：光が角の丸い四角に見え、何か分からないうすい箱になった → 札の形のまわりを、ぼかした光にする
            from PIL import ImageFilter
            g = Image.new("RGBA", (sp.width + 60, sp.height + 60), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.rounded_rectangle((18, 18, g.width - 19, g.height - 19), radius=(g.height - 36) // 2, fill=(255, 220, 90, int(220 * glow)))
            g = g.filter(ImageFilter.GaussianBlur(9)); g.alpha_composite(sp, (30, 30)); sp = g
        _cache[key] = sp
    return _cache[key]


def _lab(d, cx, cy, text, size, bg, fg):
    """絵の中の小さな札（丸い角の四角に字）。札の絵（D.pill）は影のゆとりが大きく、枠のふちにかかったので、中の札は自分で描く"""
    f = D.font(size); w_ = f.getlength(text) + size * 0.9; h_ = size * 1.35
    d.rounded_rectangle((cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2), radius=int(h_ / 2), fill=bg)
    D.ctext(d, (cx, cy), text, f, fg)


def weeks_sprite(t, p):
    """10-09：1 年＝52 週（13×4 のマス）。「1週間」で、52 マスが右の 1 週間の箱に吸いこまれる。下に「52週 → 1週間」"""
    W_, H_ = 960, 360; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 240), outline=NAVY + (255,), width=5)
    f = D.font(46)   # 試し：「1年」の札がマスの 1 段目にかかった → マスを下へ
    u0 = 0.0 if t < p["t1w"] else min(1.0, (t - p["t1w"]) / 1.1)
    _lab(d, 215, 55, "1年分（52週）" if u0 < 1.0 else "1年分 → 1週間", 44, LGREY, NAVY)   # 確認役：初めは空の板に「1年」だけ・吸いこんだあと見出しが残った
    bx, by = 770, 150                                    # 1 週間の箱（右）
    u = 0.0 if t < p["t1w"] else min(1.0, (t - p["t1w"]) / 1.1)
    if True:   # 確認役：初めの約 2 秒が空の板だった → 出た時からマスを見せる
        n = 52
        for j in range(n):
            gx, gy = 40 + (j % 13) * 44, 110 + (j // 13) * 44
            uj = min(1.0, max(0.0, u * 1.6 - (j / 52) * 0.6)); ee = uj * uj
            x_ = gx + (bx - 15 - gx) * ee; y_ = gy + (by + 20 - gy) * ee; sz = 34 * (1 - 0.6 * ee)
            if uj < 1.0: d.rounded_rectangle((x_, y_, x_ + sz, y_ + sz), radius=5, fill=(33, 168, 160, 255))
        if u <= 0: D.ctext(d, (330, 315), "52週", f, NAVY)
    if t >= p["t1w"]:
        d.line((640, 180, 700, 180), fill=NAVY, width=8); d.polygon([(714, 180), (698, 166), (698, 194)], fill=NAVY)
        d.rounded_rectangle((bx - 40, by - 50, bx + 120, by + 110), radius=14, fill=(255, 255, 255, 255), outline=ORANGE + (255,), width=8)
        for j in range(7): d.rounded_rectangle((bx - 25 + (j % 4) * 36, by - 30 + (j // 4) * 44, bx + 3 + (j % 4) * 36, by + 4 + (j // 4) * 44), radius=5, fill=(33, 168, 160, 255))
        D.ctext(d, (bx + 40, by + 135), "1週間", f, D.ORANGE)   # 確認役：右の箱に「1週間」の字がなかった（「1週間」と言う時から）
    return im


def span_sprite(t, p):
    """10-12a〜10-12b：左「2026年はじめ ×1.5」→ 右「2027年9月 ×50」（言う順）。矢印の上に「1年半ほど」、下に「30倍以上」"""
    W_, H_ = 1000, 330; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)   # 試し：「30倍以上」が枠の下のふちにかかった → 枠を高く
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 235), outline=NAVY + (255,), width=5)
    f = D.font(44); ts = p["ts"]
    if t >= ts[0]:
        D.ctext(d, (190, 70), "2026年はじめ", f, NAVY); sp = speed_tag(2, 0.0); im.alpha_composite(sp, (int(190 - sp.width / 2), 120))
    if t >= ts[1]:
        D.ctext(d, (810, 70), "2027年9月", f, NAVY); sp = speed_tag(7, 0.0); im.alpha_composite(sp, (int(810 - sp.width / 2), 120))
        d.line((330, 160, 650, 160), fill=NAVY, width=10); d.polygon([(675, 160), (648, 142), (648, 178)], fill=NAVY)
    if t >= ts[2]: D.ctext(d, (495, 115), "1年半ほど", f, NAVY)
    if t >= ts[3]:
        _lab(d, 495, 240, "30倍以上", 52, (226, 76, 66), WHITE)
    return im


RED = (226, 76, 66)


def _dash(d, x0, x1, y, col, w=6, seg=14, gap=10):
    x = x0
    while x < x1:
        d.line((x, y, min(x1, x + seg), y), fill=col, width=w); x += seg + gap


def tl3_sprite(t, p):
    """v4 のコメント（0:02.8 地面の土ぼこり）の代わり（ユーザーの選択「時間の線」）：塔が建った時期を、時間の長さどおりの間かくで並べる。
    10-01（phase 1）：2026年はじめ・2027年1月・3月・6月の点が順に出て、間に「1年」「2か月」「3か月」。「どんどん」で、先の 8月・9月 をうすい点で見せる。
    10-05（phase 2）：8月（10-02 で建った）と「2か月」はある。「1か月」で 8月→9月 の間に赤い「1か月」、「9月」で 9月 の点。3か月 → 2か月 → 1か月 を赤で並べる"""
    W_, H_ = 1220, 270; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=24, fill=(255, 255, 255, 240), outline=NAVY + (255,), width=5)
    AX = 118; X0 = 90; mx = lambda n: 270 + (n - 1) * 110        # 2027 年は 1 か月 ＝ 110 点（時間の長さどおり）
    ph2 = p["phase"] == 2
    tds = p.get("t_dots", [-1e9] * 4)
    shown = [t >= tds[j] for j in range(4)]                          # 2026はじめ・1月・3月・6月
    if ph2: shown = [True] * 4
    s8 = ph2; s9 = ph2 and t >= p["t_9"]
    ghost = (not ph2 and t >= p["t_ghost"]) or (ph2 and not s9)
    GR = (175, 185, 200)
    xs = [X0, mx(1), mx(3), mx(6)]
    last = max([xs[j] for j in range(4) if shown[j]] + [X0])
    if s8: last = mx(8)
    if s9: last = mx(9)
    # 線（2026→2027 の間は、はしょった印）
    if shown[0]: d.line((X0, AX, min(last, 160), AX), fill=NAVY, width=8)
    if shown[1]:
        d.line((160, AX, 172, AX - 12), fill=NAVY, width=6); d.line((172, AX - 12, 186, AX + 12), fill=NAVY, width=6); d.line((186, AX + 12, 198, AX), fill=NAVY, width=6)
        d.line((198, AX, last, AX), fill=NAVY, width=8)
    if ghost: _dash(d, (mx(8) if s8 else mx(6)) + 18, mx(9), AX, GR)
    if ghost and not s8: _dash(d, mx(6) + 18, mx(8), AX, GR)
    f44 = D.font(44); f48 = D.font(48)
    def dot(x, on):
        if on: d.ellipse((x - 16, AX - 16, x + 16, AX + 16), fill=ORANGE)
        else: d.ellipse((x - 14, AX - 14, x + 14, AX + 14), outline=GR, width=5, fill=(255, 255, 255))
    labs = [("2026年", None), ("1月", None), ("3月", None), ("6月", None)]
    for j in range(4):
        if not shown[j]: continue
        dot(xs[j], True)
        if j == 0: D.ctext(d, (X0, 168), "2026年", f44, NAVY); D.ctext(d, (X0, 214), "はじめ", f44, NAVY)
        else: D.ctext(d, (xs[j], 168), labs[j][0], f44, NAVY)
    # 間の長さ（上の段）
    ivs = [(1, "1年", X0, mx(1)), (2, "2か月", mx(1), mx(3)), (3, "3か月", mx(3), mx(6))]
    for j, lab, a_, b_ in ivs:
        if shown[j]: D.ctext(d, ((a_ + b_) / 2, 56), lab, f48, RED if (ph2 and j == 3) else NAVY)
    if s8:
        dot(mx(8), True); D.ctext(d, (mx(8), 168), "8月", f44, NAVY); D.ctext(d, ((mx(6) + mx(8)) / 2, 56), "2か月", f48, RED)
    elif ghost: dot(mx(8), False); D.ctext(d, (mx(8), 168), "？", f44, GR)
    if s9: dot(mx(9), True); D.ctext(d, (mx(9), 168), "9月", f44, NAVY)
    elif ghost: dot(mx(9), False); D.ctext(d, (mx(9), 168), "？", f44, GR)
    if ph2 and t >= p["t_1m"]: D.ctext(d, ((mx(8) + mx(9)) / 2 + 8, 56), "1か月", f48, RED)
    # 2027 年のくくり
    if shown[1]:
        x1_ = max(mx(6), last); d.line((245, 200, x1_ + 25, 200), fill=NAVY, width=3); d.line((245, 192, 245, 200), fill=NAVY, width=3); d.line((x1_ + 25, 192, x1_ + 25, 200), fill=NAVY, width=3)
        D.ctext(d, ((245 + x1_ + 25) / 2, 234), "2027年", f44, NAVY)
    return im


def _robo_icon(d, x, y, col, r=13):
    """小さなロボの印（3D の AI の列と同じ青い玉に、白い目と短い足）"""
    d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    d.ellipse((x - r * 0.15, y - r * 0.55, x + r * 0.6, y + r * 0.2), fill=(235, 255, 252))
    d.line((x - r * 0.45, y + r * 0.8, x - r * 0.45, y + r * 1.35), fill=col, width=3); d.line((x + r * 0.45, y + r * 0.8, x + r * 0.45, y + r * 1.35), fill=col, width=3)


def count_sprite(t, p):
    """v4 のコメント（0:57 単語を並べた札）の代わり（ユーザーの選択「棒グラフ」）：AI の数を、小さなロボの印の列で比べる（印 1 つ ＝ 1万体）。
    「30万体」で 9月 の列が 30 こ伸びる → 「20万体」で 3月 の列が 20 こ → 「10万体」で 9月 の列の右の 10 こが黄色になり「＋10万体」。
    試しの絵：印 18 点では丸の列にしか見えなかった → 26 点のロボの形（目と足）。数の札は右はしにそろえる（区切りの点線と重なった）"""
    W_, H_ = 1200, 340; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=24, fill=(255, 255, 255, 240), outline=NAVY + (255,), width=5)
    f44 = D.font(44); BLUE = (70, 130, 210); ST = 27; X1 = 140   # 試しの絵：29 点おきでは 30 こ目が「30万体」の札にかかった
    _robo_icon(d, 44, 46, BLUE); D.ctext(d, (150, 48), "＝1万体", f44, NAVY)
    def row(y, n, t0, lab, hi=None):
        u = min(1.0, max(0.0, (t - t0) / 0.8)); k = int(round(n * u))
        D.ctext(d, (70, y), lab, f44, NAVY)
        for j in range(k):
            _robo_icon(d, X1 + j * ST, y, (255, 180, 20) if (hi is not None and j >= 20 and t >= hi) else BLUE)
        return k
    y20, y30 = 130, 222; XL = W_ - 115
    if t >= p["t20"] and row(y20, 20, p["t20"], "3月") >= 20: _lab(d, XL, y20, "20万体", 48, LGREY, NAVY)
    if t >= p["t30"] and row(y30, 30, p["t30"], "9月", hi=p["t10"]) >= 30: _lab(d, XL, y30, "30万体", 48, ORANGE, WHITE)
    if t >= p["t10"] and t >= p["t20"]:
        xa = X1 + 20 * ST - ST / 2
        for yy in range(y20 - 26, y30 + 26, 16): d.line((xa, yy, xa, yy + 8), fill=NAVY, width=4)
        xb = X1 + 29 * ST + ST / 2; Y = 262; c_ = (214, 150, 0)
        d.line((xa + 4, Y, xb, Y), fill=c_, width=5); d.line((xa + 4, Y - 10, xa + 4, Y), fill=c_, width=5); d.line((xb, Y - 10, xb, Y), fill=c_, width=5)
        _lab(d, (xa + xb) / 2, 300, "＋10万体", 44, YEL, NAVY)
    return im


SPD_BARS = (("2026年", "はじめ", 1.5, "×1.5"), ("2027年", "1月", 3, "×3"), ("", "3月", 4, "×4"), ("", "6月", 10, "×10"), ("", "8月", 25, "×25"), ("", "9月", 50, "×50"))


def speedbar_sprite(t, p):
    """v4 のコメント（0:57 単語を並べた札「×1.5 → ×50」）の代わり（ユーザーの選択「棒グラフ」）：塔ごとの速さを棒で並べ、急に高くなるのを見せる。
    「2026年」で ×1.5 の棒 → 間の 4 本が順に伸びる → 「2027年」で ×50 の棒が伸びる。「1年半」で上に両はしの矢印「1年半ほど」、「30倍以上」で右に ×1.5→×50 の高さの差の印と赤い「30倍以上」"""
    W_, H_ = 1180, 470; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)   # 試しの絵：下の「2026年」「2027年」がくっつき、「30倍以上」が枠にかかった → 広げる
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=24, fill=(255, 255, 255, 240), outline=NAVY + (255,), width=5)
    ts = p["ts"]; BASE = 360; SC = 260 / 50.0
    xs = [95 + 150 * j for j in range(6)]
    d.line((40, BASE, xs[-1] + 70, BASE), fill=NAVY, width=5)
    f40 = D.font(40); f44 = D.font(44)
    tg = [ts[0]] + [ts[5] + 0.22 * j for j in range(4)] + [ts[1]]      # 間の 4 本は「1.5倍」と言い終わってから順に（文ごとの表：言う前に伸びていた）
    for j, (l1, l2, v, lab) in enumerate(SPD_BARS):
        D.ctext(d, (xs[j], BASE + 32), l1 if l1 else l2, f40, NAVY)
        if l1: D.ctext(d, (xs[j], BASE + 76), l2, f40, NAVY)
        if t < tg[j]: continue
        u = min(1.0, (t - tg[j]) / (1.0 if j == 5 else 0.35)); h = max(6, v * SC * u)
        col = ORANGE if j in (0, 5) else (240, 170, 120)
        d.rectangle((xs[j] - 36, BASE - h, xs[j] + 36, BASE), fill=col)
        if u >= 1.0 and (j != 5 or t >= ts[2]): D.ctext(d, (xs[j], BASE - h - 30), lab, f44, NAVY)
    if t >= ts[3]:
        y_ = 40; d.line((xs[0], y_, xs[5] - 70, y_), fill=NAVY, width=5)
        d.polygon([(xs[0] - 6, y_), (xs[0] + 14, y_ - 12), (xs[0] + 14, y_ + 12)], fill=NAVY); d.polygon([(xs[5] - 64, y_), (xs[5] - 84, y_ - 12), (xs[5] - 84, y_ + 12)], fill=NAVY)
        f_ = D.font(44); tw = f_.getlength("1年半ほど") + 30; cx = (xs[0] + xs[5] - 70) / 2
        d.rectangle((cx - tw / 2, y_ - 26, cx + tw / 2, y_ + 26), fill=(255, 255, 255)); D.ctext(d, (cx, y_), "1年半ほど", f_, NAVY)
    if t >= ts[4]:
        xb = xs[5] + 70; y1 = BASE - 1.5 * SC; y2 = BASE - 50 * SC
        _dash(d, xs[0] + 40, xb, y1, RED, w=4); d.line((xb, y1, xb, y2), fill=RED, width=6)
        d.polygon([(xb, y2 - 4), (xb - 12, y2 + 18), (xb + 12, y2 + 18)], fill=RED)
        _lab(d, xb + 105, (y1 + y2) / 2, "30倍以上", 48, RED, WHITE)
    return im


P4KIND = {}
# ======================================================================== 4章 S12〜S13 の 2D（絵コンテ_v2.md の 4章の表。単語の札を並べるだけにしない＝絵で見せ、字は見出しと吹き出しの中だけ）
GREEN = (60, 160, 90)
P4W, P4H = 1100, 330


def _panel():
    im = Image.new("RGBA", (P4W, P4H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, P4W - 4, P4H - 4), radius=26, fill=(255, 255, 255, 245), outline=NAVY + (255,), width=5)
    return im, d


def _bubble(d, x0, y0, x1, y1, tail=None, fill=(255, 255, 255, 255), out=NAVY):
    d.rounded_rectangle((x0, y0, x1, y1), radius=22, fill=fill, outline=out + (255,), width=4)
    if tail:
        (ax, ay), (bx, by), (cx, cy) = tail
        d.polygon([(ax, ay), (bx, by), (cx, cy)], fill=fill); d.line((ax, ay, bx, by), fill=out, width=4); d.line((bx, by, cx, cy), fill=out, width=4)


def _cloud(d, cx, cy, w, h, fill=(244, 248, 255, 255)):
    for k in range(10):
        a = 2 * math.pi * k / 10; r = h * 0.32
        x = cx + math.cos(a) * w * 0.38; y = cy + math.sin(a) * h * 0.36
        d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=NAVY + (255,), width=3)
    d.ellipse((cx - w * 0.42, cy - h * 0.38, cx + w * 0.42, cy + h * 0.38), fill=fill)


def _mini_room(d, x0, y0, w, h, tidy=True, k=1.0):
    """小さな部屋の絵：tidy＝本が棚に並び、植木・時計が元の場所。そうでなければ、空の棚と、あふれたゴミ箱"""
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=12, fill=(250, 243, 228, 255), outline=NAVY + (255,), width=3)
    d.rectangle((x0 + 3, y0 + h * 0.78, x0 + w - 3, y0 + h - 3), fill=(205, 160, 112, 255))
    sx, sy, sw, sh = x0 + w * 0.08, y0 + h * 0.18, w * 0.30, h * 0.60
    d.rectangle((sx, sy, sx + sw, sy + sh), outline=(150, 100, 60, 255), width=5)
    for q in (1, 2): d.line((sx, sy + sh * q / 3, sx + sw, sy + sh * q / 3), fill=(150, 100, 60, 255), width=4)
    bcols = [(217, 83, 79), (62, 124, 177), (240, 173, 78), (92, 184, 92), (142, 108, 194)]
    if tidy:
        for j, c in enumerate(bcols):
            bw = sw / 6.5; bx = sx + 6 + j * (bw + 2)
            d.rectangle((bx, sy + sh / 3 + 6, bx + bw, sy + sh * 2 / 3 - 2), fill=c + (255,))
        px, py = x0 + w * 0.50, y0 + h * 0.78                                   # 植木
        d.polygon([(px - 16, py - 30), (px + 16, py - 30), (px + 11, py), (px - 11, py)], fill=(201, 119, 77, 255))
        for a in (-0.7, 0.0, 0.7): d.ellipse((px + a * 22 - 14, py - 62 - abs(a) * -10, px + a * 22 + 14, py - 38), fill=(78, 154, 74, 255))
        cx_, cy_ = x0 + w * 0.68, y0 + h * 0.60                                  # 時計（台の上）
        d.rectangle((cx_ - 22, cy_ + 16, cx_ + 22, y0 + h * 0.78), outline=(169, 120, 78, 255), width=4)
        d.ellipse((cx_ - 18, cy_ - 18, cx_ + 18, cy_ + 18), fill=(255, 253, 245, 255), outline=(224, 179, 60, 255), width=4)
        d.line((cx_, cy_, cx_, cy_ - 12), fill=NAVY, width=3); d.line((cx_, cy_, cx_ + 9, cy_), fill=NAVY, width=3)
    bx, by = x0 + w * 0.86, y0 + h * 0.78                                        # ゴミ箱
    d.rectangle((bx - 22, by - 46, bx + 22, by), fill=(94, 147, 201, 255), outline=NAVY + (255,), width=3)
    if not tidy:
        for j, c in enumerate(bcols[:3]): d.rectangle((bx - 18 + j * 12, by - 66, bx - 8 + j * 12, by - 44), fill=c + (255,))
        for a in (-0.6, 0.4): d.ellipse((bx + a * 20 - 12, by - 78, bx + a * 20 + 12, by - 56), fill=(78, 154, 74, 255))


def _ne(d, cx, cy, s=1.0):
    f = D.font(int(96 * s)); D.ctext(d, (cx, cy), "≠", f, RED)


def _check_paper(d, cx, cy, kind):
    """答えの紙：kind＝"ok"（緑の ✓＝正しい答え）・"praise"（花丸と星＝ほめられる答え）・"x"（赤い ×）・"o"（◯）・"wavy"（ちがう答え）"""
    d.rounded_rectangle((cx - 60, cy - 78, cx + 60, cy + 78), radius=10, fill=(252, 250, 244, 255), outline=NAVY + (255,), width=4)
    for k_ in range(4): d.rounded_rectangle((cx - 42, cy - 56 + k_ * 22, cx + 30 - (24 if k_ == 3 else 0), cy - 48 + k_ * 22), radius=3, fill=(150, 158, 175, 255))
    if kind == "ok":
        d.line((cx - 22, cy + 40, cx - 4, cy + 58), fill=GREEN, width=10); d.line((cx - 4, cy + 58, cx + 34, cy + 16), fill=GREEN, width=10)
    elif kind == "praise":
        for q in range(3):
            r = 34 - q * 8; d.arc((cx - r, cy + 40 - r, cx + r, cy + 40 + r), 20 + q * 40, 380 + q * 40, fill=RED, width=5)
        _star(d, cx + 52, cy - 70, 20)
    elif kind == "x":
        d.line((cx - 26, cy + 18, cx + 26, cy + 66), fill=RED, width=10); d.line((cx + 26, cy + 18, cx - 26, cy + 66), fill=RED, width=10)
    elif kind == "o":
        d.ellipse((cx - 30, cy + 12, cx + 30, cy + 72), outline=RED, width=10)
    elif kind == "wavy":
        for k_ in range(3):
            pts = [(cx - 42 + q * 7, cy + 18 + k_ * 16 + 5 * math.sin(q * 1.3 + k_)) for q in range(13)]
            d.line(pts, fill=(150, 158, 175, 255), width=5)


def _star(d, cx, cy, r, col=(255, 196, 30)):
    pts = []
    for k_ in range(10):
        a = -math.pi / 2 + k_ * math.pi / 5; rr = r if k_ % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    d.polygon(pts, fill=col + (255,), outline=(200, 140, 0, 255))


def _robo2(d, cx, cy, r, a=255):
    """小さなロボ（AI）：3D と同じ形（青い丸い体・白い横長の目）"""
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(111, 155, 214, a), outline=NAVY + (a,), width=3)
    d.rounded_rectangle((cx - r * 0.5, cy - r * 0.32, cx + r * 0.5, cy - r * 0.12), radius=4, fill=(255, 255, 255, a))
    d.arc((cx - r * 0.35, cy - r * 0.05, cx + r * 0.35, cy + r * 0.45), 20, 160, fill=(255, 255, 255, a), width=4)   # にっこり


def _dash_rect(d, x0, y0, x1, y1, col, w=4, seg=12):
    for (a, b, c, e_) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        L = math.hypot(c - a, e_ - b); n = max(1, int(L / (seg * 2)))
        for q in range(n):
            u0, u1 = q / n, (q + 0.5) / n
            d.line((a + (c - a) * u0, b + (e_ - b) * u0, a + (c - a) * u1, b + (e_ - b) * u1), fill=col, width=w)


def bubble12_sprite(t, p):
    """12-02：語り手（画面の外・右上）の吹き出し「部屋を、きれいにしておいてね」。
    試しの絵：尻尾が下のまるロボを指し、まるロボが話しているように見えた → 尻尾は右上の画面の外（語り手）へ向け、右はしに付ける"""
    f = D.font(52); txt = "部屋を、きれいにしておいてね"; tw = f.getlength(txt)
    W_, H_ = int(tw + 130), 130; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    _bubble(d, 6, 24, W_ - 60, 124, tail=((W_ - 62, 44), (W_ - 2, 4), (W_ - 62, 84)))
    D.ctext(d, ((W_ - 54) / 2, 74), txt, f, NAVY)
    return im


def cmp4_sprite(t, p):
    """13-01・13-08c：左「言ったつもりの事」／右「伝わった事」。間に、言う時に赤い「≠」。kind＝room（部屋の絵）・ai（答えの紙）"""
    im, d = _panel(); f = D.font(46)
    def head(cx, txt, col):
        D.ctext(d, (cx, 42), txt, f, col)
    if t >= p["t_l"]:
        head(275, "言ったつもりの事", NAVY)
        if p["kind"] == "room": _mini_room(d, 105, 78, 340, 232, tidy=True)
        elif p["kind"] == "robot":
            _robo_pic(d, 270, 160, show=True); im.alpha_composite(check_sprite().resize((70, 70)), (330, 200))
        else: _check_paper(d, 170, 190, "ok"); D.ctext(d, (370, 190), "正しい答え", D.font(44), GREEN)
    if t >= p["t_r"]:
        head(825, "伝わった事", NAVY)
        if p["kind"] == "room": _mini_room(d, 655, 78, 340, 232, tidy=False)
        elif p["kind"] == "robot":
            _robo_pic(d, 830, 160, hide=True); im.alpha_composite(stars_sprite(3), (760, 82))
        else: _check_paper(d, 690, 190, "praise"); D.ctext(d, (910, 190), "ほめられる答え", D.font(44), RED)
    if t >= p["t_ne"]: _ne(d, 550, 190)
    return im


def wish_sprite(t, p):
    """13-03〜13-04：右に人の形。頭の横に大きな考えの雲（片づいた部屋の絵＝してほしい事の全部）。「言葉に」で口から小さな吹き出し「部屋を、きれいに」だけ。
    13-04「すてないで」：雲の中のゴミ箱に赤い ×、「元の場所へ」：本から棚への矢印（どちらも雲の中＝言わなかった事）。
    試しの絵：左の人から右の吹き出しへの線が、雲の絵を横切った → 人を右に、吹き出しを人の頭の上に"""
    im, d = _panel()
    _person(d, 960, 225, 180)
    _cloud(d, 360, 165, 470, 215)
    for k_, (x, y, r) in enumerate(((690, 190, 9), (760, 175, 12), (830, 165, 15))):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(244, 248, 255, 255), outline=NAVY + (255,), width=3)
    x0, y0, w, h = 205, 70, 320, 190
    _mini_room(d, x0, y0, w, h, tidy=True)
    if t >= p["t_x"]:
        bx, by = x0 + w * 0.86, y0 + h * 0.78 - 23
        d.line((bx - 26, by - 26, bx + 26, by + 26), fill=RED, width=9); d.line((bx + 26, by - 26, bx - 26, by + 26), fill=RED, width=9)
        _lab(d, 525, 292, "すてないで", 44, (255, 235, 235), RED)
    if t >= p["t_back"]:
        sx = x0 + w * 0.08; sy = y0 + h * 0.18
        d.rounded_rectangle((x0 + w * 0.42, y0 + h * 0.70, x0 + w * 0.42 + 30, y0 + h * 0.70 + 20), radius=4, fill=(62, 124, 177, 255))
        d.line((x0 + w * 0.42, y0 + h * 0.72, sx + w * 0.22, sy + h * 0.30), fill=ORANGE, width=7)
        _lab(d, 225, 292, "元の場所へ", 44, (255, 243, 220), (200, 110, 0))
    if t >= p["t_say"]:
        f = D.font(44); txt = "部屋を、きれいに"; tw = f.getlength(txt) + 46
        bx0 = P4W - 20 - tw; _bubble(d, bx0, 18, bx0 + tw, 96, tail=((930, 94), (948, 126), (970, 94)))
        D.ctext(d, (bx0 + tw / 2, 57), txt, f, NAVY)
    return im


def wait_sprite(t, p):
    """13-05：左の人の吹き出し「ちょっと待ってて」→ 右の人の頭の上に時計。「何分」で針がぐるぐる回り、「困った」で「？」"""
    im, d = _panel()
    _person(d, 130, 220, 190); _person(d, 900, 220, 190, col=(120, 128, 140))
    f = D.font(48); txt = "ちょっと待ってて"; tw = f.getlength(txt)
    _bubble(d, 210, 40, 210 + tw + 50, 130, tail=((214, 100), (175, 150), (214, 125)))
    D.ctext(d, (210 + (tw + 50) / 2, 85), txt, f, NAVY)
    cx, cy, r = 900, 70, 52
    if t >= p["t_clock"] - 0.6:
        d.ellipse((cx - r, cy - r + 10, cx + r, cy + r + 10), fill=(255, 253, 245, 255), outline=(224, 179, 60, 255), width=6)
        sp = 0.0 if t < p["t_clock"] else (t - p["t_clock"]) * 6.0
        a1 = -math.pi / 2 + sp; a2 = -math.pi / 2 + sp / 12
        d.line((cx, cy + 10, cx + math.cos(a1) * r * 0.8, cy + 10 + math.sin(a1) * r * 0.8), fill=NAVY, width=5)
        d.line((cx, cy + 10, cx + math.cos(a2) * r * 0.5, cy + 10 + math.sin(a2) * r * 0.5), fill=NAVY, width=7)
    if t >= p["t_q"]:
        D.ctext(d, (1010, 170), "？", D.font(90), D.ORANGE)
    return im


def ice_sprite(t, p):
    """13-06：水に浮かぶ氷山。水の上の小さな先＝吹き出し「部屋を、きれいに」（言った事）。「かくれて」で水の下の大きな部分が見え、中に言わなかった事の絵"""
    im, d = _panel()
    WL = 120
    d.rectangle((8, WL, P4W - 8, P4H - 8), fill=(120, 170, 220, 255))
    d.polygon([(470, WL), (540, 40), (610, WL)], fill=(240, 248, 255, 255), outline=NAVY)
    f = D.font(44); txt = "部屋を、きれいに"; tw = f.getlength(txt)
    _bubble(d, 640, 24, 640 + tw + 46, 100, tail=((644, 70), (585, 70), (644, 88)))
    D.ctext(d, (640 + (tw + 46) / 2, 62), txt, f, NAVY)
    u = 0.0 if t < p["t_rev"] else min(1.0, (t - p["t_rev"]) / 0.6)
    if u > 0:
        a = int(255 * u)
        d.polygon([(470, WL), (300, 200), (330, 300), (770, 300), (800, 200), (610, WL)], fill=(220, 236, 250, a), outline=NAVY + (a,))
        # 言わなかった事：ゴミ箱に ×（すてないで）・本 → 棚の矢印（元の場所へ）・時計（何分）
        bx, by = 400, 235; d.rectangle((bx - 24, by - 30, bx + 24, by + 30), fill=(94, 147, 201, a), outline=NAVY + (a,), width=3)
        d.line((bx - 28, by - 28, bx + 28, by + 28), fill=RED + (a,), width=8); d.line((bx + 28, by - 28, bx - 28, by + 28), fill=RED + (a,), width=8)
        d.rectangle((510, 200, 600, 280), outline=(150, 100, 60, a), width=5); d.line((510, 240, 600, 240), fill=(150, 100, 60, a), width=4)
        d.rectangle((470, 255, 490, 285), fill=(62, 124, 177, a)); d.line((490, 262, 520, 230), fill=ORANGE + (a,), width=6)
        d.ellipse((660, 200, 740, 280), fill=(255, 253, 245, a), outline=(224, 179, 60, a), width=5); d.line((700, 240, 700, 212), fill=NAVY + (a,), width=4); d.line((700, 240, 722, 240), fill=NAVY + (a,), width=4)
    return im


def ask_sprite(t, p):
    """13-06a〜13-07：左に人の形、右に AI の印。「言葉で」で、人から AI へ吹き出し「こうしてね」が飛ぶ。
    13-07：人の考えの雲（正しい答えの紙 ✓）と、AI が返した紙（ちがう答え）。「同じずれ」で間に赤い「≠」"""
    im, d = _panel()
    _person(d, 110, 215, 190)
    _robot_small(d, 990, 150, 62); _lab(d, 990, 262, "AI", 52, TEAL, WHITE)
    f = D.font(46); txt = "こうしてね"; tw = f.getlength(txt) + 46
    if t >= p["t_bub"] and t < p["t_ai2"]:
        u = min(1.0, (t - p["t_bub"]) / 0.9); x0 = 190 + (880 - tw - 190) * u * u * (3 - 2 * u)
        _bubble(d, x0, 120, x0 + tw, 200); D.ctext(d, (x0 + tw / 2, 160), txt, f, NAVY)
    if t >= p["t_ai2"]:
        _cloud(d, 330, 120, 260, 200); _check_paper(d, 330, 120, "ok"); d.ellipse((200, 205, 214, 219), fill=(244, 248, 255), outline=NAVY, width=3)
        _check_paper(d, 800, 165, "wavy")
        d.line((880, 165, 930, 160), fill=NAVY, width=5)
    if t >= p["t_ne"]: _ne(d, 565, 150)
    return im


def lie_sprite(t, p):
    """13-08：左上に筋書きの紙の印（冒頭と同じ紙）。小さなロボ（AI）が人に「◯」の紙を見せてにっこり。「うそ」で、うしろにかくした「×」の紙が点線で透けて見える"""
    im, d = _panel()
    sp = paper_sprite(e("03-03") + 0.3).resize((140, 105)); im.alpha_composite(sp, (14, 10))
    _person(d, 900, 210, 200)
    if t >= p["t_lie"]:
        a = min(1.0, (t - p["t_lie"]) / 0.4)
        _dash_rect(d, 340, 90, 470, 270, RED + (int(255 * a),), w=4)
        _check_paper(d, 405, 180, "x")
    _robo2(d, 470, 205, 92)
    _check_paper(d, 640, 170, "o")
    d.line((560, 220, 585, 205), fill=NAVY, width=6)
    return im


def reward_sprite(t, p):
    """13-08a：AI が答えの紙を出す → 人が花丸を付ける → 星（ごほうびの点）が AI へ飛ぶ。3 回くり返して、星が 1 つずつふえる（練習）"""
    im, d = _panel()
    _robot_small(d, 130, 160, 64); _lab(d, 130, 270, "AI", 52, TEAL, WHITE)
    _person(d, 960, 210, 200)
    ts = p["ts"]; n = sum(1 for x in ts if t >= x + 0.9)
    for k_ in range(n): _star(d, 250 + k_ * 56, 60, 24)
    for k_, x in enumerate(ts):
        if x <= t < x + 1.2:
            u = (t - x)
            if u < 0.4: _check_paper(d, 260 + 1300 * u, 180, "wavy")
            elif u < 0.75: _check_paper(d, 780, 180, "praise")
            else:
                v = (u - 0.75) / 0.45; _star(d, 780 + (250 + k_ * 56 - 780) * v, 140 + (60 - 140) * v, 24)
    return im


def two_sprite(t, p):
    """13-08b：左「正しい答え」（緑の ✓）、右「ほめられる答え」（花丸と星）。まん中の AI の印が「でも」で右へ動いて、右の紙を出す"""
    im, d = _panel(); f = D.font(44)
    _check_paper(d, 190, 165, "ok"); D.ctext(d, (190, 290), "正しい答え", f, GREEN)
    _check_paper(d, 910, 165, "praise"); D.ctext(d, (910, 290), "ほめられる答え", f, RED)
    u = 0.0 if t < p["t_move"] else min(1.0, (t - p["t_move"]) / 0.8); u = u * u * (3 - 2 * u)
    x = 550 + 150 * u   # 試しの絵：右の端まで動くと「ほめられる答え」の字に重なった → 紙の手前で止める
    _robot_small(d, x, 165, 60); _lab(d, x, 265, "AI", 48, TEAL, WHITE)
    if u >= 1.0: d.rounded_rectangle((835, 75, 985, 255), radius=14, outline=RED + (255,), width=6)
    return im


def hide_sprite(t, p):
    """13-09：左「失敗をかくし」で、小さなロボが「×」の紙をうしろへかくす。右「数字をごまかし」で、棒グラフの 1 本を、ロボが下から押し上げる（元の高さは点線）"""
    im, d = _panel()
    if t >= p["t_hide"]:
        u = min(1.0, (t - p["t_hide"]) / 0.7)
        if u < 1.0: _check_paper(d, 300 - 90 * u, 170, "x")
        _robo2(d, 260, 200, 86)
    if t >= p["t_num"]:
        bx0 = 640; base = 290
        hs = [90, 120, 70]
        u = min(1.0, (t - p["t_num"]) / 0.8)
        for k_, h in enumerate(hs):
            x = bx0 + k_ * 110; hh = h + (110 * u if k_ == 2 else 0)
            d.rectangle((x, base - hh, x + 70, base), fill=(240, 170, 120, 255) if k_ != 2 else (226, 120, 90, 255))
        _dash_rect(d, bx0 + 220, base - 70, bx0 + 290, base, NAVY, w=3, seg=8)
        d.line((bx0 - 20, base, bx0 + 330, base), fill=NAVY, width=5)
        _robo2(d, bx0 + 345, base - 40, 38)                                  # 試しの絵：ただの丸では何か分からなかった → 小さなロボ（目と口）と、上向きの矢印
        ax = bx0 + 255; ay = base - 70 - 110 * u
        d.line((ax, base - 20, ax, ay + 20), fill=RED, width=6); d.polygon([(ax, ay), (ax - 14, ay + 24), (ax + 14, ay + 24)], fill=RED)
    return im


def twins_sprite(t, p):
    """13-10〜13-11：「減っても」で「×」の紙の山が 5 枚 → 1 枚に。「本当に」で、同じ顔の小さなロボが 2 体。左はうしろに何もない（点線で中が見える）、
    「かくすのが」で右はうしろに「×」の紙（点線で見える）。13-11 で点線の透けが消え、2 体は同じに見える。下に人の形と「？」"""
    im, d = _panel()
    if t < p["t_twin"]:
        n = 5 if t < p["t_less"] else max(1, 5 - int((t - p["t_less"]) / 0.18))
        for k_ in range(n): _check_paper(d, 420 + k_ * 60, 170 - k_ * 6, "x")
        return im
    xr = p["t_xr"] <= t < p["t_off"]
    for cx in (330, 770):
        if t < p["t_off"]: _dash_rect(d, cx - 110, 60, cx + 110, 300, NAVY + (180,), w=3)
        if cx == 770 and xr: _check_paper(d, cx + 62, 165, "x")   # 試しの絵：体のうしろで見えなかった → 少し横へはみ出す
        _robo2(d, cx, 190, 92)
    if t >= p["t_q"]:
        _person(d, 550, 235, 150); D.ctext(d, (550, 85), "？", D.font(100), D.ORANGE)   # 表：下に人の形（外から見る人）と「？」
    return im


def say_sprite(text):
    """人の吹き出し（字あり）。尻尾は左下（人の頭）へ"""
    key_ = ("say", text)
    if key_ not in _cache:
        f = D.font(48); tw = f.getlength(text) + 50
        im = Image.new("RGBA", (int(tw) + 12, 132), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        _bubble(d, 6, 6, tw + 6, 92, tail=((40, 90), (18, 128), (78, 90))); D.ctext(d, (tw / 2 + 6, 49), text, f, NAVY)
        _cache[key_] = im
    return _cache[key_]


def stars_sprite(n, glow=0.0):
    W_ = max(1, n) * 54 + 10; im = Image.new("RGBA", (W_, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if glow > 0:
        from PIL import ImageFilter
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for k_ in range(n): gd.ellipse((10 + k_ * 54 - 4, 8, 10 + k_ * 54 + 50, 62), fill=(255, 220, 90, int(200 * glow)))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(7)))
    for k_ in range(n): _star(d, 32 + k_ * 54, 35, 24)
    return im


def check_sprite():
    im = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 86, 86), fill=(255, 255, 255, 235), outline=GREEN + (255,), width=5)
    d.line((24, 48, 40, 64), fill=GREEN, width=10); d.line((40, 64, 68, 28), fill=GREEN, width=10)
    return im


def burst_sprite(u):
    """v7 の点検：コップが割れても床に白い点があるだけで「割れた」と分からなかった → 割れた瞬間に、まわりへ飛ぶ線（0.5 秒で広がって消える）"""
    im = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im); al = int(255 * max(0.0, 1.0 - u))
    for k_ in range(8):
        an = math.radians(k_ * 45 + 22); r0 = 22 + 40 * u; r1 = r0 + 34
        d.line((100 + r0 * math.cos(an), 100 - r0 * math.sin(an), 100 + r1 * math.cos(an), 100 - r1 * math.sin(an)), fill=(255, 170, 40, al), width=8)
    return im


def xs_sprite(n):
    W_ = max(1, n) * 50 + 10; im = Image.new("RGBA", (W_, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k_ in range(n):
        x = 30 + k_ * 50; d.line((x - 16, 14, x + 16, 46), fill=RED, width=9); d.line((x + 16, 14, x - 16, 46), fill=RED, width=9)
    return im


def _robo_pic(d, cx, cy, s=1.0, hide=False, show=False):
    """13-08c の比べの絵：小さなロボ（右向き）と人。show＝かけらを前に出して見せる、hide＝かけらをうしろにかくす"""
    _person(d, cx + 120 * s, cy + 10 * s, 130 * s)
    _robo2(d, cx - 20 * s, cy + 30 * s, 46 * s)
    pc = (250, 250, 246, 255)
    if show:
        for k_ in range(3): d.polygon([(cx + 32 * s + k_ * 16 * s, cy + 70 * s), (cx + 44 * s + k_ * 16 * s, cy + 58 * s), (cx + 50 * s + k_ * 16 * s, cy + 72 * s)], fill=pc, outline=NAVY)
    if hide:
        for k_ in range(3): d.polygon([(cx - 120 * s + k_ * 16 * s, cy + 72 * s), (cx - 108 * s + k_ * 16 * s, cy + 60 * s), (cx - 102 * s + k_ * 16 * s, cy + 74 * s)], fill=pc, outline=NAVY)
        _dash_rect(d, cx - 130 * s, cy + 48 * s, cx - 64 * s, cy + 84 * s, RED, w=3, seg=6)


P4KIND.update(bubble12=bubble12_sprite, cmp4=cmp4_sprite, wish=wish_sprite, wait=wait_sprite, ice=ice_sprite, ask=ask_sprite, lie=lie_sprite,
              reward=reward_sprite, two=two_sprite, hide=hide_sprite, twins=twins_sprite)


def _think_rows(d, x0, y0, n, blur_u, t, wmax=420):
    """吹き出しの中の行：読める行（紺の線）→ にじんだ光の模様（色の点の波）。blur_u：上から順ににじむ割合（0〜1）"""
    ws = (400, 330, 380, 260, 360)
    for j in range(n):
        y_ = y0 + j * 34; wj = min(wmax, ws[j % 5])
        bj = min(1.0, max(0.0, blur_u * 1.6 - j * 0.15))
        if bj < 0.5: d.rounded_rectangle((x0, y_, x0 + wj, y_ + 12), radius=5, fill=NAVY + (int(255 * (1 - bj * 2)),))
        if bj > 0:
            for q in range(int(wj / 14)):
                xx = x0 + q * 14; yy = y_ + 6 + 7 * math.sin(q * 0.9 + j * 1.7 + t * 4.0)
                col = ((33, 193, 179), (169, 139, 255), (255, 150, 200))[(q + j) % 3]
                rr = 4 + 2 * math.sin(q * 1.3 + t * 3.0)
                d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=col + (int(255 * min(1.0, bj * 1.4)),))


def think_sprite(t, p):
    """11-06a〜11-07：左に AI（青い丸）。吹き出しに考えた道すじの行が 1 本ずつ出る（字は線）。右に人の形が出て、読んで、うなずく。
    11-07「だんだん」で、行が上から順に、にじんだ光の模様に変わる。「読めなく」で人の横に「？」"""
    W_, H_ = 1040, 330; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    _robot_small(d, 110, 140, 58)
    _lab(d, 110, 245, "AI", 56, TEAL, WHITE)   # 0.85 倍で貼るので 52（→ 44）
    d.rounded_rectangle((210, 40, 700, 290), radius=24, fill=(240, 246, 252, 255), outline=NAVY + (255,), width=4)
    d.polygon([(212, 160), (180, 178), (212, 192)], fill=NAVY); d.polygon([(216, 164), (190, 178), (216, 188)], fill=(240, 246, 252, 255))
    n = 0 if t < p["t_rows"] else min(6, 1 + int((t - p["t_rows"]) / 0.45))
    bu = 0.0 if t < p["t_blur"] else min(1.0, (t - p["t_blur"]) / 2.6)
    _think_rows(d, 240, 68, n, bu, t)
    if t >= p["t_person"]:
        nod = 0.0
        if t >= p["t_nod"]:
            v = (t - p["t_nod"]); nod = 10 * math.sin(v * 9.0) if v < 1.4 else 0.0
        _person(d, 880, 175 + max(0.0, nod), 190)
        if p["t_read"] <= t < p["t_blur"]:
            for q in range(5): d.ellipse((790 - q * 18 - 4, 120 - 4, 790 - q * 18 + 4, 120 + 4), fill=(120, 130, 150, 255))   # 見ている（点の線）
        if t >= p["t_q"]:
            f = D.font(80); D.ctext(d, (970, 80), "？", f, D.ORANGE)
    return im


def signal_sprite(t, p):
    """11-08〜11-09：AI が 2 体。「考えの言葉」で、にじんだ模様の小さな吹き出しが 2 体の間を行き来する。「合図」で、行き来する物が点と線（・ー）に替わる。
    「外の人」で右はしに人の形が出て、「何のこと」で「？」"""
    W_, H_ = 1040, 330; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    xa, xb = 120, 640
    _robot_small(d, xa, 140, 58); _lab(d, xa, 245, "AI", 56, TEAL, WHITE)
    if t >= p["t_b"]: _robot_small(d, xb, 140, 58); _lab(d, xb, 245, "AI", 56, TEAL, WHITE)
    if t >= p["t_x"]:
        # 1 つずつ、2 体の間を行き来する（試し：2 つが同じ所で重なった）
        v = (t - p["t_x"]) * 0.55; ph = v % 1.0; right = int(v) % 2 == 0
        x_ = (xa + 175) + (xb - xa - 350) * (ph if right else 1 - ph); y_ = 130 - 40 * math.sin(ph * math.pi)
        if t < p["t_sig"]:
            d.rounded_rectangle((x_ - 85, y_ - 36, x_ + 85, y_ + 36), radius=18, fill=(240, 246, 252, 255), outline=NAVY + (255,), width=4)
            for q in range(9):
                xx = x_ - 66 + q * 16.5; yy = y_ + 8 * math.sin(q * 1.1 + t * 5)
                col = ((33, 193, 179), (169, 139, 255), (255, 150, 200))[q % 3]; d.ellipse((xx - 6, yy - 6, xx + 6, yy + 6), fill=col)
        else:
            code = [0, 1, 0, 0, 1] if right else [1, 0, 1, 1, 0]
            xx = x_ - 85
            for c_ in code:
                if c_: d.rounded_rectangle((xx, y_ - 8, xx + 34, y_ + 8), radius=7, fill=NAVY); xx += 42
                else: d.ellipse((xx, y_ - 9, xx + 18, y_ + 9), fill=NAVY); xx += 28
    if t >= p["t_out"]:
        _person(d, 900, 175, 190)
        if t >= p["t_q"]:
            f = D.font(80); D.ctext(d, (985, 80), "？", f, D.ORANGE)
    return im


def chat_draw(base, t, where):
    """01-01：スマホの画面に、右上に質問の吹き出し（右寄せ・白）、そのあと下に答えの吹き出し（左寄せ・青）
    v1 のコメント「吹き出しの向き逆」→ v2 で質問＝左上・答え＝右下にしたら、再修正「上下逆にして」→ 質問で聞いて「右上が質問で、そのあと（下）が AI の答え」（2026-12-06 ユーザー）"""
    q = where("phone_scr", t)
    if q is None: return
    d = ImageDraw.Draw(base); cx, cy = q
    def bub(x0, y0, w_, h_, fill, n, line):
        if w_ < 30: return                       # 出始めの小さい間は描かない（組み立て：左右が逆になって止まった）
        d.rounded_rectangle((x0, y0, x0 + w_, y0 + h_), radius=20, fill=fill)
        for j in range(n):
            x1 = x0 + w_ - 18 - (30 if j == n - 1 else 0)
            if x1 > x0 + 22: d.rounded_rectangle((x0 + 16, y0 + 12 + j * 16, x1, y0 + 20 + j * 16), radius=4, fill=line)
    if t >= PL.T_Q:
        k, _ = _pop(t, PL.T_Q, 1e9); w_ = 130 * k
        bub(cx + 110 - w_, cy - 140, w_, 50, (255, 255, 255, 250), 2, (120, 130, 150, 255))    # 右上：質問（右寄せ・右のはしから左へのびる）
    if t >= PL.T_A:
        k, _ = _pop(t, PL.T_A, 1e9); w_ = 150 * k   # v3：190 では右のはしが質問とほぼそろい、左寄せに見えなかった
        bub(cx - 85, cy - 70, w_, 80, (111, 155, 214, 255), 3, (255, 255, 255, 255))           # その下：AI の答え（左寄せ・左のはしから右へのびる）


def chain_sprite(t, p):
    """01-04〜01-05（v1 のコメント「ここ分かりにくい」）：「AI → 次のAI → その次のAI → ？」を矢印でつなぎ、言う順に 1 体ずつ出して光らせる。
    光るのは、いま言っている 1 体だけ（前の体は出したまま）。最後の「？」は 01-05「何が起きる」で"""
    W_, H_ = 1180, 250; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=28, fill=(255, 255, 255, 235), outline=NAVY + (255,), width=5)
    xs = [150, 450, 750, 1040]; labs = ["AI", "次のAI", "その次のAI", ""]
    ts = p["ts"]; cur = max([i for i, x in enumerate(ts) if t >= x - 0.05] or [0])
    from PIL import ImageFilter
    for i, (x, lab) in enumerate(zip(xs, labs)):
        if t < ts[i] - 0.05: break
        u = min(1.0, (t - ts[i] + 0.05) / 0.3); kk = D.ease_out_back(u) if u < 1 else 1.0
        if i > 0:                                               # 前の体からの矢印
            x0_, x1_ = xs[i - 1] + 70, x - 70
            xe = x0_ + (x1_ - x0_) * min(1.0, u * 1.5)
            d.line((x0_, 100, xe - 14, 100), fill=NAVY, width=10); d.polygon([(xe + 8, 100), (xe - 18, 84), (xe - 18, 116)], fill=NAVY)
        if i == cur:                                            # いま言っている体を光らせる
            g = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.ellipse((x - 78, 22, x + 78, 178), fill=(255, 214, 72, 230)); g = g.filter(ImageFilter.GaussianBlur(12)); im.alpha_composite(g); d = ImageDraw.Draw(im)
        r_ = 50 * kk
        if lab: _robot_small(d, x, 100, r_)
        else:
            f_ = D.font(int(96 * kk) + 1); D.ctext(d, (x, 100), "？", f_, D.ORANGE)
        if lab and u > 0.5:
            f2 = D.font(52); D.ctext(d, (x, 207), lab, f2, NAVY)   # 0.85 倍で貼るので 52 → 44（決まりの 44 以上）
    return im


def compare_sprite(t, p):
    """08-05a〜08-06（v1 のコメント「分かりにくい」）：左「前」＝人が机で手を動かして作業／右「いま」＝料理長の帽子の人が指をさし、ロボたちが作業。
    右は「AI のほうが」で出し、帽子は「料理長」で付く"""
    W_, H_ = 1040, 340; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def box(px, lab, col, fg):
        d.rounded_rectangle((px, 8, px + 500, H_ - 8), radius=26, fill=(255, 255, 255, 240), outline=NAVY + (255,), width=5)
        sp, _o = tag_sprite(lab, 44, col, fg); im.alpha_composite(sp, (int(px + 250 - sp.width / 2), 20))
    # 左：前（人が自分で手を動かす。紙の山を 1 枚ずつゆっくり片づける）
    box(10, "前", LGREY, NAVY)
    _person(d, 130, 220, 170)
    d.rounded_rectangle((190, 250, 440, 276), radius=6, fill=(140, 106, 78))
    n_l = 6 - min(4, int(max(0.0, t - p["t0"]) / 1.6))
    for j in range(n_l): d.rectangle((300, 236 - j * 9, 380, 244 - j * 9), fill=(250, 250, 245), outline=NAVY)
    sw = math.sin((t - p["t0"]) * 5.0) * 10
    d.line((165, 200, 290 + sw, 232), fill=(143, 149, 158), width=14)                    # 手（紙へ動く）
    if t < p["t_now"]: return im
    # 右：いま（人は指をさすだけ。ロボたちが速く紙を運ぶ）
    u = min(1.0, (t - p["t_now"]) / 0.3)
    box(530, "いま", TEAL, WHITE)
    _person(d, 640, 220, 170)
    d.line((672, 175, 760, 140), fill=(143, 149, 158), width=14); d.polygon([(780, 132), (756, 128), (764, 150)], fill=(143, 149, 158))   # 指をさす腕
    if t >= p["t_hat"]:
        for cx_ in (622, 640, 658): d.ellipse((cx_ - 20, 100, cx_ + 20, 140), fill=(255, 255, 255), outline=NAVY, width=3)
        d.rounded_rectangle((614, 126, 666, 152), radius=5, fill=(255, 255, 255), outline=NAVY, width=3)
    tt = (t - p["t_now"]) * 1.6
    for j in range(3):
        ph = (tt + j / 3.0) % 1.0
        x_ = 790 + 150 * ph if ph < 0.5 else 790 + 150 * (1 - ph)
        y_ = 160 + j * 55
        _robot_small(d, x_, y_, 26)
        if ph < 0.5: d.rectangle((x_ - 18, y_ - 44, x_ + 18, y_ - 30), fill=(250, 250, 245), outline=NAVY)   # 頭にのせた紙
    if u < 1.0:
        al = im.getchannel("A"); m_ = Image.new("L", im.size, 255); ImageDraw.Draw(m_).rectangle((530, 0, W_, H_), fill=int(255 * u))
        from PIL import ImageChops
        im.putalpha(ImageChops.multiply(al, m_))
    return im


# ---------------------------------------------------------------- 描く
# ======================================================================== 5章（S15〜S17）の 2D
import dom_icons as DI
DOM_GT = {i_: t_ for i_, t_ in PL.DOM_GLOW}


def dom_badge(kind, glow=0.0):
    key = ("dombadge", kind, glow)
    if key not in _cache: _cache[key] = DI.badge(kind, 66, glow)
    return _cache[key]


def quote_sprite(text):
    """引用の札：白い地に、左に人の形の印（顔なし）、右に言葉（2 行まで）"""
    key = ("quote", text)
    if key in _cache: return _cache[key]
    lines = text.split("\n"); f = D.font(44)
    tw = max(f.getlength(x) for x in lines); W_ = int(tw + 150); H_ = 40 + 58 * len(lines) + 10
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=24, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    _person(d, 60, H_ / 2 + 4, min(96, H_ - 40), col=(120, 128, 140))
    for j, x in enumerate(lines):
        y = H_ / 2 + (j - (len(lines) - 1) / 2) * 58
        D.ctext(d, (120 + tw / 2, y), x, f, NAVY)
    _cache[key] = im
    return im


def _icon_card(d, cx, cy, kind, col, dx=0):
    """予定の札（字なし）：bus・hotel・food"""
    x0, y0 = cx - 62 + dx, cy - 52
    d.rounded_rectangle((x0, y0, x0 + 124, y0 + 104), radius=16, fill=(255, 255, 255, 255), outline=col + (255,), width=5)
    c = (cx + dx, cy)
    if kind == "bus":
        d.rounded_rectangle((c[0] - 40, c[1] - 30, c[0] + 40, c[1] + 22), radius=10, fill=(60, 150, 210)); d.rectangle((c[0] - 32, c[1] - 22, c[0] + 32, c[1] - 4), fill=(220, 240, 255))
        for x in (-24, 24): d.ellipse((c[0] + x - 9, c[1] + 16, c[0] + x + 9, c[1] + 34), fill=NAVY)
    elif kind == "hotel":
        d.polygon([(c[0] - 40, c[1] - 6), (c[0], c[1] - 40), (c[0] + 40, c[1] - 6)], fill=(214, 96, 70)); d.rectangle((c[0] - 32, c[1] - 6, c[0] + 32, c[1] + 34), fill=(240, 214, 160))
        d.rectangle((c[0] - 8, c[1] + 12, c[0] + 8, c[1] + 34), fill=NAVY)
    elif kind == "food":
        d.ellipse((c[0] - 40, c[1] - 6, c[0] + 40, c[1] + 30), fill=(240, 240, 240), outline=NAVY, width=3); d.ellipse((c[0] - 26, c[1] - 30, c[0] + 26, c[1] + 10), fill=(250, 250, 250), outline=NAVY, width=3)
        d.line((c[0] + 44, c[1] - 30, c[0] + 44, c[1] + 30), fill=NAVY, width=4)


def trip_sprite(t, p):
    """17-07：乗りかえの電車が 1 本おくれる（時計の針が進み、赤い「＋」）→ あとの予定の札（バス・宿・ごはん）が、順に右へずれる"""
    W_, H_ = 1120, 300; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    late = t >= p["t_late"]; ul = min(1.0, max(0.0, (t - p["t_late"]) / 0.6))
    # 電車（左）と時計
    tx = 70 + 40 * ul
    d.rounded_rectangle((tx, 120, tx + 170, 200), radius=18, fill=(230, 120, 52)); d.rectangle((tx + 20, 135, tx + 150, 165), fill=(220, 240, 255))
    for x in (30, 140): d.ellipse((tx + x - 12, 192, tx + x + 12, 216), fill=NAVY)
    d.line((60, 222, 300, 222), fill=NAVY, width=5)
    cx_, cy_ = 150, 70; d.ellipse((cx_ - 38, cy_ - 38, cx_ + 38, cy_ + 38), fill=(255, 255, 255), outline=NAVY, width=5)
    import math as _mm
    a_ = -_mm.pi / 2 + (2 * _mm.pi * 0.25 * ul)
    d.line((cx_, cy_, cx_ + 28 * _mm.cos(a_), cy_ + 28 * _mm.sin(a_)), fill=NAVY, width=5); d.line((cx_, cy_, cx_, cy_ - 22), fill=NAVY, width=6)
    if late:
        f = D.font(44); D.ctext(d, (cx_ + 66, cy_ - 6), "＋", f, (226, 76, 66))
    # 予定の札（右）：おくれると、順に右へずれる（ずれた分は赤い矢印）
    xs = [440, 640, 840]
    for j, kd in enumerate(("bus", "hotel", "food")):
        u = min(1.0, max(0.0, (t - p["t_shift"] - 0.35 * j) / 0.35)); dx = int(80 * (u * u * (3 - 2 * u)))
        if dx > 4:
            d.line((xs[j] - 50, 250, xs[j] - 50 + dx, 250), fill=(226, 76, 66), width=6)
            d.polygon([(xs[j] - 50 + dx + 14, 250), (xs[j] - 50 + dx, 240), (xs[j] - 50 + dx, 260)], fill=(226, 76, 66))
        _icon_card(d, xs[j], 150, kd, NAVY, dx)
    d.line((340, 150, 380, 150), fill=NAVY, width=6); d.polygon([(392, 150), (378, 140), (378, 160)], fill=NAVY)
    return im


def smooth_sprite(t, p):
    """17-10a：左「なめらか」＝まっすぐなすべり台を玉がすっと進む／右「つまずき」＝石がごろごろの坂で玉が止まる"""
    W_, H_ = 1000, 300; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    d.line((W_ / 2, 30, W_ / 2, H_ - 30), fill=(200, 205, 215), width=4)
    f = D.font(44)
    D.ctext(d, (250, 50), "なめらか", f, NAVY)
    # 左：まっすぐな坂（左上 → 右下）
    x0, y0, x1, y1 = 60, 110, 440, 250
    d.line((x0, y0, x1, y1), fill=(52, 130, 200), width=12)
    u = ((t - p["t0"]) / 1.6) % 1.0; bx = x0 + (x1 - x0) * u; by = y0 + (y1 - y0) * u - 20
    d.ellipse((bx - 16, by - 16, bx + 16, by + 16), fill=(232, 120, 52))
    if t >= p["t_bump"]:
        D.ctext(d, (750, 50), "つまずき", f, (226, 76, 66))
        X0, Y0, X1, Y1 = 560, 110, 940, 250
        d.line((X0, Y0, X1, Y1), fill=(120, 110, 100), width=12)
        for k_ in range(4):
            r_ = 16 + 4 * (k_ % 2); px = X0 + (X1 - X0) * (0.25 + 0.2 * k_); py = Y0 + (Y1 - Y0) * (0.25 + 0.2 * k_) - r_ + 4
            d.ellipse((px - r_, py - r_, px + r_, py + r_), fill=(150, 140, 128), outline=NAVY, width=3)
        u2 = min(1.0, (t - p["t_bump"]) / 0.7); px = X0 + (X1 - X0) * 0.18 * u2; py = Y0 + (Y1 - Y0) * 0.18 * u2 - 20
        d.ellipse((px - 16, py - 16, px + 16, py + 16), fill=(232, 120, 52))
    return im



# ======================================================================== 6章 S18〜S19 の 2D（絵コンテ_v2.md の 6章の表）
BLUE = (63, 127, 224); GREY6 = (130, 138, 150); RED6 = (226, 76, 66)


def _ease(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def sticky18_sprite(t, p):
    """18-05〜18-07：あとから書き足した付せん。18-05 は大きくなるだけ（字はぼかしのまま）。18-06 で言う時刻に 1 行ずつ字が読めるようになる（答えを先に出さない）。
    18-07 で「いちばんありそう」と「真ん中」に下線、間に「≠」"""
    from PIL import ImageFilter
    W_, H_ = 760, 300
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(10, 14), (W_ - 14, 4), (W_ - 6, H_ - 16), (18, H_ - 6)], fill=(255, 226, 110, 255), outline=(200, 160, 40, 255))
    f = D.font(52)
    rows = [("2027年＝いちばんありそう", ORANGE, p["t1"], (180, 520)), ("真ん中は、少し先", NAVY, p["t2"], (0, 0))]
    for j, (tx, col, tt, _) in enumerate(rows):
        y = 100 + j * 100; cx_ = W_ / 2 - (0 if j == 0 else 80)
        u = _ease((t - tt) / 0.5) if t >= tt else 0.0
        if u < 1.0:   # 字の代わりのぼかした線（言うまで読めない）
            bar = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
            ImageDraw.Draw(bar).rounded_rectangle((70, y - 18, W_ - 90 - j * 160, y + 18), radius=14, fill=(150, 130, 70, int(150 * (1 - u))))
            im.alpha_composite(bar)
        if u > 0:
            lay = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); D.ctext(ImageDraw.Draw(lay), (cx_, y), tx, f, col)
            r = 10 * (1 - u)
            if r > 0.3: lay = lay.filter(ImageFilter.GaussianBlur(r))
            if u < 1.0:
                al = lay.getchannel("A").point(lambda v_: int(v_ * u)); lay.putalpha(al)
            im.alpha_composite(lay)
    if t >= p["t_ne"]: _ne(d, 550, 190)
    return im


def wish_sprite(t, p):
    """13-03〜13-04：右に人の形。頭の横に大きな考えの雲（片づいた部屋の絵＝してほしい事の全部）。「言葉に」で口から小さな吹き出し「部屋を、きれいに」だけ。
    13-04「すてないで」：雲の中のゴミ箱に赤い ×、「元の場所へ」：本から棚への矢印（どちらも雲の中＝言わなかった事）。
    試しの絵：左の人から右の吹き出しへの線が、雲の絵を横切った → 人を右に、吹き出しを人の頭の上に"""
    im, d = _panel()
    _person(d, 960, 225, 180)
    _cloud(d, 360, 165, 470, 215)
    for k_, (x, y, r) in enumerate(((690, 190, 9), (760, 175, 12), (830, 165, 15))):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(244, 248, 255, 255), outline=NAVY + (255,), width=3)
    x0, y0, w, h = 205, 70, 320, 190
    _mini_room(d, x0, y0, w, h, tidy=True)
    if t >= p["t_x"]:
        bx, by = x0 + w * 0.86, y0 + h * 0.78 - 23
        d.line((bx - 26, by - 26, bx + 26, by + 26), fill=RED, width=9); d.line((bx + 26, by - 26, bx - 26, by + 26), fill=RED, width=9)
        _lab(d, 525, 292, "すてないで", 44, (255, 235, 235), RED)
    if t >= p["t_back"]:
        sx = x0 + w * 0.08; sy = y0 + h * 0.18
        d.rounded_rectangle((x0 + w * 0.42, y0 + h * 0.70, x0 + w * 0.42 + 30, y0 + h * 0.70 + 20), radius=4, fill=(62, 124, 177, 255))
        d.line((x0 + w * 0.42, y0 + h * 0.72, sx + w * 0.22, sy + h * 0.30), fill=ORANGE, width=7)
        _lab(d, 225, 292, "元の場所へ", 44, (255, 243, 220), (200, 110, 0))
    if t >= p["t_say"]:
        f = D.font(44); txt = "部屋を、きれいに"; tw = f.getlength(txt) + 46
        bx0 = P4W - 20 - tw; _bubble(d, bx0, 18, bx0 + tw, 96, tail=((930, 94), (948, 126), (970, 94)))
        D.ctext(d, (bx0 + tw / 2, 57), txt, f, NAVY)
    return im


def wait_sprite(t, p):
    """13-05：左の人の吹き出し「ちょっと待ってて」→ 右の人の頭の上に時計。「何分」で針がぐるぐる回り、「困った」で「？」"""
    im, d = _panel()
    _person(d, 130, 220, 190); _person(d, 900, 220, 190, col=(120, 128, 140))
    f = D.font(48); txt = "ちょっと待ってて"; tw = f.getlength(txt)
    _bubble(d, 210, 40, 210 + tw + 50, 130, tail=((214, 100), (175, 150), (214, 125)))
    D.ctext(d, (210 + (tw + 50) / 2, 85), txt, f, NAVY)
    cx, cy, r = 900, 70, 52
    if t >= p["t_clock"] - 0.6:
        d.ellipse((cx - r, cy - r + 10, cx + r, cy + r + 10), fill=(255, 253, 245, 255), outline=(224, 179, 60, 255), width=6)
        sp = 0.0 if t < p["t_clock"] else (t - p["t_clock"]) * 6.0
        a1 = -math.pi / 2 + sp; a2 = -math.pi / 2 + sp / 12
        d.line((cx, cy + 10, cx + math.cos(a1) * r * 0.8, cy + 10 + math.sin(a1) * r * 0.8), fill=NAVY, width=5)
        d.line((cx, cy + 10, cx + math.cos(a2) * r * 0.5, cy + 10 + math.sin(a2) * r * 0.5), fill=NAVY, width=7)
    if t >= p["t_q"]:
        D.ctext(d, (1010, 170), "？", D.font(90), D.ORANGE)
    return im


def ice_sprite(t, p):
    """13-06：水に浮かぶ氷山。水の上の小さな先＝吹き出し「部屋を、きれいに」（言った事）。「かくれて」で水の下の大きな部分が見え、中に言わなかった事の絵"""
    im, d = _panel()
    WL = 120
    d.rectangle((8, WL, P4W - 8, P4H - 8), fill=(120, 170, 220, 255))
    d.polygon([(470, WL), (540, 40), (610, WL)], fill=(240, 248, 255, 255), outline=NAVY)
    f = D.font(44); txt = "部屋を、きれいに"; tw = f.getlength(txt)
    _bubble(d, 640, 24, 640 + tw + 46, 100, tail=((644, 70), (585, 70), (644, 88)))
    D.ctext(d, (640 + (tw + 46) / 2, 62), txt, f, NAVY)
    u = 0.0 if t < p["t_rev"] else min(1.0, (t - p["t_rev"]) / 0.6)
    if u > 0:
        a = int(255 * u)
        d.polygon([(470, WL), (300, 200), (330, 300), (770, 300), (800, 200), (610, WL)], fill=(220, 236, 250, a), outline=NAVY + (a,))
        # 言わなかった事：ゴミ箱に ×（すてないで）・本 → 棚の矢印（元の場所へ）・時計（何分）
        bx, by = 400, 235; d.rectangle((bx - 24, by - 30, bx + 24, by + 30), fill=(94, 147, 201, a), outline=NAVY + (a,), width=3)
        d.line((bx - 28, by - 28, bx + 28, by + 28), fill=RED + (a,), width=8); d.line((bx + 28, by - 28, bx - 28, by + 28), fill=RED + (a,), width=8)
        d.rectangle((510, 200, 600, 280), outline=(150, 100, 60, a), width=5); d.line((510, 240, 600, 240), fill=(150, 100, 60, a), width=4)
        d.rectangle((470, 255, 490, 285), fill=(62, 124, 177, a)); d.line((490, 262, 520, 230), fill=ORANGE + (a,), width=6)
        d.ellipse((660, 200, 740, 280), fill=(255, 253, 245, a), outline=(224, 179, 60, a), width=5); d.line((700, 240, 700, 212), fill=NAVY + (a,), width=4); d.line((700, 240, 722, 240), fill=NAVY + (a,), width=4)
    return im


def ask_sprite(t, p):
    """13-06a〜13-07：左に人の形、右に AI の印。「言葉で」で、人から AI へ吹き出し「こうしてね」が飛ぶ。
    13-07：人の考えの雲（正しい答えの紙 ✓）と、AI が返した紙（ちがう答え）。「同じずれ」で間に赤い「≠」"""
    im, d = _panel()
    _person(d, 110, 215, 190)
    _robot_small(d, 990, 150, 62); _lab(d, 990, 262, "AI", 52, TEAL, WHITE)
    f = D.font(46); txt = "こうしてね"; tw = f.getlength(txt) + 46
    if t >= p["t_bub"] and t < p["t_ai2"]:
        u = min(1.0, (t - p["t_bub"]) / 0.9); x0 = 190 + (880 - tw - 190) * u * u * (3 - 2 * u)
        _bubble(d, x0, 120, x0 + tw, 200); D.ctext(d, (x0 + tw / 2, 160), txt, f, NAVY)
    if t >= p["t_ai2"]:
        _cloud(d, 330, 120, 260, 200); _check_paper(d, 330, 120, "ok"); d.ellipse((200, 205, 214, 219), fill=(244, 248, 255), outline=NAVY, width=3)
        _check_paper(d, 800, 165, "wavy")
        d.line((880, 165, 930, 160), fill=NAVY, width=5)
    if t >= p["t_ne"]: _ne(d, 565, 150)
    return im


def lie_sprite(t, p):
    """13-08：左上に筋書きの紙の印（冒頭と同じ紙）。小さなロボ（AI）が人に「◯」の紙を見せてにっこり。「うそ」で、うしろにかくした「×」の紙が点線で透けて見える"""
    im, d = _panel()
    sp = paper_sprite(e("03-03") + 0.3).resize((140, 105)); im.alpha_composite(sp, (14, 10))
    _person(d, 900, 210, 200)
    if t >= p["t_lie"]:
        a = min(1.0, (t - p["t_lie"]) / 0.4)
        _dash_rect(d, 340, 90, 470, 270, RED + (int(255 * a),), w=4)
        _check_paper(d, 405, 180, "x")
    _robo2(d, 470, 205, 92)
    _check_paper(d, 640, 170, "o")
    d.line((560, 220, 585, 205), fill=NAVY, width=6)
    return im


def reward_sprite(t, p):
    """13-08a：AI が答えの紙を出す → 人が花丸を付ける → 星（ごほうびの点）が AI へ飛ぶ。3 回くり返して、星が 1 つずつふえる（練習）"""
    im, d = _panel()
    _robot_small(d, 130, 160, 64); _lab(d, 130, 270, "AI", 52, TEAL, WHITE)
    _person(d, 960, 210, 200)
    ts = p["ts"]; n = sum(1 for x in ts if t >= x + 0.9)
    for k_ in range(n): _star(d, 250 + k_ * 56, 60, 24)
    for k_, x in enumerate(ts):
        if x <= t < x + 1.2:
            u = (t - x)
            if u < 0.4: _check_paper(d, 260 + 1300 * u, 180, "wavy")
            elif u < 0.75: _check_paper(d, 780, 180, "praise")
            else:
                v = (u - 0.75) / 0.45; _star(d, 780 + (250 + k_ * 56 - 780) * v, 140 + (60 - 140) * v, 24)
    return im


def two_sprite(t, p):
    """13-08b：左「正しい答え」（緑の ✓）、右「ほめられる答え」（花丸と星）。まん中の AI の印が「でも」で右へ動いて、右の紙を出す"""
    im, d = _panel(); f = D.font(44)
    _check_paper(d, 190, 165, "ok"); D.ctext(d, (190, 290), "正しい答え", f, GREEN)
    _check_paper(d, 910, 165, "praise"); D.ctext(d, (910, 290), "ほめられる答え", f, RED)
    u = 0.0 if t < p["t_move"] else min(1.0, (t - p["t_move"]) / 0.8); u = u * u * (3 - 2 * u)
    x = 550 + 150 * u   # 試しの絵：右の端まで動くと「ほめられる答え」の字に重なった → 紙の手前で止める
    _robot_small(d, x, 165, 60); _lab(d, x, 265, "AI", 48, TEAL, WHITE)
    if u >= 1.0: d.rounded_rectangle((835, 75, 985, 255), radius=14, outline=RED + (255,), width=6)
    return im


def hide_sprite(t, p):
    """13-09：左「失敗をかくし」で、小さなロボが「×」の紙をうしろへかくす。右「数字をごまかし」で、棒グラフの 1 本を、ロボが下から押し上げる（元の高さは点線）"""
    im, d = _panel()
    if t >= p["t_hide"]:
        u = min(1.0, (t - p["t_hide"]) / 0.7)
        if u < 1.0: _check_paper(d, 300 - 90 * u, 170, "x")
        _robo2(d, 260, 200, 86)
    if t >= p["t_num"]:
        bx0 = 640; base = 290
        hs = [90, 120, 70]
        u = min(1.0, (t - p["t_num"]) / 0.8)
        for k_, h in enumerate(hs):
            x = bx0 + k_ * 110; hh = h + (110 * u if k_ == 2 else 0)
            d.rectangle((x, base - hh, x + 70, base), fill=(240, 170, 120, 255) if k_ != 2 else (226, 120, 90, 255))
        _dash_rect(d, bx0 + 220, base - 70, bx0 + 290, base, NAVY, w=3, seg=8)
        d.line((bx0 - 20, base, bx0 + 330, base), fill=NAVY, width=5)
        _robo2(d, bx0 + 345, base - 40, 38)                                  # 試しの絵：ただの丸では何か分からなかった → 小さなロボ（目と口）と、上向きの矢印
        ax = bx0 + 255; ay = base - 70 - 110 * u
        d.line((ax, base - 20, ax, ay + 20), fill=RED, width=6); d.polygon([(ax, ay), (ax - 14, ay + 24), (ax + 14, ay + 24)], fill=RED)
    return im


def twins_sprite(t, p):
    """13-10〜13-11：「減っても」で「×」の紙の山が 5 枚 → 1 枚に。「本当に」で、同じ顔の小さなロボが 2 体。左はうしろに何もない（点線で中が見える）、
    「かくすのが」で右はうしろに「×」の紙（点線で見える）。13-11 で点線の透けが消え、2 体は同じに見える。下に人の形と「？」"""
    im, d = _panel()
    if t < p["t_twin"]:
        n = 5 if t < p["t_less"] else max(1, 5 - int((t - p["t_less"]) / 0.18))
        for k_ in range(n): _check_paper(d, 420 + k_ * 60, 170 - k_ * 6, "x")
        return im
    xr = p["t_xr"] <= t < p["t_off"]
    for cx in (330, 770):
        if t < p["t_off"]: _dash_rect(d, cx - 110, 60, cx + 110, 300, NAVY + (180,), w=3)
        if cx == 770 and xr: _check_paper(d, cx + 62, 165, "x")   # 試しの絵：体のうしろで見えなかった → 少し横へはみ出す
        _robo2(d, cx, 190, 92)
    if t >= p["t_q"]:
        _person(d, 550, 235, 150); D.ctext(d, (550, 85), "？", D.font(100), D.ORANGE)   # 表：下に人の形（外から見る人）と「？」
    return im


def say_sprite(text):
    """人の吹き出し（字あり）。尻尾は左下（人の頭）へ"""
    key_ = ("say", text)
    if key_ not in _cache:
        f = D.font(48); tw = f.getlength(text) + 50
        im = Image.new("RGBA", (int(tw) + 12, 132), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        _bubble(d, 6, 6, tw + 6, 92, tail=((40, 90), (18, 128), (78, 90))); D.ctext(d, (tw / 2 + 6, 49), text, f, NAVY)
        _cache[key_] = im
    return _cache[key_]


def stars_sprite(n, glow=0.0):
    W_ = max(1, n) * 54 + 10; im = Image.new("RGBA", (W_, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if glow > 0:
        from PIL import ImageFilter
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for k_ in range(n): gd.ellipse((10 + k_ * 54 - 4, 8, 10 + k_ * 54 + 50, 62), fill=(255, 220, 90, int(200 * glow)))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(7)))
    for k_ in range(n): _star(d, 32 + k_ * 54, 35, 24)
    return im


def check_sprite():
    im = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 86, 86), fill=(255, 255, 255, 235), outline=GREEN + (255,), width=5)
    d.line((24, 48, 40, 64), fill=GREEN, width=10); d.line((40, 64, 68, 28), fill=GREEN, width=10)
    return im


def burst_sprite(u):
    """v7 の点検：コップが割れても床に白い点があるだけで「割れた」と分からなかった → 割れた瞬間に、まわりへ飛ぶ線（0.5 秒で広がって消える）"""
    im = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im); al = int(255 * max(0.0, 1.0 - u))
    for k_ in range(8):
        an = math.radians(k_ * 45 + 22); r0 = 22 + 40 * u; r1 = r0 + 34
        d.line((100 + r0 * math.cos(an), 100 - r0 * math.sin(an), 100 + r1 * math.cos(an), 100 - r1 * math.sin(an)), fill=(255, 170, 40, al), width=8)
    return im


def xs_sprite(n):
    W_ = max(1, n) * 50 + 10; im = Image.new("RGBA", (W_, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k_ in range(n):
        x = 30 + k_ * 50; d.line((x - 16, 14, x + 16, 46), fill=RED, width=9); d.line((x + 16, 14, x - 16, 46), fill=RED, width=9)
    return im


def _robo_pic(d, cx, cy, s=1.0, hide=False, show=False):
    """13-08c の比べの絵：小さなロボ（右向き）と人。show＝かけらを前に出して見せる、hide＝かけらをうしろにかくす"""
    _person(d, cx + 120 * s, cy + 10 * s, 130 * s)
    _robo2(d, cx - 20 * s, cy + 30 * s, 46 * s)
    pc = (250, 250, 246, 255)
    if show:
        for k_ in range(3): d.polygon([(cx + 32 * s + k_ * 16 * s, cy + 70 * s), (cx + 44 * s + k_ * 16 * s, cy + 58 * s), (cx + 50 * s + k_ * 16 * s, cy + 72 * s)], fill=pc, outline=NAVY)
    if hide:
        for k_ in range(3): d.polygon([(cx - 120 * s + k_ * 16 * s, cy + 72 * s), (cx - 108 * s + k_ * 16 * s, cy + 60 * s), (cx - 102 * s + k_ * 16 * s, cy + 74 * s)], fill=pc, outline=NAVY)
        _dash_rect(d, cx - 130 * s, cy + 48 * s, cx - 64 * s, cy + 84 * s, RED, w=3, seg=6)


P4KIND.update(bubble12=bubble12_sprite, cmp4=cmp4_sprite, wish=wish_sprite, wait=wait_sprite, ice=ice_sprite, ask=ask_sprite, lie=lie_sprite,
              reward=reward_sprite, two=two_sprite, hide=hide_sprite, twins=twins_sprite)


def _think_rows(d, x0, y0, n, blur_u, t, wmax=420):
    """吹き出しの中の行：読める行（紺の線）→ にじんだ光の模様（色の点の波）。blur_u：上から順ににじむ割合（0〜1）"""
    ws = (400, 330, 380, 260, 360)
    for j in range(n):
        y_ = y0 + j * 34; wj = min(wmax, ws[j % 5])
        bj = min(1.0, max(0.0, blur_u * 1.6 - j * 0.15))
        if bj < 0.5: d.rounded_rectangle((x0, y_, x0 + wj, y_ + 12), radius=5, fill=NAVY + (int(255 * (1 - bj * 2)),))
        if bj > 0:
            for q in range(int(wj / 14)):
                xx = x0 + q * 14; yy = y_ + 6 + 7 * math.sin(q * 0.9 + j * 1.7 + t * 4.0)
                col = ((33, 193, 179), (169, 139, 255), (255, 150, 200))[(q + j) % 3]
                rr = 4 + 2 * math.sin(q * 1.3 + t * 3.0)
                d.ellipse((xx - rr, yy - rr, xx + rr, yy + rr), fill=col + (int(255 * min(1.0, bj * 1.4)),))


def think_sprite(t, p):
    """11-06a〜11-07：左に AI（青い丸）。吹き出しに考えた道すじの行が 1 本ずつ出る（字は線）。右に人の形が出て、読んで、うなずく。
    11-07「だんだん」で、行が上から順に、にじんだ光の模様に変わる。「読めなく」で人の横に「？」"""
    W_, H_ = 1040, 330; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    _robot_small(d, 110, 140, 58)
    _lab(d, 110, 245, "AI", 56, TEAL, WHITE)   # 0.85 倍で貼るので 52（→ 44）
    d.rounded_rectangle((210, 40, 700, 290), radius=24, fill=(240, 246, 252, 255), outline=NAVY + (255,), width=4)
    d.polygon([(212, 160), (180, 178), (212, 192)], fill=NAVY); d.polygon([(216, 164), (190, 178), (216, 188)], fill=(240, 246, 252, 255))
    n = 0 if t < p["t_rows"] else min(6, 1 + int((t - p["t_rows"]) / 0.45))
    bu = 0.0 if t < p["t_blur"] else min(1.0, (t - p["t_blur"]) / 2.6)
    _think_rows(d, 240, 68, n, bu, t)
    if t >= p["t_person"]:
        nod = 0.0
        if t >= p["t_nod"]:
            v = (t - p["t_nod"]); nod = 10 * math.sin(v * 9.0) if v < 1.4 else 0.0
        _person(d, 880, 175 + max(0.0, nod), 190)
        if p["t_read"] <= t < p["t_blur"]:
            for q in range(5): d.ellipse((790 - q * 18 - 4, 120 - 4, 790 - q * 18 + 4, 120 + 4), fill=(120, 130, 150, 255))   # 見ている（点の線）
        if t >= p["t_q"]:
            f = D.font(80); D.ctext(d, (970, 80), "？", f, D.ORANGE)
    return im


def signal_sprite(t, p):
    """11-08〜11-09：AI が 2 体。「考えの言葉」で、にじんだ模様の小さな吹き出しが 2 体の間を行き来する。「合図」で、行き来する物が点と線（・ー）に替わる。
    「外の人」で右はしに人の形が出て、「何のこと」で「？」"""
    W_, H_ = 1040, 330; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    xa, xb = 120, 640
    _robot_small(d, xa, 140, 58); _lab(d, xa, 245, "AI", 56, TEAL, WHITE)
    if t >= p["t_b"]: _robot_small(d, xb, 140, 58); _lab(d, xb, 245, "AI", 56, TEAL, WHITE)
    if t >= p["t_x"]:
        # 1 つずつ、2 体の間を行き来する（試し：2 つが同じ所で重なった）
        v = (t - p["t_x"]) * 0.55; ph = v % 1.0; right = int(v) % 2 == 0
        x_ = (xa + 175) + (xb - xa - 350) * (ph if right else 1 - ph); y_ = 130 - 40 * math.sin(ph * math.pi)
        if t < p["t_sig"]:
            d.rounded_rectangle((x_ - 85, y_ - 36, x_ + 85, y_ + 36), radius=18, fill=(240, 246, 252, 255), outline=NAVY + (255,), width=4)
            for q in range(9):
                xx = x_ - 66 + q * 16.5; yy = y_ + 8 * math.sin(q * 1.1 + t * 5)
                col = ((33, 193, 179), (169, 139, 255), (255, 150, 200))[q % 3]; d.ellipse((xx - 6, yy - 6, xx + 6, yy + 6), fill=col)
        else:
            code = [0, 1, 0, 0, 1] if right else [1, 0, 1, 1, 0]
            xx = x_ - 85
            for c_ in code:
                if c_: d.rounded_rectangle((xx, y_ - 8, xx + 34, y_ + 8), radius=7, fill=NAVY); xx += 42
                else: d.ellipse((xx, y_ - 9, xx + 18, y_ + 9), fill=NAVY); xx += 28
    if t >= p["t_out"]:
        _person(d, 900, 175, 190)
        if t >= p["t_q"]:
            f = D.font(80); D.ctext(d, (985, 80), "？", f, D.ORANGE)
    return im


def chat_draw(base, t, where):
    """01-01：スマホの画面に、右上に質問の吹き出し（右寄せ・白）、そのあと下に答えの吹き出し（左寄せ・青）
    v1 のコメント「吹き出しの向き逆」→ v2 で質問＝左上・答え＝右下にしたら、再修正「上下逆にして」→ 質問で聞いて「右上が質問で、そのあと（下）が AI の答え」（2026-12-06 ユーザー）"""
    q = where("phone_scr", t)
    if q is None: return
    d = ImageDraw.Draw(base); cx, cy = q
    def bub(x0, y0, w_, h_, fill, n, line):
        if w_ < 30: return                       # 出始めの小さい間は描かない（組み立て：左右が逆になって止まった）
        d.rounded_rectangle((x0, y0, x0 + w_, y0 + h_), radius=20, fill=fill)
        for j in range(n):
            x1 = x0 + w_ - 18 - (30 if j == n - 1 else 0)
            if x1 > x0 + 22: d.rounded_rectangle((x0 + 16, y0 + 12 + j * 16, x1, y0 + 20 + j * 16), radius=4, fill=line)
    if t >= PL.T_Q:
        k, _ = _pop(t, PL.T_Q, 1e9); w_ = 130 * k
        bub(cx + 110 - w_, cy - 140, w_, 50, (255, 255, 255, 250), 2, (120, 130, 150, 255))    # 右上：質問（右寄せ・右のはしから左へのびる）
    if t >= PL.T_A:
        k, _ = _pop(t, PL.T_A, 1e9); w_ = 150 * k   # v3：190 では右のはしが質問とほぼそろい、左寄せに見えなかった
        bub(cx - 85, cy - 70, w_, 80, (111, 155, 214, 255), 3, (255, 255, 255, 255))           # その下：AI の答え（左寄せ・左のはしから右へのびる）


def chain_sprite(t, p):
    """01-04〜01-05（v1 のコメント「ここ分かりにくい」）：「AI → 次のAI → その次のAI → ？」を矢印でつなぎ、言う順に 1 体ずつ出して光らせる。
    光るのは、いま言っている 1 体だけ（前の体は出したまま）。最後の「？」は 01-05「何が起きる」で"""
    W_, H_ = 1180, 250; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=28, fill=(255, 255, 255, 235), outline=NAVY + (255,), width=5)
    xs = [150, 450, 750, 1040]; labs = ["AI", "次のAI", "その次のAI", ""]
    ts = p["ts"]; cur = max([i for i, x in enumerate(ts) if t >= x - 0.05] or [0])
    from PIL import ImageFilter
    for i, (x, lab) in enumerate(zip(xs, labs)):
        if t < ts[i] - 0.05: break
        u = min(1.0, (t - ts[i] + 0.05) / 0.3); kk = D.ease_out_back(u) if u < 1 else 1.0
        if i > 0:                                               # 前の体からの矢印
            x0_, x1_ = xs[i - 1] + 70, x - 70
            xe = x0_ + (x1_ - x0_) * min(1.0, u * 1.5)
            d.line((x0_, 100, xe - 14, 100), fill=NAVY, width=10); d.polygon([(xe + 8, 100), (xe - 18, 84), (xe - 18, 116)], fill=NAVY)
        if i == cur:                                            # いま言っている体を光らせる
            g = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
            gd.ellipse((x - 78, 22, x + 78, 178), fill=(255, 214, 72, 230)); g = g.filter(ImageFilter.GaussianBlur(12)); im.alpha_composite(g); d = ImageDraw.Draw(im)
        r_ = 50 * kk
        if lab: _robot_small(d, x, 100, r_)
        else:
            f_ = D.font(int(96 * kk) + 1); D.ctext(d, (x, 100), "？", f_, D.ORANGE)
        if lab and u > 0.5:
            f2 = D.font(52); D.ctext(d, (x, 207), lab, f2, NAVY)   # 0.85 倍で貼るので 52 → 44（決まりの 44 以上）
    return im


def compare_sprite(t, p):
    """08-05a〜08-06（v1 のコメント「分かりにくい」）：左「前」＝人が机で手を動かして作業／右「いま」＝料理長の帽子の人が指をさし、ロボたちが作業。
    右は「AI のほうが」で出し、帽子は「料理長」で付く"""
    W_, H_ = 1040, 340; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def box(px, lab, col, fg):
        d.rounded_rectangle((px, 8, px + 500, H_ - 8), radius=26, fill=(255, 255, 255, 240), outline=NAVY + (255,), width=5)
        sp, _o = tag_sprite(lab, 44, col, fg); im.alpha_composite(sp, (int(px + 250 - sp.width / 2), 20))
    # 左：前（人が自分で手を動かす。紙の山を 1 枚ずつゆっくり片づける）
    box(10, "前", LGREY, NAVY)
    _person(d, 130, 220, 170)
    d.rounded_rectangle((190, 250, 440, 276), radius=6, fill=(140, 106, 78))
    n_l = 6 - min(4, int(max(0.0, t - p["t0"]) / 1.6))
    for j in range(n_l): d.rectangle((300, 236 - j * 9, 380, 244 - j * 9), fill=(250, 250, 245), outline=NAVY)
    sw = math.sin((t - p["t0"]) * 5.0) * 10
    d.line((165, 200, 290 + sw, 232), fill=(143, 149, 158), width=14)                    # 手（紙へ動く）
    if t < p["t_now"]: return im
    # 右：いま（人は指をさすだけ。ロボたちが速く紙を運ぶ）
    u = min(1.0, (t - p["t_now"]) / 0.3)
    box(530, "いま", TEAL, WHITE)
    _person(d, 640, 220, 170)
    d.line((672, 175, 760, 140), fill=(143, 149, 158), width=14); d.polygon([(780, 132), (756, 128), (764, 150)], fill=(143, 149, 158))   # 指をさす腕
    if t >= p["t_hat"]:
        for cx_ in (622, 640, 658): d.ellipse((cx_ - 20, 100, cx_ + 20, 140), fill=(255, 255, 255), outline=NAVY, width=3)
        d.rounded_rectangle((614, 126, 666, 152), radius=5, fill=(255, 255, 255), outline=NAVY, width=3)
    tt = (t - p["t_now"]) * 1.6
    for j in range(3):
        ph = (tt + j / 3.0) % 1.0
        x_ = 790 + 150 * ph if ph < 0.5 else 790 + 150 * (1 - ph)
        y_ = 160 + j * 55
        _robot_small(d, x_, y_, 26)
        if ph < 0.5: d.rectangle((x_ - 18, y_ - 44, x_ + 18, y_ - 30), fill=(250, 250, 245), outline=NAVY)   # 頭にのせた紙
    if u < 1.0:
        al = im.getchannel("A"); m_ = Image.new("L", im.size, 255); ImageDraw.Draw(m_).rectangle((530, 0, W_, H_), fill=int(255 * u))
        from PIL import ImageChops
        im.putalpha(ImageChops.multiply(al, m_))
    return im


# ---------------------------------------------------------------- 描く
# ======================================================================== 5章（S15〜S17）の 2D
import dom_icons as DI
DOM_GT = {i_: t_ for i_, t_ in PL.DOM_GLOW}


def dom_badge(kind, glow=0.0):
    key = ("dombadge", kind, glow)
    if key not in _cache: _cache[key] = DI.badge(kind, 66, glow)
    return _cache[key]


def quote_sprite(text):
    """引用の札：白い地に、左に人の形の印（顔なし）、右に言葉（2 行まで）"""
    key = ("quote", text)
    if key in _cache: return _cache[key]
    lines = text.split("\n"); f = D.font(44)
    tw = max(f.getlength(x) for x in lines); W_ = int(tw + 150); H_ = 40 + 58 * len(lines) + 10
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=24, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    _person(d, 60, H_ / 2 + 4, min(96, H_ - 40), col=(120, 128, 140))
    for j, x in enumerate(lines):
        y = H_ / 2 + (j - (len(lines) - 1) / 2) * 58
        D.ctext(d, (120 + tw / 2, y), x, f, NAVY)
    _cache[key] = im
    return im


def _icon_card(d, cx, cy, kind, col, dx=0):
    """予定の札（字なし）：bus・hotel・food"""
    x0, y0 = cx - 62 + dx, cy - 52
    d.rounded_rectangle((x0, y0, x0 + 124, y0 + 104), radius=16, fill=(255, 255, 255, 255), outline=col + (255,), width=5)
    c = (cx + dx, cy)
    if kind == "bus":
        d.rounded_rectangle((c[0] - 40, c[1] - 30, c[0] + 40, c[1] + 22), radius=10, fill=(60, 150, 210)); d.rectangle((c[0] - 32, c[1] - 22, c[0] + 32, c[1] - 4), fill=(220, 240, 255))
        for x in (-24, 24): d.ellipse((c[0] + x - 9, c[1] + 16, c[0] + x + 9, c[1] + 34), fill=NAVY)
    elif kind == "hotel":
        d.polygon([(c[0] - 40, c[1] - 6), (c[0], c[1] - 40), (c[0] + 40, c[1] - 6)], fill=(214, 96, 70)); d.rectangle((c[0] - 32, c[1] - 6, c[0] + 32, c[1] + 34), fill=(240, 214, 160))
        d.rectangle((c[0] - 8, c[1] + 12, c[0] + 8, c[1] + 34), fill=NAVY)
    elif kind == "food":
        d.ellipse((c[0] - 40, c[1] - 6, c[0] + 40, c[1] + 30), fill=(240, 240, 240), outline=NAVY, width=3); d.ellipse((c[0] - 26, c[1] - 30, c[0] + 26, c[1] + 10), fill=(250, 250, 250), outline=NAVY, width=3)
        d.line((c[0] + 44, c[1] - 30, c[0] + 44, c[1] + 30), fill=NAVY, width=4)


def trip_sprite(t, p):
    """17-07：乗りかえの電車が 1 本おくれる（時計の針が進み、赤い「＋」）→ あとの予定の札（バス・宿・ごはん）が、順に右へずれる"""
    W_, H_ = 1120, 300; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    late = t >= p["t_late"]; ul = min(1.0, max(0.0, (t - p["t_late"]) / 0.6))
    # 電車（左）と時計
    tx = 70 + 40 * ul
    d.rounded_rectangle((tx, 120, tx + 170, 200), radius=18, fill=(230, 120, 52)); d.rectangle((tx + 20, 135, tx + 150, 165), fill=(220, 240, 255))
    for x in (30, 140): d.ellipse((tx + x - 12, 192, tx + x + 12, 216), fill=NAVY)
    d.line((60, 222, 300, 222), fill=NAVY, width=5)
    cx_, cy_ = 150, 70; d.ellipse((cx_ - 38, cy_ - 38, cx_ + 38, cy_ + 38), fill=(255, 255, 255), outline=NAVY, width=5)
    import math as _mm
    a_ = -_mm.pi / 2 + (2 * _mm.pi * 0.25 * ul)
    d.line((cx_, cy_, cx_ + 28 * _mm.cos(a_), cy_ + 28 * _mm.sin(a_)), fill=NAVY, width=5); d.line((cx_, cy_, cx_, cy_ - 22), fill=NAVY, width=6)
    if late:
        f = D.font(44); D.ctext(d, (cx_ + 66, cy_ - 6), "＋", f, (226, 76, 66))
    # 予定の札（右）：おくれると、順に右へずれる（ずれた分は赤い矢印）
    xs = [440, 640, 840]
    for j, kd in enumerate(("bus", "hotel", "food")):
        u = min(1.0, max(0.0, (t - p["t_shift"] - 0.35 * j) / 0.35)); dx = int(80 * (u * u * (3 - 2 * u)))
        if dx > 4:
            d.line((xs[j] - 50, 250, xs[j] - 50 + dx, 250), fill=(226, 76, 66), width=6)
            d.polygon([(xs[j] - 50 + dx + 14, 250), (xs[j] - 50 + dx, 240), (xs[j] - 50 + dx, 260)], fill=(226, 76, 66))
        _icon_card(d, xs[j], 150, kd, NAVY, dx)
    d.line((340, 150, 380, 150), fill=NAVY, width=6); d.polygon([(392, 150), (378, 140), (378, 160)], fill=NAVY)
    return im


def smooth_sprite(t, p):
    """17-10a：左「なめらか」＝まっすぐなすべり台を玉がすっと進む／右「つまずき」＝石がごろごろの坂で玉が止まる"""
    W_, H_ = 1000, 300; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    d.line((W_ / 2, 30, W_ / 2, H_ - 30), fill=(200, 205, 215), width=4)
    f = D.font(44)
    D.ctext(d, (250, 50), "なめらか", f, NAVY)
    # 左：まっすぐな坂（左上 → 右下）
    x0, y0, x1, y1 = 60, 110, 440, 250
    d.line((x0, y0, x1, y1), fill=(52, 130, 200), width=12)
    u = ((t - p["t0"]) / 1.6) % 1.0; bx = x0 + (x1 - x0) * u; by = y0 + (y1 - y0) * u - 20
    d.ellipse((bx - 16, by - 16, bx + 16, by + 16), fill=(232, 120, 52))
    if t >= p["t_bump"]:
        D.ctext(d, (750, 50), "つまずき", f, (226, 76, 66))
        X0, Y0, X1, Y1 = 560, 110, 940, 250
        d.line((X0, Y0, X1, Y1), fill=(120, 110, 100), width=12)
        for k_ in range(4):
            r_ = 16 + 4 * (k_ % 2); px = X0 + (X1 - X0) * (0.25 + 0.2 * k_); py = Y0 + (Y1 - Y0) * (0.25 + 0.2 * k_) - r_ + 4
            d.ellipse((px - r_, py - r_, px + r_, py + r_), fill=(150, 140, 128), outline=NAVY, width=3)
        u2 = min(1.0, (t - p["t_bump"]) / 0.7); px = X0 + (X1 - X0) * 0.18 * u2; py = Y0 + (Y1 - Y0) * 0.18 * u2 - 20
        d.ellipse((px - 16, py - 16, px + 16, py + 16), fill=(232, 120, 52))
    return im



# ======================================================================== 6章 S18〜S19 の 2D（絵コンテ_v2.md の 6章の表）
BLUE = (63, 127, 224); GREY6 = (130, 138, 150); RED6 = (226, 76, 66)


def _ease(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def sticky18_sprite(t, p):
    """18-05〜18-07：あとから書き足した付せん。18-05 は大きくなるだけ（字はぼかしのまま）。18-06 で言う時刻に 1 行ずつ字が読めるようになる（答えを先に出さない）。
    18-07 で「いちばんありそう」と「真ん中」に下線、間に「≠」"""
    from PIL import ImageFilter
    W_, H_ = 760, 300
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(10, 14), (W_ - 14, 4), (W_ - 6, H_ - 16), (18, H_ - 6)], fill=(255, 226, 110, 255), outline=(200, 160, 40, 255))
    f = D.font(52)
    rows = [("2027年＝いちばんありそう", ORANGE, p["t1"], (180, 520)), ("真ん中は、少し先", NAVY, p["t2"], (0, 0))]
    for j, (tx, col, tt, _) in enumerate(rows):
        y = 100 + j * 100
        lay = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        u = _ease((t - tt) / 0.5) if t >= tt else 0.0
        if u < 1.0:   # ぼかした線（字の代わり）
            for k_ in range(2): dl.rounded_rectangle((70, y - 18 + k_ * 0, W_ - 90 - j * 160, y + 18), radius=14, fill=(150, 130, 70, int(150 * (1 - u))))
        if u > 0:
            D.ctext(dl, (W_ / 2 - (0 if j == 0 else 80), y), tx, f, col)
            lay2 = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); D.ctext(ImageDraw.Draw(lay2), (W_ / 2 - (0 if j == 0 else 80), y), tx, f, col)
            r = 10 * (1 - u)
            if r > 0.3: lay2 = lay2.filter(ImageFilter.GaussianBlur(r))
            lay = Image.alpha_composite(Image.new("RGBA", (W_, H_), (0, 0, 0, 0)), lay2) if True else lay
            if u < 1.0:
                for k_ in range(1): ImageDraw.Draw(lay).rounded_rectangle((70, y - 18, W_ - 90 - j * 160, y + 18), radius=14, fill=(150, 130, 70, int(150 * (1 - u))))
        im.alpha_composite(lay)
    if t >= p["t_ne"]:
        u = _ease((t - p["t_ne"]) / 0.4)
        x0a = W_ / 2 - f.getlength(rows[0][0]) / 2 + f.getlength("2027年＝"); x1a = W_ / 2 + f.getlength(rows[0][0]) / 2
        d.line((x0a, 136, x0a + (x1a - x0a) * u, 136), fill=ORANGE, width=7)
        x0b = W_ / 2 - 80 - f.getlength(rows[1][0]) / 2; x1b = x0b + f.getlength("真ん中")
        d.line((x0b, 236, x0b + (x1b - x0b) * u, 236), fill=NAVY, width=7)
        if u >= 1.0:
            fb = D.font(64); D.ctext(d, (W_ - 90, 200), "≠", fb, RED6)
    return im


def bus18_sprite(t, p):
    """18-08〜18-10：バスが来た時刻の点。時刻どおりがいちばん多く、おくれた側にだけ長くのびる。真ん中の線は時刻より少し右"""
    W_, H_ = 1000, 360; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    # 左：バス停とバス
    d.line((70, 300, 70, 120), fill=NAVY, width=7); d.ellipse((40, 80, 100, 140), fill=(60, 150, 210), outline=NAVY, width=4)
    d.rounded_rectangle((110, 230, 230, 290), radius=12, fill=(60, 150, 210)); d.rectangle((122, 240, 218, 262), fill=(220, 240, 255))
    for x in (135, 205): d.ellipse((x - 11, 282, x + 11, 304), fill=NAVY)
    # 時刻の線（横）と、来た日の点
    X0, DX, Y0, R_ = 420, 62, 276, 11   # 試しの絵：300 では「時刻」の字が板のふちで切れた。390 点の点検：点 13 では列の先が「いちばん多い」の札にかかった → 11
    d.line((300, Y0 + 20, W_ - 40, Y0 + 20), fill=NAVY, width=5)
    f = D.font(36); fs = D.font(30)
    D.ctext(d, (X0, Y0 + 42), "時刻", f, NAVY); D.ctext(d, (330, 40), "早い", fs, GREY6); D.ctext(d, (W_ - 90, 40), "おそい", fs, GREY6)
    d.line((X0, 70, X0, Y0 + 14), fill=(120, 130, 150), width=3)
    cols = {-1: 1, 0: 8, 1: 6, 2: 4, 3: 3, 4: 2, 5: 1, 6: 1}   # 26 日。真ん中（13・14 番目）は時刻の 1 つ右。390 点の点検：9 個では「いちばん多い」の札が列の先にかかった
    for c, n in cols.items():
        tt = p["t0"] if c == 0 else (p["t_late"] + 0.12 * (c - 1) if c > 0 else p["t_early"])
        for j in range(n):
            tj = tt + 0.05 * j
            if t < tj: continue
            u = _ease((t - tj) / 0.2); x = X0 + c * DX; y = Y0 - j * (2 * R_ + 3)
            col = (232, 120, 52) if c == 0 else (52, 130, 200)
            d.ellipse((x - R_ * u, y - R_ * u, x + R_ * u, y + R_ * u), fill=col)
    if t >= p["t_most"]:
        tag, _ = tag_sprite("いちばん多い", 30, (232, 120, 52), WHITE); im.alpha_composite(tag, (int(X0 - tag.width / 2), 18))
    if t >= p["t_early"] + 0.2:
        u = _ease((t - p["t_early"] - 0.2) / 0.3)
        x0, x1 = X0 - DX * 3.4, X0 - DX * 0.55
        for k_ in range(0, int((Y0 - 40 - 60) * u), 22): d.line((x0, 60 + k_, x0, 60 + k_ + 12), fill=RED6, width=4); d.line((x1, 60 + k_, x1, 60 + k_ + 12), fill=RED6, width=4)
    if t >= p["t_mid"]:
        u = _ease((t - p["t_mid"]) / 0.4); xm = X0 + DX * 1
        d.line((xm, 74, xm, 74 + (Y0 + 14 - 74) * u), fill=RED6, width=7)   # 390 点の点検：60 からでは「いちばん多い」の札の右はしにかかった
        if u >= 1.0:
            tag, _ = tag_sprite("真ん中", 34, RED6, WHITE); im.alpha_composite(tag, (int(xm + 14), 70))
            d.line((X0 + 6, Y0 + 58, xm - 14, Y0 + 58), fill=RED6, width=5); d.polygon([(xm - 4, Y0 + 58), (xm - 18, Y0 + 50), (xm - 18, Y0 + 66)], fill=RED6)
    return im


def survey19_sprite(t, p):
    """19-02：調査の札（青）と、人の形の小さな点がたくさん集まる絵"""
    W_, H_ = 900, 300; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=BLUE + (255,), width=5)
    f = D.font(48)
    if t >= p["t_a"]: D.ctext(d, (W_ / 2, 58), "2023年の秋", f, BLUE)
    if t >= p["t_b"]:
        D.ctext(d, (W_ / 2, 122), "AIの研究者　約2,800人", f, NAVY)
        n = 16 * 2   # 組んだ動画：小さな人の形を 3 列に詰めると、縦の線に見えた → 大きく 2 列
        for k_ in range(n):
            tk = p["t_b"] + 0.02 * k_
            if t < tk: continue
            cx = 75 + (k_ % 16) * 50; cy = 186 + (k_ // 16) * 54
            _person(d, cx, cy, 46, col=(90, 130, 200) if k_ % 3 else (120, 160, 215))
    return im


def q19_sprite(t, p):
    """19-03〜19-04：聞いた機械（問いの板）。見出し「この機械ができる年は？」、ロボの絵、言う時刻に 2 つの言葉"""
    W_, H_ = 900, 330; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=BLUE + (255,), width=5)
    f = D.font(46); f2 = D.font(44)
    D.ctext(d, (W_ / 2, 50), "この機械ができる年は？", f, BLUE)
    _robo2(d, 140, 215, 70)   # 組んだ動画：丸に横線の絵は、機械に見えなかった
    if t >= p["t_c"]: D.ctext(d, (540, 132), "人の助けなしで", f2, NAVY)   # 試しの絵：3 行が詰まって板のふちにかかった → 板を高くし、行の間を 64 に
    if t >= p["t_a"]: D.ctext(d, (540, 196), "どんな作業も", f2, NAVY)
    if t >= p["t_b"]: D.ctext(d, (540, 260), "人より上手く・安く", f2, NAVY)
    return im


def two19_sprite(t, p):
    """19-09〜19-10：2 つの聞き方（左右の札）と、言う瞬間に出る答え"""
    W_, H_ = 1120, 300; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = D.font(44); fa = D.font(60)
    for j, (q1, q2, ans, t0, ta) in enumerate((("何年後に", "五分五分？", "17年後", p["t_l"], p["t_la"]), ("○年後までに", "何％？", "34年後", p["t_r"], p["t_ra"]))):
        if t < t0: continue
        x0 = 10 + j * 570; u = _ease((t - t0) / 0.3)
        d.rounded_rectangle((x0, 4, x0 + 530, H_ - 4), radius=26, fill=(255, 255, 255, int(255 * u)), outline=NAVY + (int(255 * u),), width=5)
        D.ctext(d, (x0 + 265, 62), q1, f, NAVY); D.ctext(d, (x0 + 265, 120), q2, f, NAVY)
        # 小さな絵：左＝カレンダー、右＝％の円
        if j == 0:
            d.rounded_rectangle((x0 + 30, 40, x0 + 100, 110), radius=8, outline=NAVY, width=4); d.rectangle((x0 + 30, 40, x0 + 100, 58), fill=RED6)
        else:
            d.ellipse((x0 + 30, 40, x0 + 100, 110), outline=NAVY, width=4); d.pieslice((x0 + 30, 40, x0 + 100, 110), -90, 90, fill=(52, 130, 200))
        if t >= ta:
            k_ = _ease((t - ta) / 0.25)
            spr, _ = tag_sprite(ans, 60, YEL, NAVY); sw, sh = spr.size
            sp2 = spr.resize((max(1, int(sw * (0.6 + 0.4 * k_))), max(1, int(sh * (0.6 + 0.4 * k_)))))
            im.alpha_composite(sp2, (int(x0 + 265 - sp2.width / 2), int(222 - sp2.height / 2)))
    return im


def hw19_sprite(t, p):
    """19-10a：宿題のノートと、2 つの聞き方の吹き出し（言う時刻に 1 つずつ）"""
    W_, H_ = 1000, 300; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    # まん中：ノート
    cx = W_ / 2
    d.rounded_rectangle((cx - 80, 80, cx + 80, 260), radius=10, fill=(120, 170, 230), outline=NAVY, width=4)
    d.rectangle((cx - 70, 96, cx + 70, 140), fill=(255, 255, 255)); fs = D.font(30); D.ctext(d, (cx, 118), "宿題", fs, NAVY)
    for k_ in range(3): d.line((cx - 60, 170 + k_ * 26, cx + 60, 170 + k_ * 26), fill=(230, 240, 255), width=4)
    f = D.font(40)
    if t >= p["t_a"]: _bubble(d, 30, 60, 380, 170, tail=((300, 168), (370, 215), (330, 168))); D.ctext(d, (205, 115), "いつ終わる？", f, NAVY)
    if t >= p["t_b"]: _bubble(d, 620, 60, 975, 170, tail=((660, 168), (630, 215), (700, 168))); D.ctext(d, (797, 115), "明日までに？", f, NAVY)
    return im


def bars19_sprite(t, p):
    """19-11：聞き方だけで 2 倍。17年と 34年の横棒を並べる"""
    W_, H_ = 1000, 260; im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, W_ - 4, H_ - 4), radius=26, fill=(255, 255, 255, 255), outline=NAVY + (255,), width=5)
    f = D.font(44); X0, U = 250, 17.0
    u = _ease((t - p["t0"]) / 0.6)
    for j, (lab, v) in enumerate((("五分五分", 17), ("何％", 34))):
        y = 75 + j * 90
        D.ctext(d, (130, y), lab, f, NAVY)
        d.rounded_rectangle((X0, y - 26, X0 + U * v * u, y + 26), radius=10, fill=(52, 130, 200) if j == 0 else (232, 120, 52))
        if u >= 1.0: D.ctext(d, (X0 + U * v + 60, y), "%d年" % v, f, NAVY)
    if t >= p["t2"]:
        spr, _ = tag_sprite("2倍", 60, YEL, NAVY); im.alpha_composite(spr, (int(X0 + U * 17 + 130), int(75 - spr.height / 2)))   # 試しの絵：「17年」の字に重なった → 右へ
    return im


P4KIND.update(sticky18=sticky18_sprite, bus18=bus18_sprite, survey19=survey19_sprite, q19=q19_sprite, two19=two19_sprite, hw19=hw19_sprite, bars19=bars19_sprite)


def draw(t, base, where, frame_of=None, fontdir=None):
    global EVENTS
    if fontdir and not D.FDIR[0]: D.FDIR[0] = fontdir
    if EVENTS is None: EVENTS = ev_list()
    # 研究の速さの札：塔のふもとの横。その塔が映る間ずっと（08-13a は順に光る）
    CENTER = ("pic", "cal", "window", "timeline", "cycle", "compare", "weeks", "span")
    busy = any(t0_ <= t < t1_ and k_ in CENTER and "obj" not in p_ for t0_, t1_, k_, p_ in EVENTS)   # 試しの画面：説明の絵に重なった
    R0, R1 = PL.T_GLOW4[0] - 0.3, ROW_END                                   # 08-13a は一列の札で見せる（下）
    row4 = R0 <= t < R1
    if MODE[0] != "events":
        cut, c0, c1 = _cut_at(t)
        if PL.T_TAG_X <= t < B_END and not busy and not row4:
            # v1 のコメント 3 件（「札がまるロボの移動に合わせて位置変わるのやめて」「4倍の札の位置が変わる」「1倍の札も位置変わる」）：
            #   時刻ごとに置き場を選び直していたので、札が跳んだ → 置き場（塔のふもとからのずれ）は、カットの頭で 1 か所に決め、そのカットの間は塔にくっついて動くだけ
            plan = _spd_plan(where, cut, c0, c1)
            for k_, ob_, t_ in sorted(SPD_TAGS, key=lambda x: -x[0]):
                if plan.get(k_) is None: continue
                if cut in CH3_SPD and k_ not in CH3_SPD[cut]: continue
                t_show, xo = _spd_show(k_, t)
                if t < t_show - 0.05: continue
                q = _wh(where, ob_, t, cut)
                if q is None or not (40 <= q[0] <= 1240 and 40 <= q[1] <= SUB_TOP - 30): continue
                g50 = max(0.0, 1.0 - abs(t - T_GLOW50 - 0.6) / 0.6) if (k_ == 7 and T_GLOW50 <= t < T_GLOW50 + 1.2) else 0.0   # 10-08「ここです」で光る
                sp = D.pill("×", 52, fg=WHITE, bg=ORANGE)[0] if xo else speed_tag(k_, round(g50, 1))
                cx, cy = _spd_xy(q, speed_tag(k_, 0.0), plan[k_])
                kk, _ = _pop(t, t_show - 0.05, 1e9)
                _paste(base, sp, cx, cy, kk * (1.0 + 0.25 * g50), 1.0)
        if row4:
            # 4 つの札を一列に並べ、言う順に光らせる。v1 のコメント（4倍・1倍の札の位置が変わる）：一列へは、場面の札の場所から 0.5 秒でなめらかに動いて並ぶ。
            #   一列はカットの終わり（08-14 の頭）まで出し、場面の札へ跳んで戻らない
            rc, rc0, rc1 = _cut_at(R0); plan0 = _spd_plan(where, rc, rc0, rc1)
            u_ = min(1.0, (t - R0) / 0.5); u_ = u_ * u_ * (3 - 2 * u_)
            a_ = 1.0 if R1 - t > 0.2 else max(0.0, (R1 - t) / 0.2)
            for i_, k_ in enumerate((1, 2, 3, 4)):
                tg = PL.T_GLOW4[i_]; g = max(0.0, 1.0 - (t - tg) / 0.7) if t >= tg else 0.0
                sp = speed_tag(k_, round(g, 1))
                X1, Y1 = 340 + i_ * 200, 240
                q0 = _wh(where, SPD_TAGS[k_ - 1][1], R0, rc) if plan0.get(k_) is not None else None
                if q0 is not None and (40 <= q0[0] <= 1240 and 40 <= q0[1] <= SUB_TOP - 30):
                    X0, Y0 = _spd_xy(q0, speed_tag(k_, 0.0), plan0[k_])
                else: X0, Y0 = X1, Y1          # 場面に出ていなかった札は、一列の場所でふわっと出す（試し：下から動かすと、動いてくる「×3」と一瞬重なった）
                fade_ = 1.0 if (X0, Y0) != (X1, Y1) else min(1.0, max(0.0, (t - R0 - 0.5) / 0.3))   # 動いて来る札が並び終わってから出す
                X, Y = X0 + (X1 - X0) * u_, Y0 + (Y1 - Y0) * u_
                _paste(base, sp, X, Y, 1.0 + 0.25 * g, fade_ * a_ * (1.0 if (t >= tg - 0.05 or u_ < 1.0) else 0.45))   # 点検：y 160 では光って大きくなると上の札にかかった
                if i_ < 3 and u_ >= 1.0:
                    d_ = ImageDraw.Draw(base); x_ = 340 + i_ * 200 + 95
                    d_.polygon([(x_ + 16, 240), (x_, 230), (x_, 250)], fill=NAVY + (int(255 * a_),))
    if MODE[0] == "speed": return
    # 6章：2D の板が出ている間は、物さしの年の札・旗の札を出さない（試しの絵：板の上に透けて重なった）
    PANEL6 = ("paper18", "sticky18", "bus18", "survey19", "q19", "two19", "hw19", "bars19")
    # 一瞬の絵の点検：板が消えてから次のカットまでの 0.1〜0.4 秒に、札が一瞬だけ出た → 板が出るカットの間（カットの頭から終わりまで）ずっと隠す
    if t > 824.0:
        _c6, _c0, _c1 = _cut_at(t)
        busy6 = any(t0_ < _c1 and t1_ > _c0 and (k_ in PANEL6 or (k_ == "quote" and t0_ > 824.0)) for t0_, t1_, k_, p_ in (ALL_EV[0] or EVENTS))   # 点検の道具は札を 1 つずつ描くので、全部の一覧（ALL_EV）で決める
    else: busy6 = False
    ylab_r = []
    for t0, t1, kind, p in EVENTS:
        if not (t0 <= t < t1): continue
        k, a = _pop(t, t0, t1)
        if kind == "tag" and busy6 and str(p.get("obj", "")).startswith(("ylab_", "pin", "arrow")): continue
        if kind == "tag" and PL.T_ARROW20 + 0.3 <= t < s("19-07") - 0.1 and p.get("obj") in ("ylab_2030", "ylab_2040"): continue   # 試しの絵：「20年」の札が「2040」の札に重なった
        if kind == "tag":
            if "pos" in p: cx, cy = p["pos"]
            else:
                q = where(p["obj"], t)
                if q is None or not (-20 <= q[0] <= 1300 and -20 <= q[1] <= 740): continue
                cx, cy = q[0] + p.get("dx", 0), min(max(p.get("miny", 70), q[1] + p.get("dy", -120)), SUB_TOP - 60)
            spr, off = tag_sprite(p["text"], p.get("size", 48), p.get("bg", WHITE), p.get("fg"))
            cx = min(max(cx, spr.width / 2 + 20), 1260 - spr.width / 2)
            if str(p.get("obj", "")).startswith("ylab_"):   # 6章 19-13 の組んだ動画：引きでは年の札どうしが重なった → 前に出した札（左＝今から）に重なる札は出さない
                r_ = (cx - spr.width / 2, cy - spr.height / 2, cx + spr.width / 2, cy + spr.height / 2)
                if any(not (r_[2] < q_[0] - 6 or q_[2] < r_[0] - 6 or r_[3] < q_[1] or q_[3] < r_[1]) for q_ in ylab_r): continue
                ylab_r.append(r_)
            _paste(base, spr, cx + (off[0] + spr.width / 2), cy + (off[1] + spr.height / 2), k, a)
        elif kind == "bubble":
            # v2（v1 のコメントで同じ種類を全体で探した）：頭の上に入らないときに横へ移す・右上の札をよける、を時刻ごとに決めると、吹き出しが跳ぶ
            #   → カットの頭で 1 つに決め、そのカットの間はまるロボの頭にくっついて動くだけ
            spr, off = bubble_sprite(p["icon"])
            if "pos" in p: q = p["pos"]; mode = (False, False)
            else:
                cut, c0, c1 = _cut_at(t)
                q = _wh(where, p["obj"], t, cut)
                mode = _bub_mode(where, p, t0, t1, cut, c0, c1, spr)
            if q is None or not (-60 <= q[0] <= 1340): continue
            side, push = mode
            if not side:
                cx = min(max(q[0], spr.width / 2 + 10), 1270 - spr.width / 2); cy = min(max(q[1] - 40 - spr.height / 2, spr.height / 2 + 10), SUB_TOP - spr.height / 2)
            else:
                cx = min(q[0] + 170, 1270 - spr.width / 2); cy = max(spr.height / 2 + 10, min(q[1] + 60, SUB_TOP - spr.height / 2))
            if push: cy = max(cy, 100 + spr.height / 2)   # 点検：右上の「高さはイメージです」に少しかかった → その下へ
            _paste(base, spr, cx, cy, k, a)
        elif kind == "title":
            base.alpha_composite(Image.new("RGBA", base.size, (8, 14, 26, int(110 * a))))
            _paste(base, title_sprite(), 640, 300, k, a)
        elif kind == "chat":
            chat_draw(base, t, where)
        elif kind == "icons3":
            for i, (kd, tt) in enumerate(zip(("text", "paint", "code"), PL.T_ICONS)):
                if t < tt - 0.05: continue
                kk, _ = _pop(t, tt - 0.05, t1)
                _paste(base, icon_sprite(kd, 160), 640 + (i - 1) * 230, 150, kk, a)
        elif kind == "research2":
            for i, (kd, tt) in enumerate(zip(("program", "tube"), PL.T_RESEARCH)):
                if t < tt - 0.05: continue
                kk, _ = _pop(t, tt - 0.05, t1)
                _paste(base, icon_sprite(kd, 170), 640 + (i - 0.5) * 240, 230, kk, a)
            spr, off = tag_sprite("AIの研究", 52, YEL); _paste(base, spr, 640, 90, k, a)
        elif kind == "chain":
            _paste(base, chain_sprite(t, p), 640, 128, 0.85, a)   # 試し：うしろの工場のロボが箱で隠れた → 少し小さく、上へ
        elif kind == "compare":
            pp = dict(p); pp["t0"] = t0
            _paste(base, compare_sprite(t, pp), 640, 305, k, a)   # 試し：285 では左上の年の札にふれた
        elif kind == "card":
            _paste(base, card_sprite(t), 640, 250, k, a)
            if t >= PL.T_YEAR27:
                kk, _ = _pop(t, PL.T_YEAR27, t1); spr, off = tag_sprite("2027年", 56, ORANGE, WHITE); _paste(base, spr, 1125, 85, kk, a)   # v2：01-07 の比べの絵（右の箱）と重ならないよう右上へ
        elif kind == "paper":
            sc = 1.0
            if s("02-05") <= t < s("03-01"): sc = 1.0 + 0.35 * min(1.0, (t - s("02-05")) / 1.2)
            _paste(base, paper_sprite(t), 380, 300, k * sc, a)
            if t >= PL.T_MONTHS[0] - 0.05: _paste(base, months_sprite(t), 820, 330, 1.0, a)
        elif kind == "paper2":
            _paste(base, paper_sprite(e("03-03") + 0.3), 330, 330, k * 0.8, a)
        elif kind == "image_note":
            big = t < e("04-05") + 0.3
            spr, off = tag_sprite("高さはイメージです", 52 if big else 40, WHITE)
            _paste(base, spr, 1260 - spr.width / 2 - (0 if big else 0), 60 if big else 50, k if big else 1.0, a)
        elif kind == "pic":
            if "obj" in p:
                q = where(p["obj"], t)
                if q is None: continue
                cx, cy = q[0], max(90, q[1] + p.get("dy", -120))
            else: cx, cy = p["pos"]
            pp = dict(p); pp["t0"] = t0
            _paste(base, pic_sprite(p["kind"], t, pp), cx, cy, k, a)
        elif kind == "cycle":
            _paste(base, cycle_sprite(t, p["t_laps"], p.get("glow", False)), *p.get("pos", (380, 230)), k, a)   # 下書き v1：まん中だと、まるロボの頭にかかった → 左へ
        elif kind == "cal":
            _paste(base, cal_sprite(t, p), p["pos"][0], p["pos"][1], k, a)
        elif kind == "eq":
            _paste(base, eq_sprite(t, p), p["pos"][0], p["pos"][1], 1.0, a)
        elif kind == "timeline":
            _paste(base, timeline_sprite(t), 640, 220, k, a)   # 試しの画面：上の年の札と「高さはイメージです」に重なった → 下へ
        elif kind == "window":
            _paste(base, window_sprite(t, p), p["pos"][0], p["pos"][1], k, a)
        elif kind == "card2":
            _paste(base, card_sprite(e("01-08")), p["pos"][0], p["pos"][1], k, a)
        elif kind == "weeks":
            _paste(base, weeks_sprite(t, p), 640, 330, k, a)
        elif kind == "span":
            _paste(base, span_sprite(t, p), 640, 330, k, a)
        elif kind in ("say", "stars", "mark", "xs", "burst", "lab"):
            cut, c0, c1 = _cut_at(t); q = _wh(where, p["obj"], t, cut)
            if q is None: continue
            if kind == "say": spr = say_sprite(p["text"]); cx, cy = q[0] + spr.width / 2 - 20, q[1] - spr.height / 2 - 10
            elif kind == "stars":
                n = sum(1 for x in p["ts"] if t >= x)
                if n == 0: continue
                g = 0.0 if t < p["t_glow"] else max(0.0, 1.0 - abs(t - p["t_glow"] - 0.4) / 0.6)
                spr = stars_sprite(n, g); cx, cy = q[0], q[1] - 40
            elif kind == "mark": spr = check_sprite(); cx, cy = q[0], q[1] - 60
            elif kind == "lab": spr = tag_sprite(p["text"], 44, TEAL, WHITE)[0]; cx, cy = q[0], q[1] - 30
            elif kind == "burst": spr = burst_sprite((t - p["t0"]) / 0.5); cx, cy = q[0], q[1] - 10
            else:
                n = 5 if t < p["t_less"] else max(1, 5 - int((t - p["t_less"]) / 0.18)); spr = xs_sprite(n); cx, cy = q[0], q[1] - 40
            cy = min(cy, SUB_TOP - spr.height / 2)
            _paste(base, spr, cx, cy, k, a)
        elif kind in P4KIND:
            spr = P4KIND[kind](t, p)
            _paste(base, spr, p.get("pos", (640, 190))[0], p.get("pos", (640, 190))[1], k, a)
        elif kind == "dombadge":
            cut, c0, c1 = _cut_at(t)
            for i_ in range(9):
                tg = DOM_GT.get(i_)
                ts_ = wp("16-02", "1枚1枚") - 0.1 + 0.25 * i_ if i_ < 6 else tg
                if ts_ is None or t < ts_: continue
                q = _wh(where, "domtop%d" % i_, t, cut)
                if q is None or not (40 <= q[0] <= 1240 and 40 <= q[1] <= SUB_TOP - 40): continue
                on = tg is not None and tg <= t < e("16-04") + 0.9
                g = 0.0 if not on else min(1.0, (t - tg) / 0.2)
                kk, _ = _pop(t, ts_, 1e9)
                spr = dom_badge(PL.DOM_ICON_OF(i_), round(g, 1))
                _paste(base, spr, q[0], q[1] - spr.height / 2 + 6, kk * (1.0 + 0.35 * g), a)
        elif kind == "paper18":
            _paste(base, paper_sprite(PL.T_STICKY + 0.5), p.get("pos", (300, 250))[0], p.get("pos", (300, 250))[1], k * 0.8, a)   # まるロボは右下（G18d）
        elif kind == "quote":
            _paste(base, quote_sprite(p["text"]), p["pos"][0], p["pos"][1], k, a)
        elif kind == "trip":
            _paste(base, trip_sprite(t, p), 640, 200, k, a)
        elif kind == "smooth":
            _paste(base, smooth_sprite(t, p), 640, 380, k, a)
        elif kind == "tl3":
            _paste(base, tl3_sprite(t, p), 640, 255, k, a)
        elif kind == "count":
            _paste(base, count_sprite(t, p), 640, 290, k, a)
        elif kind == "speedbar":
            _paste(base, speedbar_sprite(t, p), 640, 348, k, a)   # 文ごとの表：出る時に左上の年の札にかかった → 下へ
        elif kind == "think":
            _paste(base, think_sprite(t, p), 640, 152, k * 0.8, a)   # 自分の点検：まるロボの足が字幕にかかった → 絵を 0.8 倍で上へ、カメラを下向きに（まるロボを上へ）
        elif kind == "signal":
            _paste(base, signal_sprite(t, p), 640, 152, k * 0.8, a)
        elif kind == "arrow":
            dd = ImageDraw.Draw(base); (x0_, y0_), (x1_, y1_) = p["p0"], p["p1"]; u_ = min(1.0, (t - t0) / 0.3)
            xe, ye = x0_ + (x1_ - x0_) * u_, y0_ + (y1_ - y0_) * u_; L_ = math.hypot(x1_ - x0_, y1_ - y0_); ux, uy = (x1_ - x0_) / L_, (y1_ - y0_) / L_
            col = ORANGE + (int(255 * a),)
            dd.line((x0_, y0_, xe - ux * 20, ye - uy * 20), fill=col, width=12)
            dd.polygon([(xe, ye), (xe - ux * 34 - uy * 20, ye - uy * 34 + ux * 20), (xe - ux * 34 + uy * 20, ye - uy * 34 - ux * 20)], fill=col)
        elif kind == "ring":
            cut, c0, c1 = _cut_at(t); q = _wh(where, p["obj"], t, cut)
            if q is None: continue
            dd = ImageDraw.Draw(base); r_ = 34 * k
            dd.ellipse((q[0] - r_, q[1] - r_, q[0] + r_, q[1] + r_), outline=(255, 214, 72, int(255 * a)), width=5)
        elif kind == "pipmov":
            im = frame_of(p["clip"], p["src0"] + (t - t0)) if frame_of else None
            if im is None: continue
            _paste(base, pip_sprite(im, p["w"]), p["pos"][0], p["pos"][1], k, a)

# ---------------------------------------------------------------- 札の置き場をカットごとに決める（v2）
import json as _json
_CL = _json.load(open(os.path.join(HERE, "clips.json")))
_CUTS = sorted((v[2], k) for k, v in _CL.items() if k not in PL.PIP_ONLY)
ROW_END = next(c for c, k in _CUTS if c >= e("08-13a"))                 # 08-13a の一列の札は、次のカット（08-14）の頭まで
SPD_CANDS = ((70, -10), (-70, -10), (150, -10), (70, -90), (-150, -10), (0, -110), (-70, -90), (150, -90), (-150, -90))
# v2 の点検：遠くの置き場（250 点はなれた所）を足すと、札が台から離れて空に浮いた → 置き場は塔のそばの 9 か所だけ。
#   どこに置いてもまるロボの体にかかるカットでは、そのカットの間は出さない（カットの頭で決めるので、カットの途中で消えたり跳んだりはしない）
_SPD_FIX = {}; _BUB_FIX = {}


def _cut_at(t):
    """時刻 t に映るカット：(名前, 始め, 次のカットの始め)"""
    cur, nxt = _CUTS[0], 1e9
    for i, ck in enumerate(_CUTS):
        if ck[0] <= t: cur = ck; nxt = _CUTS[i + 1][0] if i + 1 < len(_CUTS) else 1e9
    return cur[1], cur[0], nxt


def _wh(where, name, t, cut):
    try: return where(name, t, clip=cut)
    except TypeError: return where(name, t)


def _spd_show(k_, t):
    """札 k を出す時刻と、まだ「×」だけか"""
    t_ = dict((k, x) for k, _o, x in SPD_TAGS)[k_]
    if k_ in X_FIRST and t < t_ - 0.05: return PL.T_RISE[k_] + PL.RISE_DK.get(k_, PL.RISE_D) + 0.3, True   # 08-02・10-02・10-06「札は……」：建ったら「×」だけ、数字は言う瞬間に
    if k_ == 1 and t < PL.T_TAG_1 - 0.05: return t_, True
    return t_, False


def _spd_xy(q, sp, off):
    cx = min(max(q[0] + off[0], sp.width / 2 + 12), 1268 - sp.width / 2); cy = min(max(q[1] + off[1], sp.height / 2 + 100), SUB_TOP - sp.height / 2 - 6)
    return cx, cy


def _rect(cx, cy, sp, m=6):
    return (cx - sp.width / 2 - m, cy - sp.height / 2 - m, cx + sp.width / 2 + m, cy + sp.height / 2 + m)


def _hit(r, o): return not (r[2] < o[0] or o[2] < r[0] or r[3] < o[1] or o[3] < r[1])


def _maru_rect(where, t, cut, m=15):
    mc_, mh_ = _wh(where, "maru_c", t, cut), _wh(where, "maru", t, cut)
    if mc_ is None or mh_ is None: return None
    mr_ = 0.95 * ((mc_[0] - mh_[0]) ** 2 + (mc_[1] - mh_[1]) ** 2) ** 0.5   # v2 の点検：0.75 倍では、体の前の目の上に札がのった（05-05・05-09）→ 体ぜんぶ（体のまん中から頭のてっぺんまでの 0.95 倍の四角）
    mr_ += m                                         # v2 の点検：遠くの小さなまるロボでは、頭のすぐ上に札が来た → まわりに 15 点のゆとり
    return (mc_[0] - mr_, mc_[1] - mr_, mc_[0] + mr_, mc_[1] + mr_)


def _spd_plan(where, cut, c0, c1):
    """カット cut の間ずっと使う、札ごとの置き場（塔のふもとからのずれ）。新しい塔の札から決める。
    カットの間 0.25 秒ごとに、まるロボの体・先に決めた札に重ならない置き場を選ぶ。どの置き場でも先の札に重なるなら、そのカットでは出さない（古い札）"""
    if cut in _SPD_FIX: return _SPD_FIX[cut]
    a_, b_ = max(c0, PL.T_TAG_X), min(c1, B_END)
    ts = [a_ + 0.125 * i for i in range(int(max(0.0, b_ - a_) / 0.125) + 1)] + [b_ - 0.02]   # カットの終わりまで細かく見る
    plan = {}; done = []
    for k_, ob_, _t in sorted(SPD_TAGS, key=lambda x: -x[0]):
        if cut in CH3_SPD and k_ not in CH3_SPD[cut]: continue
        t_show = _spd_show(k_, -1e9)[0]
        tts = [x for x in ts if x >= t_show - 0.05]
        sp = speed_tag(k_, 0.0)
        Q = {x: _wh(where, ob_, x, cut) for x in tts}
        Q = {x: q for x, q in Q.items() if q is not None and 40 <= q[0] <= 1240 and 40 <= q[1] <= SUB_TOP - 30}
        if not Q: continue
        best, bkey = None, None
        for off in SPD_CANDS:
            tb = mb = m0 = 0
            for x, q in Q.items():
                r = _rect(*_spd_xy(q, sp, off), sp)
                mr = _maru_rect(where, x, cut)
                if mr is not None and _hit(r, mr): mb += 1
                mr0 = _maru_rect(where, x, cut, 0)
                if mr0 is not None and _hit(r, mr0): m0 += 1
                for k2, off2 in done:
                    q2 = _wh(where, SPD_TAGS[k2 - 1][1], x, cut)
                    if q2 is not None and _hit(r, _rect(*_spd_xy(q2, speed_tag(k2, 0.0), off2), speed_tag(k2, 0.0))): tb += 1
            key_ = (tb, m0, mb)          # 先の札に重ならない → 体に重ならない → ゆとり（15 点）にもかからない、の順に選ぶ
            if bkey is None or key_ < bkey: best, bkey = off, key_
            if key_ == (0, 0, 0): break
        if bkey[0] > 0 or bkey[1] > 0: continue    # どこに置いても新しい札・まるロボの体に重なる札は、このカットでは出さない（ゆとりにかかるだけなら出す）
        plan[k_] = best; done.append((k_, best))
    _SPD_FIX[cut] = plan
    return plan


def _bub_mode(where, p, t0, t1, cut, c0, c1, spr):
    """吹き出しの置き方（横へ出すか・右上の札をよけて下げるか）を、カットの中の出ている間で 1 つに決める"""
    key = (t0, p["obj"], cut)
    if key in _BUB_FIX: return _BUB_FIX[key]
    a_, b_ = max(t0, c0), min(t1, c1); side = push = False
    for i in range(int(max(0.0, b_ - a_) / 0.1) + 1):
        x = a_ + 0.1 * i; q = _wh(where, p["obj"], x, cut)
        if q is None: continue
        if q[1] - 40 - spr.height / 2 < spr.height / 2 + 10: side = True
    for i in range(int(max(0.0, b_ - a_) / 0.1) + 1):
        x = a_ + 0.1 * i; q = _wh(where, p["obj"], x, cut)
        if q is None: continue
        cx = min(q[0] + 170, 1270 - spr.width / 2) if side else min(max(q[0], spr.width / 2 + 10), 1270 - spr.width / 2)
        if PL.T_TAG_X - 6.4 <= x < B_END and cx + spr.width / 2 > 840: push = True
    _BUB_FIX[key] = (side, push)
    return _BUB_FIX[key]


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


def pip_sprite(img_or_frame, w_):
    """小窓（白いふち・丸い角）"""
    im = img_or_frame.convert("RGB"); h_ = int(w_ * im.height / im.width); im = im.resize((w_, h_), Image.LANCZOS)
    out = Image.new("RGBA", (w_ + 16, h_ + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(out)
    d.rounded_rectangle((0, 0, w_ + 15, h_ + 15), radius=18, fill=(255, 255, 255, 255))
    m = Image.new("L", (w_, h_), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w_ - 1, h_ - 1), radius=12, fill=255)
    out.paste(im, (8, 8), m)
    return out


def _img(name):
    if name not in _cache: _cache[name] = Image.open(os.path.join(TEX18, name)).convert("RGB")
    return _cache[name]


