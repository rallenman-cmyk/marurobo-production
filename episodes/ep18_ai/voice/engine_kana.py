# 18本目（21本目から写した）：VOICEVOX が読む予定のかな（audio_query の kana）を、文ごとに書き出す → kana.json（kana_hear.py が比べる相手）
#   MARU_WORK=<作業フォルダ> python3 engine_kana.py
import os, json, urllib.request, urllib.parse
W = os.environ["MARU_WORK"]; HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, "script_v1_0.json"), encoding="utf-8"))
FIX = json.load(open(W + "/stage/voice/tobari/tts_text.json", encoding="utf-8"))
out = {}
for e in L:
    q = json.load(urllib.request.urlopen(urllib.request.Request(
        "http://localhost:50021/audio_query?" + urllib.parse.urlencode({"text": FIX.get(str(e["no"]), e["text"]), "speaker": 118}), method="POST"), timeout=120))
    out[e["id"]] = q["kana"]
json.dump(out, open(os.path.join(HERE, "kana.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(out))
