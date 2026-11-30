# 声の 1 文の中の切れ目の候補ごとに、前と後ろを切り出して書き起こさせる（3 回）
import os, sys, json, wave, base64, io, urllib.request, time
import numpy as np
KEY = os.environ["GEMINI_API_KEY"]; MODEL = os.environ.get("HEAR_MODEL", "gemini-3.8-flash")
def call(x, sr):
    b = io.BytesIO()
    with wave.open(b, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.tobytes())
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(b.getvalue()).decode()}},
        {"text": "この音声を、聞こえた音のとおりに、すべてひらがなで書き起こしてください。途中で切れた音も、聞こえた分だけ書く。書き起こしだけを出力。"}]}]}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODEL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    for k in range(5):
        try: return json.load(urllib.request.urlopen(req, timeout=180))["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception as e: time.sleep(8 * (k + 1))
    return "（失敗）"
wav = sys.argv[1]; a0 = float(sys.argv[2]); a1 = float(sys.argv[3])
w = wave.open(wav); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
for c in [float(v) for v in sys.argv[4:]]:
    pre = x[int(a0 * sr):int(c * sr)]; post = x[int(c * sr):int(a1 * sr)]
    print("切れ目 %.2f 秒  前：%s  ／  後ろ：%s" % (c, " | ".join(call(pre, sr) for _ in range(3)), " | ".join(call(post, sr) for _ in range(3))), flush=True)
