# 21本目 v5 のコメント（8:00「「わちます」って読んでる「はちます」って読んで」）から作った：読みの表（tts_text.json）や直し（tweak.json）を
#   変えたのに、声を作り直し忘れた文を探す。今の表で声を作り直し（保存はしない）、今の声のファイルと長さを比べる。
#   21本目では 100 番の声が、読みの表を直す前の読み（「はちます」と言う）のまま残っていた。聞き取り（Whisper）は数字で書くので見つからない。
#   python3 voice_stale_check.py <声のフォルダ（line_NNN.wav と lines.json）> <tts_text.json> <tweak.json> [始め] [終わり]
#   長さが 0.03 秒より違う文を出す（終わりの無音を足してそろえた文も出るので、理由を確かめる）
import sys, os, json, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voicevox_maru import synth
from tts_batch_maru import trim
D, FX, TWF = sys.argv[1:4]
a = int(sys.argv[4]) if len(sys.argv) > 4 else 1; b = int(sys.argv[5]) if len(sys.argv) > 5 else 9999
L = json.load(open(os.path.join(D, "lines.json"), encoding="utf-8")); FIX = json.load(open(FX, encoding="utf-8")); TW = json.load(open(TWF, encoding="utf-8"))
bad = []
for k in sorted(L, key=int):
    no = int(k)
    if not a <= no <= b: continue
    e = L[k]; sr, raw = synth(FIX.get(k, e["text"]), e.get("style", 118), e.get("speed", 1.0), TW.get(k)); y = trim(raw, sr, thr_db=-55.0, pad=0.05)
    with wave.open(os.path.join(D, "line_%03d.wav" % no)) as w: d0 = w.getnframes() / w.getframerate()
    d = len(y) / 2 / sr
    if abs(d - d0) > 0.03: bad.append((no, round(d0, 3), round(d, 3), FIX.get(k, e["text"])))
print("今の表で作ると長さがちがう文：", len(bad), "本")
for x in bad: print("  %d 番：今 %.3f 秒 → 作り直すと %.3f 秒 ｜ %s" % x)
