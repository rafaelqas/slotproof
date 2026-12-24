param([switch]$DownloadModel, [string]$CachedModel)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Test-SlotDigest($File, $Expected) {
    if ((Get-FileHash -LiteralPath $File).Hash -ne $Expected) {throw "Checksum mismatch: $File"}
}
function Invoke-SlotFetch($Uri, $File, $Digest) {
    if (!(Test-Path -LiteralPath $File)) {
        curl.exe -fLsS --retry 3 -o "$File.part" $Uri
        if ($LASTEXITCODE) {throw "Download failed: $Uri"}
        Test-SlotDigest "$File.part" $Digest
        Move-Item -LiteralPath "$File.part" -Destination $File
    }
    Test-SlotDigest $File $Digest
}
$revision = '547ea7e236a6021ff027eab8e393f1bc38b6de81'
$name = 'Spark-X2.6-1.7B-Q4_K_M.gguf'
$model = ".local/$name"
$digest = '7abd9859c10924be3c583945456fa9b25d0569484876105a7b7376f7938fffb7'
New-Item -ItemType Directory -Force .local | Out-Null
if (!(Test-Path $model)) {
    $hub = if ($env:HF_HUB_CACHE) {$env:HF_HUB_CACHE} elseif ($env:HF_HOME) {"$env:HF_HOME/hub"} else {"$HOME/.cache/huggingface/hub"}
    $cached = "$hub/models--XHToken--Spark-X2.6-1.7B-GGUF/blobs/$digest"
    if (!$CachedModel -and (Test-Path $cached)) {$CachedModel = $cached}
    Write-Host "Official Spark-X2.6-1.7B Q4_K_M, 1,768,720,512 bytes. Free bytes:" (Get-PSDrive (Get-Location).Drive.Name).Free
    if ((Get-PSDrive (Get-Location).Drive.Name).Free -lt 2200000000) {throw 'Free 2.2 GB on the project drive first.'}
    if ($CachedModel) {
        Test-SlotDigest $CachedModel $digest
        Copy-Item -LiteralPath $CachedModel -Destination $model
    } elseif (!$DownloadModel) {
        throw 'Supply -CachedModel <path> or rerun with -DownloadModel to approve the weight download.'
    } else {
        Invoke-SlotFetch "https://huggingface.co/XHToken/Spark-X2.6-1.7B-GGUF/resolve/$revision/$name" $model $digest
    }
}
Test-SlotDigest $model $digest
$commit = '241b2d51e9c5c8c6a12287e90ab6e1eddf0f18a6'
if (!(Test-Path .local/harness)) {
    git init -q .local/harness
    git -C .local/harness fetch --depth 1 https://github.com/XHToken/spark-ace-harness.git $commit
    if ($LASTEXITCODE) {throw 'Harness fetch failed'}
    git -C .local/harness checkout -q --detach FETCH_HEAD
}
if ((git -C .local/harness rev-parse HEAD) -ne $commit) {throw 'Harness version mismatch'}
$zip = 'llama-b13704-bin-win-cpu-x64.zip'
Invoke-SlotFetch "https://github.com/ggml-org/llama.cpp/releases/download/b13704/$zip" ".local/$zip" '91751962adc1cdb3ec0d0bdf4e9daee210e28072ce4cc67722fb165a2374256b'
if (!(Test-Path .local/cpu/llama-server.exe)) {Expand-Archive ".local/$zip" .local/cpu}
npm.cmd ci --ignore-scripts --no-audit --no-fund
if ($LASTEXITCODE) {throw 'npm ci failed'}
if (!(Test-Path .venv/Scripts/python.exe)) {uv venv --python 3.12 .venv}
if ($LASTEXITCODE) {throw 'venv creation failed'}
uv pip sync --python .venv/Scripts/python.exe requirements.txt
if ($LASTEXITCODE) {throw 'Dependency installation failed'}
Write-Host 'Ready. Run node run.mjs examples/studio.txt'
