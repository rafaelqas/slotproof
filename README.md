# SlotProof 3.0

**Turn conflicting workshop notices into a programme you can check.** A volunteer has two posters for Paper Fold. The 09:40 slot clashes with Ink Lab. Local Spark misses the new room on its first reading. SlotProof asks a narrower question, finds Studio B and shows the two announcements together. The coordinator decides which one goes on Saturday’s calendar.

[Download the project](https://github.com/rafaelqas/slotproof/archive/refs/heads/main.zip) · [Illustrated walkthrough](docs/walkthrough.md) · [Independent results](docs/independent.md) · [Verify the files](docs/external-evidence.md)

**Try it without installing a model.** Extract the download and open [index.html](index.html) in Chrome or Edge. Choose **Open review desk** to inspect the seven notices. Every field links back to a source or a recorded change. Only approved sessions enter the printable programme, CSV and calendar.

![The workshop desk compares the moved slot with its source and the earlier announcement](trials/advanced/tour/images/03-recovery.png)

## Harness Engineering · four releases, one local model

**The Spark-X2.6-1.7B weights stayed unchanged.** A room can occur in a message because the workshop just left it. SlotProof learned to ask which room is current, check the answer against the notice and show the coordinator what changed.

| Release | What changed for the coordinator | 18 contrasts | 28 earlier notices |
|---|---|---:|---:|
| 1.0 | Inspect a single reading against source spans and conflict checks | 8/18 | 12/28 |
| 2.0 | Ask Spark focused questions about omissions and reconcile quoted answers | 9/18 | 19/28 |
| 2.1 | Revoke conflicting approvals after edits or resets and improve Portuguese warnings | 9/18 | 19/28 |
| 3.0 | Challenge plausible but stale values, distinguish supplied items from requirements and recover whole time ranges | **17/18** | **28/28** |

These are **development** counts with all eight fields correct before review. The 28-notice bulletin was originally unseen. Once we inspected its errors and used them to refine the workflow, it became development data. Across those two development panels only, the sequence was **20 → 28 → 28 → 45 out of 46**. Cumulative gains were nine and sixteen complete notices respectively. The step from 2.1 to 3.0 added eight and nine. The unchanged scores in 2.1 hide a [review safeguard](docs/integrity.md) that keeps a newly conflicting approval out of the calendar.

**What did the extra questions buy?** A first-pass control kept the field repairs and disabled follow-ups. Against that control, adaptive questioning raised complete rows from 10 to 17 on the 18 notices and from 17 to 28 on the 28 notices. It cost seven and fifteen extra calls respectively. [Compare quality, omissions, false links, calendar exports and runtime](docs/advanced.md#release-comparison).

## Independent validation after the freeze

Gemini graded a separate bulletin after both versions sealed their predictions. All 24 notices counted, including blocked rows.

| Original grading | 2.1 | 3.0 |
|---|---:|---:|
| Intent, title, room, instructor and attendee material correct | 17/24 | 18/24 |
| **All five plus date, start and end correct** | **12/24 (50.0%)** | **16/24 (66.7%)** |
| Exact calendar entries / intended | 3/6 | 4/6 |
| False associations | 3 | 1 |

Four more notices were complete. Eight still needed correction. Material precision and recall both reached 100% on this bulletin, yet an incorrect title remained available for approval. The batch took 11.0% longer and used 24.2% more tokens. Complete notices per minute rose 20.1%, and tokens per complete notice fell 6.8%.

Gemini’s separate sensitivity analysis gave 15/24 and 19/24 across eight fields when alternative schedule and title conventions were applied. See the [primary results, limitations and commitment record](docs/independent.md). A single bulletin cannot establish general performance or human time savings.

## Try the delivered file

Open [index.html](index.html) from the extracted folder to switch between three decisions and follow a six-step review. In [notice 8 of the bilingual sample](trials/advanced/contrast/adaptive/review.html), paper is supplied. See how the packing list changes when the same model checks what visitors should bring. Each field check includes the question, options and original answer.

From the extracted folder open **trials/advanced/tour/studio/review.html** in Chrome or Edge. It is a self-contained review of a recorded local run. It needs no server or model. GitHub's source viewer does not run HTML. The real extraction command below always starts a fresh local model process.

1. Select notice 2, check notice 3, explain the supersession and exclude 2. Ink Lab is now free of the room clash.
2. Inspect the raw Spark response for 3. Check that **Studio B** was recovered from line 6 without typing it. Notice 4 has the same room and date but withdraws Clay Time. Exclude 4 with a reason. Return to 3, record why the move supersedes the earlier notice, then approve. Approve 1 and 6 after checking their highlighted spans.
3. Leave 5 pending until its instructor and end time are verified. Exclude 7 with a reason. Preview **Run sheet** or download **Approved CSV** and **Download calendar**. The exports omit private notes. Check the calendar in a separate test calendar before importing.
4. **Save decisions** writes a private JSON journal. **Restore** loads it into the matching bulletin and version. Reopening 2, changing fields or resetting a notice returns any conflicting approvals to the queue. Resolve the collision and approve again. Closing the page without saving discards edits.

## Run local Spark on Windows x64

Tested on Windows 10 Pro, Node 24.17.0 with npm, Git, PowerShell 7, curl.exe, uv 0.11.16, Python 3.12 and Chrome. Use Node 24.11 or newer in the 24.x series. The installer uses uv for Python and the pinned dependencies. Allow about 3 GB free on the project drive plus package caches. No inference service account or API token required.

From the repository root in PowerShell, choose **one** setup command. The official model is **1,768,720,512 bytes**. The first option authorizes a download if the project copy and standard HF blob cache are absent. The second copies an existing file. Both verify its SHA-256. Setup downloads the pinned CPU runtime and Harness source, and installs packages in project folders.

```powershell
./setup.ps1 -DownloadModel
# Or reuse the same weights
./setup.ps1 -CachedModel 'E:\models\Spark-X2.6-1.7B-Q4_K_M.gguf'
```

Run with a new output directory. With no output argument the host creates a timestamped folder. Once installed, the application uses local files and IPv4 loopback only. Do not run setup again for an offline run.

```powershell
node run.mjs examples/studio.txt runs/my-day
Invoke-Item ./runs/my-day/review.html
```

**Bring your own bulletin.** Use UTF-8 text, one notice per paragraph, separated by blank lines. Keep the session name, room, instructor, date and time together. Lines within a paragraph may be in any order. Use one ISO date and one same-day 24-hour range per notice. Keep updates and cancellations as separate paragraphs naming the workshop. No implicit date inheritance. For example,

```text
We meet on 2027-09-11, 10:30–11:30.
Jo leads Print Care in Hall 2. Bring a towel.

Update for Print Care with Jo on 2027-09-11. Moved to Hall 3, 10:30–11:30.
```

Use the desk to correct missing fields and document any outside confirmation. Every approval is explicit. The desk blocks cancelled, unrelated and malformed answers. For a mistaken hard exclusion, obtain a clarified notice and run it again. An edited title or an alias can hide a conflict. Review the whole bulletin, especially references without a repeated name. No automatic inbox access, synchronization or invitations.

## How it runs

* [run.mjs](run.mjs) pins the official [SparkACEHarness](https://github.com/XHToken/spark-ace-harness/tree/241b2d51e9c5c8c6a12287e90ab6e1eddf0f18a6) source. This headless host uses the upstream core directly. It starts llama-server on 127.0.0.1 with a per-run credential, opens the Harness **createEdgeModelGateway** and supplies its loopback address and temporary credential to the extract operation. No other model is called.
* The upstream **StructuredSkillExecutor** and Python execution runtime prepare, authorize and execute the [skill contract](skill/operations.json). They check parameters and compare file snapshots before execution. The host restricts requested paths to the declared files in a fresh task directory. [extract](skill/workshop.py) sends each paragraph through the gateway. Local Spark classifies intent and extracts four quoted fields using a JSON schema. For selected problems, a follow-up call chooses a supported answer from a short list or can decline a proposed name or venue. Text and options come from the current notice and fixed extraction logic. Gold labels are used only by the evaluator.
* **deliver** reads source, trace and UI assets under a second receipt. It reconciles every paragraph, removes ungrounded field values, parses literal dates and times, and writes the desk, a private review CSV and agenda JSON. The host checks receipt hashes, invokes the Harness file and date checks on the CSV and verifies that the desk includes the source digest. Use a run only after the terminal reports verification and run.json exists.
* [Desk rules](ui/logic.js) recompute overlapping rooms and instructors, and group competing titles. Time intervals are half-open. Separate venues may run in parallel. A correction, uncertain claim or source warning requires a note. A coordinator chooses what to release. No generated text is evaluated as code.

## Check the evidence

The advanced release checks existing values as well as omissions. It asks about the destination of a move, a complete time interval or the responsibility for supplies. A blank choice leaves the question unresolved. See [paired development measurements](trials/advanced/scores.md). These are known synthetic examples. The [external bulletin](trials/external/input.txt) was evaluated separately.

Use **Rechecked fields** to inspect the follow-up and any source-boundary fixes. **Related notices** shows possible links, including references to a previous class without a repeated title. The original messages stay visible after an exclusion. A possible link is not proof that two notices refer to the same event.

[Why the second call helps](docs/experiments.md) · [Former V2 evaluation](docs/measurement.md) · [Original baseline desk](evidence/studio/review.html). These earlier evaluations are development data. Historical reports and originals remain in the approved Git snapshot at b3433f0. See [2.1 checks](docs/integrity.md) for the later replication, installation recovery and default Git checkout.

## Inspect and reproduce

See [technical review](docs/reproduce.md) for tests, fresh runs and independent calendar verification. The repository includes small synthetic inputs and actual inference receipts. The run folders contain sensitive full-text records by design. Keep your own runs private. Model files, the upstream checkout and installed packages are excluded.

## Attribution

Individual Open track entry for [HER Hack-Astron #10](https://github.com/XHToken/spark-ace-harness/issues/7). Rafael ([@rafaelqas](https://github.com/rafaelqas)) supplied the application brief, goals and machine. OpenAI Codex assisted with research, design, code, synthetic data, labels, test execution, documentation and demo automation. Gemini Neon Alto performed technical reviews. Gemini also prepared and graded the independent synthetic bulletin. Codex ran the two frozen hosts and prepared the publication materials. Only local Spark runs in the application. The example review is scripted. See [dependency notes](docs/review.md) and [Apache-2.0](LICENSE).
