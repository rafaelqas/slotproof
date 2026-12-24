# One class moved. Which room makes the calendar?

A print shop coordinator normally copies messages into a calendar, then tries to remember which poster is obsolete. In this synthetic Saturday bulletin the original Paper Fold overlaps another class for 20 minutes. The update also overlaps its own old slot for five minutes. Before running we required three specific sessions, no obsolete slot and no silent fill for missing information. [Pre-run protocol](protocol.md) · [Source](../evidence/studio/source.txt)

### 1. See the move and the omission

Line 6 says Studio B. Local Spark recognized a change but returned an empty room. Below is a readable view of [trace.json](../evidence/studio/trace.json) and [run.json](../evidence/studio/run.json) from the same run. The Harness gateway carried the request. Its structured executor read the bulletin, wrote the trace and delivered the review files under separate receipts.

![Source, actual response and receipt summary](../evidence/images/01-inference.png)

### 2. Follow the collision

Open the downloaded [review desk](../evidence/studio/review.html). Nothing is approved. Ink Lab needs Studio A until 10:00. Notice 2 starts there at 09:40. Selecting the overlap opens the other claim.

![Ink Lab cannot be approved while the original Paper Fold is active](../evidence/images/02-conflict.png)

### 3. Check the update

Notice 3 links back to the old version. Compare the unhighlighted room in the source with the blank room in the raw response. A missing required field blocks approval even with a valid timestamp.

![Original text and blank room in the Spark response](../evidence/images/03-omission.png)

### 4. Resolve without losing history

In this **scripted operator demonstration**, exclude 2 as superseded. Copy Studio B from line 6, record the reason, and accept 3. Check and accept 1 and 6. Exclude the cancellation and instruction-like message. Keep 5 pending. [Saved decisions](../evidence/exports/decisions.json) retain the original model values and corrections.

![A documented correction and the remaining unresolved notice](../evidence/images/04-correction.png)

### 5. Hand over the programme

The coordinator can print this schedule. Drafts, internal notes and the old time are absent. The [approved CSV](../evidence/exports/approved.csv) and [calendar](../evidence/exports/workshops.ics) follow the same selection.

![Three approved workshops, sorted by time](../evidence/images/05-programme.png)

### 6. Read the ICS back

A separate Python process opens the downloaded files. It checks receipt hashes, source spans, identifiers, times, titles, rooms, instructors and items against the recorded decisions and expected fixture. The browser test also reopens the obsolete claim to exercise revocation, then restores the saved decisions. [Verification output](../evidence/exports/verification.txt)

![The independent reader finds only notices 1, 3 and 6](../evidence/images/06-verification.png)

Images 1 and 6 render recorded files and verifier stdout. Images 2–5 are browser captures of the delivered desk. Reproduce them with [the walkthrough driver](../tools/walkthrough.mjs).
