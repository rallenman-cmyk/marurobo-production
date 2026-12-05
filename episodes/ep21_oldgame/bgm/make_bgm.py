# 20本目（80 年前の部品でスマホ）の BGM を新しく作る（19本目と同じやり方。回ごとに新しい曲）。Gemini の作曲モデル Lyria（lyria-3.5、約 3 分の mp3）
# 使い方：MARU_WORK=<作業フォルダ> python3 make_bgm.py D,W,M   → <作業フォルダ>/stage/bgm/bgm_d.mp3 など
#   D（暗い所のスマホ・スマホの中）：S01〜S02 暗がりに浮かぶスマホ、中へ入ると光の点がぎっしり。ふしぎ、少しきらきら、問いかけ
#   W（白い床の実験）：S03〜S06 ボタンでオン・オフ、昔のスイッチ（電球のような部品）、1 本ずつ並べる。軽やか、とことこ、好奇心
#   M（早送りと昔の機械）：S07 早送りで床がうまり、部屋いっぱいの機械ができる。わくわく、だんだん大きく、明るい
import os, sys, json, base64, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "skill", "marurobo-video-production", "scripts"))
from gemini_log import log

COMMON = ("Instrumental background music for a cute, gentle science explainer video for all ages, starring a small round robot. "
          "No vocals. Stays under a narrator: no busy lead melody, soft dynamics, steady groove, loopable, consistent energy from start to end. ")
PROMPTS = {
    "D": COMMON + "A single smartphone glows in a dark navy space; a little robot shrinks and dives inside, finding a tiny circuit city and countless glowing dots "
                  "that blink on and off; soft synth pads, twinkling celesta and glassy bells, gentle pulsing arpeggio, light soft beat, warm bass, major key, "
                  "about 92 BPM, mysterious but friendly, curious and wondering, never dark or scary.",
    "W": COMMON + "A bright endless white floor like a toy laboratory: a little robot hops on big round buttons that light up yellow, meets a glowing old glass vacuum tube, "
                  "and lines tubes up one by one; playful pizzicato strings, soft marimba, light glockenspiel accents, soft claps and shaker, round bass, "
                  "major key, about 100 BPM, light, step-by-step and curious, cheerful and calm.",
    "M": COMMON + "Fast-forward building montage: thousands of glowing tubes fill the floor and stack into a huge room-sized retro computer; "
                  "bouncy synth bass, bright plucks, building strings, light energetic drums, gentle retro computer bleeps, major key, about 116 BPM, "
                  "exciting and grand but friendly, cartoon-like, a joyful sense of scale.",
}


def make(k, out):
    body = {"contents": [{"parts": [{"text": PROMPTS[k]}]}]}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/lyria-3.5:generateContent", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for t in range(4):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=600)); log("lyria-3.5", "bgm", r, ep="ep20", what=k); break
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
