$ErrorActionPreference = 'Stop'
$projectDirectory = Split-Path -Parent $PSScriptRoot
$pythonExecutable = Join-Path $projectDirectory '.venv-video\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonExecutable)) {
    throw 'Brak .venv-video. Wykonaj instalację opisaną w video_poc/README.md.'
}
Push-Location $PSScriptRoot
try {
    & $pythonExecutable -m video_poc.app @args
} finally {
    Pop-Location
}
