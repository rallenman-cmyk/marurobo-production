# 18本目「もしも、AI が人間より賢くなったら？」：引き継ぎ（2026-12-05、下書き v1 にコメント 9 件。次は v2 で直す）

## いまの状態
- 台本 v1.0 は承認ずみ（218 文・約 20 分半・折り返し約 13:15）。台本レビュー `MARU-AIIF-v1_0`。
- 動画レビューに **MARU-AIIF-v1**（0:00〜7:20＝01-01〜09-11、84 文）を上げ、コメント 9 件をもらった。点検表 `点検_v1.md`、関所は合格。版のデータ `review_video/version_v1.json`。`projects/MARU-AIIF`（name「🤖18AIが賢くなったら」）と `meta/request` を set ずみ。工程の札は「工程:動画レビュー」。
- **次：v1 のコメント 9 件を直して v2 を上げる。** コメントは動画レビューの `comments`（version_id＝MARU-AIIF-v1）。直し方（ユーザーが質問の画面で選んだ物を含む）は `skill/.../references/feedback_log.md` の「18本目 下書き v1」の節に全部書いた。要点：
  1. 01-01 吹き出し：質問を左・答えを右に入れかえ。
  2. 01-04〜01-05：2D の絵「AI → 次の AI → その次」を矢印で、言う順に光らせる。
  3. 01-07：左「人だけ：1 年」・右「AI：1 週間」の比べの絵。
  4. 02-02：塔の影をやめ、工場の組み立てがだんだん速くなる絵。
  5. 速さの札が跳ぶ（3 件）：overlays18.py の「よける先 6 つ」をやめ、カットの頭で置き場を 1 か所に決める。08-13a の一列の札へのつながりも。
  6. 08-05a〜08-06：2D の比べの絵（前：人が作業／いま：料理長の帽子の人が指さし、ロボが作業）。
  7. 09-07（と 08-04）の式の札を言う間ずっと出し、次の絵と場所を分ける。
- 直したら、絵コンテ表を直し、点検表 `点検_v2.md` を書いて関所を通し、`fixreports`（v1→v2、コメントごと）も書く（見本 `episodes/ep04_robot/review_video/fr_*.json`・`episodes/ep21_oldgame/review_video/make_fixreport.py`）。

## ファイルの場所
- 絵コンテ表 `絵コンテ_v1.md`（最後の節「下書き v1 で、この表から変えた所」を必ず読む）。
- 声 `voice/`（yomi18.py・tweak.json・placement.json）。声の本体は作業場所だけ：消えたら `voicevox_up.sh` → `make_script_json.py` → `voicevox_maru.py`。
- 3D と組み立て `anim/`：plan18.py（時刻・置き場所）・scenes18.py（場面。`--camcheck`・`--list`・`--track`）・overlays18.py（札と 2D の絵）・assemble.py・maru17.py。
- 作業場所（声・描いた絵）は前のセッションの container にしかない。新しいセッションでは声を作り直し（同じ物ができる）、全場面を描き直す（約 2 時間）。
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
