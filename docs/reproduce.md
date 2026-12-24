# Reproduce and audit

The V1 evidence remains in evidence/. The new product demo and comparisons live under trials/. The branch harness-engineering preserves the original main branch. Use the review bundle for historical comparisons, or obtain the full Git history. Version numbers in the tables refer to the source snapshots, not to a service running on another machine.

## Inspect recorded files without new inference

From the root in PowerShell 7, with Git, uv, Python 3.12 and Node 24.17 available, run the following. Skip environment creation if it exists. No model is needed for these checks.

```powershell
uv venv --python 3.12 .venv
uv pip sync --python .venv/Scripts/python.exe requirements.txt
.venv/Scripts/python -X utf8 lab/check.py
.venv/Scripts/python -X utf8 lab/verify_release.py
.venv/Scripts/python -X utf8 tools/verify.py
.venv/Scripts/python -X utf8 tools/verify.py trials/demo
.venv/Scripts/python -X utf8 tools/verify.py trials/maintenance
./test/setup.ps1
.venv/Scripts/python -X utf8 -m unittest discover test
npm test
```

The live Harness input-mutation test skips until the full runtime is installed. The release verifier checks the archived V1 and V2 projects against their original skill digests. It also checks the current skill, embedded UI, live control, slot values, decision logs, CSV and ICS files. The receipts establish byte consistency. They are not signatures or proof of who ran the code.

## Reproduce the V2.0 matched controls

Start with [installation](../README.md). Use a fresh folder for outputs. If starting from the Git bundle, clone the enhanced branch with `git clone SlotProof-v2.1.bundle SlotProof`. The staging script exports four tracked paths for each host and shares the checked local runtime through NTFS links. Use new stage names if already present. No inputs or keys ship inside a staged host.

```powershell
./lab/stage.ps1 -Revision b3433f0 -Name ref
./lab/stage.ps1 -Revision 7555a87 -Name current
node .local/stage-ref/run.mjs lab/sealed/input.txt runs/review/base
node .local/stage-current/run.mjs lab/sealed/input.txt runs/review/choice
.venv/Scripts/python -X utf8 lab/measure.py sealed runs/review base choice
node lab/calendar.mjs sealed runs/review base choice
.venv/Scripts/python -X utf8 lab/readback.py sealed runs/review base choice
.venv/Scripts/python -X utf8 lab/field_report.py runs/review
.venv/Scripts/python -X utf8 lab/check.py runs/review
```

The browser test needs installed Chrome, or set `$env:BROWSER_CHANNEL='msedge'`. It records all initial holds and approvals, tries only the predeclared IDs without typing any fields, and downloads the resulting file. It does not determine correctness. A separate Python reader compares the actual iCalendar bytes with expected entries. The scorer checks the key and source hashes, model, revision, CPU, OS, runtime hashes, sampler, context, settings and node/python versions across arms. Only the ephemeral port may change. Replaying this published bank is a replication, never another unseen test.

After scoring, optionally run `node lab/calendar.mjs sealed runs/review --scripted-review choice` to replay three known edits in a separate assisted folder. The recorded handoff is checked by lab/verify_release.py. Keep this exercise out of the extraction metrics.

To reproduce the ablation, stage b3433f0 as base, 532efa6 as roles, bbb9d03 as targeted and 99f2d3b as choice. Use lab/diagnostic.txt and a different output parent, then run `lab/measure.py diagnostic PARENT base roles targeted choice` with the venv Python. The final snapshot 7555a87 additionally checks restored journal state. No inference code differs from 99f2d3b. An untouched baseline can also be opened in a new folder with `git worktree add --detach ../SlotProof-v1 b3433f0`.

## Reproduce the 2.1 regression checks and live control

The [integrity report](integrity.md) explains why these results are separate from the earlier measurements. Use a clone with history and a completed setup. Chrome or Edge is required for the browser steps. Run the following from the repository root. Each host needs its own unused stage name and each inference requires a new output folder.

```powershell
./lab/stage.ps1 -Revision 6a1ea35 -Name full
./lab/stage.ps1 -Revision 6a1ea35 -Name single
.venv/Scripts/python -X utf8 lab/ablate.py single
node .local/stage-full/run.mjs examples/studio.txt runs/check/studio
node .local/stage-full/run.mjs examples/oficinas.txt runs/check/oficinas
node .local/stage-full/run.mjs examples/oficinas.txt runs/check/oficinas-repeat
node .local/stage-full/run.mjs examples/studio.txt runs/check/repeat
node .local/stage-full/run.mjs examples/holdout.txt runs/check/holdout
node .local/stage-full/run.mjs lab/sealed/input.txt runs/check/choice
node .local/stage-single/run.mjs lab/sealed/input.txt runs/check/single
node tools/walkthrough.mjs runs/check
node lab/journal.mjs trials/demo --reproduce
node lab/journal.mjs runs/check --record
node tools/compare.mjs runs/check evidence/before
node lab/calendar.mjs sealed runs/check choice single
.venv/Scripts/python -X utf8 lab/check.py runs/check
.venv/Scripts/python -X utf8 tools/verify.py runs/check
.venv/Scripts/python -X utf8 tools/evaluate.py runs/check
.venv/Scripts/python -X utf8 lab/integrity.py runs/check
```

With setup complete, use `npm run test:journal` for a quick offline browser regression on the shipped examples. The archived desk intentionally fails both journal scenarios. The reproduction test expects those failures. The corrected desk must preserve other approvals, reject an inconsistent import and restore the saved journal. The verification script expects the same raw decisions on this hardware and fails explicitly if they differ. To inspect the release bundle from the new clone, run `.venv/Scripts/python -X utf8 tools/bundle.py ../SlotProof-v2.1.bundle`. It tests a default clone in a temporary directory.

## Run the product demo

```powershell
node run.mjs examples/studio.txt runs/tour/studio
node tools/walkthrough.mjs runs/tour
.venv/Scripts/python -X utf8 tools/verify.py runs/tour
```

This is the new demo with no typed correction. For historical tests and the old walkthrough use the approved checkout. The driver fails if the observed scenario changes. It never fills in a missing answer to make a run pass. Use separate directories to keep the measurements and illustrated evidence intact.
