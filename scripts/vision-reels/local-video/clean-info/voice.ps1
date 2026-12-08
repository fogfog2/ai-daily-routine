param(
    [Parameter(Mandatory)][string]$OutputDirectory,
    [System.Collections.IDictionary]$Lines = [ordered]@{
        '01_paths.wav' = '두 갈래로 나뉜 입력은 어디에서 만날까요?'
        '02_cell.wav' = '음의 잔차를 더해 삼 점 영삼이 남습니다.'
    },
    [string]$Model = $env:SUPERTONIC_MODEL_DIR,
    [string]$Python = 'python',
    [string]$FFmpeg = 'ffmpeg'
)
$ErrorActionPreference = 'Stop'
if (!$Model) { throw 'Supply -Model or set SUPERTONIC_MODEL_DIR to the Supertonic 3 model directory.' }
$manifest = New-TemporaryFile
try {
    [IO.File]::WriteAllText($manifest.FullName, ($Lines | ConvertTo-Json))
    & $Python "$PSScriptRoot/../../voice.py" --clips-json $manifest.FullName --ffmpeg $FFmpeg $Model $OutputDirectory
    if ($LASTEXITCODE -ne 0) { throw "Korean narration synthesis failed (exit $LASTEXITCODE)." }
} finally {
    Remove-Item -LiteralPath $manifest.FullName
}
