# Reproduce and audit

The publication branch main and advanced-harness both present 3.0 at release. The [external artifacts](external-evidence.md) can be checked without running a model. The previous release stays on harness-engineering at 8d59d6a, also tagged slotproof-v2.1-candidate. The V1 evidence remains in evidence/. The [development measurements](../trials/advanced/scores.md) use a [frozen host](../lab/frozen.json). The [external handoff](external.md) keeps answers with the evaluator.

The repository preserves V1 on legacy-v1 and its original tag. The original bundle utility in tools/bundle.py describes the older delivery layout where main pointed at V1. Use the [publication checks](external-evidence.md) for this tree. The sections about the old bundles below apply only to their respective historical checkouts.

## Run the current product and development study

For the tour, extract the ZIP and open index.html in Chrome or Edge. For new inference, follow [installation](../README.md) in the extracted directory. For historical runs use a full clone instead, with `git clone https://github.com/rafaelqas/slotproof.git SlotProof` and `Set-Location SlotProof` before installation. The scripts require Windows x64, PowerShell 7, Git, Node.js 24.17, uv, curl.exe and Chrome. For Edge set `$env:BROWSER_CHANNEL='msedge'`. Use the same CPU runtime and Python 3.12.10 to compare with the archived matched runs. The stage command needs a local NTFS volume, junctions and a hard link to the verified model.

```powershell
node run.mjs examples/studio.txt runs/tour/studio
node tools/walkthrough.mjs runs/tour
node lab/journal.mjs runs/tour
.venv/Scripts/python -X utf8 tools/verify.py runs/tour
# Optional full development replication in a fresh directory
./lab/reproduce.ps1 -Name independentcopy
```

The full script stages snapshots from Git. It runs each model host as a separate process, reads the calendar downloads in a separate Python process and writes new tables under runs/independentcopy. The 28-message historical baselines are checked from the shipped receipts. For fresh historical 28-message predictions use b3433f0, 70c8df3 and 8d59d6a as in the earlier protocols below. The script rejects changes to the paired hardware and runtime controls. The demo driver checks an observed outcome. It never supplies a missing answer if the local run differs.

For a complete rollback use `git worktree add --detach ../SlotProof21 slotproof-v2.1-candidate` in the bundle clone. The remaining 2.0 and 2.1 instructions below describe the respective archived versions. Run them in those checkouts with their original scripts, which expect those versions' UI and receipts.

The earlier 28-notice fixture had a Windows CRLF lock file when it was graded. Git distributes that fixture with LF. The [original lock bytes](../trials/advanced/sealed/original-lock.json) travel with the new evidence. The verifier checks their exact digest and compares them with the historical fixture allowing only line-ending conversion. External commitments always use exact bytes.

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

## Archived 2.1 demo

```powershell
node run.mjs examples/studio.txt runs/tour/studio
node tools/walkthrough.mjs runs/tour
.venv/Scripts/python -X utf8 tools/verify.py runs/tour
```

This is the new demo with no typed correction. For historical tests and the old walkthrough use the approved checkout. The driver fails if the observed scenario changes. It never fills in a missing answer to make a run pass. Use separate directories to keep the measurements and illustrated evidence intact.
