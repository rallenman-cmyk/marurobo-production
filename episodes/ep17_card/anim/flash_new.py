# 一瞬の絵（flash_check）の結果を前の版と比べ、新しく出た所だけを 6 コマずつ並べる（17本目 本番）。python3 flash_new.py <作業フォルダ>（fl9.txt と fl10.txt・out/ep17_v10.mp4 を読む）
import re, subprocess, os, sys, glob
M = sys.argv[1]; F = glob.glob(M + "/fonts/700Bold/*")[0]; out = M + "/fln"
os.makedirs(out, exist_ok=True); [os.remove(f) for f in glob.glob(out + "/*.png")]
def L(p):
    r = []
    for l in open(p):
        m = re.match(r"(\d+):(\d+\.\d+)\s+([\d.]+) 秒", l.strip())
        if m: r.append((int(m[1]) * 60 + float(m[2]), float(m[3])))
    return r
a = L(M + "/fl9.txt"); b = L(M + "/fl10.txt")
new = [x for x in b if not any(abs(x[0] - y[0]) < 0.3 for y in a)]
rows = []
for i, (t, d) in enumerate(new):
    st = t - 0.12; span = d + 0.24; step = max(1, round(span * 24 / 6))
    lab = "%d\\:%05.2f" % (t // 60, t % 60)
    p = "%s/r_%02d.png" % (out, i)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % st, "-i", M + "/out/ep17_v10.mp4", "-vf",
        "select='not(mod(n\\,%d))',scale=256:144,drawtext=fontfile=%s:text='%s +%%{n}':x=3:y=3:fontsize=14:fontcolor=yellow:box=1:boxcolor=black,tile=6x1" % (step, F, lab),
        "-frames:v", "1", p], check=True)
    rows.append(p)
for k in range(0, len(rows), 12):
    part = rows[k:k + 12]; args = []
    for p in part: args += ["-i", p]
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + args + ["-filter_complex", "vstack=%d" % len(part), "%s/fln%d.png" % (M, k // 12 + 1)], check=True)
print(len(new))
