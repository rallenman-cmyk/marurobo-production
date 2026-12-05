# 20本目のサムネの元絵を、絵の AI（gemini-3-pro-image）に「字なし」で描かせる（2026-12-05）
#   本番の 3D のコマ（まるロボ＋スマホ・光る筒の部屋・真空管 1 本）を見本に渡す。帯・矢印はこちらで重ねる（thumbs20.py）
#   使い方: GEMINI_API_KEY=… python3 gen20_ai.py <見本のフォルダ（H22a.png・A.png・tube.png）> <出力フォルダ> [案…]
#   使ったぶんは logs/gemini_usage.jsonl に 1 行ずつ足す
import json, os, sys, time, base64, urllib.request
from concurrent.futures import ThreadPoolExecutor
R, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "logs", "gemini_usage.jsonl")
def b64(p): return base64.b64encode(open(p, "rb").read()).decode()
MARU = ("The character is 'Maru-robo' from the reference images: a small glossy white sphere robot with ONE big round teal camera-lens eye "
        "(dark ring, teal iris, dark pupil, white highlight), NO arms, NO hands, NO mouth, NO eyebrows, two short dark legs with teal shoe pads, "
        "a thin grey antenna with a small glowing orange ball on top. Keep its design exactly like the reference.")
PHONE = "a modern smartphone (thin black bezel, bright screen with a few simple colorful app squares, no text) "
TUBES = ("glowing vintage vacuum tubes (glass bulbs with a warm orange glow inside, on dark sockets), like the reference tube, "
         "lined up in many long rows on tall dark racks")
STYLE = ("Polished soft 3D animated-film style like the reference renders, bright and clean, light grey floor, high contrast, crisp details. "
         "16:9 YouTube thumbnail with bold readable shapes. The TOP 20% of the frame is calm plain background (a black title bar is added later). "
         "Keep the bottom-right corner free of important things. ABSOLUTELY NO TEXT anywhere: no letters, no numbers, no symbols, no logos, no watermark.")
JOBS = {
 # A：アップ。大きなスマホと、見上げるまるロボ。うしろに光る筒の列が奥までずっと続く（大きさの答えは見せない）
 "A": (["H22a.png", "A.png", "tube.png"],
       MARU + " Composition: on the right half, " + PHONE + "standing upright, big and sharp, facing the camera straight-on. "
       "On the left-center, Maru-robo stands on the floor and looks up at the phone, curious. Behind them, a huge hall filled with " + TUBES +
       ", receding far into the distance, warm orange glow. " + STYLE),
 # C：前→後。左に小さなスマホとまるロボ、右に光る筒の棚が高くそびえる壁。まん中はあけておく（赤い矢印を重ねる）
 "C": (["H22a.png", "A.png", "tube.png"],
       MARU + " Split composition, left and right. LEFT 40%: Maru-robo stands next to " + PHONE + "standing upright on the floor, both clearly visible, bright white background. "
       "RIGHT 45%: a towering wall of " + TUBES + ", glowing warm orange, filling the right side from floor to the top. "
       "Keep the MIDDLE 15% of the frame empty plain floor (a red arrow is added later). " + STYLE),
 # B：アップ。手前に大きな真空管 1 本、その横にスマホ。まるロボが見くらべる
 "B": (["H22a.png", "tube.png", "A.png"],
       MARU + " Composition: in the center-right, one LARGE glowing vintage vacuum tube (like the reference tube) stands next to " + PHONE +
       "of the same height, both facing the camera, big and sharp. Maru-robo stands on the left, looking at them and comparing. "
       "Behind them, softly blurred, many rows of glowing tubes on racks. " + STYLE),
}
def run(k):
    imgs, prompt = JOBS[k]
    parts = [{"inline_data": {"mime_type": "image/png", "data": b64(os.path.join(R, p))}} for p in imgs] + [{"text": prompt}]
    body = {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9"}}}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3-pro-image:generateContent", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=300))
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%S+0000", time.gmtime()), "model": "gemini-3-pro-image", "kind": "thumb",
                                "usage": r.get("usageMetadata"), "ep": "ep20", "what": k}, ensure_ascii=False) + "\n")
        for p in r["candidates"][0]["content"]["parts"]:
            d = p.get("inlineData") or p.get("inline_data")
            if d: open(os.path.join(OUT, "bg_%s.png" % k), "wb").write(base64.b64decode(d["data"])); return k, "ok"
        return k, "no image " + json.dumps(r)[:200]
    except urllib.error.HTTPError as e: return k, "ERR %s %s" % (e.code, e.read()[:300])
    except Exception as e: return k, "ERR " + str(e)[:200]
ks = sys.argv[3:] or list(JOBS)
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(run, ks): print(*r)
