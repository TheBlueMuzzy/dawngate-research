# One double-click restart for Beryl and Branson (Restart Beryl.cmd runs this): closes the Beryl copy's game and launcher,
# puts in the newest launcher and mod, starts the launcher. The normal Dawngate folder is never touched.
$ErrorActionPreference = 'Stop'
$dev = if (Test-Path 'B:\Dawngate\Beryl-Dev\game') { 'B:\Dawngate\Beryl-Dev' } else { 'C:\Games\Beryl-Dev' }   # the PC, the laptop
$game = "$dev\game"

Write-Host 'Closing the Beryl and Branson game and launcher...'
function Get-Ours { Get-Process Start-Client, Dawngate -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$game\*" } }
Get-Ours | Stop-Process -Force -Confirm:$false
for ($i = 0; $i -lt 40 -and (Get-Ours); $i++) { Start-Sleep -Milliseconds 250 }
if (Get-Ours) { throw 'The old one did not close. Close it by the clock, then try again.' }

$other = Get-Process Start-Client -ErrorAction SilentlyContinue
if ($other) { throw 'Your normal Dawngate launcher is open. Quit it by the clock, then try again.' }

Write-Host 'Putting in the newest version...'
Copy-Item "$dev\build\start-client.exe" "$game\Start-Client.exe" -Force
foreach ($who in 'beryl', 'branson') {
    $from = "$PSScriptRoot\..\$who\mod\$who"
    $to = "$game\mods\$who"
    New-Item -ItemType Directory -Force "$to\art", "$to\scripts" | Out-Null
    Copy-Item "$from\mod.json" "$to\mod.json" -Force
    Remove-Item "$to\scripts\*.lua" -Force -Confirm:$false -ErrorAction SilentlyContinue   # one that was taken out must not stay
    Copy-Item "$from\scripts\*.lua" "$to\scripts\" -Force
    Copy-Item "$from\art\*.json", "$from\art\*.png", "$from\art\*.mesh" "$to\art\" -Force
    # the live file must be this same version, or it would put older numbers into the new match
    & node "$PSScriptRoot\live.js" "$from\scripts" "$PSScriptRoot\..\$who\live.lua"
    if ($LASTEXITCODE -ne 0) { throw 'The live file was not made.' }
}

# W and R: the launcher writes them here and the match reads it 20 times a second (heldkeys_direct.go; test_lua in Start-Server.ini)
Set-Content "$game\keys.lua" '' -Encoding ascii

Write-Host 'Starting the launcher...'
Start-Process "$game\Start-Client.exe" -WorkingDirectory $game
