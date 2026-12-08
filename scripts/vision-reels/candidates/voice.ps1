param(
    [Parameter(Mandatory)][string]$OutputDirectory,
    [string]$Model = $env:SUPERTONIC_MODEL_DIR,
    [string[]]$Episodes,
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
if (!$Model) { throw 'Supply -Model or set SUPERTONIC_MODEL_DIR to the Supertonic 3 model directory.' }
if (!$Episodes) {
    $scripts = Get-Content "$PSScriptRoot/narration-ko.json" -Raw -Encoding UTF8 | ConvertFrom-Json
    $Episodes = $scripts.PSObject.Properties.Name
}
& $Python "$PSScriptRoot/../voice.py" --preview $Model $OutputDirectory @Episodes
if ($LASTEXITCODE -ne 0) { throw "Preview synthesis failed (exit $LASTEXITCODE)." }
