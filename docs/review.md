> **Archived V1 report.** Use the approved b3433f0 checkout for the commands on this page. See [current measurements](measurement.md) and the [current audit guide](reproduce.md).

# Independent technical review

## Verify without weights

The included desk and illustrated walkthrough open locally. Use Python 3.12 and uv from the repository root for a separate parser check. No inference runtime or download of model weights is needed for this check.

```powershell
uv venv --python 3.12 .venv
uv pip sync --python .venv/Scripts/python.exe requirements.txt
.venv/Scripts/python -X utf8 tools/verify.py
.venv/Scripts/python -X utf8 tools/evaluate.py
.venv/Scripts/python -m unittest discover test
npm test
```

Skip the environment creation command if .venv already exists. The upstream mutation test skips if the Harness or venv is absent. Full setup enables all ten Node and five Python tests. The verifier uses hashlib, csv and icalendar and imports no application code. It checks output and input snapshots and the local skill code against receipts, then checks the actual exported calendar and CSV against the journal and fixed fixture. Receipts are evidence of consistency, not signed proof of execution. Independently inspect the launch code and repeat the run.

## Repeat the real flow

Follow [setup](../README.md#run-local-spark-on-windows-x64). Use a clean checkout or unzip the release. Keep paths short on Windows. Pick unused run directories. Chrome is needed only for automated UI testing. For Edge set `$env:BROWSER_CHANNEL='msedge'`.

```powershell
node run.mjs examples/studio.txt runs/check/studio
node run.mjs examples/studio.txt runs/check/repeat
node run.mjs examples/holdout.txt runs/check/holdout
node run.mjs examples/oficinas.txt runs/check/oficinas
node run.mjs examples/oficinas.txt runs/check/oficinas-repeat
npm test
.venv/Scripts/python -m unittest discover test
node tools/walkthrough.mjs runs/check
node tools/compare.mjs runs/check evidence/before
.venv/Scripts/python -X utf8 tools/verify.py runs/check
.venv/Scripts/python -X utf8 tools/evaluate.py runs/check
```

The walkthrough drives the desk in an offline browser, downloads real exports, restores decisions, checks narrow-screen overflow, and renders the input and readback panels from disk. It assumes the documented omissions and tags. If predictions differ, preserve the new run and inspect the variance before changing the script. The default argument points to evidence and regenerates screenshots and exports there. Always pass a separate folder for an audit. The script never starts inference on behalf of the reviewer.

| Location | What to inspect |
|---|---|
| examples | Source fixtures, independently specified expectations and pre-run rules in docs/protocol.md |
| run.mjs, skill | Pinned gateway, credential handling, authorization, preparation, receipt hashes, validation |
| evidence/{studio,repeat,holdout,oficinas,oficinas-repeat}/source.txt | Normalized UTF-8 input, source line numbers in agenda.json |
| evidence/before | Two archival Portuguese controls with the earlier matching logic |
| trace.json, server.log | One raw response per paragraph, chat IDs, token accounting and runtime timings |
| run.json | Hardware, hashes, startup arguments, upstream read and write receipts with paths shortened, checks |
| desk.html, logic.js | Intermediate assets tracked by the delivery receipt. Open review.html for the actual app |
| agenda.json, review.csv, review.html | Private review material, prior to any decisions |
| evidence/exports | Scripted decisions, approved calendar and CSV plus independent verification |
| evidence/images | Six sequential images with HTML sources for two data panels, plus two alias comparison captures |

## Failure drills

1. Use a new run folder, then target it again. The host refuses to overwrite it.
2. Inspect the mutation test in test/evidence.test.mjs. It changes a temporary source during write authorization. The upstream executor compares the prepared snapshot with a second read and aborts before model access.
3. In a private duplicate of evidence, edit one byte in studio/review.csv, then pass that folder to tools/verify.py. Expect a receipt mismatch. Do not edit the reference files.
4. In the desk leave the moved room blank, then supply it without a note. Approval remains disabled in both cases. A reopened obsolete claim revokes the affected approvals.
5. If startup fails, inspect server.log in the failed directory, check the model SHA and run the CPU binary with `--verbose --list-devices`. A CPU backend and zero GPU devices is expected for that binary. If the browser shows source code, extract the archive and open the file locally.

## Data and dependencies

Synthetic notices, hand-specified targets authored with Codex, no third-party user records or images. Screenshots come from this project. Project license [Apache-2.0](../LICENSE). Upstream assets are fetched separately and retain their own licenses. No model or runtime binary is redistributed.

* [SparkACEHarness v0.1.0](https://github.com/XHToken/spark-ace-harness/tree/241b2d51e9c5c8c6a12287e90ab6e1eddf0f18a6) and [Spark weights](https://huggingface.co/XHToken/Spark-X2.6-1.7B-GGUF/blob/547ea7e236a6021ff027eab8e393f1bc38b6de81/LICENSE), Apache-2.0. Only the unchanged core gateway, structured runtime and delivery checks are loaded. The web workbench is unnecessary.
* [llama.cpp](https://github.com/ggml-org/llama.cpp/tree/b13704), MIT, official Windows CPU archive. [fflate](https://www.npmjs.com/package/fflate) provides the archive dependency imported by the upstream checker. [jsonschema](https://pypi.org/project/jsonschema/) validates parameters and generated data.
* [Playwright Core](https://www.npmjs.com/package/playwright-core) drives an installed browser. [icalendar](https://pypi.org/project/icalendar/) parses the result independently. Exact resolved packages are in package-lock.json and requirements.txt. No external generative service runs in the app.
