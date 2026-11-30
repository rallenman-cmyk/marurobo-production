# 声 1 文を聞かせ、台本の読みと、聞き取りの答えのどちらに聞こえるかを 3 回選ばせる（並べる順は毎回まぜる）
import os, sys, json, wave, base64, io, urllib.request, time, random
KEY = os.environ["GEMINI_API_KEY"]; MODEL = os.environ.get("HEAR_MODEL", "gemini-3.5-flash")
wav, a, b = sys.argv[1], sys.argv[2], sys.argv[3]
data = base64.b64encode(open(wav, "rb").read()).decode()
win = 0; R = int(os.environ.get("ROUNDS", "3"))
for k in range(R):
    opts = [a, b] if k % 2 == 0 else [b, a]      # 台本の読みを 1 番目・2 番目に交互に置く（並べた順で答えるくせと区別するため）
    q = "この音声は、次のどちらの言葉に聞こえますか。1：「%s」 2：「%s」。数字 1 か 2 だけを答えてください。" % tuple(opts)
    body = {"contents": [{"parts": [{"inline_data": {"mime_type": "audio/wav", "data": data}}, {"text": q}]}]}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODEL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    ans = None
    for t in range(5):
        try: ans = json.load(urllib.request.urlopen(req, timeout=180))["candidates"][0]["content"]["parts"][0]["text"].strip(); break
        except Exception: time.sleep(8 * (t + 1))
    pick = opts[int(ans[0]) - 1] if ans and ans[0] in "12" else None
    win += pick == a
    print("  %d 回目：並べ方 %s → 答え %s（%s）" % (k + 1, opts, ans, "台本" if pick == a else "聞き取り"), flush=True)
print("台本の読みを選んだ回数：%d / %d → %s" % (win, R, "合格" if win * 3 >= R * 2 else "不合格"))
