# 仮のまるロボの同じ場面を、Blender を使わず Python（numpy）だけで描く：球と床を計算で当てる、太陽の影、空の明るさ
import sys, math, time, numpy as np
from PIL import Image
out, W, H, ss, fr = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
f0, f1 = map(int, fr.split(":"))
def nrm(v): return v/np.linalg.norm(v, axis=-1, keepdims=True)
cam = np.array([2.6, -3.6, 1.5]); tgt = np.array([0, 0.3, 0.55])
fw = nrm(tgt-cam); rt = nrm(np.cross(fw, [0, 0, 1])); up = np.cross(rt, fw)
fov = 2*math.atan(36/2/35)
sun = nrm(np.array([math.sin(math.radians(30))*0.64, -math.cos(math.radians(30))*0.64, 0.77]))
sky = np.array([0.68, 0.76, 0.84])
def lin2srgb(c): return np.where(c <= 0.0031308, 12.92*c, 1.055*np.power(np.clip(c, 0, None), 1/2.4)-0.055)
def ell(o, d, c, r, sc):  # 楕円体との当たり
    o2 = (o-c)/sc; d2 = d/sc; A = (d2*d2).sum(-1); Bq = 2*(o2*d2).sum(-1); C = (o2*o2).sum(-1)-r*r
    disc = Bq*Bq-4*A*C; t = (-Bq-np.sqrt(np.maximum(disc, 0)))/(2*A)
    t = np.where((disc > 0) & (t > 1e-4), t, np.inf); return t
def scene(f):
    t = (f-1)/24; ph = t*2*math.pi*1.6; rz = -t*0.35
    bc = np.array([0, rz, 0.62+0.045*abs(math.sin(ph))])
    objs = [("body", bc, 0.5, np.ones(3), np.array([0.92, 0.92, 0.9]))]
    objs.append(("lens", bc+np.array([0, -0.42, 0.05]), 0.17, np.array([1, 0.45, 1]), np.array([0.05, 0.75, 0.7])))
    for s in (-1, 1):
        p = ph+(0 if s < 0 else math.pi)
        objs.append(("shoe", np.array([0.2*s, rz+0.08*math.sin(p), 0.08+max(0, math.sin(p))*0.07]), 0.13, np.array([1, 1.5, 0.6]), np.array([0.2, 0.22, 0.26])))
    return objs
def trace(o, d, objs):
    tbest = np.full(d.shape[:-1], np.inf); idx = np.full(d.shape[:-1], -1)
    tf = np.where(d[..., 2] < 0, -o[..., 2]/np.where(d[..., 2] == 0, 1e-9, d[..., 2]), np.inf); tf = np.where(tf > 1e-4, tf, np.inf)
    m = tf < tbest; tbest[m] = tf[m]; idx[m] = 99
    for i, (_, c, r, sc, _) in enumerate(objs):
        ti = ell(o, d, c, r, sc); m = ti < tbest; tbest[m] = ti[m]; idx[m] = i
    return tbest, idx
def render(f):
    objs = scene(f); w, h = W*ss, H*ss
    xs = (np.arange(w)+0.5)/w*2-1; ys = 1-(np.arange(h)+0.5)/h*2
    th = math.tan(fov/2); X, Y = np.meshgrid(xs*th, ys*th*h/w)
    d = nrm(fw+X[..., None]*rt+Y[..., None]*up); o = np.broadcast_to(cam, d.shape)
    t, idx = trace(o, d, objs); p = o+d*t[..., None]
    col = np.broadcast_to(sky*0.8, d.shape).copy(); n = np.zeros_like(d); base = np.zeros_like(d)
    m = idx == 99; n[m] = [0, 0, 1]; base[m] = [0.55, 0.6, 0.66]
    for i, (name, c, r, sc, bcol) in enumerate(objs):
        m = idx == i; n[m] = nrm((p[m]-c)/sc**2); base[m] = bcol
    hit = idx >= 0
    so = p+n*1e-3; st, _ = trace(so, np.broadcast_to(sun, d.shape), objs); lit = np.isinf(st)
    ndl = np.clip((n*sun).sum(-1), 0, None)*lit
    amb = 0.25+0.15*n[..., 2]
    hv = nrm(sun-d); spec = np.clip((n*hv).sum(-1), 0, None)**40*0.4*lit
    shade = base*(ndl[..., None]*1.1+amb[..., None]*sky)+spec[..., None]
    for i, (name, *_ ) in enumerate(objs):
        if name == "lens": m = idx == i; shade[m] += objs[i][4]*2.0
    col[hit] = shade[hit]
    img = lin2srgb(col/(1+col))*1.15
    img = img.reshape(H, ss, W, ss, 3).mean((1, 3))
    Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)).save(f"{out}/f_{f:04d}.png")
t0 = time.time()
for f in range(f0, f1+1): render(f)
print("TIME_PER_FRAME %.3f" % ((time.time()-t0)/(f1-f0+1)))
