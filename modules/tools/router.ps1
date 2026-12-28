param([string]$in, [string]$out, [int]$seed = 0, [double]$secs = 50)
Add-Type -TypeDefinition (Get-Content -Raw "$PSScriptRoot\router.cs") -ReferencedAssemblies System.Core
exit [Router]::Run($in, $out, $seed, $secs)
