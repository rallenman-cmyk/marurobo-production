# まるロボ 18本目「もしも、AI が人間より賢くなったら？」：PC の本番描画（3D の 183 カット・合わせて 27447 コマ。冒頭〜6章）
#   使い方：PowerShell に README_PC.md の 1 行を貼って Enter
#   同時に描く本数：最後に -Workers 2 のように付ける（既定 3、1〜4）
#   一部だけ描く：最後に -Only B12e,I35 のように付ける（カットの名前をカンマで区切る）
#   描く細かさ：-Samples 24（既定。光の跳ね返りを減らす --fast と合わせて、48 の約 3 倍速い）。大きくすると、きれいになるが時間がかかる
#   途中で止まったり窓を閉じたりしても、同じ行をもう一度走らせれば、できている所は飛ばして続きから描く
#   描いているあいだ、PC がスリープしないようにする（画面は消えてもよい。ノート PC は電源につなぎ、ふたは閉じない）
#   終わると、送るファイルだけを C:\marurobo\marurobo_render\ep18_v1 にまとめる。Google ドライブ（パソコン版）があれば、そこへもコピーする
#   （9本目の手順と同じ作り。18本目の 3D の中の絵（ドミノの板の絵）は anim/tex18 の PNG を使う）
param([string]$Only = "", [string]$Blender = "", [int]$Workers = 3, [int]$Worker = 0, [int]$Samples = 24)
$ErrorActionPreference = "Continue"
$kit = Split-Path -Parent $PSScriptRoot                      # ...\marurobo_ep18
$anim = Join-Path $kit "episodes\ep18_ai\anim"
$env:MARU_REQUIRE_REAL = "1"   # 本物のまるロボ（story.blend）がないときは止める（代わりの体で本番を描かない）
$env:TEX18 = Join-Path $anim "tex18"   # ドミノの板の絵（5章）
$root = "C:\marurobo"
if (-not (Test-Path $root)) { $root = Split-Path -Parent $kit }
$JOBS = @(
  @("E01", 158, "scenes18.py"),
  @("E01b", 156, "scenes18.py"),
  @("E01c", 49, "scenes18.py"),
  @("E01d", 164, "scenes18.py"),
  @("E01c_pip", 376, "scenes18.py"),
  @("E01d2", 193, "scenes18.py"),
  @("E01e", 120, "scenes18.py"),
  @("B09b_pip", 156, "scenes18.py"),
  @("E01f", 60, "scenes18.py"),
  @("E01g", 75, "scenes18.py"),
  @("E01g2", 176, "scenes18.py"),
  @("E01g3", 169, "scenes18.py"),
  @("E01g4", 186, "scenes18.py"),
  @("E02", 166, "scenes18.py"),
  @("E02b", 160, "scenes18.py"),
  @("E02b_pip", 175, "scenes18.py"),
  @("E02c", 114, "scenes18.py"),
  @("E02d", 188, "scenes18.py"),
  @("E02e", 117, "scenes18.py"),
  @("E03", 200, "scenes18.py"),
  @("E03a2", 143, "scenes18.py"),
  @("E03a3", 111, "scenes18.py"),
  @("E03b", 88, "scenes18.py"),
  @("E03c", 158, "scenes18.py"),
  @("B04", 121, "scenes18.py"),
  @("B04b", 172, "scenes18.py"),
  @("B04c", 153, "scenes18.py"),
  @("B04c2", 183, "scenes18.py"),
  @("B04d", 201, "scenes18.py"),
  @("B04d2", 173, "scenes18.py"),
  @("B04e", 109, "scenes18.py"),
  @("B04e2", 144, "scenes18.py"),
  @("B04e3", 181, "scenes18.py"),
  @("B04f", 136, "scenes18.py"),
  @("B05", 169, "scenes18.py"),
  @("B05a2", 152, "scenes18.py"),
  @("B05a3", 121, "scenes18.py"),
  @("B05a4", 129, "scenes18.py"),
  @("B05b", 179, "scenes18.py"),
  @("B05b2", 120, "scenes18.py"),
  @("B05c", 196, "scenes18.py"),
  @("B05c2", 146, "scenes18.py"),
  @("B05d", 147, "scenes18.py"),
  @("B06", 108, "scenes18.py"),
  @("B06a2", 130, "scenes18.py"),
  @("B06b", 173, "scenes18.py"),
  @("B06b2", 159, "scenes18.py"),
  @("B06b3", 157, "scenes18.py"),
  @("B06c", 198, "scenes18.py"),
  @("B06d", 172, "scenes18.py"),
  @("B06e", 121, "scenes18.py"),
  @("B07", 112, "scenes18.py"),
  @("B07a2", 151, "scenes18.py"),
  @("B07b", 130, "scenes18.py"),
  @("B07c", 189, "scenes18.py"),
  @("B07d", 82, "scenes18.py"),
  @("B07d2", 169, "scenes18.py"),
  @("B07e", 108, "scenes18.py"),
  @("B07f", 197, "scenes18.py"),
  @("B08", 100, "scenes18.py"),
  @("B08b", 120, "scenes18.py"),
  @("B08b2", 53, "scenes18.py"),
  @("B08b3", 191, "scenes18.py"),
  @("B08c", 172, "scenes18.py"),
  @("B08d", 161, "scenes18.py"),
  @("B08e", 163, "scenes18.py"),
  @("B08f", 95, "scenes18.py"),
  @("B08g", 139, "scenes18.py"),
  @("B08g2", 152, "scenes18.py"),
  @("B08h", 215, "scenes18.py"),
  @("B08i", 151, "scenes18.py"),
  @("B08i2", 193, "scenes18.py"),
  @("B08j", 116, "scenes18.py"),
  @("B08k", 183, "scenes18.py"),
  @("B09", 178, "scenes18.py"),
  @("B09a2", 157, "scenes18.py"),
  @("B09b", 111, "scenes18.py"),
  @("B09c", 145, "scenes18.py"),
  @("B09c2", 174, "scenes18.py"),
  @("B09d", 70, "scenes18.py"),
  @("B09d2", 108, "scenes18.py"),
  @("B09d3", 142, "scenes18.py"),
  @("B09e", 105, "scenes18.py"),
  @("B09e2", 173, "scenes18.py"),
  @("B09f", 152, "scenes18.py"),
  @("B09f2", 153, "scenes18.py"),
  @("B09g", 131, "scenes18.py"),
  @("B10", 143, "scenes18.py"),
  @("B10b", 133, "scenes18.py"),
  @("B10c", 60, "scenes18.py"),
  @("B10c2", 198, "scenes18.py"),
  @("B10d", 178, "scenes18.py"),
  @("B10e2", 65, "scenes18.py"),
  @("B10e3", 136, "scenes18.py"),
  @("B10f", 123, "scenes18.py"),
  @("B10g", 234, "scenes18.py"),
  @("B10h", 211, "scenes18.py"),
  @("B10i", 140, "scenes18.py"),
  @("B10j", 323, "scenes18.py"),
  @("B10k", 140, "scenes18.py"),
  @("B10l", 126, "scenes18.py"),
  @("B11", 115, "scenes18.py"),
  @("B11b", 135, "scenes18.py"),
  @("B11b2", 97, "scenes18.py"),
  @("B11c", 119, "scenes18.py"),
  @("C11", 54, "scenes18.py"),
  @("C11b", 194, "scenes18.py"),
  @("C11c", 128, "scenes18.py"),
  @("C11d", 366, "scenes18.py"),
  @("C11e", 155, "scenes18.py"),
  @("C11f", 178, "scenes18.py"),
  @("C11g", 212, "scenes18.py"),
  @("B11g", 187, "scenes18.py"),
  @("B11h", 103, "scenes18.py"),
  @("B12", 53, "scenes18.py"),
  @("A12", 113, "scenes18.py"),
  @("A12b", 83, "scenes18.py"),
  @("A12c", 178, "scenes18.py"),
  @("A12d", 204, "scenes18.py"),
  @("A12e", 58, "scenes18.py"),
  @("A12f", 97, "scenes18.py"),
  @("A12g", 142, "scenes18.py"),
  @("A13", 130, "scenes18.py"),
  @("A13b", 96, "scenes18.py"),
  @("A13c", 274, "scenes18.py"),
  @("A13d", 175, "scenes18.py"),
  @("A13e", 133, "scenes18.py"),
  @("A13f", 129, "scenes18.py"),
  @("A13g", 131, "scenes18.py"),
  @("A13g2", 179, "scenes18.py"),
  @("A13h", 189, "scenes18.py"),
  @("A13h2", 185, "scenes18.py"),
  @("A13h3", 146, "scenes18.py"),
  @("A13i", 141, "scenes18.py"),
  @("A13j", 207, "scenes18.py"),
  @("A13k", 92, "scenes18.py"),
  @("A14", 145, "scenes18.py"),
  @("A14b", 92, "scenes18.py"),
  @("A14c", 168, "scenes18.py"),
  @("A15", 91, "scenes18.py"),
  @("A15b", 190, "scenes18.py"),
  @("A15c", 132, "scenes18.py"),
  @("D16", 118, "scenes18.py"),
  @("D16b", 246, "scenes18.py"),
  @("D16c", 147, "scenes18.py"),
  @("D16d", 163, "scenes18.py"),
  @("D16e", 80, "scenes18.py"),
  @("D16f", 126, "scenes18.py"),
  @("D16g", 57, "scenes18.py"),
  @("D17", 119, "scenes18.py"),
  @("D17b", 123, "scenes18.py"),
  @("D17c", 149, "scenes18.py"),
  @("D17d", 86, "scenes18.py"),
  @("D17e", 69, "scenes18.py"),
  @("D17f", 90, "scenes18.py"),
  @("D17g", 214, "scenes18.py"),
  @("D17h", 153, "scenes18.py"),
  @("D17i", 94, "scenes18.py"),
  @("D17j", 202, "scenes18.py"),
  @("D17k", 176, "scenes18.py"),
  @("D17l", 153, "scenes18.py"),
  @("G18", 102, "scenes18.py"),
  @("G18b", 120, "scenes18.py"),
  @("G18c", 186, "scenes18.py"),
  @("G18d", 239, "scenes18.py"),
  @("G18e", 200, "scenes18.py"),
  @("G18f", 118, "scenes18.py"),
  @("G18g", 181, "scenes18.py"),
  @("G18h", 151, "scenes18.py"),
  @("G18i", 166, "scenes18.py"),
  @("G18j", 190, "scenes18.py"),
  @("G19", 130, "scenes18.py"),
  @("G19b", 191, "scenes18.py"),
  @("G19c", 246, "scenes18.py"),
  @("G19d", 199, "scenes18.py"),
  @("G19e", 152, "scenes18.py"),
  @("G19f", 140, "scenes18.py"),
  @("G19g", 178, "scenes18.py"),
  @("G19h", 207, "scenes18.py"),
  @("G19i", 205, "scenes18.py"),
  @("G19j", 105, "scenes18.py"),
  @("G19k", 170, "scenes18.py"),
  @("G19l", 151, "scenes18.py")
)
if ($Only) { $want = @($Only.Split(",") | ForEach-Object { $_.Trim() }); $sel = New-Object System.Collections.ArrayList; foreach ($j in $JOBS) { if ($want -contains $j[0]) { [void]$sel.Add($j) } }; $JOBS = $sel.ToArray() }
$out = Join-Path $root "render_ep18_v1"
$log = Join-Path $root "render_log_ep18.txt"
$done = Join-Path $out "_done"
New-Item -ItemType Directory -Force -Path $done | Out-Null
$Workers = [Math]::Max(1, [Math]::Min($Workers, 4))
$who = ""
if ($Worker -gt 0) { $who = "[描き手{0}] " -f $Worker; $Host.UI.RawUI.WindowTitle = "まるロボ 描き手 $Worker" }

function Note([string]$m) {
  $line = "{0}  {1}{2}" -f (Get-Date -Format "MM/dd HH:mm"), $who, $m
  Write-Host $line
  for ($t = 0; $t -lt 10; $t++) { try { Add-Content -Path $log -Value $line -Encoding UTF8 -ErrorAction Stop; break } catch { Start-Sleep -Milliseconds 300 } }
}
function Fmt([TimeSpan]$t) {
  if ($t.TotalHours -ge 1) { return ("{0}時間{1}分" -f [int][Math]::Floor($t.TotalHours), $t.Minutes) }
  return ("{0}分{1}秒" -f $t.Minutes, $t.Seconds)
}
function Claim([string]$tag) {
  try { $fs = [System.IO.File]::Open((Join-Path $done "$tag.lock"), [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write); $fs.Close(); return $true }
  catch { return $false }
}
function Release([string]$tag) { Remove-Item (Join-Path $done "$tag.lock") -Force -ErrorAction SilentlyContinue }
function AllChunks() { $c = @(); foreach ($j in $JOBS) { for ($a = 0; $a -lt $j[1]; $a += 100) { $c += ,@($j[0], $a, [Math]::Min($a + 99, $j[1] - 1), $j[2]) } }; return ,$c }
function Left() { $n = 0; foreach ($c in (AllChunks)) { $tag = "{0}_{1:D4}-{2:D4}" -f $c[0], $c[1], $c[2]; if (-not (Test-Path (Join-Path $done "$tag.ok"))) { $n++ } }; return $n }

# Google ドライブ（パソコン版）の場所。1 本できるたびに、そこへすぐコピーする（こちらで進み具合を見られるように）
$gdrive = @(Get-PSDrive -PSProvider FileSystem | ForEach-Object { $_.Root }) + @($env:USERPROFILE) | ForEach-Object { foreach ($nm in "マイドライブ", "My Drive") { Join-Path $_ $nm } } | Where-Object { Test-Path $_ } | Select-Object -First 1
$gep = $null
if ($gdrive) { $gep = Join-Path $gdrive "marurobo_render\ep18_v1"; New-Item -ItemType Directory -Force -Path $gep -ErrorAction SilentlyContinue | Out-Null }

# ---------------------------------------------------------------- Blender 4.3 を探す
$blender = $Blender
if (-not $blender -or -not (Test-Path $blender)) { $blender = "C:\Program Files\Blender Foundation\Blender 4.3\blender.exe" }
if (-not (Test-Path $blender)) {
  $c = @(Get-ChildItem $root -Directory -Filter "blender-4.3*" -ErrorAction SilentlyContinue | ForEach-Object { Get-ChildItem $_.FullName -Recurse -Depth 1 -Filter blender.exe -ErrorAction SilentlyContinue }) +
       @(Get-ChildItem "C:\Program Files\Blender Foundation" -Filter blender.exe -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.FullName -match "4\.3" }) | Select-Object -First 1
  if ($c) { $blender = $c.FullName }
}
if (-not (Test-Path $blender) -and $Worker -eq 0) {
  # Blender 4.3 が無ければ、持ち運び版（入れなくても動く zip）を C:\marurobo に落として広げる
  Note "Blender 4.3 が見つかりません。持ち運び版を落とします（約 300MB。初回だけ・数分）"
  $zip = Join-Path $root "blender-4.3.2-windows-x64.zip"
  try {
    if (-not (Test-Path $zip)) { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; (New-Object Net.WebClient).DownloadFile("https://download.blender.org/release/Blender4.3/blender-4.3.2-windows-x64.zip", $zip) }
    Note "広げています…"
    Expand-Archive -Path $zip -DestinationPath $root -Force
    $c = Get-ChildItem $root -Directory -Filter "blender-4.3*" -ErrorAction SilentlyContinue | ForEach-Object { Get-ChildItem $_.FullName -Recurse -Depth 1 -Filter blender.exe -ErrorAction SilentlyContinue } | Select-Object -First 1
    if ($c) { $blender = $c.FullName; Note ("Blender を用意しました：{0}" -f $blender) }
  } catch { Note ("Blender を落とせませんでした（{0}）。手で入れてください：https://download.blender.org/release/Blender4.3/blender-4.3.2-windows-x64.msi" -f $_.Exception.Message) }
}
if (-not (Test-Path $blender)) { Note "Blender 4.3 が見つかりません。https://download.blender.org/release/Blender4.3/blender-4.3.2-windows-x64.msi を入れてから、もう一度走らせてください"; exit 1 }
if (-not (Test-Path (Join-Path $anim "scenes18.py"))) { Note "見つかりません：$anim\scenes18.py（marurobo_ep18.zip を C:\marurobo に展開し直してください）"; exit 1 }

# ---------------------------------------------------------------- 100 コマずつ mp4 で描く（できている範囲と、ほかの描き手が描いている範囲は飛ばす）
function Run-Jobs {
  $times = @()
  foreach ($c in (AllChunks)) {
    $key = $c[0]; $a = $c[1]; $b = $c[2]; $py = $c[3]
    $tag = "{0}_{1:D4}-{2:D4}" -f $key, $a, $b
    $mp4 = Join-Path $out "$tag.mp4"; $mark = Join-Path $done "$tag.ok"
    if ((Test-Path $mark) -and (Test-Path $mp4)) { continue }
    if (-not (Claim $tag)) { continue }
    if ((Test-Path $mark) -and (Test-Path $mp4)) { Release $tag; continue }
    if (Test-Path $mp4) { Remove-Item $mp4 -Force -ErrorAction SilentlyContinue }
    Note ("{0}：{1}〜{2} コマ目を描いています" -f $key, $a, $b)
    $t0 = Get-Date
    $blog = Join-Path $out ("blender_log{0}.txt" -f $Worker)
    $argv = @("-b", "--factory-startup", "--python-exit-code", "1", "--python", (Join-Path $anim $py), "--", $key, $out, "--samples", "$Samples", "--res", "1920", "1080", "--frames", "$a", "$b", "--gpu", "--video", "--fast")
    & $blender @argv *>> $blog
    $code = $LASTEXITCODE; $dt = (Get-Date) - $t0
    if ($code -eq 0 -and (Test-Path $mp4) -and ((Get-Item $mp4).Length -gt 10000)) {
      New-Item -ItemType File -Force -Path $mark | Out-Null
      if ($gep) { Copy-Item $mp4 $gep -Force -ErrorAction SilentlyContinue; Copy-Item (Join-Path $out "$($key)_log.json") $gep -Force -ErrorAction SilentlyContinue }
      $times += $dt.TotalSeconds; $avg = ($times | Measure-Object -Average).Average; $n = Left
      Note ("{0}：{1}〜{2} できました（{3}）。残り {4} 本、およそ {5}" -f $key, $a, $b, (Fmt $dt), $n, (Fmt ([TimeSpan]::FromSeconds($avg * $n / $Workers))))
    } else {
      Note ("{0}：{1}〜{2} が止まりました（終了コード {3}）。{4} の最後の 20 行を送ってください。次へ進みます" -f $key, $a, $b, $code, $blog)
    }
    Release $tag
  }
}

if ($Worker -gt 0) { Run-Jobs; exit 0 }

# ---------------------------------------------------------------- まとめ役（描き手を起こして見守り、最後にまとめる）
Add-Type -Namespace Maru -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
[void][Maru.Power]::SetThreadExecutionState([uint32]2147483649)
Get-ChildItem $done -Filter "*.lock" -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
# ほかの回（QR回など）の描画が動いているあいだは待つ（同じグラフィックボードを取り合うと、どちらも遅くなる）
$waited = $false
while ($true) {
  $busy = @(Get-CimInstance Win32_Process -Filter "Name='blender.exe'" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -match '\s-b\s' })
  if ($busy.Count -eq 0) { break }
  if (-not $waited) { Note ("ほかの回の描画（Blender {0} 本）が動いています。終わるのを待ってから、18本目を描き始めます（このままで大丈夫です）" -f $busy.Count); $waited = $true }
  Start-Sleep -Seconds 300
}
if ($waited) { Note "ほかの回の描画が終わったので、18本目を描き始めます" }
if ($gep) { Get-ChildItem $out -File -ErrorAction SilentlyContinue | Where-Object { $_.Extension -eq ".mp4" -or $_.Name -like "*_log.json" } | ForEach-Object { if (-not (Test-Path (Join-Path $gep $_.Name))) { Copy-Item $_.FullName $gep -Force -ErrorAction SilentlyContinue } } }
$total = (AllChunks).Count
Note ("はじめます：{0} カット・{1} 本（100 コマずつ）。残り {2} 本。同時に {3} 本。Blender：{4}" -f $JOBS.Count, $total, (Left), $Workers, $blender)
$tAll = Get-Date
if ($Workers -le 1) { Run-Jobs }
else {
  $n0 = @(Get-Content $log -Encoding UTF8 -ErrorAction SilentlyContinue).Count
  $procs = @()
  for ($k = 1; $k -le $Workers; $k++) {
    $al = '-NoProfile -ExecutionPolicy Bypass -File "{0}" -Only "{1}" -Blender "{2}" -Workers {3} -Worker {4} -Samples {5}' -f $PSCommandPath, $Only, $blender, $Workers, $k, $Samples
    $procs += Start-Process -FilePath "powershell.exe" -ArgumentList $al -WindowStyle Minimized -PassThru
    Start-Sleep -Seconds 20
  }
  Write-Host "描き手 $Workers 人が描いています（タスクバーの「まるロボ 描き手」の窓）。進み具合は、この窓にも出ます"
  while (@($procs | Where-Object { -not $_.HasExited }).Count -gt 0) {
    Start-Sleep -Seconds 15
    $all = @(Get-Content $log -Encoding UTF8 -ErrorAction SilentlyContinue)   # 描き手が書いている最中は読めないことがある（次の回に読む）
    if ($all.Count -gt $n0 -and $all.Count -gt 0) { $all[$n0..($all.Count - 1)] | ForEach-Object { Write-Host $_ }; $n0 = $all.Count }
  }
}
# 送るファイルをまとめる（mp4 と、場面ごとの記録 *_log.json）
$dst = Join-Path $root "marurobo_render\ep18_v1"
New-Item -ItemType Directory -Force -Path $dst | Out-Null
Get-ChildItem $out -File | Where-Object { $_.Extension -eq ".mp4" -or $_.Name -like "*_log.json" } | ForEach-Object { Copy-Item $_.FullName $dst -Force }
$left = Left
$mb = [Math]::Round(((Get-ChildItem $dst -File | Measure-Object Length -Sum).Sum) / 1MB)
Note ("送るファイルを {0} にまとめました（{1} MB）" -f $dst, $mb)
$g = @(Get-PSDrive -PSProvider FileSystem | ForEach-Object { $_.Root }) + @($env:USERPROFILE) | ForEach-Object { foreach ($nm in "マイドライブ", "My Drive") { Join-Path $_ $nm } } | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($g) { $gd = Join-Path $g "marurobo_render"; New-Item -ItemType Directory -Force -Path $gd | Out-Null; Copy-Item $dst $gd -Recurse -Force; Note ("Google ドライブ（{0}\ep18_v1）にコピーしました" -f $gd) }
[void][Maru.Power]::SetThreadExecutionState([uint32]2147483648)
if ($left -gt 0) { Note ("終わりました（{0}）。まだ {1} 本そろっていません。同じ行をもう一度走らせると、足りない所だけ描きます" -f (Fmt ((Get-Date) - $tAll)), $left) }
elseif ($g) { Note ("ぜんぶ終わりました（{0}）。Google ドライブへのアップロードは自動で進みます（終わるまで PC は入れたままに）。チャットで知らせてください" -f (Fmt ((Get-Date) - $tAll))) }
else { Note ("ぜんぶ終わりました（{0}）。{1} のフォルダを、Google ドライブの marurobo_render にアップロードして、チャットで知らせてください" -f (Fmt ((Get-Date) - $tAll)), $dst) }
