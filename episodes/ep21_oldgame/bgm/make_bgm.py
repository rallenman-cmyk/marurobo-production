# 21本目（昔のゲームの小ささ）の BGM を新しく作る（20本目と同じやり方。回ごとに新しい曲）。Gemini の作曲モデル Lyria（lyria-3.5、約 3 分の mp3）
# 使い方：MARU_WORK=<作業フォルダ> python3 make_bgm.py R,G   → <作業フォルダ>/stage/bgm/bgm_r.mp3 など
#   R（まるロボの部屋）：S01〜S03 テレビでゲーム・つぶの雨・部屋がうまる。ふしぎ、少しどきどき、明るい
#   G（ゲームの世界の比べる広場）：S04〜 点の絵のような世界で、つぶ・サイコロ・写真の山を比べる。軽やか、昔のゲーム機のような音を少し、好奇心
#   本物のゲームの曲に似せない（決まり）。曲名・作品名はたのみの文に書かない
import os, sys, json, base64, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "skill", "marurobo-video-production", "scripts"))
from gemini_log import log

COMMON = ("Instrumental background music for a cute, gentle science explainer video for all ages, starring a small round robot. "
          "No vocals. Stays under a narrator: no busy lead melody, soft dynamics, steady groove, loopable, consistent energy from start to end. ")
PROMPTS = {
    "R": COMMON + "A cozy living room: a little robot plays a game console, then countless tiny teal grains rain from the ceiling and slowly fill the room; "
                  "soft marimba, pizzicato strings, light glockenspiel sparkles, gentle shaker, warm round bass, major key, about 98 BPM, "
                  "curious and a little surprised, playful, never scary.",
    "G": COMMON + "Inside a bright, original pixel-art style world: a little robot compares tiny grains, dice and piles of data on a sunny green field; "
                  "soft square-wave and triangle-wave chip tones mixed with warm acoustic marimba and light brushes, bouncy bass, major key, about 108 BPM, "
                  "cheerful, nostalgic and curious, an original tune that does not imitate any existing game music.",
}


def make(k, out):
    body = {"contents": [{"parts": [{"text": PROMPTS[k]}]}]}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/lyria-3.5:generateContent", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for t in range(4):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=600)); log("lyria-3.5", "bgm", r, ep="ep21", what=k); break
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
