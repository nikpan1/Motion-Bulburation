param(
  [string]$BuildDirectory = '',
  [string[]]$Documents = @('overview','abstracts','introduction','literature-review','problem-statement','architecture','evaluation','diagrams','references','thesis')
)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../../..')).Path
$packageName = (Split-Path (Split-Path $PSScriptRoot -Parent) -Leaf) + '-pl'
if (-not $BuildDirectory) { $BuildDirectory = Join-Path $projectRoot "build/$packageName" }
New-Item -ItemType Directory -Force $BuildDirectory | Out-Null
$env:MIKTEX_USERCONFIG = Join-Path $projectRoot 'build/new-concept-detailed/miktex/config'
$env:MIKTEX_USERDATA = Join-Path $projectRoot 'build/new-concept-detailed/miktex/data'
Push-Location $PSScriptRoot
try {
  foreach ($name in $Documents) {
    for ($pass = 1; $pass -le 3; $pass++) {
      $compilerOutput = & pdflatex '--disable-installer' '--interaction=nonstopmode' '--halt-on-error' "--output-directory=$BuildDirectory" "$name.tex" 2>&1
      $compilerOutput | Set-Content -Encoding utf8 (Join-Path $BuildDirectory "$name-pass$pass.txt")
      if ($LASTEXITCODE -ne 0) { throw "LaTeX failed: $name, pass $pass. See $BuildDirectory." }
    }
    Copy-Item -LiteralPath (Join-Path $BuildDirectory "$name.pdf") -Destination (Join-Path $PSScriptRoot "$name.pdf") -Force
    Write-Output "Wygenerowano $name.pdf"
  }
} finally { Pop-Location }
