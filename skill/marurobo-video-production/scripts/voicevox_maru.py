# まるロボの声を、VOICEVOX の「夜語トバリ（ノーマル）」で1文ずつ作る（2026-11-29 ユーザー決定。Gemini の支払いをなくすため。無料）
#   先に voicevox_up.sh でエンジンを動かす（localhost:50021）
#   台本・読み直し・できた声の置き方は tts_batch_maru.py と同じ：
#     台本 stage/script/script_v2_timed.json、読み直し tts_text.json（文の番号 → 読ませる文。かなで書くと確実）
#     できた声は stage/voice/tobari/line_NNN.wav（前後の無音を 40ms 残して切る）。lines.json に足す。前の声は old/ に残す
#   クレジット：概要欄に「VOICEVOX:夜語トバリ」と必ず書く（VOICEVOX とトバリの規約）
# 使い方:
#   python3 voicevox_maru.py [--only=3,7,12] [--style=118] [--speed=1.0]
#   スタイルの番号：118 ノーマル（決まり）／119 明るい／120 哀しみ／121 呆れ
import sys, os, io, json, time, wave, shutil, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tts_batch_maru import trim
SC = os.environ.get("MARU_WORK", "."); OUT = SC + "/stage/voice/tobari"; os.makedirs(OUT, exist_ok=True)
ENGINE = "http://localhost:50021"


def synth(text, style, speed):
    q = json.load(urllib.request.urlopen(urllib.request.Request(
        ENGINE + "/audio_query?" + urllib.parse.urlencode({"text": text, "speaker": style}), method="POST"), timeout=120))
    q["speedScale"] = speed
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
    lp = OUT + "/lines.json"; lines = json.load(open(lp, encoding="utf-8")) if os.path.exists(lp) else {}
    for e in L:
        no = e["no"]
        if only and no not in only: continue
        sr, raw = synth(FIX.get(str(no), e["text"]), style, speed)
        y = trim(raw, sr); wp = OUT + "/line_%03d.wav" % no
        if os.path.exists(wp): os.makedirs(OUT + "/old", exist_ok=True); shutil.copy(wp, OUT + "/old/line_%03d_%s.wav" % (no, time.strftime("%Y%m%d%H%M%S")))
        with wave.open(wp, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y)
        dur = round(len(y) / 2 / sr, 3)
        lines[str(no)] = dict(no=no, text=e["text"], dur=dur, batch="voicevox", style=style, speed=speed, t0=0.0, t1=dur)
        json.dump(lines, open(lp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
        print("保存", no, dur, "秒", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
