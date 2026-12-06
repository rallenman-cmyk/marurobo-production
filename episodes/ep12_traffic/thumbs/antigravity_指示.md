# 12本目のサムネ：Antigravity に渡す指示（2026-12-06）

ユーザー「サムネをアンチグラビティーで作るので参考画像とプロンプトおくって」。
決まり：`skill/marurobo-video-production/references/thumbnail_rules.md`。

## 1. 調べたこと（同じ話の動画 22 本。2026-12-06）
| 動画 | 再生 | 登録者 | サムネ |
|---|---|---|---|
| Googleマップはなぜ渋滞がわかるのか（ゆっくりIT解説） | 5.1万 | 3.6千 | 夜の町に光る道。白い字 2 行「Googleマップは／なぜ**渋滞**がわかるのか」、渋滞だけ赤 |
| Google Maps is unreasonably fast（Veritasium） | 906万 | 2150万 | 暗い地図に赤いピン 2 つと青い道、「How?」だけ |
| タイの HowTum（Google Maps の渋滞） | 33万 | 7千 | 人がスマホの地図を指す・地図アプリの画面 |
| How does your map spot a jam?（ML in Motion・短い） | 20万 | 1.2千 | 夜の町の赤い車の列を上から |
| How Google Maps knows there's traffic（Insider） | 18万 | 422万 | 車の中、手に持ったスマホの地図 |
| How Google Maps knows there's traffic（Simple but Surprising） | 8万 | 2.5万 | 車の台のスマホ（地図に赤い線）＋大きな字 |
| 3D Eye（3D アニメ・短い） | 12万 | 20万 | 3D の道に車の列と光る点、地図アプリの印 |
| 国内のほか 15 本（1 千再生まで） | — | — | カーナビ・スマホの画面に赤い線、字が多い |
- 伸びている形：**主役は「地図の画面の赤い線」か「車の列」**。字は 1 行の問い「なぜ渋滞がわかる？」で、**「渋滞」を赤**にする。答え（スマホの点）はサムネに出していない。
- まるロボの回の型（建物の深層型：上に黒い帯・白い極太字 1 行・下は明るい 3D）と合わせる。

## 2. 案（2 つ）
| 案 | 帯の問い（白・極太 1 行） | 色 | 絵 |
|---|---|---|---|
| A アップ（おすすめ・調べた型） | 地図はなぜ渋滞が分かる？（12 字） | 「地図」黄・「渋滞」赤 | 夕方の渋滞の中の車の中。前の台のスマホの地図が大きく正面、その道に太い赤い線。助手席のまるロボが画面を目を大きくしてのぞきこむ |
| B 本編の約束の絵 | 地図の赤い線、誰が描いた？（13 字） | 「地図」黄・「赤い線」赤 | 夕方の大通りに車がぎっしり。空に半透明の大きな地図が浮かび、その道が赤く光る。まるロボは車の助手席の窓から顔を出して、空の地図を見上げる |

## 3. 参考画像（本編の本番の絵。字幕なし）
1 まるロボの形（正面・全身） / 2 まるロボの目のアップ / 3 車の中のスマホの地図（赤い線） / 4 車の中のまるロボとおじさん / 5 渋滞の車の窓から見上げるまるロボ / 6 空に浮かぶ地図と渋滞の列 / 7 上から見た渋滞の列
→ 1・2 は全部の案に必ず付ける（まるロボの形の見本）。A は 3・4、B は 5・6・7 を付ける。

## 4. Antigravity へのプロンプト（そのまま貼る）

### 4-1. 手順（Antigravity のエージェントへ）
```
YouTube のサムネ（1280×720）を作ってください。手順は 2 段です。
1) 画像生成で「字のない絵」だけを作る（下の英語の指示＋参考画像）。絵に字・数字・ロゴ・黒い帯を描かせない。
2) その絵の上に、プログラム（Python の Pillow など）で黒い帯と字を重ねる。字は画像生成に描かせない。
   - 上に真っ黒 (0,0,0) の帯：高さ 133px（画面の 18.5%）。
   - 帯の中に 1 行の問い：フォント Noto Sans JP の Black（900）、字の高さ約 102px、横幅は画面の 92〜97%（足りなければ字を横に詰める。0.80 倍まで）。
   - 字の色：白 (255,255,255)。物の名前は黄 (251,254,5)、渋滞・赤い線は赤 (248,3,3)。ふちは付けない（同じ色で少し太らせるだけ）。
   - 帯の下の絵は明るく：明るさ平均 165〜180・鮮やかさ 0.27〜0.31。暗い・白っぽいときは色を補正。
3) 点検：1280・320・210 幅に縮めて、字が読める／まるロボの形が崩れていない（一つ目・アンテナ・脚と靴・腕なし・口なし）／字がまるロボの顔にかかっていない／右下（再生時間が出る所）に大事な物がない。
```

### 4-2. 共通の英語の指示（画像生成の頭に付ける）
```
Background art for a YouTube thumbnail, 16:9 (1280x720), bright clean soft 3D illustration in the style of the reference images (simple low-poly city, smooth plastic-like materials, warm sunset light), high contrast, vivid colors. ABSOLUTELY NO TEXT anywhere (no letters, numbers, logos, signs, UI labels). Do NOT draw any black bar. The TOP 20% of the frame is simple background (a title bar is added later), keep important things below it. Keep the bottom-right corner free of important things.
Mascot robot (must match reference images 1 and 2 exactly): a glossy white sphere body, ONE large round camera-lens eye (navy outer ring, teal iris ring, glossy dark pupil with a white highlight), a thin grey antenna with a small orange-cream ball on the tip, two short stubby dark-grey legs with grey shoes. No mouth, no arms, no hands, no eyebrows, no hat.
Map screens: draw the map as simple flat roads on a light grey grid with NO letters; congested roads are thick bright red lines, light roads green, a few yellow. The driver (if visible) looks forward at the road, never at the phone.
```

### 4-3. 案 A（参考画像 1・2・3・4）
```
Close-up inside a small light-blue car stuck in an evening traffic jam (red brake lights of the car ahead blurred through the windshield). A smartphone in a holder on the dashboard is the hero object: LARGE, facing the camera, filling the center-right half; its screen shows a simple flat map with one thick glowing bright RED road line running up the middle and green roads around it, a small teal arrow marker on the road, no letters. On the left, the mascot robot sits on the passenger seat, leaning toward the phone, its big lens eye wide open in surprise (small iris, bright highlight), looking at the red line. Warm sunset light from the side windows, soft bokeh background. Only these things.
```

### 4-4. 案 B（参考画像 1・2・5・6・7）
```
A wide evening city avenue packed with a long line of small colorful cartoon cars in a traffic jam, brake lights glowing, low-poly beige buildings and round trees on both sides, warm orange sunset sky. High above the road floats a huge translucent dark-navy map panel with a glowing light-blue rim, seen from below at an angle; on it a few thin green roads and ONE thick road glowing bright RED directly above the jammed avenue. In the lower-left foreground, the mascot robot pokes its head out of the passenger window of a light-blue car in the jam, looking UP at the floating red map line with its big lens eye wide open. No phones, no light beams, no dots. Only these things.
```
