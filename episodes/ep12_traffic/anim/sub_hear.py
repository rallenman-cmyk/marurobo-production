# 字幕 1 枚ぶんの声を書き起こして、その字幕の読みと合っているかを確かめる（7本目 anim/sub_hear.py を 9本目用に。2026-11-21 v2 の点検）
#   関所（pre_upload_gate.py）が、字幕 1 枚ずつの聞き取りを求める。切る所がずれていると、前の字幕の終わりの言葉や、
#   次の字幕の頭の言葉が入る・抜けるので、似ている度が下がる。
#   9本目は組み立てが作った字幕（subs_events.json）をそのまま使う：声だけの音（文の声を placement の時刻に置いた物）から、
#   字幕の出ている間（次の字幕の始まりまで）を切り出して聞かせる。2 つの文にまたがる字幕もそのまま聞ける。
#   MARU_WORK=<作業> python3 sub_hear.py 出力.json [subs_events.json]
#   12本目：SUB_TO=<秒> で、章ごとの下書きの終わりまでの字幕だけを聞く。SUB_AGAIN=1 で、出力.json の「合わない」字幕だけを聞き直して書き足す
#     （聞き取りのモデルが、声のない所に言葉を足す（「〜のです」のあとに「が」など）ことがあるため。聞き直しても合わない物は、文の声を台本と比べて確かめる）
import os, sys, json, wave, difflib, re, base64, io, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
SUBP = sys.argv[2] if len(sys.argv) > 2 else os.path.join(H, "subs_events.json")
KEY = os.environ["GEMINI_API_KEY"]
VD = os.path.join(os.environ["MARU_WORK"], "stage", "voice", "achernar")
P = json.load(open(os.path.join(H, "..", "voice", "placement.json"), encoding="utf-8"))
SC = {x["no"]: x for x in json.load(open(os.path.join(H, "..", "voice", "script_v1_0.json"), encoding="utf-8"))}
kata2hira = lambda s: "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)
# 16本目 v1：「まるロボは」の助詞「は」を「わ」、のばす音「ー」を別の音として数え、合っている字幕を「合わない」としていた。
#   のばす音は消し、助詞になりうる「は・を・へ」は「わ・お・え」にそろえてから比べる（両方に同じことをする）
norm = lambda s: re.sub(r"[^ぁ-ゖ]", "", kata2hira(s)).translate(str.maketrans("はをへ", "わおえ"))
MODEL = os.environ.get("HEAR_MODEL", "gemini-3-flash-preview")


def wav_bytes(x, sr):
    b = io.BytesIO()
    with wave.open(b, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(x.tobytes())
    return b.getvalue()


def call(parts, js=False):
    body = {"contents": [{"parts": parts}]}
    if js: body["generationConfig"] = {"responseMimeType": "application/json"}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/%s:generateContent" % MODEL, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "x-goog-api-key": KEY})
    for k in range(5):
        try: return json.load(urllib.request.urlopen(req, timeout=180))["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception: time.sleep(10 * (k + 1))
    return None


def hear(x, sr):
    # 12本目 v3 の点検：1.3 秒の「……あれ？」は、何回聞かせても、声にない長い文（「こんにちは、わたしのなまえは…」）を作られた（通しの聞き取りでは「あれっ」と聞こえる）
    #   → 2 秒より短い音は、前後に 0.6 秒の無音を足し、「短い言葉だけ。声のない所に言葉を足さない」と書き添える（判定はこれまでどおり聞き取りの結果で）
    tip = ""
    if len(x) < 2.0 * sr:
        z = np.zeros(int(0.6 * sr), np.int16); x = np.concatenate([z, x, z])
        tip = "短い言葉が 1 つだけ入った音声です。声のない所に言葉を足さないでください。"
    return call([{"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(wav_bytes(x, sr)).decode()}},
                 {"text": tip + "この音声を、聞こえた音のとおりに、すべてひらがなで書き起こしてください。漢字・カタカナ・英字は使わない（英字の読みもひらがなで）。書き起こしだけを出力。"}]) or "（聞き取り失敗）"


def choose(x, sr, yomi, wrong):
    """（16本目 ep16_leak/anim/sub_hear.py から写した）台本の読みと、聞き取りの答え（まちがい）を並べて選ばせる。3 回。並べる順は毎回まぜる。台本の読みを選んだ回を True で返す"""
    import random
    opts = [yomi] + [w_ for w_ in dict.fromkeys(norm(w) for w in wrong) if w_ and w_ != norm(yomi)][:3]
    out = []
    for k in range(3):
        o = opts[:]; random.Random(k * 7 + len(yomi)).shuffle(o)
        r = call([{"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(wav_bytes(x, sr)).decode()}},
                  {"text": "この音声の言葉は、次のどれですか。1 つだけ選んで、そのまま答えてください（ほかの字は書かない）：" + "／".join(o)}]) or ""
        out.append(norm(r) == norm(yomi))
    return out


def edge_off(yomi, heard):
    """関所（subs_sync_check の③）と同じ見方：頭・終わりで 2 字以上が入る・抜けるか"""
    y, g = norm(yomi), norm(heard)
    bl = [m for m in difflib.SequenceMatcher(None, y, g, autojunk=False).get_matching_blocks() if m.size >= 2]
    if not bl: return False
    a0, b0 = bl[0].a, bl[0].b; a1, b1 = bl[-1].a + bl[-1].size, bl[-1].b + bl[-1].size
    return a0 > 1 or b0 > 1 or len(y) - a1 > 1 or len(g) - b1 > 1


# 声だけの音
sr = None; tr = None
for p in P:
    with wave.open(os.path.join(VD, "line_%03d.wav" % p["no"])) as w:
        if sr is None:
            sr = w.getframerate(); tr = np.zeros(int((P[-1]["end"] + 5) * sr), np.int32)
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        if w.getnchannels() > 1: x = x.reshape(-1, w.getnchannels()).mean(1).astype(np.int16)
    i0 = int(p["start"] * sr); tr[i0:i0 + len(x)] += x[:len(tr) - i0]
tr = np.clip(tr, -32768, 32767).astype(np.int16)
SUBS = sorted(tuple(s) for s in json.load(open(SUBP, encoding="utf-8")))
if os.environ.get("SUB_TO"): SUBS = [x for x in SUBS if x[1] <= float(os.environ["SUB_TO"]) + 0.5]
jobs = []
for m, (a, c, t) in enumerate(SUBS):
    nx = SUBS[m + 1][0] if m + 1 < len(SUBS) else c
    ls = [p for p in P if p["start"] < max(c, nx) and p["end"] > a]
    jobs.append(dict(at=round(a, 2), text=t.replace("\\N", ""), lines=[p["no"] for p in ls],
                     seg=tr[int(max(0, a - 0.15) * sr):int(min(nx, c + 0.3) * sr)]))   # 頭は 0.15 秒前から（0.05 秒では「ぺ」の破裂が欠けて「でた」と聞こえた）
print("聞き取る字幕", len(jobs), "枚", flush=True)
CACHE = os.path.join(os.environ["MARU_WORK"], "sub_yomi_cache9.json")
YC = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
need = [j for j in jobs if j["text"] not in YC]
for k in range(0, len(need), 40):
    ch = need[k:k + 40]
    items = [dict(card=j["text"], line_tts="".join(SC[n]["tts"] for n in j["lines"])) for j in ch]
    for _ in range(3):
        r = call([{"text": "次の JSON の各項目について、card（字幕）を、ナレーターが読むとおりにすべてひらがなで書いてください。"
                   "line_tts は文全体の読み方の手がかりです（数字・英字の読みはこれに従う）。句読点・記号は書かない。"
                   "出力は、入力と同じ順のひらがなの文字列の JSON 配列だけ。\n" + json.dumps(items, ensure_ascii=False)}], js=True)
        try:
            r = json.loads(r)
            if len(r) == len(ch): break
        except Exception: r = None
    if not r: raise SystemExit("読みが作れない")
    for j, y in zip(ch, r): YC[j["text"]] = y
json.dump(YC, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
OLD = {}
if os.environ.get("SUB_AGAIN") and os.path.exists(OUT):
    OLD = {r["at"]: r for r in json.load(open(OUT, encoding="utf-8"))}
again = lambda j: not OLD or j["at"] not in OLD or (OLD[j["at"]]["score"] is not None and OLD[j["at"]]["score"] < 0.8)
with ThreadPoolExecutor(4) as ex:
    heard = list(ex.map(lambda j: hear(j["seg"], sr) if again(j) else OLD[j["at"]]["heard"], jobs))
bad = []; res = []
for j, h in zip(jobs, heard):
    ref = norm(YC[j["text"]])
    sc = difflib.SequenceMatcher(None, ref, norm(h)).ratio() if ref else None
    for _ in range(2):                    # 合わないときは 2 回まで聞き直し、いちばん合う聞き取りを使う（聞き取りの言いまちがい「見張り→みひらき」を数えないため。v2 の点検）
        if sc is None or sc >= 0.8: break
        h2 = hear(j["seg"], sr); s2 = difflib.SequenceMatcher(None, ref, norm(h2)).ratio()
        if s2 > sc: h, sc = h2, s2
    r_ = dict(at=j["at"], text=j["text"], yomi=YC[j["text"]], heard=h, score=sc)
    # 12本目 v4（2026-11-29）：関所が頭・終わりのずれも数えるようになり、書き起こしの聞きまちがい（「まえ」→「まね」・「ぽうっ」→「ぽっ」）で止まった。
    #   声だけを聞かせると台本どおり、字幕の頭も声の 0.04〜0.10 秒前 → 16本目と同じく、台本の読みと聞き取りを並べて選ばせ、3 回中 2 回以上で合格（confirmed）
    if sc is not None and (sc < 0.8 or edge_off(YC[j["text"]], h)):
        old_ = OLD.get(j["at"], {})
        if old_.get("confirmed") and old_.get("heard") == h: r_["choice"], r_["confirmed"] = old_["choice"], True
        else:
            r_["choice"] = choose(j["seg"], sr, YC[j["text"]], [h]); r_["confirmed"] = sum(r_["choice"]) >= 2
    res.append(r_)
    if sc is not None and sc < 0.8 and not r_.get("confirmed"): bad.append(res[-1])
print("読みと合わない字幕（似ている度 0.8 未満）：", len(bad), "枚 ／ 比べられない：", sum(1 for r in res if r["score"] is None), "枚")
for r in bad: print(" ", r["at"], "%.2f" % r["score"], r["text"], "／ 読み", r["yomi"], "／ 聞こえた", r["heard"], "／ 選ばせて", r.get("choice"))
for r in res:
    if r.get("choice") is not None: print("  選ばせた", r["at"], r["text"], "／ 書き起こし", r["heard"], "／ 選ばせて", r["choice"], "合格" if r.get("confirmed") else "不合格")
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
