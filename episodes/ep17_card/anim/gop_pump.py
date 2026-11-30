# 17本目 v10 のコメント「ソファの横が点滅」「ゴミ箱の上が点滅」から：PC の 100 コマずつの mp4 は 18 コマごとに区切りのコマ（キーフレーム）があり、
#   そこで平らな面の明るさが 2 段ほど跳ねて、点滅に見えた。動画ごとに、区切りのコマでの跳ね（止まった所の明るさの差）を、ふつうのコマの差とくらべる。
#   python3 gop_pump.py <落とした mp4 のフォルダ> → 動画ごとに「区切りでの跳ね（止まった所の平均の差）・ふつうのコマの差・比」
import subprocess, sys, os, glob, json, numpy as np
from concurrent.futures import ThreadPoolExecutor
W, H, B = 192, 104, 8      # 8×8 の升（平らな面の明るさの段は升ごとにそろって出る）。高さは 8 で割れる 104（108 から下の 4 を切る）
def one(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "scale=%d:108,crop=%d:%d:0:0,format=gray" % (W, W, H), "-f", "rawvideo", "-"], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
    if len(F) < 20: return None
    G = F.reshape(len(F), H // B, B, W // B, B).mean((2, 4))           # 升ごとの平均
    tex = F.reshape(len(F), H // B, B, W // B, B).std((2, 4)).mean(0)    # 升の中のでこぼこ（平らな升だけ見る）
    kf = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "frame=pict_type", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.split()
    keys = [i for i, t in enumerate(kf) if t.startswith("I") and i > 0]
    d = np.abs(np.diff(G, axis=0))                                       # d[i-1] = コマ i とコマ i-1 の差
    # 止まった升：となりの 2 コマ（i-2→i-1、i→i+1）の差が小さい
    def jump(i):
        if i < 2 or i + 1 >= len(G): return None
        st = (d[i - 2] < 0.6) & (d[i] < 0.6) & (tex < 6)
        return float(d[i - 1][st].mean()) if st.sum() > 20 else None
    kj = [x for x in (jump(i) for i in keys) if x is not None]
    nj = [x for x in (jump(i) for i in range(2, len(G) - 1) if i not in keys) if x is not None]
    if not kj or not nj: return None
    return os.path.basename(f), float(np.mean(kj)), float(np.median(nj)), len(keys)
fs = sorted(glob.glob(os.path.join(sys.argv[1], "*_[0-9][0-9][0-9][0-9]-[0-9][0-9][0-9][0-9].mp4")))
with ThreadPoolExecutor(8) as ex: R = [r for r in ex.map(one, fs) if r]
R.sort(key=lambda r: -r[1])
json.dump(R, open(os.path.join(sys.argv[1], "..", "gop_pump.json"), "w"), ensure_ascii=False)
for n, kj, nj, nk in R[:30]: print("%-24s 区切りでの跳ね %.2f  ふつう %.2f  比 %.1f" % (n, kj, nj, kj / max(nj, 0.01)))
v = np.array([r[1] for r in R]); print("動画 %d 本：区切りでの跳ね 0.5 をこえる %d 本・1.0 をこえる %d 本・まん中 %.2f" % (len(R), (v > 0.5).sum(), (v > 1.0).sum(), np.median(v)))
