# 20本目 本番（2026-12-05）：字幕 1 枚ずつの聞き取りを、Gemini の代わりに Whisper（faster-whisper・この作業場所で動く）で行う
#   Gemini の前払いの残高が切れて sub_hear.py が動かなかった。ユーザーの選択「Whisper で聞き取る」。
#   切り出し方（字幕の頭の 0.15 秒前から次の字幕の頭まで）・比べ方（似ている度 0.8・頭と終わりの 2 字）・出力の形は sub_hear.py と同じ。
#   読み（yomi）と聞き取り（heard）は、どちらも同じ道具（pykakasi）でひらがなにそろえてから比べる。数字は先に読みに直す（num_yomi）
#   Whisper は短い言葉で書き方がゆれるので、合わないときは温度を変えて 2 回まで聞き直し、いちばん合う聞き取りを使う（sub_hear.py と同じ考え）
#   MARU_WORK=<作業> python3 sub_hear_whisper.py 出力.json [subs_events.json]
import os, sys, json, re, wave, difflib
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
SUBP = sys.argv[2] if len(sys.argv) > 2 else os.path.join(H, "subs_events.json")
VD = os.path.join(os.environ["MARU_WORK"], "stage", "voice", "tobari")
P = json.load(open(os.path.join(H, "..", "voice", "placement.json"), encoding="utf-8"))
import pykakasi
KK = pykakasi.kakasi()
from faster_whisper import WhisperModel
WM = WhisperModel(os.environ.get("WHISPER_MODEL", "small"), device="cpu", compute_type="int8",
                  download_root=os.path.join(os.environ["MARU_WORK"], "whisper"))

D = "ぜろ いち に さん よん ご ろく なな はち きゅう".split()
def _n4(n):
    """1〜9999 の読み（音の変わる所：さんびゃく・ろっぴゃく・はっぴゃく・さんぜん・はっせん）"""
    s = ""; th, hu, te, on = n // 1000, n // 100 % 10, n // 10 % 10, n % 10
    if th: s += {1: "せん", 3: "さんぜん", 8: "はっせん"}.get(th, D[th] + "せん")
    if hu: s += {1: "ひゃく", 3: "さんびゃく", 6: "ろっぴゃく", 8: "はっぴゃく"}.get(hu, D[hu] + "ひゃく")
    if te: s += ("" if te == 1 else D[te]) + "じゅう"
    if on: s += D[on]
    return s
def num_yomi(t):
    """字の中の数（1,000・190億・1万7千・13.5・0.00006）を読みに直す"""
    def one(m):
        x = m.group(0).replace(",", "")
        if "." in x:
            a, b = x.split(".")
            return (_n4(int(a)) if int(a) else "れい") + "てん" + "".join(D[int(c)] for c in b)
        n = int(x)
        if n == 0: return "ぜろ"
        out = ""; units = ["", "まん", "おく", "ちょう"]; k = 0
        while n:
            q = n % 10000
            if q: out = _n4(q) + units[k] + out
            n //= 10000; k += 1
        return out
    t = re.sub(r"\d[\d,]*(\.\d+)?", one, t)
    for a, b in (("万", "まん"), ("億", "おく"), ("千", "せん"), ("百", "ひゃく")): t = t.replace(a, b)
    return t
kata2hira = lambda s: "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)
FIXY = (("1つ", "ひとつ"), ("一つ", "ひとつ"), ("kW", "きろわっと"), ("キロワット", "きろわっと"), ("砂粒", "すなつぶ"), ("砂つぶ", "すなつぶ"))   # 1 回目の関所の測り：読みの作り方で「いちつ」「さりゅう」となり、頭・終わりのずれに数えられた（字幕と聞き取りの両方に同じ直しをする）
def hira(t):
    for a_, b_ in FIXY: t = t.replace(a_, b_)
    return "".join(kata2hira(x["hira"]) for x in KK.convert(num_yomi(t)))
# sub_hear.py と同じ比べ方（助詞の「は・を・へ」、のばす音、終わりの小さな「っ」）
norm = lambda s: re.sub(r"っ$", "", re.sub(r"[^ぁ-ゖ]", "", kata2hira(s)).translate(str.maketrans("はをへ", "わおえ")))

sr = None; tr = None
for p in P:
    with wave.open(os.path.join(VD, "line_%03d.wav" % p["no"])) as w:
        if sr is None:
            sr = w.getframerate(); tr = np.zeros(int((P[-1]["end"] + 5) * sr), np.int32)
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        if w.getnchannels() > 1: x = x.reshape(-1, w.getnchannels()).mean(1).astype(np.int16)
    i0 = int(p["start"] * sr); tr[i0:i0 + len(x)] += x[:len(tr) - i0]
tr = np.clip(tr, -32768, 32767).astype(np.int16)
def to16k(seg):
    y = seg.astype(np.float32) / 32768
    if sr != 16000: y = np.interp(np.arange(int(len(y) * 16000 / sr)) * sr / 16000, np.arange(len(y)), y).astype(np.float32)
    return y
def hear(seg, temp=0.0):
    ss, _ = WM.transcribe(to16k(seg), language="ja", beam_size=5, temperature=temp, condition_on_previous_text=False, vad_filter=False)
    return "".join(s.text for s in ss).strip() or "（聞き取り失敗）"

if os.environ.get("RESCORE"):   # 前の聞き取り（heard_raw）を使い、読みと似ている度だけ作り直す（Whisper は回さない）
    res = json.load(open(os.environ["RESCORE"], encoding="utf-8"))
    for r_ in res:
        r_["yomi"] = hira(r_["text"]); r_["heard"] = hira(r_["heard_raw"])
        r_["score"] = difflib.SequenceMatcher(None, norm(r_["yomi"]), norm(r_["heard"])).ratio()
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("作り直した", len(res), "枚 ／ 0.8 未満", sum(1 for r_ in res if r_["score"] < 0.8)); sys.exit(0)
SUBS = sorted(tuple(s) for s in json.load(open(SUBP, encoding="utf-8")))
res, bad = [], []
for m, (a, c, t) in enumerate(SUBS):
    nx = SUBS[m + 1][0] if m + 1 < len(SUBS) else c
    seg = tr[int(max(0, a - 0.15) * sr):int(min(nx, c + 0.3) * sr)]
    text = t.replace("\\N", ""); yomi = hira(text); ref = norm(yomi)
    h = hear(seg); sc = difflib.SequenceMatcher(None, ref, norm(hira(h))).ratio() if ref else None
    edge = lambda g: (ref[:2] == g[:2]) + (ref[-2:] == g[-2:])
    for temp in (0.4, 0.8):
        if sc is None or (sc >= 0.8 and edge(norm(hira(h))) == 2): break
        h2 = hear(seg, temp); s2 = difflib.SequenceMatcher(None, ref, norm(hira(h2))).ratio()
        if (s2, edge(norm(hira(h2)))) > (sc, edge(norm(hira(h)))): h, sc = h2, s2
    r_ = dict(at=round(a, 2), text=text, yomi=yomi, heard=hira(h), heard_raw=h, score=sc, by="whisper-" + os.environ.get("WHISPER_MODEL", "small"))
    res.append(r_)
    if sc is not None and sc < 0.8: bad.append(r_)
    print("%.2f %.2f %s ／ %s" % (a, sc or 0, text, h), flush=True)
print("読みと合わない字幕（似ている度 0.8 未満）：", len(bad), "枚 ／ 聞いた", len(res), "枚")
for r in bad: print(" ", r["at"], "%.2f" % r["score"], r["text"], "／ 読み", r["yomi"], "／ 聞こえた", r["heard_raw"])
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
