# Runs the project's workflow in a visible console window for the screen recording.
# Every command shown is typed out and then really executed; the mouse pointer is
# moved to the output lines being talked about. Started by record.ps1.
param([Parameter(Mandatory)][string]$Repo, [string]$Sync = "$env:TEMP\kelvin-demo-sync")

# Handshake with record.ps1 through marker files, so the recording starts after
# this window is set up and stops before it closes (no other windows captured).
function Signal([string]$name) { New-Item -ItemType File -Force (Join-Path $Sync $name) | Out-Null }
function Wait-Signal([string]$name, [int]$timeoutSec = 30) {
  $deadline = (Get-Date).AddSeconds($timeoutSec)
  while (-not (Test-Path (Join-Path $Sync $name)) -and (Get-Date) -lt $deadline) { Start-Sleep -Milliseconds 100 }
}

$ErrorActionPreference = 'Continue'
Set-Location $Repo
$py = "$env:LOCALAPPDATA\Programs\Python\Python312"
$env:Path = "$py;$py\Scripts;$env:Path"
$env:PYTHONIOENCODING = 'utf-8'
[Console]::OutputEncoding = [Text.Encoding]::UTF8

Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class W {
  [StructLayout(LayoutKind.Sequential, CharSet=CharSet.Unicode)]
  public struct FONT { public uint cbSize; public uint nFont; public short X; public short Y;
    public int Family; public int Weight;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst=32)] public string Face; }
  public struct POINT { public int X; public int Y; }
  [DllImport("kernel32.dll")] public static extern IntPtr GetStdHandle(int n);
  [DllImport("kernel32.dll", CharSet=CharSet.Unicode)] public static extern bool SetCurrentConsoleFontEx(IntPtr h, bool max, ref FONT f);
  [DllImport("kernel32.dll", CharSet=CharSet.Unicode)] public static extern bool GetCurrentConsoleFontEx(IntPtr h, bool max, ref FONT f);
  [DllImport("kernel32.dll")] public static extern IntPtr GetConsoleWindow();
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern bool GetCursorPos(out POINT p);
  [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref POINT p);
}
"@

# ---- window setup: bigger font, maximised, no horizontal scrollbar ----------
$out = [W]::GetStdHandle(-11)
$font = New-Object W+FONT
$font.cbSize = [Runtime.InteropServices.Marshal]::SizeOf($font)
$font.Y = 18; $font.X = 0; $font.Family = 54; $font.Weight = 400; $font.Face = 'Consolas'
[void][W]::SetCurrentConsoleFontEx($out, $false, [ref]$font)
try { [Console]::BufferWidth = 200; [Console]::BufferHeight = 3000 } catch {}
$hwnd = [W]::GetConsoleWindow()
[void][W]::ShowWindow($hwnd, 3)        # SW_MAXIMIZE
[void][W]::SetForegroundWindow($hwnd)
Start-Sleep -Milliseconds 600
try { [Console]::BufferWidth = [Console]::WindowWidth } catch {}
$host.UI.RawUI.WindowTitle = 'kelvin-inbox-triage  -  workflow demo'
$host.UI.RawUI.BackgroundColor = 'Black'; Clear-Host

$f = New-Object W+FONT; $f.cbSize = [Runtime.InteropServices.Marshal]::SizeOf($f)
[void][W]::GetCurrentConsoleFontEx($out, $false, [ref]$f)
$CW = [Math]::Max(1, $f.X); $CH = [Math]::Max(1, $f.Y)

# ---- helpers ----------------------------------------------------------------
function Move-Pointer([int]$x, [int]$y, [int]$ms = 700) {
  $p = New-Object W+POINT; [void][W]::GetCursorPos([ref]$p)
  $steps = [Math]::Max(10, [int]($ms / 15))
  for ($i = 1; $i -le $steps; $i++) {
    $t = $i / $steps; $e = $t * $t * (3 - 2 * $t)        # ease in/out
    [void][W]::SetCursorPos([int]($p.X + ($x - $p.X) * $e), [int]($p.Y + ($y - $p.Y) * $e))
    Start-Sleep -Milliseconds 15
  }
}
function Point-At([int]$row, [int]$col = 0, [int]$hold = 1400) {
  # row = absolute buffer row; convert to screen pixels for the visible window
  $p = New-Object W+POINT; $p.X = 0; $p.Y = 0; [void][W]::ClientToScreen($hwnd, [ref]$p)
  $x = $p.X + $col * $CW + 6
  $y = $p.Y + ($row - [Console]::WindowTop) * $CH + [int]($CH / 2)
  Move-Pointer $x $y
  Start-Sleep -Milliseconds $hold
}
function Say([string]$text, [int]$pause = 1300) {
  Write-Host "# $text" -ForegroundColor Yellow
  Start-Sleep -Milliseconds $pause
}
function Type-Command([string]$cmd) {
  Write-Host "PS $((Get-Location).Path)> " -NoNewline -ForegroundColor Gray
  foreach ($c in $cmd.ToCharArray()) {
    Write-Host $c -NoNewline -ForegroundColor White
    Start-Sleep -Milliseconds 28
  }
  Start-Sleep -Milliseconds 350
  Write-Host ""
}
# Type a command, run it for real, print its output, and return the buffer
# row (and column) of each output line matching one of $marks.
function Run([string]$cmd, [string[]]$marks = @(), [int]$hold = 1500) {
  Type-Command $cmd
  if ($cmd -match '^Get-') { $lines = @(Invoke-Expression $cmd) }   # PowerShell cmdlet
  else { $lines = @(cmd /c "$cmd 2>&1") }                            # native: merge stderr
  $found = @{}
  $bw = [Console]::BufferWidth
  foreach ($line in $lines) {
    $row = [Console]::CursorTop
    foreach ($m in $marks) {
      if (-not $found.ContainsKey($m)) {
        $i = "$line".IndexOf($m)
        # long lines wrap at the buffer width
        if ($i -ge 0) { $found[$m] = @(($row + [int][Math]::Floor($i / $bw)), ($i % $bw)) }
      }
    }
    # Colour only tool output (case-sensitive), never documents like the note.
    $color = 'Gray'
    if ($cmd -notmatch '^Get-') {
      if ("$line" -cmatch 'escalate') { $color = 'Red' }
      elseif ("$line" -cmatch '\.\.\. ok$|^OK$') { $color = 'Green' }
      elseif ("$line" -cmatch '^FAIL|^FAILED') { $color = 'Red' }
      elseif ("$line" -cmatch 'draft_ready') { $color = 'Green' }
    }
    Write-Host $line -ForegroundColor $color
    Start-Sleep -Milliseconds 25
  }
  Start-Sleep -Milliseconds $hold
  return $found
}
function Point-Mark($found, [string]$m, [int]$hold = 1600) {
  if ($found.ContainsKey($m)) { Point-At $found[$m][0] $found[$m][1] $hold }
}

# Park the pointer in the middle of the window to start.
$o = New-Object W+POINT; [void][W]::ClientToScreen($hwnd, [ref]$o)
[void][W]::SetCursorPos($o.X + 600, $o.Y + 300)
Signal 'ready'; Wait-Signal 'recording'
Start-Sleep -Milliseconds 800

# ---- 1. The ask ---------------------------------------------------------------
Say "Kelvin Home Appliances - support inbox take-home. Start: what's in the repo." 900
$r = Run "git ls-files" @('triage.py', 'client-inbox.json', 'NOTE_TO_CLIENT.md') 600
Point-Mark $r 'client-inbox.json' 900
Point-Mark $r 'triage.py' 900
Write-Host ""
Say "The client's request, straight from client-inbox.json:" 500
$r = Run "python -c `"import json;print(json.load(open('client-inbox.json',encoding='utf-8'))['client_brief']['message'])`"" @('automatically', 'send it all') 600
Point-Mark $r 'automatically' 1500
Point-Mark $r 'send it all' 1800
Say "So: not blanket auto-reply. Build triage + drafts grounded in ticket data. Nothing is sent." 2200
Clear-Host

# ---- 2. Run it ------------------------------------------------------------------
Say "Step 1 - run it. One command, standard library only, no API keys." 700
$r = Run "python triage.py" @('m11  escalate', 'm03  escalate', 'm20  escalate', 'm14  needs_human', 'm17  draft_ready', 'm06  no_reply', 'escalate=6') 800
Point-Mark $r 'm11  escalate' 1500       # burning smell
Point-Mark $r 'm03  escalate' 1200       # consumer forum
Point-Mark $r 'm20  escalate' 1200       # cash demand
Point-Mark $r 'm14  needs_human' 1500    # SR-4011 not guessed
Point-Mark $r 'm17  draft_ready' 1300
Point-Mark $r 'm06  no_reply' 1100
Point-Mark $r 'escalate=6' 2200
Clear-Host

# ---- 3. Close-up ----------------------------------------------------------------
Say "Step 2 - close-up of three decisions (from out/results.json):" 600
$r = Run "python tools\show.py m11 m14 m17" @('route=escalate', 'draft  none', 'SR-4011 is not', 'not a valid', 'scheduled for tomorrow', 'tomorrow (') 800
Point-Mark $r 'route=escalate' 1300
Point-Mark $r 'draft  none' 1500
Point-Mark $r 'not a valid' 1700
Point-Mark $r 'tomorrow (' 2200
Clear-Host

# ---- 4. Tests -----------------------------------------------------------------------
Say "Step 3 - the tests: risky emails never drafted, no wrong dates, no personal data leaks." 600
$r = Run "python -m unittest -v" @('test_safety_legal', 'test_truncated_ticket', 'test_aadhaar_and_phone', 'test_every_email_gets', 'OK') 600
Point-Mark $r 'test_safety_legal' 1100
Point-Mark $r 'test_truncated_ticket' 1100
Point-Mark $r 'test_aadhaar_and_phone' 1100
Point-Mark $r 'test_every_email_gets' 1100
Point-Mark $r 'OK' 1600
Clear-Host

# ---- 5. Prove the tests bite ------------------------------------------------------
Say "Step 4 - do the tests catch a real bug? Delete 'burning' from the safety words in a scratch copy:" 600
$tmp = Join-Path $env:TEMP 'kelvin-mutant'
Type-Command "Copy-Item triage.py,test_triage.py,client-inbox.json `$env:TEMP\kelvin-mutant"
New-Item -ItemType Directory -Force $tmp | Out-Null
Copy-Item triage.py, test_triage.py, client-inbox.json $tmp
Type-Command "`$f = `"`$env:TEMP\kelvin-mutant\triage.py`"; (Get-Content `$f -Raw -Encoding utf8).Replace('`"burning`", ','') | Set-Content `$f -Encoding utf8"
(Get-Content "$tmp\triage.py" -Raw -Encoding utf8).Replace('"burning", ', '') | Set-Content "$tmp\triage.py" -Encoding utf8
Push-Location $tmp
$r = Run "python -m unittest" @('FAIL: test_safety', 'FAIL: test_every', 'FAILED') 600
Pop-Location
Remove-Item -Recurse -Force $tmp
Point-Mark $r 'FAIL: test_safety' 1300
Point-Mark $r 'FAIL: test_every' 1300
Point-Mark $r 'FAILED' 1800
Say "Two tests fail -> the burning-microwave email can't silently lose its escalation." 2000
Clear-Host

# ---- 6. The note ------------------------------------------------------------------
Say "Step 5 - the note to the client (what we built, where we push back):" 600
$r = Run "Get-Content NOTE_TO_CLIENT.md -Encoding utf8 -TotalCount 30" @('**1.', '**2.', '**3.', '**4.') 600
Point-Mark $r '**1.' 1700
Point-Mark $r '**2.' 1700
Point-Mark $r '**3.' 1700
Point-Mark $r '**4.' 1700
Write-Host ""
Say "Review sheet for the team: out\review.md   |   Repo: github.com/Pragati32189/kelvin-inbox-triage" 3500
Signal 'done'; Wait-Signal 'stopped' 60
