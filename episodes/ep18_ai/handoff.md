# 18本目「もしも、AI が人間より賢くなったら？」：引き継ぎ（2026-12-06、下書き v3 を上げた。確認待ち）

## いまの状態（2026-12-06、v2 を上げた。ユーザーの確認待ち）
- 台本 v1.0 は承認ずみ（218 文・約 20 分半）。台本レビュー `MARU-AIIF-v1_0`。
- 動画レビュー：v1（コメント 9 件）→ **MARU-AIIF-v2 を上げた**（0:00〜7:20＝01-01〜09-11、84 文）。修正対応表 `fixreports/MARU-AIIF-v1-v2-20261206T0050`（控え `review_video/fr_v1_v2.json`・`explain_v1_v2.json`）、点検表 `点検_v2.md`（関所合格）、版のデータ `review_video/version_v2.json`、`meta/request` を set ずみ。工程の札は「工程:動画レビュー」。絵コンテ表は `絵コンテ_v2.md`。
- v2 で直したこと（くわしくは feedback_log「18本目 v2 で直した結果」）：吹き出しの左右／01-04 の「AI → 次のAI → その次のAI → ？」／01-07 の左右の比べ／02-02 を工場の組み立てが速くなる絵に（E02b を描き直し）／速さの札と吹き出しをカットごとに 1 か所（overlays18.py の `_spd_plan`・`_bub_mode`。どこに置いてもまるロボにかかるカットでは出さない）／05-09 のカメラを台の右うしろへ（B05d を描き直し）／08-05a の前／いまの比べ／式・数の札を言い終わって 1 秒残す。
- v2 の結果：8 件は確認、0:03 の吹き出しだけ再修正「上下逆」→ 聞いて「右上が質問、その下が答え」→ **MARU-AIIF-v3 を上げた**（fixreports/MARU-AIIF-v2-v3-20261206T0110・点検_v3.md・version_v3.json。01-01 の 2D だけ変更、音と字幕は v2 と同じ）。
- **次：ユーザーの確認を待つ。** コメントが来たら直して v3。OK なら 3章を作る（台本 v1.0 の 10-01 から）。

## ファイルの場所
- 絵コンテ表 `絵コンテ_v2.md`（最後の 2 つの節「下書き v1 で、この表から変えた所」「v2 で変えた所」を必ず読む）。
- 声 `voice/`（yomi18.py・tweak.json・placement.json）。声の本体は作業場所だけ：消えたら `voicevox_up.sh` → `make_script_json.py` → `voicevox_maru.py`。
- 3D と組み立て `anim/`：札を重ねた絵を組み立てずに見る `ov_preview.py`・札の跳び／まるロボへのかかりを数える `spd_jump_check.py`・plan18.py（時刻・置き場所）・scenes18.py（場面。`--camcheck`・`--list`・`--track`）・overlays18.py（札と 2D の絵）・assemble.py・maru17.py。
- 作業場所（声・描いた絵）は container にしかない（v2 はこのセッションで全部作り直した：声 218 本は v1 と同じ長さ・字は Noto Sans CJK JP を 700Bold／900Black に置き、札の道具が読む名前 NotoSansJP_700Bold.ttf などで写しを作る）。新しいセッションでは声を作り直し（同じ物ができる）、全場面を描き直す（約 2 時間）。
- 描く：`bash anim/render_all.sh <blender> $MARU_WORK/rd1 [場面…]`（480×270・4 サンプル・3 コマおき）。組む：`python3 anim/assemble.py $MARU_WORK/rd1 $MARU_WORK/stage/av/fonts <出力.mp4> --to 439.999`。
- BGM（Lyria。作り直すと別の曲）は動画レビューの asset：Q 051ac4540737e223ccb5b830742deaa8・F 8566179c3f94178de384a607bb5f0ecd・N 1b0a979000480d630db374cbe082a265。大きさは bgm/bgm_bus.py の RMS 0.0062。

## 点検の道具（この回で使った順）
- `anim/tag_overlap_check.py`（札どうし 0）・`anim/cover_check.py`（札がまるロボの体に 0。残るのはアンテナの先だけ）・`anim/hitcheck.py <場面> maru,book`（全場面 0）・`scenes18.py --camcheck`（0）・`MARU_PLANONLY=1`（動きの遅れ）。
- 聞き取りは Whisper（ユーザー決定）：字幕は `anim/sub_hear.py`、通しは `skill/.../scripts/listen_mix_whisper.py`（混ぜた音を文ごとに聞く。この回で作った）。
- 文ごとの 3 枚 `anim/line_sheet.py`、一瞬の絵 `flash_check.py`、関所 `pre_upload_gate.py`。

## この版で分かったこと（決まりにも書いた）
- 確認役に 3 枚の表を見せると、0.9 秒の動き（塔が建つ）を「ない」と言う → つなげた動画で確かめてから直す。
- `maru17.py` の運ぶ物（follow）は、場面の 2 秒前からしか計算しない穴があった（本が置き場に残った）→ 直した。ほかの回の maru17.py にも同じ穴がある（SKILL.md に書いた）。
- 速さの札は、まるロボをよける先を 6 つ持ち、画面の中に収める。言葉の 0.1 秒前に出す絵は、0.35 秒以内に場面が変わるなら変わり目に合わせる（overlays18.py）。
- まるロボの動きの遅れが 3 つ残る（向き直り約 1 秒：193.7・211.4・294.9 秒）。絵では目立たなかったが、本番の前にもう一度見る。
