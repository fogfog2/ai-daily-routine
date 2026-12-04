param(
    [Parameter(Mandatory)][string]$OutputDirectory,
    [System.Collections.IDictionary]$Lines = [ordered]@{
        '01_paths.wav' = '두 갈래로 나뉜 입력은 어디에서 만날까요?'
        '02_cell.wav' = '음의 잔차를 더해 삼 점 영삼이 남습니다.'
    }
)
$ErrorActionPreference = 'Stop'
$folder = (New-Item -ItemType Directory -Force -Path $OutputDirectory).FullName
$voice = New-Object -ComObject SAPI.SpVoice
$korean = @($voice.GetVoices() | Where-Object { $_.GetDescription() -like '*Heami*' })
if (!$korean) { throw 'Microsoft Heami Desktop (Korean) is required.' }
$voice.Voice = $korean[0]
$voice.Rate = 2
foreach ($line in $lines.GetEnumerator()) {
    $stream = New-Object -ComObject SAPI.SpFileStream
    $stream.Open((Join-Path $folder $line.Key), 3)
    try {
        $voice.AudioOutputStream = $stream
        [void]$voice.Speak($line.Value)
    } finally {
        $stream.Close()
    }
}
