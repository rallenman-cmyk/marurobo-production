# 18本目（AI が人間より賢くなったら）の BGM。この回のために作った新しい曲（make_bgm.py。git には入れない）。作業フォルダの stage/bgm/bgm_q/f/n.mp3
#   Q：S01〜S03（暗い所のスマホ）／F：S04〜S08（夕方の原っぱ）／N：S09〜（夜になる原っぱ。低い音を足す）。章ごとに足していく
#   切り替え・大きさ・くり返しは 21本目の bgm_bus.py と同じ（3本目の make を使う）
import os, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("bgm_bus_ep03", os.path.join(HERE, "..", "..", "ep03_ad", "bgm", "bgm_bus.py"))
B3 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(B3)

PLAN = [("Q", "S01"), ("F", "S04"), ("N", "S09"), ("F", "S12"), ("N", "S14"), ("F", "S15")]   # 5章 v8：15-01 で明るい曲へ（朝の曲は作らず、夕方の曲 F。ユーザーの選択）   # 4章：明るい部屋（S12〜S13）は夕方の曲 F にもどし、冷える S14 で夜の曲 N（絵コンテ表の 4章）
OFFSET = {("Q", "S01"): 0.0, ("F", "S04"): 8.0, ("N", "S09"): 10.0, ("F", "S12"): 8.0, ("N", "S14"): 10.0, ("F", "S15"): 19.0}   # 5章 v8：8 秒からは 11 秒間 9 dB 静かな前奏で、15-01 の「明るい曲に替わる」が分からなかった（1 秒ごとに測った）→ 音のそろう 19 秒から   # 曲を 0.25 秒ごとに測った（2026-12-05）：F は 0〜5 秒が無音・N は 0〜10 秒が静かな前奏 → 飛ばす。Q は静かな頭を冒頭に使う   # 下書きの点検（曲を 0.25 秒ごとに測った）：R は 0〜11 秒、G は 0〜9 秒が音の少ない前奏 → 飛ばす
SECTION_DB = {}   # 場面ごとの曲の下げ（dB）。この場面から次の場面までの大きさ
RMS = 0.0062   # 18本目 下書き v1 の点検：21本目と同じ 0.0035 では声より 31 dB 下だった（決まりは約 26 dB 下）→ 5 dB 上げた
_RMS_OLD = 0.0076   # 7本目と同じ（声 -24 dB に合わせた大きさ）   # 7本目 v6：声を 4 dB 下げたので、曲も 4 dB 下げて差をそのままに（v5 まで 0.012）   # SKILL：新しい回は最初から 0.012（声より約 23 dB 下）
_load0 = B3.load


def _looped(path, sr):
    """曲を 1 本の長い流れにする：頭はそのまま、5 秒〜(終わり-8 秒) を 2 秒重ねながら 6 回くり返す（16本目：S は S12〜S29 と長く、4 回では 7 秒足りなかった）"""
    x = _load0(path, sr)
    a, e, k = int(5 * sr), len(x) - int(8 * sr), int(2 * sr)
    LOOP = {"bgm_q": (5, 148), "bgm_f": (10, 168), "bgm_n": (12, 152)}   # 測った：Q は 150 秒から・F は 165 秒から・N は 155 秒から終わりへ小さくなる → その前までをくり返す   # 21本目：くり返す所（測った：R は 164 秒から、G は 149 秒から終わりへ小さくなる）
    for k_, (a_, e_) in LOOP.items():
        if os.path.basename(path).startswith(k_): a, e = int(a_ * sr), int(e_ * sr)
    if False:   # 20本目の曲 D だけの決まり（この回は使わない）   # 6章 v7 の点検（通しを聞かせた・BGM だけを測った）：曲 D は 0〜20 秒が静かな前奏・166 秒から終わりへ小さくなる。
        a, e = int(20 * sr), int(165 * sr)            #   5 秒から〜終わり 8 秒前をくり返すと、753〜770 秒で 10 dB 静かになった。曲 D が初めてくり返すのは 6章（それより前の章の音は変わらない）
    body = x[a:e]; out = x[:e].copy()
    while len(out) < 1300 * sr:   # 21本目：曲 G は 2章のあと（S04〜最後まで約 1,030 秒）で 6 回では足りなかった → 1,300 秒になるまでくり返す
        o = out.copy(); o[-k:] = o[-k:] * np.linspace(1, 0, k) + body[:k] * np.linspace(0, 1, k)
        out = np.concatenate([o, body[k:]])
    return out


def make(END, SCST, sr, work):
    B3.SRC = os.path.join(work, "stage", "bgm")
    B3.PLAN, B3.OFFSET, B3.RMS = PLAN, OFFSET, RMS
    B3.load = _looped
    y = B3.make(END, SCST, sr)
    # v4 のコメント（10-03「bgmの音量少し大きい」）：曲 M は全体の大きさ（RMS）は W と同じでも、高い音が約 5 dB 多く大きく聞こえた
    #   → 4章（S10 から）だけ 3 dB 下げる（2章の M は承認ずみなので変えない）。曲の替わり目の 2 秒前から 1.5 秒かけて下げる
    # 7章で、場面ごとの大きさを「足していく」から「その場面の大きさ」に替えた（S19 で 0 dB にもどす）。S18 までの大きさは前と同じ（S10 から −3 dB）
    env = np.ones(len(y)); cur = 1.0
    for sc, db in sorted(((k, v) for k, v in SECTION_DB.items() if k in SCST), key=lambda kv: SCST[kv[0]]):
        a = int(max(0.0, SCST[sc] - 2.0) * sr); b = a + int(1.5 * sr); g = 10 ** (db / 20.0)
        env[a:b] = np.linspace(cur, g, max(0, min(b, len(y)) - a)); env[b:] = g; cur = g
    # 3章 11-04「……まっ暗」：BGM をほぼ消す（-16 dB）→ 箱の中は少し低く（-5 dB）→ 外へ出る 11-10 でもとへ（絵コンテ表の 3章）
    import sys as _s; _s.path.insert(0, os.path.join(HERE, "..", "anim")); import timing as _T
    KP = [(0.0, 0.0), (_T.s("11-04") - 0.25, 0.0), (_T.s("11-04") + 0.05, -16.0), (_T.s("11-05") - 0.1, -16.0), (_T.s("11-05") + 2.0, -5.0),
          (_T.s("11-10") - 0.6, -5.0), (_T.s("11-10") + 0.6, 0.0),
          # 4章 14-03：声に合わせて、しぼませる（声のあと 1 秒以内に 15-01 へ。絵コンテ表の 4章）
          (_T.s("14-03"), 0.0), (_T.e("14-03") + 0.4, -14.0), (_T.e("14-03") + 0.9, -14.0), (_T.e("14-03") + 1.4, 0.0), (len(env) / sr + 1.0, 0.0)]
    tt = np.arange(len(env)) / sr
    env = env * 10 ** (np.interp(tt, [k[0] for k in KP], [k[1] for k in KP]) / 20.0)
    y = y * (env[:, None] if np.ndim(y) > 1 else env)
    return y
