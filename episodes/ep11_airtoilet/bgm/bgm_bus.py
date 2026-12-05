# 11本目（飛行機のトイレ）の BGM。この回のために作った新しい曲（make_bgm.py。git には入れない）。作業フォルダの stage/bgm/bgm_a/p/d.mp3
#   A：S01〜S06（雲の上の機内・トイレ）／P：S07〜（管の中・タンク）／D：5〜7章（ボタンの奥のコンピューター・センサー）。章ごとに足していく
#   切り替え・大きさ・くり返しは 17本目の bgm_bus.py と同じ（3本目の make を使う）
import os, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("bgm_bus_ep03", os.path.join(HERE, "..", "..", "ep03_ad", "bgm", "bgm_bus.py"))
B3 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(B3)

PLAN = [("A", "S01"), ("P", "S07"), ("A", "S12"), ("D", "S18"), ("A", "S28")]   # 3〜4章：説明にもどるので A（機内の曲）。5〜7章：コンピューター・センサー＝D（6章の空気を抜く機械・高さの板も）。8章〜まとめ：空港・終わり＝A
OFFSET = {("A", "S01"): 10.5, ("P", "S07"): 1.0, ("A", "S12"): 10.5, ("D", "S18"): 0.0, ("A", "S28"): 10.5}   # 1 秒ごとの大きさを測った：A は頭 10 秒が静かな前奏（−24 dB。本体は −14 dB）→ 飛ばす
SECTION_DB = {}
RMS = 0.0054   # 19本目と同じ大きさ（19本目 v4 のコメント「bgm もう少し音量下げて」→ 0.0076 から −3 dB（曲ごとでなく全体を下げ、章の間の大きさはそろえたまま）
_RMS_OLD = 0.0076   # 7本目と同じ（声 -24 dB に合わせた大きさ）   # 7本目 v6：声を 4 dB 下げたので、曲も 4 dB 下げて差をそのままに（v5 まで 0.012）   # SKILL：新しい回は最初から 0.012（声より約 23 dB 下）
_load0 = B3.load


def _looped(path, sr):
    """曲を 1 本の長い流れにする：頭はそのまま、5 秒〜(終わり-8 秒) を 2 秒重ねながら 6 回くり返す（16本目：S は S12〜S29 と長く、4 回では 7 秒足りなかった）"""
    x = _load0(path, sr)
    a, e, k = int(5 * sr), len(x) - int(8 * sr), int(2 * sr)
    body = x[a:e]; out = x[:e].copy()
    for _ in range(6):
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
    for sc, db in SECTION_DB.items():
        if sc not in SCST: continue
        a = int(max(0.0, SCST[sc] - 2.0) * sr); b = a + int(1.5 * sr); g = 10 ** (db / 20.0)
        env = np.ones(len(y)); env[a:b] = np.linspace(1.0, g, max(0, min(b, len(y)) - a)); env[b:] = g
        y = y * (env[:, None] if np.ndim(y) > 1 else env)
    return y
