# 20本目（80 年前の部品でスマホ）の BGM。この回のために作った新しい曲（make_bgm.py。git には入れない）。作業フォルダの stage/bgm/bgm_d/w/m.mp3
#   D：S01〜S02（暗い所のスマホ・スマホの中）／W：S03〜S06（白い床の実験）／M：S07（早送り・昔の機械）。章ごとに足していく
#   切り替え・大きさ・くり返しは 17本目の bgm_bus.py と同じ（3本目の make を使う）
import os, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("bgm_bus_ep03", os.path.join(HERE, "..", "..", "ep03_ad", "bgm", "bgm_bus.py"))
B3 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(B3)

PLAN = [("D", "S01"), ("W", "S03"), ("M", "S07"), ("W", "S08"), ("M", "S10"), ("D", "S14"), ("W", "S19"), ("M", "S20"), ("W", "S21")]   # 7章：最初の不思議にもどる・この先・まとめは白い床の曲 W、80 年の早送りは曲 M   # 5章（電気を入れる → 日本中の明かりが消える）：暗い所の曲 D   # 4章（機械を並べる → 空へ → 東京）：早送り・組み上げの曲 M   # 3章（機械の中を歩く・数をくらべる）：白い床の実験の曲 W にもどす
OFFSET = {("D", "S01"): 16.5, ("W", "S03"): 14.0, ("M", "S07"): 16.5, ("W", "S08"): 60.0, ("M", "S10"): 60.0, ("D", "S14"): 16.5, ("W", "S19"): 60.0, ("M", "S20"): 50.0, ("W", "S21"): 100.0}   # 下書きの点検（BGM のへこみを道具で数えた）：D・M は出だし約 16 秒が音の少ない前奏で、早送りの所で 0.3〜0.7 秒ずつ 8 回途切れた → 前奏を飛ばす
# 7章 v8 の通しの聞き取り「BGM が途切れる」：曲 M の 95.5 秒に 10 dB 静かな所があり、S20（60 秒から）の 20-08 に当たった → S20 は 50 秒から（静かな所に当たらない。曲 M を 0.25 秒ごとに測った）
SECTION_DB = {"S10": -3.0, "S19": 0.0, "S20": -3.0, "S21": 0.0}   # 場面ごとの曲の下げ（dB）。この場面から次の場面までの大きさ（7章：曲 M だけ 3 dB 下げる。W は 3章と同じ大きさ）
RMS = 0.0054   # 19本目と同じ大きさ（19本目 v4 のコメント「bgm もう少し音量下げて」→ 0.0076 から −3 dB（曲ごとでなく全体を下げ、章の間の大きさはそろえたまま）
_RMS_OLD = 0.0076   # 7本目と同じ（声 -24 dB に合わせた大きさ）   # 7本目 v6：声を 4 dB 下げたので、曲も 4 dB 下げて差をそのままに（v5 まで 0.012）   # SKILL：新しい回は最初から 0.012（声より約 23 dB 下）
_load0 = B3.load


def _looped(path, sr):
    """曲を 1 本の長い流れにする：頭はそのまま、5 秒〜(終わり-8 秒) を 2 秒重ねながら 6 回くり返す（16本目：S は S12〜S29 と長く、4 回では 7 秒足りなかった）"""
    x = _load0(path, sr)
    a, e, k = int(5 * sr), len(x) - int(8 * sr), int(2 * sr)
    if os.path.basename(path).startswith("bgm_d"):   # 6章 v7 の点検（通しを聞かせた・BGM だけを測った）：曲 D は 0〜20 秒が静かな前奏・166 秒から終わりへ小さくなる。
        a, e = int(20 * sr), int(165 * sr)            #   5 秒から〜終わり 8 秒前をくり返すと、753〜770 秒で 10 dB 静かになった。曲 D が初めてくり返すのは 6章（それより前の章の音は変わらない）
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
    # 7章で、場面ごとの大きさを「足していく」から「その場面の大きさ」に替えた（S19 で 0 dB にもどす）。S18 までの大きさは前と同じ（S10 から −3 dB）
    env = np.ones(len(y)); cur = 1.0
    for sc, db in sorted(((k, v) for k, v in SECTION_DB.items() if k in SCST), key=lambda kv: SCST[kv[0]]):
        a = int(max(0.0, SCST[sc] - 2.0) * sr); b = a + int(1.5 * sr); g = 10 ** (db / 20.0)
        env[a:b] = np.linspace(cur, g, max(0, min(b, len(y)) - a)); env[b:] = g; cur = g
    y = y * (env[:, None] if np.ndim(y) > 1 else env)
    return y
