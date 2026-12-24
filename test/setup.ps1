# Integration test using a local Git repository. No network or model required.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '../tools/harness.ps1')
$root = Join-Path ([IO.Path]::GetTempPath()) ('slotproof-' + [guid]::NewGuid())
$harness = Join-Path $root 'harness'
$source = Join-Path $root 'offline'
try {
    git init -q $source
    git -C $source -c user.name=Test -c user.email=test@example.invalid commit -qm first --allow-empty
    $commit = git -C $source rev-parse HEAD
    if ($LASTEXITCODE) { throw 'Could not set up local fixture' }
    try {
        Initialize-SlotHarness $harness $commit (Join-Path $root 'missing') 2>$null
        throw 'Expected fetch failure'
    } catch {
        if ($_.Exception.Message -notlike 'Harness fetch failed*') { throw }
    }
    Initialize-SlotHarness $harness $commit $source
    Initialize-SlotHarness $harness $commit (Join-Path $root 'missing')
    if ((git -C $harness rev-parse HEAD) -ne $commit) { throw 'Resume failed' }
    try {
        Initialize-SlotHarness $harness ('0' * 40) $source
        throw 'Replaced existing checkout'
    } catch {
        if ($_.Exception.Message -ne 'Harness version mismatch') { throw }
    }
    $occupied = Join-Path $root 'occupied'
    git init -q $occupied
    'keep' | Set-Content -LiteralPath (Join-Path $occupied 'original.txt')
    try {
        Initialize-SlotHarness $occupied $commit $source
        throw 'Unexpected checkout'
    } catch {
        if ($_.Exception.Message -ne 'Harness directory is not empty') { throw }
    }
    Write-Output 'PASS setup retries interrupted fetch, reuses the pin and protects other checkouts.'
} finally {
    $location = (Resolve-Path -LiteralPath $root).Path
    if ($location -eq [IO.Path]::GetFullPath($root) -and
        (Split-Path -Leaf $location) -match '^slotproof-[a-f0-9-]{36}$') {
        Remove-Item -LiteralPath $location -Recurse -Force
    }
}
