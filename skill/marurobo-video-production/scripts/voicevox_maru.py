# まるロボの声を、VOICEVOX の「夜語トバリ（ノーマル）」で1文ずつ作る（2026-11-29 ユーザー決定。Gemini の支払いをなくすため。無料）
#   先に voicevox_up.sh でエンジンを動かす（localhost:50021）
#   台本・読み直し・できた声の置き方は tts_batch_maru.py と同じ：
#     台本 stage/script/script_v2_timed.json、読み直し tts_text.json（文の番号 → 読ませる文。かなで書くと確実）
#     できた声は stage/voice/tobari/line_NNN.wav（-55 dB より小さい前後を、50ms 残して切る。2026-11-30 20本目：-42 dB では終わりの弱い「す」が切れた。SKILL §3「声の頭と終わりを、きつく切らない」）。lines.json に足す。前の声は old/ に残す
#   クレジット：概要欄に「VOICEVOX:夜語トバリ」と必ず書く（VOICEVOX とトバリの規約）
# 使い方:
#   python3 voicevox_maru.py [--only=3,7,12] [--style=118] [--speed=1.0]
#   スタイルの番号：118 ノーマル（決まり）／119 明るい／120 哀しみ／121 呆れ
import sys, os, io, json, time, wave, shutil, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tts_batch_maru import trim
SC = os.environ.get("MARU_WORK", "."); OUT = SC + "/stage/voice/tobari"; os.makedirs(OUT, exist_ok=True)
ENGINE = "http://localhost:50021"


def tweak_query(q, tw):
    """文ごとの細かい直し（stage/voice/tobari/tweak.json の 1 文分）。2026-11-30 20本目で足した。
    pauses：読点などの間の長さ（秒）を順に。null はそのまま／mora：[句の番号, 音の番号, "vowel_length" か "consonant_length" か "pitch", かける数（pitch は足す数）]／pitch：全体の高さ（pitchScale）／no_q：問いの上がる音を付けない句の番号／voiced：無声の音を声にする [句, 音]"""
    if not tw: return q
    i = 0
    for ap in q["accent_phrases"]:
        if ap.get("pause_mora"):
            P = tw.get("pauses", [])
            if i < len(P) and P[i] is not None: ap["pause_mora"]["vowel_length"] = P[i]
            i += 1
    for a, b, f, v in tw.get("mora", []):
        m = q["accent_phrases"][a]["moras"][b]
        if f == "pitch": m[f] += v
        elif m.get(f): m[f] *= v
    # 2026-12-03 11本目：無声になる音（かなの「_シ」など）を声にする。voiced：[[句の番号, 音の番号], ...]。
    #   「こしては」の「シ」がささやき声になり、聞き取りが 3 回とも「こうして」と聞いた（字幕の頭のずれに数えられた）
    for a, b in tw.get("voiced", []):
        ms_ = q["accent_phrases"][a]["moras"]; m = ms_[b]
        if m.get("vowel"): m["vowel"] = m["vowel"].lower()
        if not m.get("pitch"):
            nb = [x["pitch"] for x in (ms_[b - 1] if b > 0 else None, ms_[b + 1] if b + 1 < len(ms_) else None) if x and x.get("pitch")]
            m["pitch"] = sum(nb) / len(nb) if nb else 5.6
        if not m.get("vowel_length") or m["vowel_length"] < 0.06: m["vowel_length"] = 0.06   # 0.05 では聞き取りが「こうして」のまま（試しで 0.06＋前の音を 0.7 倍にして 3 回とも「こして」）
    if "pitch" in tw: q["pitchScale"] = tw["pitch"]
    for a in tw.get("no_q", []):   # 20本目 6章：問いの句（is_interrogative）の終わりに足される上がる音（「それだけえ？」）をなくす。上げたいときは mora の pitch で
        q["accent_phrases"][a]["is_interrogative"] = False
    return q


def synth(text, style, speed, tw=None):
    q = json.load(urllib.request.urlopen(urllib.request.Request(
        ENGINE + "/audio_query?" + urllib.parse.urlencode({"text": text, "speaker": style}), method="POST"), timeout=120))
    q["speedScale"] = speed
    if tw and tw.get("accent"):   # 2026-12-05 21本目：句の高さの下がる所を替える。accent：[[句の番号, 下がる音の番号], ...]（「いちもじぶん」が「いちも・じぶん（自分）」に聞こえた）
        for a_, v_ in tw["accent"]: q["accent_phrases"][a_]["accent"] = v_
        q["accent_phrases"] = json.load(urllib.request.urlopen(urllib.request.Request(
            ENGINE + "/mora_pitch?speaker=%d" % style, data=json.dumps(q["accent_phrases"]).encode(),
            headers={"Content-Type": "application/json"}, method="POST"), timeout=120))
    q = tweak_query(q, tw)
    wav = urllib.request.urlopen(urllib.request.Request(
        ENGINE + "/synthesis?speaker=%d" % style, data=json.dumps(q).encode(),
        headers={"Content-Type": "application/json"}), timeout=300).read()
    with wave.open(io.BytesIO(wav)) as w: return w.getframerate(), w.readframes(w.getnframes())


def main(a):
    only = [int(x) for x in next((s.split("=")[1] for s in a if s.startswith("--only=")), "").split(",") if x]
    style = int(next((s.split("=")[1] for s in a if s.startswith("--style=")), "118"))
    speed = float(next((s.split("=")[1] for s in a if s.startswith("--speed=")), "1.0"))
    L = json.load(open(SC + "/stage/script/script_v2_timed.json", encoding="utf-8"))
    FIX = json.load(open(OUT + "/tts_text.json", encoding="utf-8")) if os.path.exists(OUT + "/tts_text.json") else {}
    TW = json.load(open(OUT + "/tweak.json", encoding="utf-8")) if os.path.exists(OUT + "/tweak.json") else {}
    lp = OUT + "/lines.json"; lines = json.load(open(lp, encoding="utf-8")) if os.path.exists(lp) else {}
    for e in L:
        no = e["no"]
        if only and no not in only: continue
        sr, raw = synth(FIX.get(str(no), e["text"]), style, speed, TW.get(str(no)))
        y = trim(raw, sr, thr_db=-55.0, pad=0.05); wp = OUT + "/line_%03d.wav" % no
        if os.path.exists(wp): os.makedirs(OUT + "/old", exist_ok=True); shutil.copy(wp, OUT + "/old/line_%03d_%s.wav" % (no, time.strftime("%Y%m%d%H%M%S")))
        with wave.open(wp, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y)
        dur = round(len(y) / 2 / sr, 3)
        lines[str(no)] = dict(no=no, text=e["text"], dur=dur, batch="voicevox", style=style, speed=speed, t0=0.0, t1=dur, tweak=TW.get(str(no)))
        json.dump(lines, open(lp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print("保存", no, dur, "秒", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
