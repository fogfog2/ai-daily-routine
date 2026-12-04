param([Parameter(Mandatory)][string]$OutputDirectory)
$ErrorActionPreference = 'Stop'
$lines = [ordered]@{}
Get-ChildItem (Split-Path $PSScriptRoot) -Filter '*.json' | ForEach-Object {
    $spec = Get-Content -LiteralPath $_.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($spec.scenes -and $spec.scenes[0].animation) {
        foreach ($i in 0, 1) {
            $lines[($spec.id + '-' + $i + '.wav')] = $spec.comparison.options[$i][1]
        }
    }
}
& "$PSScriptRoot/../local-video/clean-info/voice.ps1" $OutputDirectory -Lines $lines
