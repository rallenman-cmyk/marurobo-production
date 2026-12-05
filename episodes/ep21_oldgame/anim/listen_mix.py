# 通しの音（声・BGM・効果音を混ぜた物）を強い聞き取りに最初から最後まで聞かせ、読みちがい・音の変な所を時刻つきで出させる
# python3 listen_mix.py <動画か音.mp4> <台本の文（1 行 1 文）.txt> <出力.txt>
import sys, os, base64, json, subprocess, urllib.request
src, scr, out = sys.argv[1:4]
mp3 = out + ".mp3"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "1", "-b:a", "96k", mp3], check=True)
key = os.environ["GEMINI_API_KEY"]; model = os.environ.get("LISTEN_MODEL", "gemini-3.1-pro-preview")
prompt = ("これは日本語の解説動画の音（ナレーション・BGM・効果音）です。台本は下のとおりです。\n" + open(scr, encoding="utf-8").read() +
          "\n\n最初から最後まで注意して聞いて、次を時刻（秒）つきで、箇条書きで出してください。見つからなければ「なし」。\n"
          "1. 台本と読みがちがう所・言葉が抜けた所・聞き取りにくい所\n2. 声がのびる・途切れる・機械っぽい・急に高さが変わる所\n"
          "3. BGM が急に大きく・小さくなる所、途切れる所、声のじゃまになる大きさの所\n4. 効果音が大きすぎる・声と重なって聞き取りにくい所・場ちがいな音\n5. 文と文の間が短すぎる・長すぎる所")
body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(mp3, "rb").read()).decode()}}, {"text": prompt}]}]}
req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent?key=%s" % (model, key), json.dumps(body).encode(), {"Content-Type": "application/json"})
r = json.load(urllib.request.urlopen(req, timeout=600))
txt = "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"])
open(out, "w", encoding="utf-8").write(txt); print(txt)
