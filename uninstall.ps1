<#
  Prism uninstaller - double-click uninstall.cmd.
  Closes the widgets, removes the login tasks and the link in Rainmeter's skins folder.
  Add -RemoveFiles to also delete .venv, fonts and generated files. Rainmeter itself stays installed.
#>
param([switch]$RemoveFiles)
$ErrorActionPreference = 'Continue'
$Root = $PSScriptRoot
$RM = 'C:\Program Files\Rainmeter\Rainmeter.exe'

Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" | Where-Object CommandLine -match 'palette\.py' |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
if (Get-Process Rainmeter -ErrorAction SilentlyContinue) {
    & $RM !DeactivateConfigGroup Prism; Start-Sleep 2
}
Unregister-ScheduledTask -TaskName 'Prism Palette' -Confirm:$false -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName 'Prism Rainmeter' -Confirm:$false -ErrorAction SilentlyContinue

$ini = "$env:APPDATA\Rainmeter\Rainmeter.ini"
$skins = "$([Environment]::GetFolderPath('MyDocuments'))\Rainmeter\Skins"
if (Test-Path $ini) {
    $m = Select-String $ini -Pattern '^SkinPath=(.+)$' -Encoding Unicode -ErrorAction SilentlyContinue
    if (-not $m) { $m = Select-String $ini -Pattern '^SkinPath=(.+)$' }
    if ($m) { $skins = $m.Matches[0].Groups[1].Value.TrimEnd('\') }
}
$link = Join-Path $skins 'Prism'
if ((Test-Path $link) -and (Get-Item $link -Force).LinkType -eq 'Junction') { Remove-Item $link -Force }

if ($RemoveFiles) {
    Remove-Item "$Root\.venv", "$Root\Prism\@Resources\Fonts", "$Root\Prism\Gallery", "$Root\Prism\Side", "$Root\Prism\More" -Recurse -Force -ErrorAction SilentlyContinue
}
Write-Host 'Prism removed. (Rainmeter is still installed; the DPI setting for Rainmeter is left as it is.)'
Write-Host 'To undo the DPI setting: right-click Rainmeter.exe > Properties > Compatibility > Change high DPI settings.'
Read-Host 'Press Enter to close'
