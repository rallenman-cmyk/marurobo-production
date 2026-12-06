# 21本目（20本目から写した）：動画レビューの版データを作る（vr_version.py build の結果に、字幕（subs）とメモを足す）
# 使い方：python3 make_version.py BUILT.json OUT.json "メモ"
#   BUILT.json：skill/.../scripts/vr_version.py build が作ったもの
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
built, out, notes = sys.argv[1], sys.argv[2], sys.argv[3]
d = json.load(open(built, encoding="utf-8"))
S = {x["no"]: x for x in json.load(open(os.path.join(HERE, "..", "voice", "script_v1_0.json"), encoding="utf-8"))}
P = json.load(open(os.path.join(HERE, "..", "voice", "placement.json"), encoding="utf-8"))
END = d.get("duration", 1e9)   # 16本目：章ごとに見せるので、動画の長さの中の文だけ
FROM = float(os.environ.get("FROM", "0"))   # 18本目 3章：章だけの下書き（assemble.py --from）は、その秒を引いて動画の頭からの時刻に
d["subs"] = [dict(id=S[p["no"]]["id"], t0=round(p["start"] - FROM, 2), t1=round(p["end"] - FROM, 2), text=S[p["no"]]["text"], who="ナレーション") for p in P if p["start"] >= FROM and p["end"] - FROM <= END]   # 20本目：次の章の文の頭が入らないよう、言い終わる文だけ
d["notes"] = notes
json.dump(d, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out, len(d["subs"]), "字幕", d.get("segment_count"), "区切り")
