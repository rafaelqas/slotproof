# Choosing when to ask Spark again

The volunteer needs a usable schedule, not a second transcript to reconcile. We started with the [approved release](../evidence/studio/review.html), including the omission on the sixth line. All 33 existing messages are **development data**, including the folder historically named holdout. They were concatenated in studio, holdout, oficinas order for both the old and new host. No frozen response is fed into an inference run.

## What changed

The application still uses the same official Spark model, its original five-field JSON contract and the same prompt for the first reading. The official SparkACEHarness edge gateway forwards every inference to a short-lived CPU process on IPv4 loopback. The native structured executor authorizes each read, validates parameters and checks snapshots. The first operation now finishes all first readings before asking targeted questions, so identical prompt prefixes can be reused. It records every call and its options. The second operation re-derives the candidates, validates answers and checks verbatim spans before delivering the agenda, CSV and offline desk.

Consider the update to Paper Fold. The first response recognized a move but omitted its destination. From “moving to Studio B” the skill offers the quoted place and an empty alternative. A separate Spark call sees the notice and those choices. It can select Studio B or abstain. Unlike an automatic fill, this leaves some plausible names blank. The desk shows what changed, the raw answers, the related earlier notice and any outstanding conflict. A decision about supersession still belongs to a person.

| Completed run | Exact intent /33 | Filled hits /101 | All five /33 | Calls | Prompt / cached | Generated | Seconds | Peak MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [Approved](../trials/diagnostic/base/run.json) | 30 | 85 | 17 | 33 | 7202 / 5578 | 858 | 134.271 | 1404.9 |
| [Bilingual examples](../trials/diagnostic/roles/run.json) | 24 | 90 | 11 | 33 | 12845 / 11050 | 1195 | 175.902 | 1457.0 |
| [Open follow-up](../trials/diagnostic/targeted/run.json) | 30 | 94 | 25 | 45 | 9485 / 7140 | 1152 | 202.818 | 1442.5 |
| [Bounded choice](../trials/diagnostic/choice/run.json) | 31 | 96 | 27 | 43 | 9126 / 6802 | 922 | 158.512 | 1442.0 |

Each row reports delivered values before a reviewer touched them. The original and bounded runs produced identical first-pass fields. The chosen approach cost 24.241 extra seconds for the batch. The numbers are single wall-clock observations on this workstation. File caches were not flushed. [Mismatches and attribution](../trials/diagnostic/metrics.json) · [Protocol](../lab/protocol.md)

* **Longer bilingual prompt.** It separated names well but copied example facts into an instruction-like non-event and confused entire sentences with required materials. Thirteen raw rows and eleven delivered rows were exact. We stopped a follow-up built on this failed prompt during its first request and excluded that incomplete run. The four completed runs above are the entire scored development comparison.
* **Open specialist.** With the original first pass, a second focused extraction sometimes found a missing room. It also accepted a whole coffee announcement as a venue. Literal copying alone does not establish the right role. It was slower and less accurate than the chosen version.
* **Bounded choice.** Restrict a missing or disputed instructor or venue to source candidates plus abstention. Separately recheck uncertain intent or an apparently empty event against a short list of labels. The new prompt contains brief examples. The primary output remains immutable. For the ten follow-ups, five changed a prediction, three abstained and two left the classification unchanged. The second Spark reading alone changed complete rows from 17 to 21. Source-boundary repairs brought this to 27. Four filled omissions came from Spark and one from a deterministic span repair. There were no correct-to-wrong transitions in this development comparison. This is a joint intervention. It does not isolate the effect of the grammar from the revised routing and instructions.
* **Span repairs.** When the quoted host is also the suffix of a title, separate the two. Recover a missing article immediately after a material verb. Recover a uniquely case-matched name in original casing and drop a generic workshop prefix in that repair. Every accepted substring must still occur in that notice. Dates and times are unchanged.
* **Related notices.** A prior name in an update, matching instructor, matching room and date or an immediate demonstrative reference can surface competing claims. Both original texts stay visible after exclusion. Proximity can be wrong. The desk never copies the old venue or time into the new claim. Links do not earn credit for field extraction.

We kept reasoning disabled in all comparisons. We did not test a different decoding budget, repeated sampling or a larger model. The failures were mainly short spans and roles, and a second unconstrained answer already imposed a substantial cost. No speed or accuracy claim is made for untested modes.

## Limits of the design

Capitalized candidate shapes miss lowercase names, some scripts and atypical layouts. A correct substring can be assigned to the wrong role. The check can miss an existing but wrong value without a recognized competing cue. An uncertain notice may be classified as scheduled. A wrong intent can also prevent the correct recheck from triggering. Missing evidence, ambiguous references and timezone conversion require an organizer. Review the entire bulletin, including non-events and withdrawn claims. Nothing synchronizes with a live calendar.
