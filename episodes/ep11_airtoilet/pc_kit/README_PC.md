# まるロボ 11本目「飛行機のトイレは、流すとどこへ行く？」　PC の本番描画

3D の 202 カット（合わせて 29,010 コマ・約 16 分）を、1920×1080 で描きます。字幕・札・音は、こちら（クラウド）で重ねるので、描かなくて大丈夫です。

## やること（2つだけ）
1. 届いた `marurobo_ep11.zip` を右クリック →「すべて展開」→ 展開先を `C:\marurobo` にする。`C:\marurobo\marurobo_ep11` ができれば OK。
2. PowerShell を開いて、次の 1 行を貼って Enter。あとは放っておくだけ（Blender 4.3 が入っていなければ、自動で持ち運び版を落として使います）：

```powershell
$f = Get-ChildItem C:\marurobo -Recurse -Filter run_pc_render_ep11.ps1 | Select-Object -First 1; if ($f) { powershell -ExecutionPolicy Bypass -File $f.FullName } else { "marurobo_ep11.zip を C:\marurobo に展開し直してください" }
```

3. 100 コマずつ mp4 で、3 本同時に描きます（グラフィックボードを使います）。最初の何本かが終わると、残りの時間の見込みが出ます。
   - 描き手ごとに小さな窓（「まるロボ 描き手 1〜3」、最小化）が開きます。進み具合は最初の窓と `C:\marurobo\render_log_ep11.txt` に出ます。
   - 止めるときは、最初の窓と描き手の窓をぜんぶ閉じる。同じ 1 行をもう一度走らせれば、できている所は飛ばして続きから描きます。
   - ほかの回の描画が動いていたら、それが終わるのを待ってから描き始めます。
4. 終わると `C:\marurobo\marurobo_render\ep11_v2` にまとまり、Google ドライブ（パソコン版）があれば `marurobo_render\ep11_v2` へ自動でコピーされます。終わったらチャットで知らせてください。
5. 止まった所があれば、`render_log_ep11.txt` と、そこに書いてある `blender_log*.txt` の最後の 20 行をチャットに貼ってください。

## 最初に 1 カットだけ試すとき（おすすめ）
まるロボが大きな箱を押す場面（F01a）だけ描いて、きれいさと時間を確かめる：

```powershell
$f = Get-ChildItem C:\marurobo -Recurse -Filter run_pc_render_ep11.ps1 | Select-Object -First 1; if ($f) { powershell -ExecutionPolicy Bypass -File $f.FullName -Only F01a } else { "見つかりません" }
```

`C:\marurobo\render_ep11_v2\F01a_0000-0099.mp4` を開いて見る。よければ、上の「やること」の 2 の 1 行で残りを描く（F01a は飛ばされます）。

## 付けられるもの（1 行の最後に足す）
- ` -Workers 2`：同時に描く本数（1〜4。既定 3）。パソコンが重いときは減らす。
- ` -Only F01a,X11d`：一部のカットだけ描く。カットの名前は `episodes/ep11_airtoilet/anim/clips.json` の F01a〜X11d（前半）。
- ` -Samples 48`：描く細かさ（既定 24。光の跳ね返りを減らす速い設定と合わせて描く）。大きいほどざらつきが減るが、時間がかかる。

## 中身
- `pc_kit/run_pc_render_ep11.ps1`：描く順番と、100 コマずつの mp4 にする手順（7本目と同じ作り）。
- `episodes/ep11_airtoilet/anim/`：場面を組む道具（`scenes11.py`・`plan11.py`＝時刻と置き場所・`maru17.py`＝まるロボの動き・`timing.py`＝声の時刻・`pc_out.py`＝グラフィックボードと mp4）。`episodes/ep06_haizen/anim/` の `kit.py`・`core.py`・`plan.py`、`episodes/ep05_vacuum/anim/` の `kit.py`・`plan.py` も使う。3D の中の絵（PNG）はない。
- `episodes/ep03_ad/storyboard/scenes.py`：まるロボ・材質・光の部品（3本目と同じ）。
- `episodes/ep11_airtoilet/voice/`：声の時刻（動きを声に合わせるため）。
