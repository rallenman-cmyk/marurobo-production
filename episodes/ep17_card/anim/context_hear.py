# 字幕の頭の言葉を取りちがえたと出た字幕を、前の字幕の頭から続けて切り出し、選択肢なしで 3 回書き起こす（17本目 本番。SKILL「前の文から続けて聞かせて確かめる」）。
#   3 回とも、書き起こしの後ろ側にこの字幕の読みが頭から終わりまで入っていれば（関所の測りと同じそろえ方で、頭・終わりの 2 字以上の抜けがない）confirmed を付ける
#   MARU_WORK=<作業> python3 context_hear.py <聞き取り.json> <時刻,時刻,…> <placement.json> <subs_sync_check.py>
import os, sys, json, wave, base64, io, urllib.request, time, re, difflib
import numpy as np
W = os.environ["MARU_WORK"]; KEY = os.environ["GEMINI_API_KEY"]; MODEL = os.environ.get("HEAR_MODEL", "gemini-3.5-flash")
hp, ats = sys.argv[1], [float(v) for v in sys.argv[2].split(",")]
P = json.load(open(sys.argv[3], encoding="utf-8")); VD = W + "/stage/voice/achernar"
H = json.load(open(hp, encoding="utf-8"))
ns = {"re": re}; exec(open(sys.argv[4], encoding="utf-8").read().split("import difflib as _dl")[1].split("eb = None")[0], ns); nm = ns["_nm"]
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
def inside(y, g):
    """書き起こし g の中に、読み y が頭から終わりまで入っているか（頭・終わりの 2 字以上の抜けがない）"""
    y, g = nm(y), nm(g)
    bl = [m for m in difflib.SequenceMatcher(None, y, g, autojunk=False).get_matching_blocks() if m.size >= 2]
    if not bl: return False
    got = sum(m.size for m in bl)
    return bl[0].a <= 1 and len(y) - (bl[-1].a + bl[-1].size) <= 1 and got >= 0.8 * len(y)
SUBS = sorted(H, key=lambda h: h["at"])
for at in ats:
    k = min(range(len(SUBS)), key=lambda i: abs(SUBS[i]["at"] - at)); h = SUBS[k]; pv = SUBS[k - 1]
    nx = SUBS[k + 1]["at"] if k + 1 < len(SUBS) else h["at"] + 6
    seg = tr[int(pv["at"] * sr):int(nx * sr)]
    gs = [hear(seg) for _ in range(3)]
    ok = all(inside(h["yomi"], g) for g in gs)
    h["context"] = dict(heard=gs, prev=pv["text"], how="前の字幕の頭から続けて切り出し、選択肢なしで 3 回書き起こし")
    if ok: h["confirmed"] = True
    print("%7.2f %s  読み %s ／ %s" % (h["at"], "合格" if ok else "不合格", h["yomi"], " | ".join(g[-len(h["yomi"]) - 6:] for g in gs)), flush=True)
json.dump(H, open(hp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
