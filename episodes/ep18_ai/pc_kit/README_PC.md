# まるロボ 18本目「もしも、AI が人間より賢くなったら？」　PC の本番描画

3D の 183 カット（合わせて 27,447 コマ。冒頭〜6章、本編の約 16 分）を、1920×1080 で描きます。字幕・札・音は、こちら（クラウド）で重ねるので、描かなくて大丈夫です。

## やること（2つだけ）
1. 届いた `marurobo_ep18.zip` を右クリック →「すべて展開」→ 展開先を `C:\marurobo` にする。`C:\marurobo\marurobo_ep18` ができれば OK。
2. PowerShell を開いて、次の 1 行を貼って Enter。あとは放っておくだけ（Blender 4.3 が入っていなければ、自動で持ち運び版を落として使います）：

```powershell
$f = Get-ChildItem C:\marurobo -Recurse -Filter run_pc_render_ep18.ps1 | Select-Object -First 1; if ($f) { powershell -ExecutionPolicy Bypass -File $f.FullName } else { "marurobo_ep18.zip を C:\marurobo に展開し直してください" }
```

3. 100 コマずつ mp4 で、3 本同時に描きます（グラフィックボードを使います）。最初の何本かが終わると、残りの時間の見込みが出ます。
   - 描き手ごとに小さな窓（「まるロボ 描き手 1〜3」、最小化）が開きます。進み具合は最初の窓と `C:\marurobo\render_log_ep18.txt` に出ます。
   - 止めるときは、最初の窓と描き手の窓をぜんぶ閉じる。同じ 1 行をもう一度走らせれば、できている所は飛ばして続きから描きます。
   - ほかの回の描画が動いていたら、それが終わるのを待ってから描き始めます。
4. 終わると `C:\marurobo\marurobo_render\ep18_v1` にまとまり、Google ドライブ（パソコン版）があれば `marurobo_render\ep18_v1` へ自動でコピーされます。終わったらチャットで知らせてください。
5. 止まった所があれば、`render_log_ep18.txt` と、そこに書いてある `blender_log*.txt` の最後の 20 行をチャットに貼ってください。

## 最初に 1 カットだけ試すとき（おすすめ）
まるロボがドミノを押す場面（D16e）だけ描いて、きれいさと時間を確かめる：

```powershell
$f = Get-ChildItem C:\marurobo -Recurse -Filter run_pc_render_ep18.ps1 | Select-Object -First 1; if ($f) { powershell -ExecutionPolicy Bypass -File $f.FullName -Only D16e } else { "見つかりません" }
```

`C:\marurobo\render_ep18_v1\D16e_0000-0099.mp4` を開いて見る。よければ、上の「やること」の 2 の 1 行で残りを描く（D16e は飛ばされます）。

## 付けられるもの（1 行の最後に足す）
- ` -Workers 2`：同時に描く本数（1〜4。既定 3）。パソコンが重いときは減らす。
- ` -Only D16e,G18c`：一部のカットだけ描く。カットの名前は `episodes/ep18_ai/anim/clips.json` の E01〜G19l（*_pip は小窓用の短いクリップ）。
- ` -Samples 48`：描く細かさ（既定 24。光の跳ね返りを減らす速い設定と合わせて描く）。大きいほどざらつきが減るが、時間がかかる。

## 中身
- `pc_kit/run_pc_render_ep18.ps1`：描く順番と、100 コマずつの mp4 にする手順（7本目と同じ作り）。
- `episodes/ep18_ai/anim/`：場面を組む道具（`scenes18.py`・`plan18.py`＝時刻と置き場所・`maru17.py`＝まるロボの動き・`timing.py`＝声の時刻・`tex18/`＝ドミノの板の絵）。`episodes/ep06_haizen/anim/` の `kit.py`・`core.py`・`plan.py`・`pc_out.py` も使う。
- `episodes/ep03_ad/storyboard/scenes.py`：まるロボ・材質・光の部品（3本目と同じ）。
- `episodes/ep18_ai/voice/`：声の時刻（動きを声に合わせるため）。
