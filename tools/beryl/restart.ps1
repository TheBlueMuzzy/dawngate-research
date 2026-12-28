# One double-click restart for Beryl (Restart Beryl.cmd runs this): closes the Beryl copy's game and launcher,
# puts in the newest launcher and mod, starts the launcher. The normal Dawngate folder is never touched.
$ErrorActionPreference = 'Stop'
$dev = 'C:\Games\Beryl-Dev'
$game = "$dev\game"

Write-Host 'Closing the Beryl game and launcher...'
function Get-Ours { Get-Process Start-Client, Dawngate -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$game\*" } }
Get-Ours | Stop-Process -Force -Confirm:$false
for ($i = 0; $i -lt 40 -and (Get-Ours); $i++) { Start-Sleep -Milliseconds 250 }
if (Get-Ours) { throw 'The old one did not close. Close it by the clock, then try again.' }

$other = Get-Process Start-Client -ErrorAction SilentlyContinue
if ($other) { throw 'Your normal Dawngate launcher is open. Quit it by the clock, then try again.' }

Write-Host 'Putting in the newest version...'
Copy-Item "$dev\build\start-client.exe" "$game\Start-Client.exe" -Force
Copy-Item "$PSScriptRoot\mod\beryl\mod.json" "$game\mods\beryl\mod.json" -Force
Copy-Item "$PSScriptRoot\mod\beryl\scripts\*.lua" "$game\mods\beryl\scripts\" -Force
New-Item -ItemType Directory -Force "$game\mods\beryl\art" | Out-Null
Copy-Item "$PSScriptRoot\mod\beryl\art\*.json", "$PSScriptRoot\mod\beryl\art\*.png", "$PSScriptRoot\mod\beryl\art\*.mesh" "$game\mods\beryl\art\" -Force
# the live file must be this same version, or it would put older numbers into the new match
& node "$PSScriptRoot\live.js" "$PSScriptRoot\mod\beryl\scripts" "$PSScriptRoot\live.lua"
if ($LASTEXITCODE -ne 0) { throw 'The live file was not made.' }

Write-Host 'Starting the launcher...'
Start-Process "$game\Start-Client.exe" -WorkingDirectory $game
