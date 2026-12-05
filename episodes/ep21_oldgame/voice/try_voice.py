# 21本目：声の作り直しの候補を何通りか作り、強い型（gemini-3.1-pro-preview）で 3 回ずつひらがなで聞かせて比べる
#   python3 try_voice.py <候補の json>   候補 = [{"name":..., "text": 読ませる文, "tweak": {...}}, ...]
import os, sys, json, base64, wave, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../skill/marurobo-video-production/scripts"))
from voicevox_maru import synth
from tts_batch_maru import trim
from gemini_log import log
W = os.environ["MARU_WORK"]; OUT = W + "/try"; os.makedirs(OUT, exist_ok=True)
ASK = ("この音声を、聞こえた音のとおりに、ひらがなだけで書き起こしてください。漢字・カタカナ・算用数字・記号は一つも使わない。"
       "意味を考えて直さず、聞こえた音だけを書く。次の JSON だけを出力：{\"kana\": \"ひらがなの書き起こし\"}")
def hear(p):
    b = base64.b64encode(open(p, "rb").read()).decode()
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": b}}, {"text": ASK}]}], "generationConfig": {"responseMimeType": "application/json"}}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-pro-preview:generateContent",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    r = json.load(urllib.request.urlopen(req, timeout=180)); log("gemini-3.1-pro-preview", "listen", r, ep="ep21", what="try_voice")
    t = r["candidates"][0]["content"]["parts"][0]["text"]
    try: return json.loads(t)["kana"]
    except Exception: return t
if sys.argv[1] == "--hear":   # できている声を 3 回ずつ聞くだけ：python3 try_voice.py --hear a.wav b.wav
    for p in sys.argv[2:]: print(os.path.basename(p), "｜", " ／ ".join(hear(p) for _ in range(3)), flush=True)
    sys.exit()
for c in json.load(open(sys.argv[1], encoding="utf-8")):
    sr, raw = synth(c["text"], 118, 1.0, c.get("tweak"))
    y = trim(raw, sr, thr_db=-55.0, pad=0.05); p = OUT + "/%s.wav" % c["name"]
    with wave.open(p, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y)
    print(c["name"], round(len(y) / 2 / sr, 2), "秒 ｜", " ／ ".join(hear(p) for _ in range(3)), flush=True)
