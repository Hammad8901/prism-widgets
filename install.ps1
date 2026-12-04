<#
  Prism installer - double-click install.cmd, or:
      powershell -ExecutionPolicy Bypass -File install.ps1 [-Name Alex] [-City Berlin]

  Everything stays in this folder; no admin rights needed.
    1. checks Rainmeter (offers to install it with winget)
    2. creates .venv with Pillow (for the wallpaper colours)
    3. downloads the free fonts (Google Fonts, SIL Open Font License)
    4. builds the 35 widgets for your screen scaling
    5. links the Prism folder into Rainmeter's skins folder
    6. adds two login tasks: "Prism Rainmeter" and "Prism Palette"
    7. shows the Halo style
  Undo with uninstall.cmd.
#>
param([string]$Name = '', [string]$City = '')
$ErrorActionPreference = 'Stop'
$Root = $PSScriptRoot
$RM = 'C:\Program Files\Rainmeter\Rainmeter.exe'
function Step($m) { Write-Host "`n==> $m" -ForegroundColor Cyan }

# ---------------------------------------------------------------- 1. Rainmeter
Step 'Checking Rainmeter'
if (-not (Test-Path $RM)) {
    $ans = Read-Host 'Rainmeter is not installed. Install it now with winget? (Y/n)'
    if ($ans -match '^(n|no)$') { throw 'Install Rainmeter from https://www.rainmeter.net then run this again.' }
    winget install --id Rainmeter.Rainmeter -e --accept-source-agreements --accept-package-agreements
    if (-not (Test-Path $RM)) { throw 'Rainmeter install did not finish. Install it from https://www.rainmeter.net and run this again.' }
}
Write-Host "   found $RM"

# ---------------------------------------------------------------- 2. Python
Step 'Checking Python (3.10 or newer)'
$py = $null
foreach ($cand in 'py -3', 'python') {
    $c = $cand -split ' '
    if (Get-Command $c[0] -ErrorAction SilentlyContinue) {
        $v = & $c[0] $c[1..9] -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null
        if ($v -and [version]$v -ge [version]'3.10') { $py = $c; break }
    }
}
if (-not $py) { throw 'Python 3.10+ not found. Install it from https://www.python.org/downloads/ (tick "Add python.exe to PATH") and run this again.' }
if (-not (Test-Path "$Root\.venv\Scripts\python.exe")) { & $py[0] $py[1..9] -m venv "$Root\.venv" }
& "$Root\.venv\Scripts\python.exe" -m pip install -r "$Root\requirements.txt" --quiet
if ($LASTEXITCODE) { throw 'pip install failed' }
$pyx = "$Root\.venv\Scripts\python.exe"

# ---------------------------------------------------------------- 3. fonts
Step 'Downloading fonts'
$fonts = "$Root\Prism\@Resources\Fonts"; New-Item -ItemType Directory -Force $fonts | Out-Null
$base = 'https://github.com/google/fonts/raw/main/ofl'
$list = 'poppins/Poppins-Thin.ttf', 'poppins/Poppins-Light.ttf', 'poppins/Poppins-Regular.ttf', 'poppins/Poppins-SemiBold.ttf',
        'bebasneue/BebasNeue-Regular.ttf', 'michroma/Michroma-Regular.ttf', 'sharetechmono/ShareTechMono-Regular.ttf',
        'rajdhani/Rajdhani-Medium.ttf', 'rajdhani/Rajdhani-SemiBold.ttf', 'dmserifdisplay/DMSerifDisplay-Regular.ttf',
        'dmserifdisplay/DMSerifDisplay-Italic.ttf', 'vt323/VT323-Regular.ttf', 'pressstart2p/PressStart2P-Regular.ttf',
        'monoton/Monoton-Regular.ttf', 'sixcaps/SixCaps.ttf', 'audiowide/Audiowide-Regular.ttf',
        'spacemono/SpaceMono-Regular.ttf', 'spacemono/SpaceMono-Bold.ttf', 'majormonodisplay/MajorMonoDisplay-Regular.ttf',
        'unicaone/UnicaOne-Regular.ttf'
$ProgressPreference = 'SilentlyContinue'
foreach ($f in $list) {
    $out = Join-Path $fonts (Split-Path $f -Leaf)
    if (-not (Test-Path $out)) { Invoke-WebRequest "$base/$f" -OutFile $out -UseBasicParsing }
}
Write-Host "   $($list.Count) fonts ready"

# ---------------------------------------------------------------- 4. build
Step 'Building the widgets for your screen'
Add-Type -Namespace PrismDpi -Name N -MemberDefinition '[DllImport("user32.dll")] public static extern uint GetDpiForSystem();'
$scale = [math]::Round([PrismDpi.N]::GetDpiForSystem() / 96, 2)
$userFile = "$Root\prism_user.json"
if (-not (Test-Path $userFile)) {
    if (-not $Name) { $Name = Read-Host 'Your first name for the Greeting widget (Enter to skip)' }
    if (-not $City) { $City = Read-Host 'Your city for the World Clock (Enter to skip)' }
    $u = [ordered]@{ scale = $scale }
    if ($Name) { $u.name = $Name }
    if ($City) { $u.home_city = $City }
    [IO.File]::WriteAllText($userFile, ($u | ConvertTo-Json), (New-Object Text.UTF8Encoding $false))
}
& $pyx "$Root\build_rings.py" | Out-Null
& $pyx "$Root\build_styles.py"
& $pyx "$Root\Prism\@Resources\palette.py" | Out-Null
Write-Host "   screen scaling $([int]($scale * 100))% -> widget scale $scale"

# Rainmeter is not DPI-aware by default: Windows stretches it (blurry, wrong positions).
# Mark it DPI-aware so Prism draws sharp at real pixels.
if ($scale -gt 1) {
    $k = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers'
    New-Item $k -Force -ErrorAction SilentlyContinue | Out-Null
    New-ItemProperty -Path $k -Name $RM -Value '~ HIGHDPIAWARE' -PropertyType String -Force | Out-Null
    Write-Host '   marked Rainmeter as DPI-aware (sharp text). Other Rainmeter skins may look smaller.'
}

# ---------------------------------------------------------------- 5. link into Rainmeter
Step 'Linking Prism into Rainmeter'
Get-Process Rainmeter -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep 1
$ini = "$env:APPDATA\Rainmeter\Rainmeter.ini"
$skins = "$([Environment]::GetFolderPath('MyDocuments'))\Rainmeter\Skins"
if (Test-Path $ini) {
    $m = Select-String $ini -Pattern '^SkinPath=(.+)$' -Encoding Unicode -ErrorAction SilentlyContinue
    if (-not $m) { $m = Select-String $ini -Pattern '^SkinPath=(.+)$' }
    if ($m) { $skins = $m.Matches[0].Groups[1].Value.TrimEnd('\') }
}
New-Item -ItemType Directory -Force $skins | Out-Null
$link = Join-Path $skins 'Prism'
if (Test-Path $link) {
    $item = Get-Item $link -Force
    if ($item.LinkType -ne 'Junction') { throw "$link already exists and is not a link. Move it away and run this again." }
    Remove-Item $link -Force
}
New-Item -ItemType Junction -Path $link -Target "$Root\Prism" | Out-Null
Write-Host "   $link -> $Root\Prism"

# ---------------------------------------------------------------- 6. login tasks
Step 'Adding login tasks'
$s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit 0 -MultipleInstances IgnoreNew
$t1 = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"; $t1.Delay = 'PT10S'
Register-ScheduledTask -TaskName 'Prism Rainmeter' -Action (New-ScheduledTaskAction -Execute $RM) -Trigger $t1 -Settings $s -Force | Out-Null
$t2 = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"; $t2.Delay = 'PT20S'
$a2 = New-ScheduledTaskAction -Execute "$Root\.venv\Scripts\pythonw.exe" -Argument "`"$Root\Prism\@Resources\palette.py`" --watch" -WorkingDirectory $Root
Register-ScheduledTask -TaskName 'Prism Palette' -Action $a2 -Trigger $t2 -Settings $s -Force | Out-Null
Write-Host '   "Prism Rainmeter" starts Rainmeter, "Prism Palette" recolours the widgets when your wallpaper changes'

# ---------------------------------------------------------------- 7. show it
Step 'Starting'
Start-ScheduledTask 'Prism Rainmeter'; Start-Sleep 6
& $RM !RefreshApp; Start-Sleep 4
& $RM !ActivateConfig 'Prism\Home' 'Halo.ini'; Start-Sleep 2
& $RM !SetWindowPosition '50%' '30%' '50%' '50%' 'Prism\Home'
& $RM !ZPos '-2' 'Prism\Home'
Start-ScheduledTask 'Prism Palette'

Write-Host "`nDone. Halo is on your desktop (press Win+D to see it)." -ForegroundColor Green
Write-Host 'Right-click it for Next style / Gallery. More in README.md.'
Read-Host 'Press Enter to close'
