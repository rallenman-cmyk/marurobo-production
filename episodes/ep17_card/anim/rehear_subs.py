# 字幕の出る時刻ちょうどから次の字幕までの声だけを切り出し、選択肢を出さずに 3 回書き起こさせる。
# 3 回とも頭・終わりが台本の読みと同じ（のばす音・っ をそろえて、2 字以上の入る・抜けるがない）なら confirmed
import os, sys, json, wave, base64, io, urllib.request, time, re, difflib
import numpy as np
W = os.environ["MARU_WORK"]; KEY = os.environ["GEMINI_API_KEY"]; MODEL = os.environ.get("HEAR_MODEL", "gemini-3.5-flash")
hp, ats = sys.argv[1], [float(v) for v in sys.argv[2].split(",")]
P = json.load(open(sys.argv[3], encoding="utf-8")); VD = W + "/stage/voice/achernar"
H = json.load(open(hp, encoding="utf-8"))
sys.path.insert(0, os.path.dirname(sys.argv[4])); src = open(sys.argv[4], encoding="utf-8").read()
ns = {"re": re}; exec(src.split("import difflib as _dl")[1].split("eb = None")[0], ns); nm = ns["_nm"]   # 関所の測りと同じそろえ方
sr = 24000; tr = np.zeros(int((P[-1]["end"] + 5) * sr), np.int32)
for p in P:
    w = wave.open(VD + "/line_%03d.wav" % p["no"]); x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    i = int(p["start"] * sr); tr[i:i + len(x)] += x[:len(tr) - i]
tr = np.clip(tr, -32768, 32767).astype(np.int16)
def hear(seg):
    b = io.BytesIO()
    with wave.open(b, "wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(seg.tobytes())
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(b.getvalue()).decode()}},
        {"text": "この音声を、聞こえた音のとおりに、すべてひらがなで書き起こしてください。書き起こしだけを出力。"}]}]}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODEL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    for k in range(5):
        try: return json.load(urllib.request.urlopen(req, timeout=180))["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception: time.sleep(8 * (k + 1))
    return ""
def edge_ok(y, g):
    y, g = nm(y), nm(g)
    bl = [m for m in difflib.SequenceMatcher(None, y, g, autojunk=False).get_matching_blocks() if m.size >= 2]
    if not bl: return False
    return bl[0].a <= 1 and bl[0].b <= 1 and len(y) - (bl[-1].a + bl[-1].size) <= 1 and len(g) - (bl[-1].b + bl[-1].size) <= 1
SUBS = sorted(H, key=lambda h: h["at"])
for at in ats:
    k = min(range(len(SUBS)), key=lambda i: abs(SUBS[i]["at"] - at)); h = SUBS[k]
    nx = SUBS[k + 1]["at"] if k + 1 < len(SUBS) else h["at"] + 6
    seg = tr[int(h["at"] * sr):int(nx * sr)]
    gs = [hear(seg) for _ in range(3)]
    sc = [difflib.SequenceMatcher(None, nm(h["yomi"]), nm(g)).ratio() for g in gs]
    ok = all(edge_ok(h["yomi"], g) for g in gs) and min(sc) >= 0.8
    h["rehear"] = dict(heard=gs, score=[round(s, 2) for s in sc], how="字幕の出る時刻ちょうどから切り出し、選択肢なしで 3 回書き起こし")
    if ok: h["confirmed"] = True
    print("%7.2f %s  読み %s ／ %s" % (h["at"], "合格" if ok else "不合格", h["yomi"], " | ".join(gs)), flush=True)
json.dump(H, open(hp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
