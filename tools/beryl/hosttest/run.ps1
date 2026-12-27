param($Secs,$Probe)
$made=$false; $e=New-Object System.Threading.EventWaitHandle($false,[System.Threading.EventResetMode]::ManualReset,'Global\Dawngate L2G',[ref]$made)
node "$PSScriptRoot\run.js" $Secs $Probe
$e.Dispose()
