# One class moved. Which room makes the calendar?

A print shop coordinator normally copies messages into a calendar, then tries to remember which poster is obsolete. In this synthetic Saturday bulletin the original Paper Fold overlaps another class for 20 minutes. The update also overlaps its own old slot for five minutes. Before running we required three specific sessions, no obsolete slot and explicit evidence for any recovered field. [Pre-run protocol](protocol.md) · [Source](../trials/advanced/tour/studio/source.txt)

This seven-notice demonstration shows a scripted review. In the separate [blind evaluation](independent.md), 3.0 matched eight fields on 16/24 notices before review. A wrong title could still pass the desk checks.

### Three decisions behind a reminder

Open the [interactive tour](../index.html) to switch between three captured examples. All three come from synthetic development bulletins. No person has edited the fields in these images.

* [Portuguese materials](../trials/advanced/tour/images/materials.png). The paper is supplied. Visitors need a pencil. Compare the first reading with the narrower question in [notice 8](../trials/advanced/contrast/adaptive/review.html).
* [A new time before the old one](../trials/advanced/tour/images/time.png). A whole interval is selected from the source. The later mention in the paragraph is the obsolete time.
* [A room change](../trials/advanced/tour/images/room.png). The same model rereads the direction of the update. Check both rooms against the source in [notice 24](../trials/advanced/sealed/adaptive/review.html).

### 1. See how the room was recovered

Line 6 says Studio B. Local Spark recognized a change but returned an empty room. A second call gave Spark the choice of the venue span or a blank. It selected Studio B. Both decisions remain visible. Below is a readable view of [trace.json](../trials/advanced/tour/studio/trace.json) and [run.json](../trials/advanced/tour/studio/run.json) from the same run. The Harness gateway carried the request. Its structured executor read the bulletin, wrote the trace and delivered the review files under separate receipts.

![Source, actual response and receipt summary](../trials/advanced/tour/images/01-inference.png)

### 2. Follow the collision

Open the downloaded [review desk](../trials/advanced/tour/studio/review.html). Nothing is approved. Ink Lab needs Studio A until 10:00. Notice 2 starts there at 09:40. Selecting the overlap opens the other claim.

![Ink Lab cannot be approved while the original Paper Fold is active](../trials/advanced/tour/images/02-conflict.png)

### 3. Check the update

Notice 3 links back to the old version. Compare the first raw response, the recovered room and the earlier notice. The venue has been recovered before any decision. A competing announcement still blocks approval.

![Original text, blank first answer and the checked room](../trials/advanced/tour/images/03-recovery.png)

### 4. Resolve without losing history

In this **scripted operator demonstration**, exclude 2 as superseded. Notice 4 shares the room and day and says “take it off”. The current desk recognizes that it explicitly names a different workshop. Exclude 4 with a reason. Confirm Studio B against line 6, record the reason, and accept 3. The operator never types the room or edits any extracted field. Check and accept 1 and 6. Exclude the instruction-like message. Keep 5 pending. [Saved decisions](../trials/advanced/tour/exports/decisions.json) retain both model readings and the decision notes.

![A documented correction and the remaining unresolved notice](../trials/advanced/tour/images/04-confirmation.png)

### 5. Hand over the programme

The coordinator can print this schedule. Drafts, internal notes and the old time are absent. The [approved CSV](../trials/advanced/tour/exports/approved.csv) and [calendar](../trials/advanced/tour/exports/workshops.ics) follow the same selection.

![Three approved workshops, sorted by time](../trials/advanced/tour/images/05-programme.png)

### 6. Read the ICS back

A separate Python process opens the downloaded files. It checks receipt hashes, source spans, identifiers, times, titles, rooms, instructors and items against the recorded decisions and expected fixture. The browser test also reopens the obsolete claim to exercise revocation, then restores the saved decisions. A [separate test](../lab/journal.mjs) edits a pending row and resets a correction to create two new collisions. In both cases the affected approval returns to review and the saved decisions reopen. [Verification output](../trials/advanced/tour/exports/verification.txt)

![The independent reader finds only notices 1, 3 and 6](../trials/advanced/tour/images/06-verification.png)

Images 1 and 6 render recorded files and verifier stdout. Images 2–5 are browser captures of the delivered desk. Reproduce them with [the walkthrough driver](../tools/walkthrough.mjs).
