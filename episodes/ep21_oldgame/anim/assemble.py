# 21本目（20本目から写した）：確認用の通しを組む（3D のクリップ＋2D の札＋字幕＋声・BGM・効果音）
# MARU_WORK=<作業フォルダ> python3 assemble.py <描いたクリップの親フォルダ> <フォントの親フォルダ> <出力.mp4> [--from 秒 --to 秒]
#   クリップ：<親>/<名前>/<名前>_NNNNN.png（--step で間引いたコマ）と <名前>_log.json（効果音・画面の場所）。clips.json（scenes.py --list）の範囲
#   つなぎ：切り替わる時刻（＝その文の字幕が出る時刻）から 0.35 秒で溶かす。章の変わり目は 0.6 秒（SKILL §3-5）
#   字幕：subs_jp.events_v（声の出ている時間で分けた字幕を替える）。BGM：bgm/bgm_bus.py（声の間は 6 dB 下げる）
#   効果音：ログの events。大事な短い音（pop・pi・snap・click）が声と重なったら、前後 0.5 秒以内の声のすき間へずらす（4本目 v10）
#   点検：<出力>_check.txt（2.2 秒以上の間・1.0 秒未満の字幕・25 字 2 行こえ・クリップの足りない所・効果音と声の重なり）
import os, sys, json, glob, wave, subprocess, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
W = os.environ["MARU_WORK"]
sys.path.insert(0, os.path.join(W, "tools"))
os.environ.setdefault("MARU_VOICE", os.path.join(W, "stage", "voice", "tobari"))   # 20本目から声は VOICEVOX の夜語トバリ
import timing as T
import overlays21 as OV
import sfx
import subs_jp as SJ
# 4章（2026-11-26）：字幕の道具は声のフォルダの placement.json を読む。リポジトリの置き場所の表と食いちがわないよう、組むたびに写す
#   （4章を足したとき、古い写し（127 文）を読んで止まった。3章の 16-08・17-02 の作り直しの長さも、写しには入っていなかった）
import shutil as _sh
_sh.copyfile(os.path.join(HERE, "..", "voice", "placement.json"), os.path.join(SJ.VOICE, "placement.json"))
import subs_one as SO
RD, FONTDIR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FROM = float(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 0.0
TO = float(sys.argv[sys.argv.index("--to") + 1]) if "--to" in sys.argv else T.END
FPS, SR, WV, HV = 24, 48000, 1280, 720
CL = json.load(open(os.path.join(HERE, "clips.json")))
import plan21 as _PL
PIP_ONLY = set(_PL.PIP_ONLY)   # 小窓だけに使うクリップ（v4 のコメントで右下のまるロボの小窓 P11m を消した。5章：想像の場面の間のまるロボ P14m）
ORDER = sorted([k for k in CL if k not in PIP_ONLY], key=lambda k: CL[k][2])
CHAPTER = {"G04"}   # 21本目：舞台が変わる所（部屋のテレビの中へ → ゲームの世界）だけ溶かす。同じ舞台の中はすぱっと切りかえる
TWO_D = set()   # この回は 2D だけの場面なし
SEPIA = set()
# v3（5本目 v2「左上の小窓を出しつつ、メインの映像もそこのシーンを」）：26-05「ぶつかって曲がるだけだった先輩たち」で、
#   メインの絵も昔の先輩がぶつかって曲がる場面（S06b・セピア）にする：(差しかえるカット, 始め, 使うクリップ, そのクリップの秒)
REPLAY = []   # 冒頭・1章は差し替えなし

# ---------------------------------------------------------------- 字幕（声の終わり +0.35 秒・次の字幕の 0.05 秒前まで。1.2 秒未満なら次の前までのばす）
P = [p for p in T.P if p["end"] <= TO]   # v1 の点検：--to のすぐ前に次の章の文（08-01）の頭 0.3 秒と字幕が入った → 範囲の中で言い終わる文だけ（始まりで決めると 0.001 秒の差で残った）
lines = []
for k, p in enumerate(P):
    nxt = P[k + 1]["start"] if k + 1 < len(P) else p["end"] + 1.5
    end = max(p["end"] + 0.35, p["start"] + 1.2)
    lines.append((p["start"], min(end, nxt - 0.05), p["text"]))
# 波形で確かめた切り替わり（文の頭からの秒）。自動で選ぶと外れた所（5本目 v2 のコメント：「これを」が早い・「あれ」が遅い・「ぱっ」がだいぶ早い・改行の位置がおかしい）
#   ID: (分け方（None＝自動の分け方のまま）, [切り替わりの秒, …])。最後の 1 枚が 1.0 秒未満なら、次の文の前までのばす
FIX_AT = {}
ID_OF = {v: k for k, v in T.TEXT.items()}
NEXT_START = {p["start"]: (P[k + 1]["start"] if k + 1 < len(P) else p["end"] + 1.5) for k, p in enumerate(P)}
SUBS = []
for a, c, t in lines:
    fx_ = FIX_AT.get(ID_OF.get(t))
    if fx_:
        ps_ = fx_[0] or SJ.plan_tame(t); ts_ = [a] + [a + x for x in fx_[1]]
        assert len(ps_) == len(ts_), (t, ps_)
        if c - ts_[-1] < 1.0: c = min(ts_[-1] + 1.0, NEXT_START[a] - 0.05)
        SUBS += [(ts_[i], ts_[i + 1] if i + 1 < len(ts_) else c, ps_[i]) for i in range(len(ps_))]
        continue
    # 7本目 v6：1 行ずつの字幕（subs_one.py。文の区切りで必ず分け、2 行の字幕は出さない）
    _p = SJ._placement().get(t)
    ev_ = SO.events(a, c, t, os.path.join(SJ.VOICE, "line_%03d.wav" % _p["no"]), SJ, speed=_p.get("speed", 1.0), c_max=NEXT_START[a] - 0.05)
    SUBS += [(float(x), float(y), z) for x, y, z in ev_]
SUBS = [(a_, c_, t_.strip("　 ")) for a_, c_, t_ in SUBS]   # 分けた頭に残る空白を取る（9本目 v2「　すぐに止まった…」）
SUBS = SO.balance(sorted(SUBS), MIN=2.02, CPS=7.9)      # 2 秒に足りない字幕は、となりから時間を借りる（7本目 v8 の作り）   # 時刻を 1/100 秒に切り捨てても 2 秒・8 字を割らないよう、少しゆとりを持たせる（9本目 v2：2.00 秒が 1.99 秒・8.0 字が 8.01 字になった）
json.dump(SUBS, open(os.path.join(HERE, "subs_events_pre.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)   # 声の切れ目へ合わせる前（subs_sync.py を試すため）
import subs_sync as SY     # 9本目 v2：切り替わりを声の切れ目へ（関所 subs_sync_check.py で 10 枚がずれていた。時刻で長さを合わせず、足りない 1 枚はとなりとまとめる）
SUBS = SY.fix(SUBS, json.load(open(os.path.join(HERE, "..", "voice", "placement.json"), encoding="utf-8")),
              os.path.join(os.environ.get("MARU_WORK", ""), "stage", "voice", "tobari"))
# 16本目：1 行が 25 字をこえる字幕は、まん中に近い「、」で 2 行にする（関所の「1 行 25 字まで」。1 か所だけでなく全部に効く）
def _wrap(t_):
    out = []
    for ln in t_.split("\\N"):
        if len(ln) > 25:
            cut = [i + 1 for i, ch in enumerate(ln[:-1]) if ch in "、。？！"]
            if cut:
                c_ = min(cut, key=lambda i: abs(i - len(ln) / 2)); out += [ln[:c_], ln[c_:]]; continue
        out.append(ln)
    return "\\N".join(out)
SUBS = [(a_, c_, _wrap(t_)) for a_, c_, t_ in SUBS]
# v1 の確認役：読みにくい 2 行の分け方（上の行が短すぎる・「オンとオフを｜切りかえる」で言葉の続きが切れる）→ 手で分ける（1 行 25 字まで）
WRAP_FIX = {"これからは、この部品を「昔のスイッチ」と呼ぶことにします。": "これからは、この部品を\\N「昔のスイッチ」と呼ぶことにします。",
            "作りはちがいますが、どちらもオンとオフを切りかえる、同じ役目の部品だからです。": "作りはちがいますが、どちらも\\Nオンとオフを切りかえる、同じ役目の部品だからです。"}
SUBS = [(a_, c_, WRAP_FIX.get(t_.replace("\\N", ""), t_)) for a_, c_, t_ in SUBS]
# 16本目 v1：「……」でためたあとの答えは別の字幕にする（台本 v0.2 のコメント「やっぱり以降はテロップ別にして」・SKILL）。
#   声の切れ目へ合わせる道具（subs_sync）が、短い答えの文（「やっぱり、だめ。」1.0 秒）を前の「……」の字幕にまとめていた。
#   「……\N」で 2 つの文がつながった字幕は、答えの文の声の頭で分け、答えが 2 秒に足りなければ、次の字幕の上の行にする
def _split_tame(S):
    S = sorted(S); out = []; i = 0
    while i < len(S):
        a_, c_, t_ = S[i]
        if "……\\N" in t_:
            x_, y_ = t_.split("……\\N", 1); x_ += "……"
            tb = next((p["start"] for p in P if p["text"].startswith(y_[:6]) and a_ < p["start"] < c_), None)
            if tb is not None:
                out.append((a_, tb - 0.05, x_))
                if c_ - tb >= 2.0 or i + 1 >= len(S) or "\\N" in S[i + 1][2] or len(S[i + 1][2]) > 25:
                    out.append((tb, c_, y_))
                else:
                    S[i + 1] = (tb, S[i + 1][1], y_ + "\\N" + S[i + 1][2])
                i += 1; continue
        out.append(S[i]); i += 1
    return out
SUBS = _split_tame(SUBS)
# 16本目 v2（v1 のコメント「テロップの切り替わりが早い」2 件・「……え？」の 1 枚が遅い）：
#   ① 1 枚の中で文が変わる字幕（「……え？\Nそれは、」）は、文の切れ目で分ける（字幕をまとめるのは同じ文の中だけ。SKILL）
#   ② 字幕 1 枚ずつ、最初の言葉を声が言い始める 0.05 秒前に替える。続けて読んでいる所では分けない（subs_mora.py）
#   ③ 2 秒に足りない 1 枚は、短い声（「……え？」など 8 字まで、1 秒以上）なら残して 字幕_ため.json に書き、ほかは同じ文のとなりとまとめる
import re as _re
import subs_mora as SM
def _split_sent(S):
    out = []
    for a, c, t in S:
        parts = [x for x in _re.split(r"(?<=[。？！])(?:\\N)?", t) if x.strip()]
        if len(parts) == 1: out.append((a, c, t)); continue
        L = sum(len(x) for x in parts); x0 = a
        for x in parts:
            x1 = x0 + (c - a) * len(x) / L; out.append((x0, x1, x.replace("\\N", ""))); x0 = x1
    return out
SUBS = _split_sent(SUBS)
_SC = {e["no"]: e for e in json.load(open(os.path.join(HERE, "..", "voice", "script_v1_0.json"), encoding="utf-8"))}
SUBS, SM_MOVED, SM_MERGED = SM.fix(SUBS, P, _SC, os.environ["MARU_VOICE"])
TAME = []
def _min2(S):
    """2 秒に足りない 1 枚：短い 1 文（8 字まで・1 秒以上）は残す。ほかは同じ声（文の番号）の中のとなりとまとめる。声をまたいではまとめない"""
    S = [list(x) for x in sorted(S)]
    while True:
        loc = SM._locate([tuple(x) for x in S], P); ch = False
        for i, (a, c, t) in enumerate(S):
            if c - a >= 2.0: continue
            keep = len(t.replace("\\N", "")) <= 8 and c - a >= 1.0
            if keep and _re.search(r"(？|！|……)$", t):          # ため・問いの短い 1 枚（「……え？」）は、答えと別の字幕のまま
                TAME.append(t); continue
            if keep and t.endswith("。") and (i + 1 >= len(S) or loc[i + 1] is None or loc[i] is None or loc[i + 1][0] != loc[i][0]):
                TAME.append(t); continue                         # 1 つの声が短い 1 文だけ（「やっぱり、だめ。」）
            for j in (i + 1, i - 1):
                if not (0 <= j < len(S)) or loc[j] is None or loc[i] is None: continue
                li = loc[i][0]; lj = loc[j][0]
                if li != lj: continue                            # 声（文の番号）をまたいではまとめない
                x, y = (S[j], S[i]) if j < i else (S[i], S[j])
                tt = x[2] + ("\\N" if len(x[2].replace("\\N", "")) + len(y[2].replace("\\N", "")) > 25 else "") + y[2]
                if tt.count("\\N") > 1 or any(len(z) > 25 for z in tt.split("\\N")): continue
                S[min(i, j)] = [x[0], y[1], tt]; del S[max(i, j)]; ch = True; break
            if ch: break
        if not ch: return [tuple(x) for x in S]
SUBS = _min2(SUBS)
SUBS = [(a_, c_, _wrap(t_.strip("　 "))) for a_, c_, t_ in SUBS]   # 文で分けたあとにも頭に空白が残った（19本目 v1 の点検「　絵は、とても…」）→ もう一度取る
# 17本目 v1：あとの道具（声の切れ目へ合わせる・2 秒に足りない 1 枚をまとめる）が FIX_AT の分け方をまとめ直すので、最後にもう一度 FIX_AT どおりに分ける
def _refix(S):
    out = []
    for a_, c_, t_ in S:
        hit = None
        for id_, (ps_, ts_) in FIX_AT.items():
            if ps_ and len(ps_) > 1 and t_.replace("\\N", "") == "".join(ps_).replace("\\N", ""): hit = (id_, ps_, ts_)
        if not hit: out.append((a_, c_, t_)); continue
        id_, ps_, ts_ = hit; st_ = T.s(id_); cuts = [a_] + [st_ + x for x in ts_] + [c_]
        out += [(cuts[i], cuts[i + 1] - (0.0 if i + 1 == len(ps_) else 0.0), ps_[i]) for i in range(len(ps_))]
    return out
SUBS = _refix(SUBS)
# 17本目 v1：1 秒 8 字をこえる 1 枚は、次の字幕の 0.05 秒前まで（声のない間に）出しておく（08-05「……いったい」が 2.1 秒で 19 字だった）
SUBS = sorted(SUBS)
for i_ in range(len(SUBS)):
    a_, c_, t_ = SUBS[i_]; n_ = len(t_.replace("\\N", "").replace(" ", ""))
    if n_ / (c_ - a_) > 8.0 and i_ + 1 < len(SUBS):
        SUBS[i_] = (a_, max(c_, min(SUBS[i_ + 1][0] - 0.05, a_ + n_ / 7.5)), t_)
    a_, c_, t_ = SUBS[i_]
    if c_ - a_ < 2.0 and i_ + 1 < len(SUBS) and SUBS[i_ + 1][0] - 0.05 - a_ >= 2.0:   # 2 秒に足りない 1 枚も、次の字幕まで間があれば 2 秒まで出す（05-03：声の頭の「あ」を消して 1.8 秒になった）
        SUBS[i_] = (a_, a_ + 2.05, t_)
for a_, c_, t_ in SUBS:      # 19本目：「……」で始まるための字幕（「……もう、届いたようです。」1.94 秒）も、1 秒以上なら残す（SKILL 1.5 の 5：ための字幕は 1 秒以上）
    if t_.startswith("……") and 1.0 <= c_ - a_ < 2.0: TAME.append(t_)
json.dump(sorted(set(TAME)), open(os.path.join(HERE, "..", "字幕_ため.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
SUB_STARTS = sorted(x[0] for x in SUBS)
if os.environ.get("SUBS_ONLY"): json.dump(SUBS, open(os.path.join(HERE, "subs_events.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0); sys.exit(0)

# ---------------------------------------------------------------- クリップのコマ・ログ
LOG, FR = {}, {}
for nm in list(ORDER) + sorted(PIP_ONLY):
    d = os.path.join(RD, nm)
    lg = os.path.join(d, nm + "_log.json")
    if os.path.exists(lg):
        LOG[nm] = json.load(open(lg))
        # 19本目 v3 の点検：clips.json（カットの範囲の表）が古いまま組み立て、足したカットが入らず・声を作り直したカットが 0.2 秒ずれていた
        #   → 描いた記録の始まり・終わりが表とちがえば止める（カットや声の時刻を変えたら、--list で表を作り直し、ちがうカットを描き直す）
        if abs(LOG[nm]["t0"] - CL[nm][0]) > 0.02 or LOG[nm]["t1"] < CL[nm][1] - 0.02:
            raise SystemExit("カットの表と描いた記録がちがう：%s 記録 %.2f〜%.2f 表 %.2f〜%.2f（表を --list で作り直したか・描き直したかを見る）" % (nm, LOG[nm]["t0"], LOG[nm]["t1"], CL[nm][0], CL[nm][1]))
    fs = sorted(glob.glob(os.path.join(d, nm + "_[0-9]*.png")))
    FR[nm] = {int(os.path.basename(f)[len(nm) + 1:-4]): f for f in fs}
_img = {}
# 場面の終わりと、溶けて切りかわる間は、その場面を止めた絵にする（9本目 v3：次の場面のために人物を置き直すのが、
# 溶ける間や切りかわりの直前に見えて、消えたり、追うカメラが壁に入って暗くなった）。
# 止める時刻：次の場面の 0.1 秒前。それより前 0.6 秒の間に、映っている人物が 1 コマで 150px 以上飛ぶ所があれば、その手前
def _hold(nm, tn):
    h = tn - 0.1; lg = LOG.get(nm)
    if not lg: return h
    for ob in ("maru_c", "ojisan", "ball"):
        tr = lg["track"].get(ob) or []
        for p_, q_ in zip(tr, tr[1:]):
            t_ = lg["t0"] + q_[0] / lg["fps"]
            if not (tn - 0.6 <= t_ <= tn + 0.4): continue
            on_ = lambda r: 0 <= r[1] <= 1280 and 0 <= r[2] <= 720 and r[3] > 0
            if not (on_(p_) or on_(q_)): continue
            if ((p_[1] - q_[1]) ** 2 + (p_[2] - q_[2]) ** 2) ** 0.5 / max(1, q_[0] - p_[0]) > 150:
                h = min(h, lg["t0"] + p_[0] / lg["fps"])
    return h
HOLD = {ORDER[i]: _hold(ORDER[i], CL[ORDER[i + 1]][2]) for i in range(len(ORDER) - 1)}


SHORT = set()


def frame(nm, t):
    """クリップ nm の時刻 t の絵（間引いたコマのうち、t より前でいちばん近いもの）"""
    if nm in TWO_D:                       # 想像の場面（2D）。下書きの 3D と同じく 1 秒 8 コマで動かす（ほかの絵と動きの細かさをそろえる）
        import jp5
        return jp5.frame(math.floor(t * 8) / 8)
    if nm not in FR or not FR[nm]: return None
    t0 = CL[nm][0]; k = int(round((t - t0) * FPS))
    ks = [x for x in FR[nm] if x <= k]
    kk = max(ks) if ks else min(FR[nm])
    # 19本目 v3 の点検：描画が途中で止まったカット（60 枚のうち 27 枚）を、最後のコマで止めて組み立て、「足りない」と出なかった
    #   → 使うコマが、いまの時刻より 0.5 秒以上前なら、絵が足りないと数える
    if k - kk > 0.5 * FPS: SHORT.add(nm)
    key = (nm, kk)
    if key not in _img:
        if len(_img) > 40: _img.clear()
        im = Image.open(FR[nm][kk]).convert("RGB").resize((WV, HV), Image.BICUBIC)
        if nm in SEPIA: im = OV.sepia(im)
        _img[key] = im
    return _img[key]


# 音の大きさ（7本目 v5「声大きい」「SEの音でかい」「叩く音うるさい」）：声 -24（v5 は -20）、効果音 0.5（v5 は 0.8）、人の打つ音はさらに 0.35 倍
VOICE_DB = -24.0; FX_GAIN = 0.5; TYPE_GAIN = 0.35


def active(t):
    """時刻 t に映すクリップと、溶かす割合：[(名前, 重み)]"""
    cur = None
    for i, nm in enumerate(ORDER):
        if CL[nm][2] <= t: cur = i
    if cur is None: return [(ORDER[0], 1.0)]
    nm = ORDER[cur]; tc = CL[nm][2]; dur = 0.6 if nm in CHAPTER else 0.35
    # 20本目 下書きの点検：同じ舞台の中のカットを 0.35 秒で溶かすと、同じまるロボが 2 体に見えた（SKILL 12本目「同じまるロボを別の向きから撮った 2 つのカットは溶かさず、すぱっと切りかえる」）
    #   → 舞台が変わる所（CHAPTER）だけ溶かし、同じ舞台の中はすぱっと切りかえる
    if nm not in CHAPTER: dur = 0.0
    if cur > 0 and dur > 0 and t < tc + dur:
        k = (t - tc) / dur; k = k * k * (3 - 2 * k)
        return [(ORDER[cur - 1], 1 - k), (nm, k)]
    return [(nm, 1.0)]


def where(name, t, clip=None):
    """2D の札をつける物の、画面の場所（1280×720）"""
    cands = [clip] if clip else [n for n, _ in active(t)][::-1]
    for nm in cands:
        if nm not in LOG or name not in LOG[nm]["track"]: continue
        tr = LOG[nm]["track"][name]; k = (t - CL[nm][0]) * FPS
        if not tr: continue
        best = min(tr, key=lambda r: abs(r[0] - k))
        if best[3] <= 0: return None
        return (best[1], best[2])
    return None


# ---------------------------------------------------------------- 音
N = int((T.END + 1) * SR)
voice = np.zeros(N, np.float32)
VD = os.environ["MARU_VOICE"]
on = np.zeros(N, np.float32)
for p in P:
    with wave.open(os.path.join(VD, "line_%03d.wav" % p["no"])) as wv:
        sr0 = wv.getframerate(); x = np.frombuffer(wv.readframes(wv.getnframes()), np.int16).astype(np.float32) / 32768
    if sr0 != SR: x = np.interp(np.arange(int(len(x) * SR / sr0)) * sr0 / SR, np.arange(len(x)), x).astype(np.float32)
    v = x[np.abs(x) > 0.01]; r = np.sqrt((v ** 2).mean() + 1e-12); x *= 10 ** (VOICE_DB / 20) / r
    # 文の頭と終わりをなめらかに（切り出しの端がいきなり大きいと「プツッ」「ザッ」と鳴る。ep02 v13「ノイズ入ってる」）
    fi, fo = int(0.012 * SR), int(0.025 * SR)
    x[:fi] *= np.linspace(0, 1, fi, dtype=np.float32) ** 2; x[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32) ** 2
    i = int(p["start"] * SR); voice[i:i + len(x)] += x[:N - i]; on[i:i + len(x)] = 1
sys.path.insert(0, os.path.join(HERE, "..", "bgm"))
import bgm_bus
SCST = {}
for p in P: SCST.setdefault(T.L[p["no"]]["scene"], p["start"])
music = bgm_bus.make(T.END + 1, SCST, SR, W)[:N]
g = np.where(on > 0, 10 ** (-6 / 20), 1.0).astype(np.float32)
# 7章 21-14：5 人の演奏を聞かせる間は BGM を止める（0.4 秒で下げ、演奏のあと 0.6 秒で戻す）
if hasattr(_PL, "T_BAND0"):
    _a, _b = int((_PL.T_BAND0 - 0.4) * SR), int((_PL.T_BAND1 + 0.8) * SR)
    if _a < N:
        _r = int(0.4 * SR); g[_a:_a + _r] *= np.linspace(1, 0, _r)[:max(0, min(_r, N - _a))]; g[_a + _r:_b] = 0.0
        _r2 = int(0.6 * SR); g[_b:_b + _r2] *= np.linspace(0, 1, _r2)[:max(0, min(_r2, N - _b))]
kk = int(0.4 * SR)   # 0.4 秒の移動平均（累積和で。np.convolve だと何十分もかかる）
gp = np.pad(g.astype(np.float64), (kk // 2, kk - kk // 2), mode="edge"); cs_ = np.concatenate([[0.0], np.cumsum(gp)])
g = ((cs_[kk:] - cs_[:-kk]) / kk)[:N].astype(np.float32)
# 効果音（クリップのログを合わせ、同じ物は 1 つに）
EV = {}
def _seen(src, t):
    """鳴らした物（track の名前）が、時刻 t に映っているクリップの画面の中にあるか。src + "_f"（足もと）があれば、どちらかが入っていればよい"""
    if _seen1(src + "_f", t): return True
    return _seen1(src, t)


def _seen1(src, t):
    nm = max(active(t), key=lambda q: q[1])[0]
    lg = LOG.get(nm)
    if not lg or src not in lg["track"]: return False
    k = (t - CL[nm][0]) * lg["fps"]; pts = lg["track"][src]
    q = min(pts, key=lambda p: abs(p[0] - k))
    return 0 <= q[1] <= 1280 and 0 <= q[2] <= 720 and q[3] > 0
_LIVEPIP = [(t0_, t1_, p_["clip"]) for t0_, t1_, k_, p_ in OV.ev_list() if k_ == "pip" and p_.get("live")]
def _seen_pip(src, t):
    """20本目 7章（確認役 v8 の 7）：小窓（live）に映るまるロボの音は鳴らす。小窓が出ている時刻で、小窓のクリップの画面の中にあるか"""
    if not src.startswith("maru"): return False
    for t0_, t1_, cl_ in _LIVEPIP:
        if not (t0_ + 0.3 <= t < t1_ - 0.2): continue
        lg = LOG.get(cl_)
        if not lg or cl_ not in CL: continue
        for s_ in (src + "_f", src):
            if s_ not in lg["track"]: continue
            k = (t - CL[cl_][0]) * lg["fps"]; q = min(lg["track"][s_], key=lambda p: abs(p[0] - k))
            if 0 <= q[1] <= 1280 and 0 <= q[2] <= 720 and q[3] > 0: return True
    return False
DROP = []
_SHOWN_END = {nm: (CL[ORDER[i + 1]][2] if i + 1 < len(ORDER) else CL[nm][1]) for i, nm in enumerate(ORDER)}   # 映る範囲＝始まり〜次のカットの始まり
for nm in ORDER:
    if nm not in LOG: continue
    for e_ in LOG[nm]["events"]:
        t, kind, gain = e_[:3]; src = e_[3] if len(e_) > 3 else ""
        if src in ("row0", "row1") and kind == "koto": src = ""      # 20本目：声がまねする「コトッ」は必ず鳴らす（描いたあとに直した。記録に古い名前が残っていても）
        if kind in ("chichi", "shimmer"): src = ""      # 20本目 下書きの点検：光の点のちかちか・画面から出てくる音が、目じるしの点（頭脳のまん中・スマホ）が画面の外で消えていた。点・まるロボは映っている
        # 17本目 v1 の点検：同じ場面の全部のカットの記録に、場面全部の音が入っている。直す前に描いたカットの古い時刻の音まで鳴っていた
        #   → 音は、その時刻に映っているカット（小窓だけのクリップは除く）の記録からだけ取る
        if nm in PIP_ONLY or not (CL[nm][2] - 0.05 <= t < _SHOWN_END[nm] + 0.05): continue
        if kind == "street": continue                                   # 町の音は鳴らさない（SKILL §3。前に描いたカットの記録に残っている分も）
        if (round(t, 2), kind) in EV: continue
        if src and not _seen(src, t) and not _seen_pip(src, t): DROP.append((round(t, 2), kind)); EV[(round(t, 2), kind)] = 0.0; continue
        EV[(round(t, 2), kind)] = gain * (TYPE_GAIN if kind == "key" and src.startswith("typist") else 1.0)
# 17本目 v1 の点検：まるロボの電子音（beep_）が 1 秒の中に同じ種類で重なったら、大きい 1 つだけ鳴らす（首振りが自分で鳴らす音と、場面で足した音が重なっていた）
_bp = sorted(k for k in EV if k[1].startswith("beep_") and EV[k] > 0)
for i_, (t_, k_) in enumerate(_bp):
    for (t2, k2) in _bp[i_ + 1:]:
        if t2 - t_ > 1.0: break
        if k2 == k_ and EV[(t_, k_)] > 0 and EV[(t2, k2)] > 0:
            lo = (t_, k_) if EV[(t_, k_)] < EV[(t2, k2)] else (t2, k2); EV[lo] = 0.0
OVKEYS = set()
for (t_, k_, g_) in OV.sfx_list():      # 16本目：札・図に合わせて鳴らす音（絵の物の記録にない音）
    EV[(round(t_, 2), k_)] = g_; OVKEYS.add((round(t_, 2), k_))
# 17本目 v1 のコメント「SEの音量大きい」（4:53 のブー）：種類ごとに測ると、ブーは平均 −29 dB で声と同じ大きさだった。
#   長く鳴る音は、声（平均 −27 dB）より 10 dB 以上小さく（平均 −38 dB 以下）なるよう、種類ごとの上限を決める
KIND_CAP = {"dosun": 0.3, "sand_heavy": 0.2, "sand_soft": 0.16, "buzz_ng": 0.14, "chime_ok": 0.16, "pi": 0.2, "buzz": 0.25, "land": 0.2, "bubu": 0.2, "rattle": 0.35, "thump": 0.2}   # 3章：ブッブー・ドンは長いので、平均が声より 10 dB 以上小さく（−38 dB）
for (t_, k_) in list(EV):
    if k_ in KIND_CAP and EV[(t_, k_)] > KIND_CAP[k_]: EV[(t_, k_)] = KIND_CAP[k_]
# 21本目 下書き v1 の通しの聞き取り：「ドスン」（2:38・3:10）・積み上がる音（3:14）・ざあっ（0:42）・つぶのふる音（3:37）が大きく、声と重なって聞き取りにくい
#   → ドスン・つぶの音に上の限りを付けた（KIND_CAP）。100 個が積み上がる小さなドスン（0.12）は、声の「どんどん積み上がって」の下なので、さらに半分
for (t_, k_) in list(EV):
    if k_ == "dosun" and 0 < EV[(t_, k_)] < 0.2: EV[(t_, k_)] *= 0.5
# 打つ音（人がタイプライターを打つ音）は、続けて鳴らすのを 3 秒まで（7本目 v5「叩く音うるさい」）
_run = None
for (t, kind) in sorted(EV):
    if kind != "key" or EV[(t, kind)] == 0: continue
    if _run is None or t - _last > 0.6: _run = t
    _last = t
    if t - _run > 3.0: EV[(t, kind)] = 0.0
_LOUD = {"band": 4, "mel": 9, "bass": 9, "zaza": 9, "tapedon": 9, "same3": 7, "pu": 9}   # 7章：声より何 dB 小さくするか（ほかは 15）。演奏は声を止めて聞かせる（絵コンテ表 7章）
_von = np.abs(voice) > 0.02; _VREF = float(np.sqrt(np.mean(voice[_von] ** 2))) if _von.any() else 0.07   # 声の出ている所の大きさ（効果音の上の限りに使う）
SHIFT = {"pop", "pi", "snap", "click", "pipi", "notify"}
fx = np.zeros(N, np.float32); moves = []; overl = []
# 効果音と声の重なりは、声が本当に出ている所（文の中の「……」の間は除く）で見る
_hop = int(0.02 * SR); _m = N // _hop
_env = np.abs(voice[:_m * _hop]).reshape(_m, _hop).max(1) > 0.02
_env = np.convolve(_env.astype(float), np.ones(5), mode="same") > 0      # 前後 0.04 秒の余白
voiced = lambda t0, t1: _env[max(0, int(t0 * SR) // _hop):max(0, int(t1 * SR) // _hop + 1)].any()
motor_on = []
for (t, kind), gain in sorted(EV.items()):
    if kind == "motor_on": motor_on.append(t); continue
    if kind == "motor_off":
        if motor_on:
            t0m = motor_on.pop(0); m1 = sfx.make("motor"); n_ = int((t - t0m) * SR)
            if n_ > 0:
                seg = np.tile(m1, n_ // len(m1) + 1)[:n_].astype(np.float32); fade = min(len(seg) // 2, int(0.25 * SR))
                seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
                i = int(t0m * SR); fx[i:i + n_] += seg[:N - i] * 0.8
        continue
    x = sfx.make(kind, SR)
    if x is None: continue
    x = x.astype(np.float32) * gain
    # 21本目 v1 のコメント（1:28「SEの音量大きい」）：種類ごとに測ると、ジャーン・ドスンが声より 7〜9 dB 下しかなかった（ほかの音も 13〜18 dB 下）
    #   → どの効果音も、いちばん大きい 0.4 秒が、声の出ている所の大きさより 15 dB 以上小さくなるよう、ここで下げる（種類ごとの上の限りの手書きにたよらない）
    _w = max(1, int(0.4 * SR)); _pk = max((np.sqrt(np.mean(x[i:i + _w] ** 2)) for i in range(0, max(1, len(x) - _w + 1), max(1, _w // 4))), default=0.0)
    _lim = _VREF * 10 ** (-_LOUD.get(kind, 15) / 20) / FX_GAIN   # 7章：楽器・演奏・クイズの音は「聞かせる音」（声のない間に鳴る）なので、上の限りをゆるめる
    if _pk > _lim: x = x * (_lim / _pk)
    dur = len(x) / SR
    # 20本目 下書きの点検：ボタンの「カチッ」（3D の物が鳴らす音）が声をよけて 0.82 秒ずれた。SKILL（12本目）の決まり：
    #   物が鳴らす音は声と重なっても動かさない。ずらすのは札の音（OV.sfx_list）だけで、札より前へは 0.15 秒まで
    if kind in SHIFT and (round(t, 2), kind) in OVKEYS and voiced(t, t + dur):
        best = None
        for d_ in np.arange(-0.15, 0.4 + 0.01, 0.02):
            if not voiced(t + d_, t + d_ + dur) and (best is None or abs(d_) < abs(best)): best = d_
        if best is not None: moves.append((round(t, 2), kind, round(best, 2))); t += best
        else: overl.append((round(t, 2), kind)); x = x * 0.5      # 言葉の瞬間に出る札の音：ずらせないときは半分の大きさに（声をじゃましない）
    i = int(t * SR)
    if i < 0: continue
    fx[i:i + len(x)] += x[:N - i]
# 16本目：駅の環境音（9本目の床の音）は使わない。夜の虫の声などは効果音（crickets）で鳴らす
bed = 0.0
_fo = np.ones(N, np.float32); _a, _b = int(_PL.T_FADE7 * SR), int(T.END * SR)   # 動画の終わり：最後の 1.5 秒で曲・効果音を小さく（絵も暗くする。overlays21 の fade7）
_fo[_a:_b] = np.linspace(1.0, 0.0, max(0, _b - _a)); _fo[_b:] = 0.0
mix = voice + (music * g + fx * FX_GAIN + bed) * _fo
if os.environ.get("MARU_DUMP_STEMS"):     # 20本目：声・BGM・効果音を別に残して、大きさの差を測る（SKILL §6：BGM は声より約 26 dB 下・効果音は声より小さく）
    _st = os.path.splitext(OUT)[0] + "_stems"; os.makedirs(_st, exist_ok=True)
    for _nm, _x in (("voice", voice), ("bgm", music * g), ("fx", fx * FX_GAIN)):
        with wave.open(os.path.join(_st, _nm + ".wav"), "wb") as _w:
            _w.setnchannels(1); _w.setsampwidth(2); _w.setframerate(SR); _w.writeframes((np.clip(_x[int(FROM * SR):int(TO * SR)], -1, 1) * 32767).astype(np.int16).tobytes())
mix /= max(1.0, np.abs(mix).max() / 0.89)
a0, a1 = int(FROM * SR), int(TO * SR)
tmp = os.path.splitext(OUT)[0] + "_tmp"; os.makedirs(tmp, exist_ok=True)
with wave.open(os.path.join(tmp, "mix.wav"), "wb") as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((mix[a0:a1] * 32767).astype(np.int16).tobytes())

# ---------------------------------------------------------------- 字幕の ASS
def ts(x): x = math.floor(max(0.0, x - FROM) * 100 + 1e-6) / 100; return "%d:%02d:%05.2f" % (x // 3600, x % 3600 // 60, x % 60)   # 頭も終わりも 1/100 秒に切り捨て（四捨五入で 2.00 秒の字幕が 1.99 秒になった。9本目 v2）
style = SJ.STYLE_MAIN   # 19本目 v1 のユーザー「フォントもいつもと違う」：可変の字から作った太字は中の名前が Thin のままで、字幕の道具が太字を重ねて太く崩れた → 決まりの Noto Sans CJK JP の Bold（静的な字）を置き、その名前で呼ぶ      # 16本目 v1 のユーザー「テロップのフォント違う」：この作業場所の 700Bold にあるのは Noto Sans JP（CJK と同じ字の形）。
#   名前が合わないと、ffmpeg は別の字（丸い字）に置きかえていた。名前は fc-scan で調べた物を使う
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1280", "PlayResY: 720", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       style, "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for a, c, t in SUBS:
    if c < FROM or a > TO: continue
    ass.append("Dialogue: 0,%s,%s,Main,,0,0,0,,%s" % (ts(a), ts(c), t.replace("\n", "\\N")))
open(os.path.join(tmp, "subs.ass"), "w", encoding="utf-8").write("\n".join(ass) + "\n")
json.dump(SUBS, open(os.path.join(HERE, "subs_events.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

# ---------------------------------------------------------------- 絵（1 コマずつ組んで、ffmpeg へ流す）
ffdir = os.path.join(FONTDIR, "700Bold")
# 字幕のフォントが本当に置いてあるかを確かめる（無いと ffmpeg は黙って別の字にする。16本目 v1 のユーザー「テロップのフォント違う」）
_fam = style.split(",")[1]
_have = subprocess.run(["fc-scan", "--format", "%{family}\n"] + glob.glob(os.path.join(ffdir, "*.tt[fc]")) + glob.glob(os.path.join(ffdir, "*.otf")), capture_output=True, text=True).stdout
if _fam not in [x.strip() for l in _have.splitlines() for x in l.split(",")]:
    raise SystemExit("字幕のフォント「%s」が %s にない（あるのは %s）" % (_fam, ffdir, _have.split()))
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (WV, HV), "-r", str(FPS), "-i", "-",
       "-i", os.path.join(tmp, "mix.wav"), "-vf", "subtitles=%s:fontsdir=%s" % (os.path.join(tmp, "subs.ass"), ffdir),
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-shortest", OUT]
pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
missing = set(); last = None
nf = int((TO - FROM) * FPS)
for fi in range(nf):
    t = FROM + fi / FPS
    act = active(t); im = None
    for i_, (nm, wgt) in enumerate(act):
        # 溶けて切りかわる間、前の場面はその直前の絵で止める（9本目 v3：場面の先で人物を次の場所へ置き直すので、溶ける間に消えたり、追うカメラが壁に入って暗くなった）
        f_ = frame(nm, min(t, HOLD.get(nm, 1e9)))
        for r_nm, r0, r_clip, r_src in REPLAY:     # 前の場面をもう一度（メインの絵を差しかえる。頭は 0.35 秒で溶かす）
            if nm == r_nm and t >= r0:
                g_ = frame(r_clip, r_src + (t - r0))
                if g_ is not None:
                    kq = min(1.0, (t - r0) / 0.35); kq = kq * kq * (3 - 2 * kq)
                    f_ = g_ if (f_ is None or kq >= 1) else Image.blend(f_, g_, kq)
        if f_ is None: missing.add(nm); continue
        im = f_.copy() if im is None else Image.blend(im, f_, wgt)
    if im is None: im = last if last is not None else Image.new("RGB", (WV, HV), (20, 24, 32))
    last = im
    base = im.convert("RGBA")
    OV.draw(t, base, where, frame_of=frame, fontdir=FONTDIR)
    pr.stdin.write(base.convert("RGB").tobytes())
    if fi % 1200 == 0: print("%.0f 秒" % t, flush=True)
pr.stdin.close(); pr.wait()

# ---------------------------------------------------------------- 点検
chk = []
gaps = [(P[k]["end"], P[k + 1]["start"] - P[k]["end"], T.L[P[k + 1]["no"]]["id"]) for k in range(len(P) - 1) if P[k + 1]["start"] - P[k]["end"] >= 2.2]
chk.append("2.2 秒以上の間：" + ("、".join("%.1f 秒（%s の前）" % (g_, i_) for _, g_, i_ in gaps) or "なし"))
short = [(a, c - a, t) for a, c, t in SUBS if c - a < 1.0]
chk.append("1.0 秒未満の字幕：" + ("、".join("%.1f秒 %.2f 秒「%s」" % (a, d_, t[:12]) for a, d_, t in short) or "なし"))
over = [t for a, c, t in SUBS if any(SJ.width(r) > 25 for r in t.split("\\N")) or t.count("\\N") > 1]
chk.append("鳴らした効果音（時刻・種類・大きさ）：" + "、".join("%.1f %s %.2f" % (t, k, g) for (t, k), g in sorted(EV.items()) if g > 0))
chk.append("映っていないので鳴らさなかった効果音：" + ("、".join("%.1f %s" % x for x in sorted(DROP)) or "なし"))
chk.append("25 字・2 行をこえる字幕：" + ("、".join(over) or "なし"))
chk.append("終わりを早めに止めた場面（置き直しの手前）：" + ("、".join("%s %.2f 秒前" % (k_, CL[ORDER[ORDER.index(k_) + 1]][2] - v_) for k_, v_ in HOLD.items() if CL[ORDER[ORDER.index(k_) + 1]][2] - v_ > 0.11) or "なし"))
chk.append("絵の足りないクリップ：" + ("、".join(sorted(missing | SHORT)) or "なし"))
if SHORT: print("\n".join(chk)); raise SystemExit("描画が途中までのカットがある（0.5 秒以上コマがない）：" + "、".join(sorted(SHORT)))
# 19本目 v6 の点検：場面の作りが途中でエラーになり絵が 0 枚のカット（H15h・H16b）を、前のカットの絵のまま組み立て、止まらなかった
if missing: print("\n".join(chk)); raise SystemExit("絵が 1 枚もないカットがある（描画の失敗）：" + "、".join(sorted(missing)))
chk.append("声のすき間へずらした効果音：" + ("、".join("%.2f %s → %+.2f 秒" % m for m in moves) or "なし"))
chk.append("声と重なるので半分の大きさにした効果音（札が言葉の瞬間に出る音）：" + ("、".join("%.2f %s" % m for m in overl) or "なし"))
small = [p.get("text") for t0_, t1_, kind, p in OV.EVENTS if kind == "tag" and p.get("size", 48) < 44]
chk.append("44 より小さい札の字：" + ("、".join(small) or "なし（札 48・年や数 56〜60）"))
cps = []
for p in P:
    d_ = p["end"] - p["start"]; c_ = len(p["text"].replace("…", "").replace("、", "").replace("。", ""))
    if d_ > 0 and not (4.0 <= c_ / d_ <= 9.5): cps.append("%s %.1f字/秒" % (T.L[p["no"]]["id"], c_ / d_))
chk.append("極端に遅い・速い声（4〜9.5 字/秒の外）：" + ("、".join(cps) or "なし"))
open(os.path.splitext(OUT)[0] + "_check.txt", "w", encoding="utf-8").write("\n".join(chk) + "\n")
print("\n".join(chk))
print("→ %s（%.1f MB）" % (OUT, os.path.getsize(OUT) / 1e6))
