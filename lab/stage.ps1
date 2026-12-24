# Local-only checkout for matching controls. Never stage fixtures or labels with the host.
param([Parameter(Mandatory)][string]$Revision, [Parameter(Mandatory)][ValidatePattern('^[a-z0-9_-]+$')][string]$Name)
$ErrorActionPreference = 'Stop'
$root=Split-Path $PSScriptRoot -Parent
Set-Location $root
$stage=Join-Path $root ".local/stage-$Name"
if (Test-Path $stage) {throw 'Choose a new stage name.'}
$commit=git rev-parse --verify --end-of-options "$Revision^{commit}"
if ($LASTEXITCODE) {throw 'Stage requires the project Git history.'}
git archive --format=zip -o "$stage.zip" $commit -- run.mjs ui skill package.json
if ($LASTEXITCODE) {throw 'Could not export the host.'}
Expand-Archive -LiteralPath "$stage.zip" -DestinationPath $stage
foreach($d in @('node_modules','.venv','.local/cpu','.local/harness')){
    $dest=Join-Path $stage $d
    New-Item -ItemType Directory -Path (Split-Path $dest -Parent) -Force | Out-Null
    New-Item -ItemType Junction -Path $dest -Target (Join-Path $root $d) | Out-Null
}
$gguf='.local/Spark-X2.6-1.7B-Q4_K_M.gguf'
New-Item -ItemType HardLink -Path (Join-Path $stage $gguf) -Target (Join-Path $root $gguf) | Out-Null
Write-Host "Staged $commit in .local/stage-$Name"
