# Records the full-screen workflow demo (with mouse pointer) to docs/workflow-demo.mp4.
#
#   powershell -ExecutionPolicy Bypass -File tools\screencast\record.ps1
#
# Needs Python 3.12 with imageio-ffmpeg (pip install imageio-ffmpeg) for the
# ffmpeg binary. Don't touch the mouse or keyboard while it runs (~2.5 min).
param([string]$Out)

$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
if (-not $Out) { $Out = Join-Path $repo 'docs\workflow-demo.mp4' }
$py = "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"
$ffmpeg = & $py -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"

Add-Type -AssemblyName System.Windows.Forms
$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$w = $b.Width - ($b.Width % 2); $h = $b.Height - ($b.Height % 2)   # H.264 needs even sizes

$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $ffmpeg
$psi.Arguments = "-y -loglevel error -f gdigrab -framerate 20 -draw_mouse 1 " +
  "-offset_x $($b.X) -offset_y $($b.Y) -video_size ${w}x${h} -i desktop " +
  "-c:v libx264 -preset ultrafast -crf 24 -pix_fmt yuv420p `"$Out.tmp.mp4`""
$psi.UseShellExecute = $false
$psi.RedirectStandardInput = $true
$psi.CreateNoWindow = $true
$sync = Join-Path $env:TEMP 'kelvin-demo-sync'
if (Test-Path $sync) { Get-ChildItem $sync | Remove-Item -Force }
New-Item -ItemType Directory -Force $sync | Out-Null
function Wait-For([string]$name, [int]$sec) {
  $deadline = (Get-Date).AddSeconds($sec)
  while (-not (Test-Path (Join-Path $sync $name)) -and (Get-Date) -lt $deadline) { Start-Sleep -Milliseconds 100 }
}

# 1. open the demo window; wait until it's maximised and ready
$demo = Start-Process conhost.exe -PassThru -ArgumentList @(
  'powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass',
  '-File', "`"$PSScriptRoot\demo_driver.ps1`"", '-Repo', "`"$repo`"", '-Sync', "`"$sync`"")
Wait-For 'ready' 30

# 2. start recording, then let the demo begin
$rec = [System.Diagnostics.Process]::Start($psi)
Start-Sleep -Milliseconds 1500
New-Item -ItemType File (Join-Path $sync 'recording') | Out-Null

# 3. when the demo says it's done, stop recording before its window closes
Wait-For 'done' 600
Start-Sleep -Milliseconds 500
$rec.StandardInput.Write('q'); $rec.StandardInput.Flush()
$rec.WaitForExit(30000) | Out-Null
New-Item -ItemType File (Join-Path $sync 'stopped') | Out-Null
$demo.WaitForExit()
Remove-Item -Recurse -Force $sync

# Re-encode for a smaller, web-friendly file (faststart = plays while loading).
& $ffmpeg -y -loglevel error -i "$Out.tmp.mp4" -c:v libx264 -preset slow -crf 26 `
  -pix_fmt yuv420p -movflags +faststart $Out
Remove-Item "$Out.tmp.mp4" -ErrorAction SilentlyContinue
Get-Item $Out | Select-Object FullName, @{n = 'MB'; e = { [math]::Round($_.Length / 1MB, 2) } }
