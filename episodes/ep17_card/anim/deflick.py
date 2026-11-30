# 17本目 v10 のコメント「ソファの横が点滅」「ゴミ箱の上が点滅」：PC の mp4（100 コマずつ・18 コマごとに区切りのコマ）の圧縮で、
#   平らな面の明るさが区切りなどで 1〜3 段跳ね、次の段まで続いて点滅に見えた（ユーザーの選択「こちらで段を消す処理」、2026-11-30）。
#   升（8×8 画素）ごとの明るさをコマで追い、前の 2 コマと後ろの 2 コマで止まっているのに、そのコマだけで段がつく所を
#   「圧縮の段」として打ち消す（打ち消す量はためておき、動いたら少しずつ 0 へもどす）。打ち消す量はなめらかに広げてかける。
#   使い方（関数）：fix(frames) → 直したコマ（numpy の uint8、(n, H, W, 3)）と、打ち消した段の数
import numpy as np
from PIL import Image
B = 8; STEP_MIN, STEP_MAX, STILL = 0.35, 4.0, 0.25


def _blocks(Y):
    n, H, W = Y.shape; h, w = H // B, W // B
    return Y[:, :h * B, :w * B].reshape(n, h, B, w, B).mean((2, 4))


def fix(F):
    F = F.astype(np.float32); n, H, W, _ = F.shape
    Y = F @ np.array([0.299, 0.587, 0.114], np.float32)
    G = _blocks(Y); d = np.diff(G, axis=0)                # d[i-1] = コマ i − コマ i-1
    C = np.zeros(G.shape[1:], np.float32); out = np.empty_like(F); steps = 0
    for i in range(n):
        if i >= 3 and i + 2 < n:
            dj = d[i - 1]
            still = (np.abs(d[i - 3]) < STILL) & (np.abs(d[i - 2]) < STILL) & (np.abs(d[i]) < STILL) & (np.abs(d[i + 1]) < STILL)
            st = still & (np.abs(dj) >= STEP_MIN) & (np.abs(dj) <= STEP_MAX)
            moving = ~still & (np.abs(dj) >= STILL)
            C[st] -= dj[st]; steps += int(st.sum())
            C[moving] *= 0.85                                  # 動いた所は、ためた量を少しずつ 0 へ
        np.clip(C, -6, 6, out=C)
        up = np.asarray(Image.fromarray(C).resize((W // B * B, H // B * B), Image.BILINEAR), np.float32)
        full = np.zeros((H, W), np.float32); full[:up.shape[0], :up.shape[1]] = up
        out[i] = np.clip(F[i] + full[..., None], 0, 255)
    return out.astype(np.uint8), steps
