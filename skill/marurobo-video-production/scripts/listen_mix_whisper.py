# 通しの音（声・BGM・効果音を混ぜた物）を、文ごとに Whisper で聞き、台本の読みと比べる（2026-12-05 18本目：Gemini の前払いが切れ、ユーザー「聞き取りは今後ウィスパーで」）
#   python3 listen_mix_whisper.py <通し.mp4 か .wav> <placement.json> <出力.json> [読みの直し方の .py（WORD の表を持つ）]
#   ・文ごとに、その文の声の時刻（前後 0.15 秒）だけを、混ぜた音から切り出して聞く（BGM・効果音で声が聞き取りにくい所を見つけるため）
#   ・同じ文を、声だけの音（line_NNN.wav）で聞いた結果とは比べない。混ぜた音で台本の読みと 0.8 未満なら「聞き取りにくい」として出す
#   ・合わない文は 2 回まで聞き直し、いちばん合う聞き取りを使う（聞き取りのゆれを数えないため）
#   ・文の間（前の文の終わり〜次の文の頭）の長さも出す（0.25 秒未満・2.2 秒こえ）
import os, sys, json, re, difflib, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import whisper_hear as WH

src, plp, out = sys.argv[1:4]
WORD = []
if len(sys.argv) > 4:
    sp = importlib.util.spec_from_file_location("yomi_mod", sys.argv[4]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    WORD = getattr(m, "WORD", [])
P = json.load(open(plp, encoding="utf-8"))
x = WH.load(src); SR = 16000
k2h = lambda s: "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)
norm = lambda s: re.sub(r"っ$", "", re.sub(r"[^ぁ-ゖ]", "", k2h(s)).translate(str.maketrans("はをへ", "わおえ")))


def ref(s):
    s = s.replace("ヶ", "か").replace("ヵ", "か")
    for a, b in sorted(WORD, key=lambda q: -len(q[0])): s = s.replace(a, b)
    return WH.kana(re.sub(r"[ 「」]", "", s))


res = []; bad = []
for i, p in enumerate(P):
    a, b = max(0.0, p["start"] - 0.15), p["end"] + 0.15
    seg = x[int(a * SR):int(b * SR)]
    want = norm(ref(p["text"]))
    best = None
    for _ in range(3):
        raw = WH.text(seg, SR); h = norm(ref(raw))
        sc = difflib.SequenceMatcher(None, want, h).ratio() if want else 1.0
        if best is None or sc > best[0]: best = (sc, raw, h)
        if sc >= 0.8: break
    gap = (p["start"] - P[i - 1]["end"]) if i else None
    r = dict(no=p["no"], start=p["start"], text=p["text"], score=round(best[0], 3), heard_raw=best[1], heard=best[2], gap_before=None if gap is None else round(gap, 2))
    res.append(r)
    if best[0] < 0.8: bad.append(r)
    print("%3d %6.2f %.2f %s ｜ %s" % (p["no"], p["start"], best[0], p["text"], best[1]), flush=True)
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("混ぜた音で聞き取りにくい文（0.8 未満）：%d / %d" % (len(bad), len(res)))
for r in bad: print("  ", r["no"], r["start"], r["score"], r["text"], "｜", r["heard_raw"])
sh = [r for r in res if r["gap_before"] is not None and r["gap_before"] < 0.25]
lg = [r for r in res if r["gap_before"] is not None and r["gap_before"] > 2.2]
print("文の間 0.25 秒未満：%d（%s）／ 2.2 秒こえ：%d（%s）" % (len(sh), " ".join("%d" % r["no"] for r in sh), len(lg), " ".join("%d" % r["no"] for r in lg)))
print("LISTEN_DONE")
