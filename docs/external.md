# Independent evaluation handoff

This is the original prospective protocol. See [completed evaluation](independent.md) and [evidence](external-evidence.md) for the actual commitments, the missing external advance record of the wrapper hash and the historical 2.1 adapter.

This is a two-party protocol. The evaluator holds the labels and publication of a new test remains a separate decision. The application never imports a scorer. The operator must not receive the key or calendar before prediction. Keep those on the evaluator's computer. A separate checkout alone is not an access-control boundary.

## Before sharing any inputs

1. Start with the release bundle and compare the revision and file hashes in [the frozen manifest](../lab/frozen.json) with the copy agreed by both parties. The operator and evaluator install the pinned dependencies per [README](../README.md). Chrome or Edge is needed on the grading machine. No model run is needed there.
2. The evaluator writes a private folder with three UTF-8 files, LF endings, no BOM. Choose synthetic or authorized input. Use one notice per paragraph with a blank line between notices. Number from 1 in input order. Include English, Portuguese, supplied and required items together, uncertainty, conflicting claims, substitution, implicit references and misdirection. Keep the distribution and all outcomes, including failures. The historical examples are already known.
3. Define accepted names, boundary rules and schedule expectations before inference. Use one exact answer per field. An intentionally absent literal span is empty. Use a parent ID for a reference, never credit a title inferred from another paragraph as a direct quote. Mark genuine alternatives as tentative with blank unresolved times. A replacement is a change. For an explicit old and new time pair, use the new one. A withdrawn session is cancelled. Attribute only what is requested from attendees to bring. Use local same-day ISO dates and 24-hour times. Keep leading articles on requested items. Explain ambiguous grading choices in an accompanying private note.

**input.txt** contains just the bulletin. Example only, never use as an unseen case.

```text
2030-05-18, 09:00-10:00. Jo leads Ink at Studio A. Bring paper.
```

**key.json** is an ordered array. Each row has language, optional parent (earlier one-based ID) and exactly eight string labels in the order intent, title, venue, instructor, attendee item, date, start and end. Intents are confirmed, change, cancelled, tentative and other. Use en or pt for language. The evaluation is literal except for case and whitespace. The evaluator may also retain explanatory notes in each record.

```json
[{"language":"en","labels":["confirmed","Ink","Studio A","Jo","paper","2030-05-18","09:00","10:00"]}]
```

**calendar.json** is the predetermined set of safe approval attempts without editing or typing notes. Give the expected summary, location, date, start, end and description. If no attendee material is expected, omit the newline and Bring line. An empty array means no release test. Include ordinary approvable examples to measure unnecessary holds.

```json
[{"id":1,"fields":["Ink","Studio A","2030-05-18","09:00","10:00","Host: Jo\nBring: paper"]}]
```

From project root the evaluator runs `.venv/Scripts/python lab/commit_key.py D:/PrivateBank`. This writes lock.json. Give the operator only input.txt and the printed digest. Keep all answer files private. Record both parties' hash commitments separately. They detect drift but do not authenticate an author.

## Operator, predictions only

Clone the release bundle, install the runtime, then export the frozen host. The host stage contains product files and runtime links. Place the bulletin outside it. Use an unused output path. PowerShell 7 example below.

```powershell
$freeze = Get-Content -Raw lab/frozen.json | ConvertFrom-Json
./lab/stage.ps1 -Revision $freeze.revision -Name external
.venv/Scripts/python -X utf8 lab/blind.py run .local/stage-external D:/Inbox/input.txt runs/external
```

This command accepts no answer path. It reads the product manifest, runs a fresh Spark through the official Harness, validates the actual receipts and writes prediction-lock.json. Give the printed digest and the entire output directory to the evaluator through an authorized channel. Keep the original. Any runtime failure must be recorded, with no silent rerun or exclusion of difficult messages.

## Evaluator, after predictions are frozen

Use the same frozen release. Keep the returned directory intact. Install the pinned Python dependencies, Node packages and a browser. The following command runs a local offline browser, verifies both commitments and reads the actual ICS. Only the predeclared IDs are passed to the browser driver. Neither the key nor the expected fields are passed to the application.

```powershell
.venv/Scripts/python -X utf8 lab/blind.py grade D:/Results/external D:/PrivateBank $predictionDigest $keyDigest
```

Read assessment.json, audit.json and the downloaded audit.ics if any. Report all five semantic labels and all eight values separately, including omissions, added errors, nonempty precision and recall, per-language scores, correction candidates, initial holds and wrong yet approvable rows. Read exact calendar matches against both exported and intended totals. Score the fields of every row, including blocked rows. Blocking earns no credit by itself. A hold on a correct, preselected event is a proxy for additional effort. Actual operator time is unmeasured. Keep failures and disagreements in the evaluation report. Any later revision requires a different new bank for unseen claims.
