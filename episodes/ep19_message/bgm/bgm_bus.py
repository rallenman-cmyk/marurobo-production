# 19本目（メッセージの旅）の BGM。この回のために作った新しい曲（make_bgm.py。git には入れない）。作業フォルダの stage/bgm/bgm_h/j/f.mp3
#   H：S01〜S03（朝の部屋）／J：S04〜S07（スマホの中）／F：S08（空の旅）／U：S09（地面の下へ）／G：S10〜S11（光の線の中・建物）／R：S12〜S14（分かれ道の機械）／A：S15〜S17（アプリの会社の建物）／W：S18〜S19（写真の包みの大行列）／T：S20〜S23（友だちの町・友だちのスマホ）／Z：S24〜S25（本当の速さ・道のりの地図・まとめ）。章ごとに足していく
#   切り替え・大きさ・くり返しは 17本目の bgm_bus.py と同じ（3本目の make を使う）
import os, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("bgm_bus_ep03", os.path.join(HERE, "..", "..", "ep03_ad", "bgm", "bgm_bus.py"))
B3 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(B3)

PLAN = [("H", "S01"), ("J", "S04"), ("F", "S08"), ("U", "S09"), ("G", "S10"), ("R", "S12"), ("A", "S15"), ("W", "S18"), ("T", "S20"), ("Z", "S24")]
OFFSET = {}
RMS = 0.0054   # 19本目 v4 のコメント「bgm もう少し音量下げて」→ 0.0076 から −3 dB（曲ごとでなく全体を下げ、章の間の大きさはそろえたまま）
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
    return B3.make(END, SCST, sr)
