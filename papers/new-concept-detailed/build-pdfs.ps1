param([string]$BuildDirectory = "")
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
if (-not $BuildDirectory) { $BuildDirectory = Join-Path $projectRoot 'build/new-concept-detailed' }
New-Item -ItemType Directory -Force $BuildDirectory | Out-Null
$env:MIKTEX_USERCONFIG = Join-Path $BuildDirectory 'miktex/config'
$env:MIKTEX_USERDATA = Join-Path $BuildDirectory 'miktex/data'
New-Item -ItemType Directory -Force $env:MIKTEX_USERCONFIG,$env:MIKTEX_USERDATA | Out-Null
Push-Location $PSScriptRoot
try {
  foreach ($name in @('analysis','algorithms','introduction','introduction-references')) {
    for ($pass = 1; $pass -le 3; $pass++) {
      $compilerOutput = & pdflatex '--disable-installer' '--interaction=nonstopmode' '--halt-on-error' "--output-directory=$BuildDirectory" "$name.tex" 2>&1
      $compilerOutput | Set-Content -Encoding utf8 (Join-Path $BuildDirectory "$name-pass$pass.txt")
      if ($LASTEXITCODE -ne 0) { throw "LaTeX failed: $name, pass $pass. See $BuildDirectory." }
    }
    Copy-Item -LiteralPath (Join-Path $BuildDirectory "$name.pdf") -Destination (Join-Path $PSScriptRoot "$name.pdf") -Force
    Write-Output "Compiled $name.pdf"
  }
} finally { Pop-Location }
