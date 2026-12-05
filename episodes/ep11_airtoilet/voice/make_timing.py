# 11本目（20本目から写した）：声の長さ（tobari/lines.json）から、台本 json の start/end を作り、narration.py で placement.json を作る
#   17本目の make_timing.py から写した。間：同じ場面の中 0.6 秒／場面（S01…）が変わる所 0.9 秒／動きを見せる所は EXTRA（長い方）
#   MARU_WORK=<作業フォルダ> python3 make_timing.py   → stage/script/script_v2_timed.json と、このフォルダの placement.json
import os, sys, json, shutil
W = os.environ["MARU_WORK"]; HERE = os.path.dirname(os.path.abspath(__file__))
VD = W + "/stage/voice/tobari"
P = W + "/stage/script/script_v2_timed.json"
L = json.load(open(os.path.join(HERE, "script_v1_0.json"), encoding="utf-8"))
V = json.load(open(VD + "/lines.json", encoding="utf-8"))
# 動きを見せる所（絵コンテ v1 の表）。値＝前の文との間（秒）。言い終えてから動き、結果を少し止めて見せる（SKILL §3）
EXTRA = {
    "01-02": 0.8,   # 外の機体 → 通路へ切りかえ
    "01-05": 2.2,   # 01-04 で押してから約 2 秒、何も起きない（5章の秒数とそろえる）→ ゴォッ
    "01-06": 1.4,   # ゴォッ → 驚いて天井まで跳ね、こつん → 着く（言う前に見せる）
    "02-01": 1.0,   # 目がぐるぐる → のぞきこむ
    "03-01": 1.2,   # 座席へ切りかえ。跳んで入って窓へ
    "03-05": 1.0,   # ため
    "04-02": 0.9,   # もう一度の絵へ
    "05-01": 2.6,   # 04-06 のあと題を 2 秒以上見せる
    "05-03": 1.8,   # 押してから、何も起きない間（ゆっくり）
    "05-05": 0.9, "05-06": 0.9, "05-07": 0.8,
    "06-07": 0.8,
    "07-02": 1.4,   # 縮む → 便器のふちへ跳び移る
    "08-01": 2.2,   # 07-04 で押してから約 2 秒 → ゴォッ（01-05 とそろえる）
    "09-01": 1.4,   # 穴の中の暗がり → 管の中
    "09-07": 0.9,   # ため（本当の速さは……）
    "09-08": 1.2,   # ビュンッ を見せる
    "10-02": 0.9, "10-03": 0.8, "10-07": 0.8,
    "11-04": 0.9,
}
# 11本目 下書きの点検：「管」を声が「カン」と読んでいた → 「くだ」で 12 文を作り直した（長さが 0.01〜0.06 秒かわった）。
#   描きおえた前半（01-01〜11-08）の絵と時刻を動かさないよう、作り直した文のすぐ後ろの間で差を吸収する（声の間は 0.86〜1.4 秒のまま）
ADJ = {"09-03": +0.010, "10-02": -0.042, "09-08": -0.11, "20-19": +0.331, "29-03": +0.35}   # 29-03：関所で 29-02「細いですよね。」の字幕が 1.72 秒（2 秒未満）→ 細い管を見せる間を 0.35 秒のばす   # 09-08：09-07「ビュンッ」の「ビ」を 1.8 倍にした（聞き取りで「ぎゅん」）ぶん   # 20-19：20-18 の「秒数」→「時間」（2026-12-03 ユーザーの選択。聞き取りで「ぎょうすう」）で声が 0.331 秒短くなったぶん
t, prev = 0.5, None
for e in L:
    d = V[str(e["no"])]["dur"]
    if prev is None:
        g = 0.0
    else:
        g = 0.9 if e["scene"] != prev["scene"] else 0.6
        if e["id"] in EXTRA: g = max(g, EXTRA[e["id"]])
        g += ADJ.get(e["id"], 0.0)
    t += g
    e["start"], e["end"] = round(t, 3), round(t + d, 3)
    e.pop("gap_before", None)
    if g >= 0.6: e["gap_before"] = g
    t += d
    prev = e
json.dump(L, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("声の合計 %.0f 秒・間を入れて %.0f 秒（%d 分 %02d 秒）" % (sum(V[k]["dur"] for k in V), t, t // 60, t % 60))
os.environ["MARU_VOICE"] = VD
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "skill", "marurobo-video-production", "scripts"))
import narration
out, problems = narration.place()
print("置けない文", problems)
shutil.copy(VD + "/placement.json", os.path.join(HERE, "placement.json"))
shutil.copy(VD + "/lines.json", os.path.join(HERE, "lines.json"))
N2 = next(e["no"] for e in L if e["id"] == "11-08")
ch2 = [p for p in out if p["no"] <= N2]
print("冒頭〜2章（01-01〜11-08）：%.1f 秒（%d 分 %02d 秒）" % (ch2[-1]["end"], ch2[-1]["end"] // 60, ch2[-1]["end"] % 60))
