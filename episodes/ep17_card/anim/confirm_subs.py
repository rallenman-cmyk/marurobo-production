# 聞き取りで合わない・頭や終わりがずれると出た字幕だけ、声だけの音を字幕の出る時刻ちょうどから切り出し、
# 台本の読みと聞き取りの答えを並べて 4 回選ばせる（台本の読みを 1 番目・2 番目に交互に置く）。3 分の 2 以上で台本なら confirmed を付ける
import os, sys, json, wave, base64, io, urllib.request, time
import numpy as np
W = os.environ["MARU_WORK"]; KEY = os.environ["GEMINI_API_KEY"]; MODEL = os.environ.get("HEAR_MODEL", "gemini-3.5-flash")
hp, ats = sys.argv[1], [float(v) for v in sys.argv[2].split(",")]
P = json.load(open(sys.argv[3], encoding="utf-8")); VD = W + "/stage/voice/achernar"
H = json.load(open(hp, encoding="utf-8"))
sr = 24000; tr = np.zeros(int((P[-1]["end"] + 5) * sr), np.int32)
for p in P:
    w = wave.open(VD + "/line_%03d.wav" % p["no"]); x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    i = int(p["start"] * sr); tr[i:i + len(x)] += x[:len(tr) - i]
tr = np.clip(tr, -32768, 32767).astype(np.int16)
def ask(seg, opts):
    b = io.BytesIO()
    with wave.open(b, "wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(seg.tobytes())
    q = "この音声は、次のどちらの言葉に聞こえますか。1：「%s」 2：「%s」。数字 1 か 2 だけを答えてください。" % tuple(opts)
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(b.getvalue()).decode()}}, {"text": q}]}]}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODEL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    for k in range(5):
        try: return json.load(urllib.request.urlopen(req, timeout=180))["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception: time.sleep(8 * (k + 1))
SUBS = sorted(H, key=lambda h: h["at"])
for at in ats:
    k = min(range(len(SUBS)), key=lambda i: abs(SUBS[i]["at"] - at)); h = SUBS[k]
    nx = SUBS[k + 1]["at"] if k + 1 < len(SUBS) else h["at"] + 6
    seg = tr[int(h["at"] * sr):int(nx * sr)]
    a, b = h["yomi"], h["heard"]; win = 0; log = []
    for r in range(4):
        opts = [a, b] if r % 2 == 0 else [b, a]; ans = ask(seg, opts)
        pick = opts[int(ans[0]) - 1] if ans and ans[0] in "12" else None; win += pick == a; log.append([opts.index(a) + 1, ans])
    ok = win * 3 >= 4 * 2
    h["choice"] = dict(rounds=log, script_wins=win, of=4, how="字幕の出る時刻ちょうどから切り出し、台本の読みを 1・2 番目に交互に置いた"); 
    if ok: h["confirmed"] = True
    print("%7.2f 台本 %d/4 %s  %s ／ 聞き取り %s" % (h["at"], win, "合格" if ok else "不合格", a, b), flush=True)
json.dump(H, open(hp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
