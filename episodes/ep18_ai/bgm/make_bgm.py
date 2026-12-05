# 18本目（AI が人間より賢くなったら）の BGM を新しく作る（21本目と同じやり方。回ごとに新しい曲）。Gemini の作曲モデル Lyria（lyria-3.5、約 3 分の mp3）
# 使い方：MARU_WORK=<作業フォルダ> python3 make_bgm.py Q,F,N   → <作業フォルダ>/stage/bgm/bgm_q.mp3 など
#   Q（暗い所のスマホ）：S01〜S03 AI の今・研究の速さの筋書き・問い。静かで少しふしぎ、好奇心
#   F（夕方の原っぱ）：S04〜S08 塔が 1 本ずつ建つ。落ちついて前へ進む、少しずつ高まる
#   N（夜になる原っぱ）：S09〜 塔が速く建つ・中が見えない。低い音、静かな緊張（こわがらせすぎない。語りは静かなまま）
import os, sys, json, base64, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "skill", "marurobo-video-production", "scripts"))
from gemini_log import log

COMMON = ("Instrumental background music for a cute, gentle science explainer video for all ages, starring a small round robot. "
          "No vocals. Stays under a narrator: no busy lead melody, soft dynamics, steady groove, loopable, consistent energy from start to end. ")
PROMPTS = {
    "Q": COMMON + "Floating in a calm dark-blue space around a glowing smartphone; tiny robots quietly assemble other tiny robots inside the screen. "
                  "soft felt piano, warm synth pads, light glassy plucks, gentle pulse, minor-to-major ambiguity, about 84 BPM, "
                  "curious, mysterious but friendly, thoughtful, never scary.",
    "F": COMMON + "A wide grassy field at sunset; a little robot watches stone towers rise one by one into the sky. "
                  "warm acoustic guitar picking, soft strings, light marimba, gentle kick, slowly building momentum, major key, about 96 BPM, "
                  "hopeful, wondering, steady forward motion with a faint sense of something growing bigger.",
    "N": COMMON + "The same field turning to night; towers keep rising faster and higher into the clouds. "
                  "low sustained strings, deep soft synth bass pulse, sparse piano notes, subtle ticking texture, minor key, about 90 BPM, "
                  "quiet tension and awe, restrained, cinematic but not horror, leaves room for a calm narrator.",
}


def make(k, out):
    body = {"contents": [{"parts": [{"text": PROMPTS[k]}]}]}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/lyria-3.5:generateContent", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for t in range(4):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=600)); log("lyria-3.5", "bgm", r, ep="ep18", what=k); break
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
