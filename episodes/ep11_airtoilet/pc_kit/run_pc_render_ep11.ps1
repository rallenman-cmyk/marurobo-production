# まるロボ 11本目「飛行機のトイレは、流すとどこへ行く？」：PC の本番描画（3D の 122 カット・合わせて 20460 コマ。承認ずみの範囲：本編 301.80〜1010.00 秒）
#   使い方：PowerShell に README_PC.md の 1 行を貼って Enter
#   同時に描く本数：最後に -Workers 2 のように付ける（既定 3、1〜4）
#   一部だけ描く：最後に -Only B12e,I35 のように付ける（カットの名前をカンマで区切る）
#   描く細かさ：-Samples 24（既定。光の跳ね返りを減らす --fast と合わせて、48 の約 3 倍速い）。大きくすると、きれいになるが時間がかかる
#   途中で止まったり窓を閉じたりしても、同じ行をもう一度走らせれば、できている所は飛ばして続きから描く
#   描いているあいだ、PC がスリープしないようにする（画面は消えてもよい。ノート PC は電源につなぎ、ふたは閉じない）
#   終わると、送るファイルだけを C:\marurobo\marurobo_render\ep11_v3 にまとめる。Google ドライブ（パソコン版）があれば、そこへもコピーする
#   （9本目の手順と同じ作り。出力・記録のフォルダは 11本目だけのもの。11本目は 3D の中に字も絵（PNG）もないので、フォント・絵は要らない）
param([string]$Only = "", [string]$Blender = "", [int]$Workers = 3, [int]$Worker = 0, [int]$Samples = 24)
$ErrorActionPreference = "Continue"
$kit = Split-Path -Parent $PSScriptRoot                      # ...\marurobo_ep11
$anim = Join-Path $kit "episodes\ep11_airtoilet\anim"
$env:MARU_REQUIRE_REAL = "1"   # 本物のまるロボ（story.blend）がないときは止める（代わりの体で本番を描かない）
$root = "C:\marurobo"
if (-not (Test-Path $root)) { $root = Split-Path -Parent $kit }
$JOBS = @(
  @("T12a", 278, "scenes11.py"),
  @("F12w", 24, "scenes11.py"),
  @("T12c", 130, "scenes11.py"),
  @("X12b", 212, "scenes11.py"),
  @("X13b", 141, "scenes11.py"),
  @("X13c", 106, "scenes11.py"),
  @("X13d", 130, "scenes11.py"),
  @("X13e", 238, "scenes11.py"),
  @("F13m", 104, "scenes11.py"),
  @("X13g", 115, "scenes11.py"),
  @("X13f", 140, "scenes11.py"),
  @("X13h", 192, "scenes11.py"),
  @("E14a", 287, "scenes11.py"),
  @("E14b", 158, "scenes11.py"),
  @("X14c", 163, "scenes11.py"),
  @("X14d", 168, "scenes11.py"),
  @("X15a", 96, "scenes11.py"),
  @("F15b", 109, "scenes11.py"),
  @("X15c", 180, "scenes11.py"),
  @("X15d", 266, "scenes11.py"),
  @("T15m", 144, "scenes11.py"),
  @("X15e", 152, "scenes11.py"),
  @("F16a", 141, "scenes11.py"),
  @("F16b", 101, "scenes11.py"),
  @("F16c", 138, "scenes11.py"),
  @("F16d", 275, "scenes11.py"),
  @("F17a", 123, "scenes11.py"),
  @("F17b", 189, "scenes11.py"),
  @("F17b2", 154, "scenes11.py"),
  @("F17c", 259, "scenes11.py"),
  @("F17d", 159, "scenes11.py"),
  @("F17e", 280, "scenes11.py"),
  @("F17f", 127, "scenes11.py"),
  @("F18a", 268, "scenes11.py"),
  @("F18a2", 107, "scenes11.py"),
  @("F18b", 227, "scenes11.py"),
  @("F19a", 110, "scenes11.py"),
  @("F19a2", 180, "scenes11.py"),
  @("F19a4", 169, "scenes11.py"),
  @("F19a3", 148, "scenes11.py"),
  @("F19b", 193, "scenes11.py"),
  @("F20a", 131, "scenes11.py"),
  @("F20p", 109, "scenes11.py"),
  @("F20a2", 215, "scenes11.py"),
  @("F20b", 180, "scenes11.py"),
  @("X20c", 243, "scenes11.py"),
  @("F20m", 128, "scenes11.py"),
  @("X20c2", 181, "scenes11.py"),
  @("F20d", 105, "scenes11.py"),
  @("F20d2", 365, "scenes11.py"),
  @("F20e", 54, "scenes11.py"),
  @("F20e2", 110, "scenes11.py"),
  @("F20f", 149, "scenes11.py"),
  @("F20g", 116, "scenes11.py"),
  @("F20g2", 229, "scenes11.py"),
  @("F20h", 161, "scenes11.py"),
  @("F21a", 214, "scenes11.py"),
  @("F21a2", 136, "scenes11.py"),
  @("F21b", 304, "scenes11.py"),
  @("F21c", 206, "scenes11.py"),
  @("G22a", 208, "scenes11.py"),
  @("X22b", 138, "scenes11.py"),
  @("X22c", 293, "scenes11.py"),
  @("E22d", 154, "scenes11.py"),
  @("F22e", 141, "scenes11.py"),
  @("F22f", 119, "scenes11.py"),
  @("F22g", 79, "scenes11.py"),
  @("X23a", 113, "scenes11.py"),
  @("X23b", 325, "scenes11.py"),
  @("X23c", 125, "scenes11.py"),
  @("X23d", 166, "scenes11.py"),
  @("X23e", 196, "scenes11.py"),
  @("X24a", 151, "scenes11.py"),
  @("X24b", 288, "scenes11.py"),
  @("X24c", 144, "scenes11.py"),
  @("F24m", 329, "scenes11.py"),
  @("X24d", 206, "scenes11.py"),
  @("X24e", 154, "scenes11.py"),
  @("X24f", 183, "scenes11.py"),
  @("X24g", 124, "scenes11.py"),
  @("X24h", 160, "scenes11.py"),
  @("A25a", 272, "scenes11.py"),
  @("F25b", 151, "scenes11.py"),
  @("F25m", 147, "scenes11.py"),
  @("X25c", 158, "scenes11.py"),
  @("F25d", 128, "scenes11.py"),
  @("X26a", 202, "scenes11.py"),
  @("X26b", 153, "scenes11.py"),
  @("T26c", 248, "scenes11.py"),
  @("T26d", 270, "scenes11.py"),
  @("F26m", 146, "scenes11.py"),
  @("T26e", 157, "scenes11.py"),
  @("X26f", 173, "scenes11.py"),
  @("F26n", 129, "scenes11.py"),
  @("X26g", 147, "scenes11.py"),
  @("F27a", 126, "scenes11.py"),
  @("F27b", 100, "scenes11.py"),
  @("A27c", 160, "scenes11.py"),
  @("F27d", 107, "scenes11.py"),
  @("X27e", 184, "scenes11.py"),
  @("G28a", 120, "scenes11.py"),
  @("G28b", 157, "scenes11.py"),
  @("G28c", 116, "scenes11.py"),
  @("G28d", 141, "scenes11.py"),
  @("X28e", 182, "scenes11.py"),
  @("X28f", 112, "scenes11.py"),
  @("G28m", 106, "scenes11.py"),
  @("A28g", 124, "scenes11.py"),
  @("X29a", 232, "scenes11.py"),
  @("F29b", 169, "scenes11.py"),
  @("F29c", 99, "scenes11.py"),
  @("X29d", 113, "scenes11.py"),
  @("X29e", 179, "scenes11.py"),
  @("F29f", 206, "scenes11.py"),
  @("F29g", 152, "scenes11.py"),
  @("A30a", 120, "scenes11.py"),
  @("X30b", 190, "scenes11.py"),
  @("X30c", 138, "scenes11.py"),
  @("A30d", 88, "scenes11.py"),
  @("X30e", 198, "scenes11.py"),
  @("X30f", 184, "scenes11.py"),
  @("F30g", 163, "scenes11.py")
)
if ($Only) { $want = @($Only.Split(",") | ForEach-Object { $_.Trim() }); $sel = New-Object System.Collections.ArrayList; foreach ($j in $JOBS) { if ($want -contains $j[0]) { [void]$sel.Add($j) } }; $JOBS = $sel.ToArray() }
$out = Join-Path $root "render_ep11_v3"
$log = Join-Path $root "render_log_ep11.txt"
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
if ($gdrive) { $gep = Join-Path $gdrive "marurobo_render\ep11_v3"; New-Item -ItemType Directory -Force -Path $gep -ErrorAction SilentlyContinue | Out-Null }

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
if (-not (Test-Path (Join-Path $anim "scenes11.py"))) { Note "見つかりません：$anim\scenes11.py（marurobo_ep11.zip を C:\marurobo に展開し直してください）"; exit 1 }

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
  if (-not $waited) { Note ("ほかの回の描画（Blender {0} 本）が動いています。終わるのを待ってから、11本目を描き始めます（このままで大丈夫です）" -f $busy.Count); $waited = $true }
  Start-Sleep -Seconds 300
}
if ($waited) { Note "ほかの回の描画が終わったので、11本目を描き始めます" }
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
$dst = Join-Path $root "marurobo_render\ep11_v3"
New-Item -ItemType Directory -Force -Path $dst | Out-Null
Get-ChildItem $out -File | Where-Object { $_.Extension -eq ".mp4" -or $_.Name -like "*_log.json" } | ForEach-Object { Copy-Item $_.FullName $dst -Force }
$left = Left
$mb = [Math]::Round(((Get-ChildItem $dst -File | Measure-Object Length -Sum).Sum) / 1MB)
Note ("送るファイルを {0} にまとめました（{1} MB）" -f $dst, $mb)
$g = @(Get-PSDrive -PSProvider FileSystem | ForEach-Object { $_.Root }) + @($env:USERPROFILE) | ForEach-Object { foreach ($nm in "マイドライブ", "My Drive") { Join-Path $_ $nm } } | Where-Object { Test-Path $_ } | Select-Object -First 1
if ($g) { $gd = Join-Path $g "marurobo_render"; New-Item -ItemType Directory -Force -Path $gd | Out-Null; Copy-Item $dst $gd -Recurse -Force; Note ("Google ドライブ（{0}\ep11_v3）にコピーしました" -f $gd) }
[void][Maru.Power]::SetThreadExecutionState([uint32]2147483648)
if ($left -gt 0) { Note ("終わりました（{0}）。まだ {1} 本そろっていません。同じ行をもう一度走らせると、足りない所だけ描きます" -f (Fmt ((Get-Date) - $tAll)), $left) }
elseif ($g) { Note ("ぜんぶ終わりました（{0}）。Google ドライブへのアップロードは自動で進みます（終わるまで PC は入れたままに）。チャットで知らせてください" -f (Fmt ((Get-Date) - $tAll))) }
else { Note ("ぜんぶ終わりました（{0}）。{1} のフォルダを、Google ドライブの marurobo_render にアップロードして、チャットで知らせてください" -f (Fmt ((Get-Date) - $tAll)), $dst) }
