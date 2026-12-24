# Resume an interrupted first fetch without resetting an existing checkout.
function Initialize-SlotHarness {
    param(
        [Parameter(Mandatory)][string]$Directory,
        [Parameter(Mandatory)][string]$Commit,
        [Parameter(Mandatory)][string]$Repository
    )
    if (!(Test-Path -LiteralPath $Directory)) {
        git init -q $Directory
        if ($LASTEXITCODE) { throw 'Harness initialization failed' }
    }
    if (!(Test-Path -LiteralPath (Join-Path $Directory '.git'))) {
        throw 'Expected a Harness Git checkout'
    }
    $head = git -C $Directory rev-parse --verify --quiet HEAD
    if (!$LASTEXITCODE) {
        if ($head -ne $Commit) { throw 'Harness version mismatch' }
        return
    }
    # Only an empty, unborn repository is safe to resume.
    $refs = git -C $Directory for-each-ref '--format=%(refname)'
    if ($LASTEXITCODE -or $refs) { throw 'Unexpected Harness references' }
    $pending = git -C $Directory status --porcelain --ignored
    if ($LASTEXITCODE -or $pending) { throw 'Harness directory is not empty' }
    git -C $Directory fetch --depth 1 $Repository $Commit
    if ($LASTEXITCODE) { throw 'Harness fetch failed. Rerun setup to retry.' }
    git -C $Directory checkout -q --detach $Commit
    if ($LASTEXITCODE -or (git -C $Directory rev-parse HEAD) -ne $Commit) {
        throw 'Harness checkout failed'
    }
}
