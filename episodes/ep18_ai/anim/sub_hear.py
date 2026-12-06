# 18本目：字幕 1 枚ずつの聞き取りを Whisper でする（2026-12-05 ユーザー「聞き取りは今後ウィスパーでやって」。Gemini の 402 で止まった）
#   前の作り（Gemini で読みを作り、聞き取り、合わない字幕を選ばせる）は sub_hear_gemini_before_whisper.py に残した。
#   読み（yomi）：字幕の字を pykakasi でひらがなにした物。聞き取り（heard）：Whisper の書き起こしを同じ pykakasi でひらがなにした物
#   （漢字の読み方が 2 通りある字も、両方に同じ直し方をするので比べられる）。合わない字幕は、もう 1 回聞き直していちばん合う方を使う
# 20本目：16本目の sub_hear.py（合わない字幕だけ、台本の読みと聞こえた読みを選ばせる作りがある）を写した。声は tobari
# 字幕 1 枚ぶんの声を書き起こして、その字幕の読みと合っているかを確かめる（7本目 anim/sub_hear.py を 9本目用に。2026-11-21 v2 の点検）
#   関所（pre_upload_gate.py）が、字幕 1 枚ずつの聞き取りを求める。切る所がずれていると、前の字幕の終わりの言葉や、
#   次の字幕の頭の言葉が入る・抜けるので、似ている度が下がる。
#   9本目は組み立てが作った字幕（subs_events.json）をそのまま使う：声だけの音（文の声を placement の時刻に置いた物）から、
#   字幕の出ている間（次の字幕の始まりまで）を切り出して聞かせる。2 つの文にまたがる字幕もそのまま聞ける。
#   MARU_WORK=<作業> python3 sub_hear.py 出力.json [subs_events.json]
import os, sys, json, wave, difflib, re, base64, io, urllib.request, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
SUBP = sys.argv[2] if len(sys.argv) > 2 else os.path.join(H, "subs_events.json")
KEY = os.environ.get("GEMINI_API_KEY", "")   # Whisper にしてからは使わない
VD = os.path.join(os.environ["MARU_WORK"], "stage", "voice", "tobari")
P = json.load(open(os.path.join(H, "..", "voice", "placement.json"), encoding="utf-8"))
SC = {x["no"]: x for x in json.load(open(os.path.join(H, "..", "voice", "script_v1_0.json"), encoding="utf-8"))}
kata2hira = lambda s: "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)
# 16本目 v1：「まるロボは」の助詞「は」を「わ」、のばす音「ー」を別の音として数え、合っている字幕を「合わない」としていた。
#   のばす音は消し、助詞になりうる「は・を・へ」は「わ・お・え」にそろえてから比べる（両方に同じことをする）
norm = lambda s: re.sub(r"っ$", "", re.sub(r"[^ぁ-ゖ]", "", kata2hira(s)).translate(str.maketrans("はをへ", "わおえ")))   # 終わりの小さな「っ」（「え？」→「えっ」）は数えない
MODEL = os.environ.get("HEAR_MODEL", "gemini-3.8-flash")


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


RAW = {}


def hear(x, sr):
    r = WH.text(x, sr); RAW[id(x)] = r
    return _ref(r)


def choose(x, sr, yomi, wrong):
    """台本の読みと、聞き取りの答え（まちがい）を並べて選ばせる。3 回。並べる順は毎回まぜる。台本の読みを選んだ回を True で返す"""
    import random
    opts = [yomi] + [w_ for w_ in dict.fromkeys(norm(w) for w in wrong) if w_ and w_ != norm(yomi)][:3]
    out = []
    for k in range(3):
        o = opts[:]; random.Random(k * 7 + len(yomi)).shuffle(o)
        r = call([{"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(wav_bytes(x, sr)).decode()}},
                  {"text": "この音声の言葉は、次のどれですか。1 つだけ選んで、そのまま答えてください（ほかの字は書かない）：" + "／".join(o)}]) or ""
        out.append(norm(r) == norm(yomi))
    return out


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
jobs = []
for m, (a, c, t) in enumerate(SUBS):
    nx = SUBS[m + 1][0] if m + 1 < len(SUBS) else c
    ls = [p for p in P if p["start"] < max(c, nx) and p["end"] > a]
    jobs.append(dict(at=round(a, 2), text=t.replace("\\N", ""), lines=[p["no"] for p in ls],
                     seg=tr[int(max(0, a - 0.15) * sr):int(min(nx, c + 0.3) * sr)]))   # 頭は 0.15 秒前から（0.05 秒では「ぺ」の破裂が欠けて「でた」と聞こえた）
# 3章の下書き：章だけを聞くときは、字幕の表は全部のまま（次の字幕が本当の次になるように。SKILL 19本目）、聞く範囲だけ時刻で選ぶ
if os.environ.get("HEAR_FROM"):
    _a, _b = float(os.environ["HEAR_FROM"]), float(os.environ.get("HEAR_TO", "1e9"))
    jobs = [j for j in jobs if _a <= j["at"] < _b]
print("聞き取る字幕", len(jobs), "枚", flush=True)
sys.path.insert(0, os.path.join(H, "..", "..", "..", "skill", "marurobo-video-production", "scripts"))
import whisper_hear as WH
sys.path.insert(0, os.path.join(H, "..", "voice"))
from yomi18 import yomi as _yomi


import yomi18 as _Y


def _ref(s):
    """読み：声を作ったときの読ませ方の表（数字・英字・札など）で直してから、ひらがなに。字幕と聞き取り（Whisper の漢字まじりの文）の両方に同じ直し方をする
    （下書き v1：字幕だけ直すと、Whisper の「2027年」「札」と形がちがって合わないとした。どちらも直さないと「1本」の数字が消えて合わないとした）"""
    s = s.replace("ヶ", "か").replace("ヵ", "か")   # 下書き v1e：Whisper は「2ヶ月」と書き、読みの表の「2か月」に当たらず「ゖがつ」になって合わないとした（表より先に直す）
    for a_, b_ in sorted(_Y.WORD, key=lambda x: -len(x[0])): s = s.replace(a_, b_)
    return WH.kana(s.replace(" ", ""))


YC = {j["text"]: _ref(j["text"]) for j in jobs}
heard = [hear(j["seg"], sr) for j in jobs]
bad = []; res = []
for j, h in zip(jobs, heard):
    ref = norm(YC[j["text"]])
    sc = difflib.SequenceMatcher(None, ref, norm(h)).ratio() if ref else None
    for _ in range(2):                    # 合わないときは 2 回まで聞き直し、いちばん合う聞き取りを使う（聞き取りの言いまちがい「見張り→みひらき」を数えないため。v2 の点検）
        if sc is None or sc >= 0.8: break
        h2 = hear(j["seg"], sr); s2 = difflib.SequenceMatcher(None, ref, norm(h2)).ratio()
        if s2 > sc: h, sc = h2, s2
    # 20本目 v1：似ている度は高いのに、頭・終わりの 2 字だけ聞き取りがゆれる（声は「ジュッポン」なのに「じっぽん」と書く）と、
    #   関所の「頭・終わりのずれ」に数えられた → 頭・終わりの 2 字が読みと合わないときも 2 回まで聞き直し、いちばん合う聞き取りを使う。
    #   本当に切り替わりがずれている字幕は、何回聞いてもとなりの言葉が入る・抜けるので、これで隠れることはない
    edge = lambda g: (ref[:2] == g[:2]) + (ref[-2:] == g[-2:])
    for _ in range(2):
        if sc is None or edge(norm(h)) == 2: break
        h2 = hear(j["seg"], sr)
        if edge(norm(h2)) > edge(norm(h)): h, sc = h2, difflib.SequenceMatcher(None, ref, norm(h2)).ratio()
    r_ = dict(at=j["at"], text=j["text"], yomi=YC[j["text"]], heard=h, score=sc, heard_raw=RAW.get(id(j["seg"])))
    if sc is not None and sc < 0.8:
        # 2026-11-28（16本目 本番。ユーザーの選択「合わない字幕だけ聞き直す」）：書き起こしは短い言葉（「え？」「たったったっ」）で
        #   言葉を足す・数を多く書くので、408 枚を通すたびに毎回ちがう 2 枚ほどが合わないと出た。合わない字幕だけ、
        #   台本の読みと聞き取りの答えを並べて「どれか」を選ばせ（並べる順は毎回まぜる。位置で答える癖があるため）、
        #   3 回のうち 2 回以上で台本の読みを選べば合格にする。選んだ結果は choice に残す（score は書き起こしの値のまま）
        r_["confirmed"] = False          # Whisper にしてから、選ばせる確かめ（Gemini）は使わない。合わない字幕は一覧に出して、声を聞いて確かめる
    res.append(r_)
    if sc is not None and sc < 0.8 and not r_.get("confirmed"): bad.append(res[-1])
print("読みと合わない字幕（似ている度 0.8 未満）：", len(bad), "枚 ／ 比べられない：", sum(1 for r in res if r["score"] is None), "枚")
for r in bad: print(" ", r["at"], "%.2f" % r["score"], r["text"], "／ 読み", r["yomi"], "／ 聞こえた", r["heard"], "／ 選ばせて", r.get("choice"))
for r in res:
    if r.get("confirmed"): print("  選ばせて合格", r["at"], r["text"], "／ 書き起こし", r["heard"], "／ 選ばせて", r["choice"])
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
