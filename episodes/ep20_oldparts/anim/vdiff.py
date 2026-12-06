# 20本目 v10（2026-12-06）：2 つの通しを 1 コマずつ比べ、絵のちがう所を秒で出す（直した所だけが替わったかを確かめる）
#   python3 vdiff.py 前の版.mp4 新しい版.mp4 [1 秒のコマ数=24]
import subprocess, numpy as np, sys
a, b = sys.argv[1], sys.argv[2]; W, H = 160, 90; FPS = float(sys.argv[3]) if len(sys.argv) > 3 else 24.0
def rd(p): return subprocess.Popen(["ffmpeg","-v","error","-i",p,"-vf","scale=%d:%d"%(W,H),"-f","rawvideo","-pix_fmt","gray","-"],stdout=subprocess.PIPE)
pa, pb = rd(a), rd(b); n = 0; bad = []
while True:
    x = pa.stdout.read(W*H); y = pb.stdout.read(W*H)
    if len(x) < W*H or len(y) < W*H: break
    d = np.abs(np.frombuffer(x,np.uint8).astype(int)-np.frombuffer(y,np.uint8).astype(int)).mean()
    if d > 1.0: bad.append((n, d))
    n += 1
print("コマ", n)
# ちがうコマを、続いた所ごとにまとめる
g = []
for k, d in bad:
    if g and k - g[-1][1] <= 2: g[-1][1] = k; g[-1][2] = max(g[-1][2], d)
    else: g.append([k, k, d])
for s, e, d in g: print("ちがう %7.2f〜%7.2f 秒  %d コマ  最大 %.1f" % (s/FPS, e/FPS, e-s+1, d))
