# 11本目（飛行機のトイレ）の BGM を新しく作る（20本目と同じやり方。回ごとに新しい曲）。Gemini の作曲モデル Lyria（lyria-3.5、約 3 分の mp3）
# 使い方：MARU_WORK=<作業フォルダ> python3 make_bgm.py D,W,M   → <作業フォルダ>/stage/bgm/bgm_d.mp3 など
#   A（雲の上の機内・トイレ）：冒頭〜1章／P（管の中・タンク）：2章〜／D（ボタンの奥のコンピューター・センサー）：5〜7章
import os, sys, json, base64, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "skill", "marurobo-video-production", "scripts"))
from gemini_log import log

COMMON = ("Instrumental background music for a cute, gentle science explainer video for all ages, starring a small round robot. "
          "No vocals. Stays under a narrator: no busy lead melody, soft dynamics, steady groove, loopable, consistent energy from start to end. ")
PROMPTS = {
    "A": COMMON + "Above a sea of white clouds, inside a calm airplane cabin with soft afternoon sunlight; a little robot curiously peeks into a tiny airplane restroom "
                  "and wonders where things go; airy synth pads, soft plucked guitar, light glockenspiel, gentle brushed drums, warm round bass, major key, about 96 BPM, "
                  "light, curious and a little mysterious, peaceful and friendly, never scary.",
    "P": COMMON + "A tiny robot rides a whoosh of air through a long white tube, chasing a cute round object, then pops out into a big pale-blue tank; "
                  "bouncy pizzicato and marimba, playful synth plucks, light snappy drums, gentle whoosh-like risers kept soft, round bass, major key, about 112 BPM, "
                  "adventurous, quick and cheerful, cartoon-like, a fun sense of speed.",
    "D": COMMON + "Looking inside the wall behind a button: a tiny glowing circuit board, timers ticking, sensors watching quietly; soft digital arpeggios, "
                  "clean electric piano, gentle ticking percussion like a clock, light synth bass, subtle bleeps, major key, about 100 BPM, smart, neat and curious, calm and friendly.",
}


def make(k, out):
    body = {"contents": [{"parts": [{"text": PROMPTS[k]}]}]}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/lyria-3.5:generateContent", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for t in range(4):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=600)); log("lyria-3.5", "bgm", r, ep="ep11", what=k); break
        except Exception as e:
            print("retry", k, repr(e)[:160], flush=True); time.sleep(30 * (t + 1))
    else:
        raise SystemExit("失敗 " + k)
    for p in r["candidates"][0]["content"]["parts"]:
        if "inlineData" in p:
            open(out, "wb").write(base64.b64decode(p["inlineData"]["data"])); print(k, out, os.path.getsize(out), p["inlineData"].get("mimeType")); return
    raise SystemExit("音が返らない " + json.dumps(r)[:300])


if __name__ == "__main__":
    d = os.path.join(os.environ["MARU_WORK"], "stage", "bgm"); os.makedirs(d, exist_ok=True)
    for k in sys.argv[1].split(","):
        make(k, os.path.join(d, "bgm_%s.mp3" % k.lower()))
