# 21本目：声の長さ（tobari/lines.json）から、台本 json の start/end を作り、narration.py で placement.json を作る
#   17本目の make_timing.py から写した。間：同じ場面の中 0.6 秒／場面（S01…）が変わる所 0.9 秒／動きを見せる所は EXTRA（長い方）
#   MARU_WORK=<作業フォルダ> python3 make_timing.py   → stage/script/script_v2_timed.json と、このフォルダの placement.json
import os, sys, json, shutil
W = os.environ["MARU_WORK"]; HERE = os.path.dirname(os.path.abspath(__file__))
VD = W + "/stage/voice/tobari"
P = W + "/stage/script/script_v2_timed.json"
L = json.load(open(os.path.join(HERE, "script_v1_0.json"), encoding="utf-8"))
V = json.load(open(VD + "/lines.json", encoding="utf-8"))
# 動きを見せる所（絵コンテ v1 の表）。値＝前の文との間（秒）。言い終えてから動き、結果を少し止めて見せる（SKILL §3）
# 絵コンテ_v1.md の表の「前の間」から作った（0.6・0.9 のいつもの間は書かない）
EXTRA = {
    "02-02": 0.8,
    "02-05": 1.2,
    "02-06": 1.0,
    "03-02": 1.6,
    "03-04": 1.0,
    "04-01": 2.0,
    "04-03": 1.0,
    "05-01": 1.0,
    "05-08": 0.8,
    "06-03": 1.2,
    "06-06": 1.5,
    "07-03": 1.0,
    "07-05": 0.8,
    "08-04": 1.4,
    "09-06": 1.0,
    "09-07": 1.0,
    "10-03": 1.0,
    "10-06": 1.2,
    # 3章（絵コンテ表 3章）
    "12-07": 1.0, "12-09": 0.8, "13-02": 1.5, "13-03": 1.0, "13-04": 0.8, "13-05": 1.0,
    # 4章（絵コンテ表 4章）：画面が出てまるロボが寄る・四角に寄る・絵がはんこになる・押す所へ移る・早送りで世界ができる・上がって見下ろす
    "14-01": 1.4, "14-03": 1.0, "15-01": 1.2, "15-06": 1.0, "15-08": 0.8, "15-09": 1.8, "15-10": 1.2,
    # 5章（絵コンテ表 5章）：小窓が出る・インク台が出る・インクをつけて押す・インク台が替わる・押す・見くらべる・重ねる
    "17-01": 1.4, "17-06": 0.8, "17-08": 1.4, "17-09": 0.8, "17-10": 1.4, "17-11": 1.2, "17-12": 0.8, "17-13": 1.0,
    # 6章（絵コンテ表 6章）：鏡が立つ・向きを変える・ひっくり返して押す・減る・鏡の前・鳥
    "18-01": 1.4, "18-04": 0.8, "18-05": 1.0, "18-08": 1.0, "18-09": 1.0, "18-10": 0.8, "18-11": 0.8,
    # 7章（絵コンテ表 7章）：歩く・つぶがふる・入れ物が並ぶ・押す・楽譜が落ちる・玉が流れる・吸いこむ・ふたが開く・
    #   楽器が 1 つずつ鳴る（前の文の終わりに鳴る音を聞かせる）・6 本目を置く・演奏（21-14 のあと声を止めて 3 秒あまり曲を聞かせる）・
    #   くり返し・巻く・40 つぶ・プッ・2 つの場面の音を聞かせる（23-04・23-05 のあと 1 秒あまり）
    "19-01": 1.4, "19-03": 0.8, "19-04": 0.8, "19-06": 0.8, "19-07": 0.8, "19-08": 0.8,
    "20-03": 1.0, "20-05": 0.8, "20-07": 0.8,
    "21-05": 1.0, "21-06": 0.8, "21-07": 1.0, "21-09": 1.0, "21-10": 1.0, "21-11": 1.0, "21-12": 0.8, "21-13": 1.0, "21-14": 1.0, "21-15": 4.0,
    "22-01": 1.0, "22-03": 0.8, "22-04": 1.0, "22-06": 0.8, "22-07": 1.0, "22-08": 0.8,
    "23-01": 1.4, "23-03": 0.8, "23-04": 0.8, "23-05": 1.8, "23-06": 1.8, "23-09": 0.8,
    "24-01": 1.4,
}
t, prev = 0.5, None
for e in L:
    d = V[str(e["no"])]["dur"]
    if prev is None:
        g = 0.0
    else:
        g = 0.9 if e["scene"] != prev["scene"] else 0.6
        if e["id"] in EXTRA: g = max(g, EXTRA[e["id"]])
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
ch2 = [p for p in out if p["no"] <= 76]
print("冒頭〜2章（01-01〜10-08）：%.1f 秒（%d 分 %02d 秒）" % (ch2[-1]["end"], ch2[-1]["end"] // 60, ch2[-1]["end"] % 60))
