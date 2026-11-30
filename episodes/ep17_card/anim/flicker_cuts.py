# 17本目 v10 のコメント「ゴミ箱の上が点滅」「ソファの横が点滅」から：通しの動画を 1 回読んで、カットごとに「行って戻る」明るさのゆれ
#   （コマ i が i-1・i+1 とちがうのに、i-1 と i+1 は近い＝点滅。動く物は i-1 と i+1 もちがうので入らない）の地図を作り、強い順に並べる。
#   python3 flicker_cuts.py <通し.mp4> <clips.json> <地図を書くフォルダ>
#   カットの頭と終わりの 0.7 秒（溶けて切りかわる間）は数えない。出力：カット・ゆれが 2 をこえる画素の割合（%）・上位 0.5% の強さ
import subprocess, sys, os, json, numpy as np
from PIL import Image
v, cj, od = sys.argv[1], sys.argv[2], sys.argv[3]; os.makedirs(od, exist_ok=True)
C = json.load(open(cj)); FPS = 24; W, H = 320, 180
order = sorted([(x[2], k) for k, x in C.items() if not k.startswith("P")])
spans = []
for i, (t, k) in enumerate(order):
    t1 = order[i + 1][0] if i + 1 < len(order) else 974.0
    spans.append((k, t + 0.7, t1 - 0.7))
p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", v, "-vf", "scale=%d:%d,format=gray" % (W, H), "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
acc = {k: [np.zeros((H, W), np.float32), 0] for k, _, _ in spans}
buf = []; fi = 0; si = 0
while True:
    b = p.stdout.read(W * H)
    if len(b) < W * H: break
    buf.append(np.frombuffer(b, np.uint8).astype(np.float32)); buf = buf[-3:]
    if len(buf) == 3:
        t = (fi - 1) / FPS
        while si < len(spans) and t > spans[si][2]: si += 1
        if si < len(spans) and spans[si][1] <= t <= spans[si][2]:
            a, m, c = buf
            o = np.clip(np.minimum(np.abs(m - a), np.abs(m - c)) - 0.5 * np.abs(a - c), 0, None).reshape(H, W)
            acc[spans[si][0]][0] += o; acc[spans[si][0]][1] += 1
    fi += 1
res = []
for k, t0, t1 in spans:
    s, n = acc[k]
    if n < 6: continue
    m = s / n; res.append((float((m > 2.0).mean() * 100), float(np.percentile(m, 99.5)), k, t0))
    Image.fromarray(np.clip(m * 40, 0, 255).astype(np.uint8)).save(os.path.join(od, k + ".png"))
for a, b, k, t0 in sorted(res, reverse=True)[:40]: print("%-7s %5.0f秒(%d:%02d)  2 をこえる画素 %.2f%%  上位0.5%% %.2f" % (k, t0, t0 // 60, t0 % 60, a, b))
