# Audit the independent run without a model

The public record contains the operator's frozen artifacts and the [reported outcomes](independent.md). The two desks open locally after extraction. They contain the source paragraphs and proposed fields, including mistakes. The calendar downloads from the studio walkthrough belong to a different, scripted demonstration.

| Evidence | 2.1 | 3.0 |
|---|---|---|
| Product revision | `8d59d6a` | `440c3f2` |
| Prediction manifest | [lock](../trials/external/v21/prediction-lock.json) | [lock](../trials/external/v3/prediction-lock.json) |
| Prompt, raw JSON, follow-ups and usage | [trace](../trials/external/v21/trace.json) | [trace](../trials/external/v3/trace.json) |
| Harness operations and receipts | [run](../trials/external/v21/run.json) | [run](../trials/external/v3/run.json) |
| Server output | [log](../trials/external/v21/server.log) | [log](../trials/external/v3/server.log) |
| Proposed rows | [JSON](../trials/external/v21/agenda.json) | [JSON](../trials/external/v3/agenda.json) |
| Approval state before any decision | [initial](../trials/external/v21/initial.json) | [initial](../trials/external/v3/initial.json) |
| Review desk | [open locally](../trials/external/v21/review.html) | [open locally](../trials/external/v3/review.html) |

[Shared input](../trials/external/input.txt) · [Run order and hashes](../trials/external/plan.json) · [Commitments](../trials/external/manifest.json) · [File checksums](../trials/external/SHA256SUMS.txt)

## Public verification

From the extracted project root with Python 3.12 and PowerShell 7, check the artifacts without starting a model or reading a key. The first loop checks the public evidence including the supplementary initial browser captures and runtime summaries. Each prediction lock covers nine files. The public folder omits workstation paths from the driver's console output by excluding those extra streams. It preserves the nine bound files byte for byte. The original operator ZIP hashes in the manifest identify the separate deliveries to the evaluator.

```powershell
$dir = 'trials/external'
foreach ($line in Get-Content "$dir/SHA256SUMS.txt") {
    $hash,$file = $line -split '  ',2
    if ((Get-FileHash -LiteralPath "$dir/$file").Hash -ne $hash) { throw $file }
}
$proof = Get-Content -Raw "$dir/manifest.json" | ConvertFrom-Json
foreach ($v in 'v21','v3') {
    $file = "$dir/$v/prediction-lock.json"
    if ((Get-FileHash $file).Hash -ne $proof.blindRuns.$v.predictionLockSHA256) { throw $file }
    $lock = Get-Content -Raw $file | ConvertFrom-Json
    foreach ($row in $lock.outputs.psobject.Properties) {
        if ((Get-FileHash "$dir/$v/$($row.Name)").Hash -ne $row.Value) { throw $row.Name }
    }
    if ($lock.outputs.'source.txt' -ne $proof.inputSHA256) { throw 'Input mismatch' }
}
foreach ($row in $proof.frozen.files.psobject.Properties) {
    if ((Get-FileHash $row.Name).Hash -ne $row.Value) { throw $row.Name }
}
python -B -X utf8 lab/check.py trials/external
if ($LASTEXITCODE) { throw 'Receipt or trace mismatch' }
```

For an independent Git check use a full clone. Run `git diff --exit-code 440c3f2 HEAD -- run.mjs package.json skill ui`. The application should be byte-identical. For the previous host inspect the Git objects at 8d59d6a. The original [protocol](external.md), [grading functions](../lab/assessment.py) and [calendar readback](../lab/readback.py) document the method.

The blind inputs supplied to the operator were synthetic. The [development answer files](../lab/advanced.md) are unrelated to the external grade. The historical private delivery ZIPs are not needed for any public verification command.

## Historical snapshot selection

The original [blind driver](../lab/blind.py) expects only the 3.0 manifest. The [historical adapter](../trials/external/blind_v21.py) verifies the delivery checkout and obtains nine 2.1 hashes directly from Git. It substitutes only the Python process's snapshot selector. The application, prediction checks, scoring functions and approval logic stay unchanged. The 3.0 operator ran the original driver directly. The operator captured initial state from separate offline copies after sealing, using an empty list of approvals.

The historical adapter requires the exact **pre-publication** delivery HEAD `b26264c659667d290946ddbcd7650d2d391d112c`. In a full clone, create a separate checkout with `git worktree add --detach ../grading-host b26264c`. Keep the absolute paths to the public evidence in the publication checkout. Run the following from there with Python 3.12.

```powershell
$evidence = (Resolve-Path trials/external).Path
Push-Location ../grading-host
try {
    python -I -B -X utf8 "$evidence/blind_v21.py" verify "$evidence/v21" c2b28bf10f33f597fc8af80b6ed9b89d5cb30c9e33e3a6fa2ae1f4f9fc19038c
    if ($LASTEXITCODE) { throw 'Historical verification failed' }
} finally { Pop-Location }
```

## Evaluator-only reproduction

Use unmodified working copies of the predictions. From the grading checkout with dependencies installed, follow [the evaluator procedure](external.md) for 3.0. For 2.1 use the historical adapter's grade command with the same arguments. Use the original bank and document the timing limitation on the wrapper digest. Neither invocation needs inference. Never put private answers into the application stage.

The public package excludes the private key, calendar selection, wrapper, per-row grades, evaluator calendar outputs and full audit report. The initial browser snapshots contain no grading decisions. The reported scores cannot be independently recalculated from predictions alone. The instructions above verify what the operator delivered.
