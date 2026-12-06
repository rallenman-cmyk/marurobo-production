# 21本目（2026-12-05、ユーザー「声の確認はウィスパーでやって、他のセッションもウィスパーでやってる」）：
#   sub_hear.py の Gemini の聞き取りが、使える量の上限（402）で止まったので、Whisper（faster-whisper の medium・この作業場所で動く）に替えた。
#   字幕 1 枚ぶんの声を Whisper（large-v3-turbo。medium は「1粒」を「1つ分」と書くことがあった）で書き起こし、字幕の字（台本）と書き起こしを、同じ道具（pykakasi）でひらがなにしてから比べる。
#   Whisper は漢字・数字で書くので、「8つ」を「やっつ」と読んだか「はっつ」と読んだかは分からない（数の読みは、声を作るときの読みの表で決めている）。
#   切り出し方は sub_hear.py と同じ（字幕の出ている間。頭は 0.15 秒前から）。出力の形も同じ（関所の subs_sync_check.py がそのまま読む）。
#   MIX=1：声だけでなく、組み立てた通しの音（BGM・効果音入り）から切り出して聞く（通しの音で声が聞き取れるかの確かめ）
#   MARU_WORK=<作業> python3 sub_hear_whisper.py 出力.json [subs_events.json] [--from 秒]   （MIX=1 のときは MIX_WAV=<通しの音.wav>）
import os, sys, json, wave, difflib, re, subprocess
import numpy as np
import pykakasi
from faster_whisper import WhisperModel
H = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]
SUBP = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else os.path.join(H, "subs_events.json")
FROM = float(sys.argv[sys.argv.index("--from") + 1]) if "--from" in sys.argv else 0.0
VD = os.path.join(os.environ["MARU_WORK"], "stage", "voice", "tobari")
P = json.load(open(os.path.join(H, "..", "voice", "placement.json"), encoding="utf-8"))
_K = pykakasi.kakasi()
kata2hira = lambda s: "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in s)
_D = "ぜろ いち に さん よん ご ろく なな はち きゅう".split()
def _n4(n):
    """0〜9999 の読み（さんびゃく・はっせん などの音の変わりも）"""
    out = ""; th, h, t, o = n // 1000, n // 100 % 10, n // 10 % 10, n % 10
    if th: out += {1: "せん", 3: "さんぜん", 8: "はっせん"}.get(th, _D[th] + "せん")
    if h: out += {1: "ひゃく", 3: "さんびゃく", 6: "ろっぴゃく", 8: "はっぴゃく"}.get(h, _D[h] + "ひゃく")
    if t: out += ("" if t == 1 else _D[t]) + "じゅう"
    if o: out += _D[o]
    return out
def num_kana(n):
    if n == 0: return "ぜろ"
    out = ""
    for unit, nm in ((10 ** 8, "おく"), (10 ** 4, "まん")):
        if n >= unit: out += _n4(n // unit) + nm; n %= unit
    return out + _n4(n)
def _numval(m):
    """「1万5千」「15,000」「1億」などを数に"""
    t = m.group(0).replace(",", ""); v = 0; cur = 0
    for part in re.findall(r"[0-9]+|[万億千百]", t):
        if part.isdigit(): cur = int(part)
        elif part == "千": v += cur * 1000; cur = 0
        elif part == "百": v += cur * 100; cur = 0
        elif part == "万": v = (v + cur) * 10000; cur = 0
        elif part == "億": v = (v + cur) * 10 ** 8; cur = 0
    return num_kana(v + cur)
def kana(s):
    """ひらがなにする。数（「1万5千」「15000」）は、どちらで書いても同じ読みになるよう先に読みへ（Whisper は数を数字で書く）"""
    s = s.replace("\\N", "")
    for d_, k_ in (("1", "ひと"), ("2", "ふた"), ("3", "みっ"), ("4", "よっ"), ("5", "いつ"), ("6", "むっ"), ("7", "なな"), ("8", "やっ"), ("9", "ここの")):
        s = re.sub(r"(?<![0-9])" + d_ + r"つ", k_ + "つ", s)   # 「1つ」「1つぶ」「8つ」は ひとつ・ひとつぶ・やっつ（Whisper は「一粒」「8つ」と書く）
    s = s.replace("一粒", "ひとつぶ").replace("一つ", "ひとつ")
    # 7章の点検（2026-12-06）：pykakasi が「1人目」を いちにんめ、「係」を けい、Whisper の「瞬き」を またたき と読み、声（ひとりめ・かかり・まばたき）と合わないと数えた → 声の読みにそろえる
    for a_, b_ in (("1人目", "ひとりめ"), ("一人目", "ひとりめ"), ("2人目", "ふたりめ"), ("二人目", "ふたりめ"), ("1人", "ひとり"), ("一人", "ひとり"),
                   ("2人", "ふたり"), ("二人", "ふたり"), ("係り", "かかり"), ("係", "かかり"), ("瞬き", "まばたき")):
        s = s.replace(a_, b_)
    s = re.sub(r"[0-9][0-9,]*(?:[万億千百][0-9]*)*", _numval, s)
    return "".join(kata2hira(x["hira"]) for x in _K.convert(s))
norm = lambda s: re.sub(r"っ$", "", re.sub(r"[^ぁ-ゖ0-9]", "", kata2hira(s)).translate(str.maketrans("はをへ", "わおえ")))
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
if os.environ.get("MIX"):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", os.environ["MIX_WAV"], "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True)
    mx = np.frombuffer(r.stdout, np.int16)
    tr = np.zeros(len(tr), np.int16); n_ = min(len(tr), len(mx)); tr[:n_] = mx[:n_]
SUBS = sorted(tuple(s) for s in json.load(open(SUBP, encoding="utf-8")) if s[0] >= FROM - 1e-6)
jobs = []
for m, (a, c, t) in enumerate(SUBS):
    nx = SUBS[m + 1][0] if m + 1 < len(SUBS) else c
    jobs.append(dict(at=round(a, 2), text=t.replace("\\N", ""), seg=tr[int(max(0, a - 0.15) * sr):int(min(nx, c + 0.3) * sr)]))
print("聞き取る字幕", len(jobs), "枚", flush=True)
M = WhisperModel(os.environ.get("WHISPER_MODEL", "large-v3-turbo"), device="cpu", compute_type="int8", download_root=os.environ.get("WHISPER_DIR", os.path.join(os.environ["MARU_WORK"], "..", "whisper_models")))
def hear(x):
    y = x.astype(np.float32) / 32768.0
    if sr != 16000:
        idx = np.arange(0, len(y), sr / 16000.0); y = np.interp(idx, np.arange(len(y)), y).astype(np.float32)
    segs, _ = M.transcribe(y, language="ja", beam_size=5, vad_filter=False, condition_on_previous_text=False)
    return "".join(s.text for s in segs)
res = []; bad = []
for j in jobs:
    raw = hear(j["seg"]); h = kana(raw); ref = norm(kana(j["text"]))
    sc = difflib.SequenceMatcher(None, ref, norm(h)).ratio() if ref else None
    r_ = dict(at=j["at"], text=j["text"], yomi=kana(j["text"]), heard=h, heard_raw=raw, score=sc, by="whisper-" + os.environ.get("WHISPER_MODEL", "large-v3-turbo") + (" mix" if os.environ.get("MIX") else ""))
    res.append(r_)
    if sc is not None and sc < 0.8: bad.append(r_)
    print("%7.2f %.2f %s ／ %s" % (j["at"], sc or 0, j["text"], raw), flush=True)
print("読みと合わない字幕（似ている度 0.8 未満）：", len(bad), "枚 ／ 比べられない：", sum(1 for r in res if r["score"] is None), "枚")
for r in bad: print(" ", r["at"], "%.2f" % r["score"], r["text"], "／ 聞こえた", r["heard_raw"])
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
