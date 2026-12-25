# What changed on an unseen workshop bulletin?

A participant in Encadernação Japonesa needs a metal ruler. The glue is provided. On [notice 4](../trials/external/input.txt), SlotProof 2.1 left the packing list empty. The 3.0 desk recovered “régua metálica”. Open the [2.1 desk](../trials/external/v21/review.html) and [3.0 desk](../trials/external/v3/review.html) locally to compare the two readings.

Gemini independently prepared and graded a bilingual bulletin after the product was frozen and recommended 3.0 for publication. This is an external **AI evaluation**. The scores below come from the evaluator's findings as relayed by the project owner. The published run files support separate checks on predictions, review state and resource use. A private answer bank is needed to reproduce the grades.

## Primary outcome · original grading

One bulletin, 24 notices, one complete run per version. Every row counts before human correction, including blocked rows. A complete row must match intent, title, venue, instructor and attendee material **plus date, start and end**. The first five describe semantic extraction. They cannot stand in for the eight-field outcome. Case and whitespace are normalized. Correct absences count for exact matches. A block earns no points by itself.

| Measure | SlotProof 2.1 | SlotProof 3.0 |
|---|---:|---:|
| All eight fields exact | 12/24 (50.0%) | **16/24 (66.7%)** |
| Rows with at least one mismatch | 12/24 | 8/24 |
| Exact calendar events / intended events | 3/6 | 4/6 |
| Initially available for approval | 4/24 | 5/24 |
| Initially held | 20/24 | 19/24 |
| Approved by the operator during inference | 0 | 0 |

Four more notices were fully correct, a gain of **16.7 percentage points** or **33.3% more complete rows** relative to 12. The number with a mismatch fell by 33.3%. Review remains mandatory for all 24. Calendar grading uses six predetermined approval attempts with no field edits or notes. It has a separate denominator from both row accuracy and the number of enabled buttons.

Gemini reported **100% precision and 100% recall for attendee materials in 3.0 on this bulletin**. Six of the 24 proposals included an attendee item (2, 3, 4, 14, 21 and 23). Precision counts exact populated matches over proposed populated values. Recall uses expected populated values as its denominator. This result does not describe all fields or imply that every workshop is safe to release.

### Where review still matters

| Notice | What the operator can see |
|---|---|
| 11 · Doors and coffee | A classification regression. Version 2.1 asked again and chose other. Version 3.0 kept tentative. Both retained 08:30 as a start, so the classification difference alone cannot determine the eight-field outcome. |
| 17 · Letterpress Demo | “No need to bring anything” led 3.0 to require a note about a negative material instruction. The attendee field was already blank. This unnecessary hold prevented immediate approval. |
| 18 · Origami Modular | Version 3.0 correctly cleared the supplied materials but retained “na Sala Pinho” in the title. The same venue appears in its own field. This erroneous row was available for approval. |

The [initial browser state](../trials/external/v3/initial.json) records both the hold and the available button. Inspect the [raw model requests and responses](../trials/external/v3/trace.json) alongside the [delivered fields](../trials/external/v3/agenda.json). A literal phrase can still describe the wrong role.

## Sensitivity analysis · separate from the primary outcome

Gemini also reported a combined alternative treatment of inconsistencies in the reference answers. The same frozen predictions then yielded **15/24 (62.5%)** for 2.1 and **19/24 (79.2%)** for 3.0. This adds three complete rows to each total. The gap remains four rows. No new run was made. These numbers do not replace the primary results or change the primary cost calculations.

The following breakdown is transcribed from **Gemini’s independent evaluation report**, as supplied by the project owner. This excerpt is distinct from the full report and the evaluator’s private files. The original key and predictions remain unchanged. No grading was repeated for publication.

| Gemini scenario | 2.1 five fields | 2.1 eight fields | 3.0 five fields | 3.0 eight fields |
|---|---:|---:|---:|---:|
| **Frozen primary** | **17/24** | **12/24** | **18/24** | **16/24** |
| S1 · literal schedule | 17/24 | 13/24 | 18/24 | 17/24 |
| S2 · title convention | 19/24 | 14/24 | 20/24 | 18/24 |
| S3 · S1 and S2 | 19/24 | 15/24 | 20/24 | 19/24 |

**S1 · Notice 15.** “Correction for the session above: move it to Patio Room, same date and time.” The original reference names notice 13 as parent and assigns 2031-03-14, 09:30–11:00. The paragraph contains no literal date or times. The [protocol](external.md) says “An intentionally absent literal span is empty” and SlotProof does not inherit dates across paragraphs. The preceding notice is 14, Serigrafia Básica. S1 leaves date, start and end empty and uses parent 14. The schedule affects only the eight-field count. Parent links are assessed separately.

**S2 · Notices 2 and 6.** The original reference requires “Oficina de Xilogravura”. The historical convention and prompt tend to drop the generic “Oficina de” prefix. The same bank expects “Marcenaria Leve” without “oficina de” in notice 22. S2 accepts “Xilogravura” for 2 and 6. Each title counts in both measures. Notice 22 is the comparison example, not a third change.

| Reference scoring reported by Gemini | 2.1 targets found | 2.1 false links | 3.0 targets found | 3.0 false links |
|---|---:|---:|---:|---:|
| Frozen primary | 4/5 | 3 | 4/5 | 1 |
| S1 and S3, each | 5/5 | 2 | 5/5 | 0 |

The five reference targets are independent of the five semantic fields per row. The alternative readings concern scoring only. They leave the observed coffee, Letterpress and Origami failures visible.

## Cost on the same machine

| Measured on the 24 notices | 2.1 | 3.0 |
|---|---:|---:|
| Calls, first + follow-up | 24 + 3 | 24 + 9 |
| Prompt tokens including cache | 5,971 | 7,532 |
| Generated tokens | 740 | 806 |
| Total tokens | 6,711 | 8,338 |
| Server launch through delivery check | 128.840 s | 142.991 s |
| Server peak working set | 1,442.8 MiB | 1,444.9 MiB |
| Complete rows per application minute | 5.59 | 6.71 |
| Tokens per complete row | 559.25 | 521.13 |

The batch took 11.0% longer. Using the primary counts, 60 × exact rows / application seconds rose **20.1%**. Total tokens / exact rows fell **6.8%** despite higher batch token use. The difference between the reported peak working sets was **+2.1 MiB**. Cached tokens are included once. Application time excludes the initial weights check and grading. Full driver times were 138.849 and 151.706 seconds. No operator labor time was measured.

Both hosts used the same Xeon E5-2690 v2, eight CPU threads, llama.cpp b13704, Q4_K_M, one 4,096-token slot, seed 17, temperature zero and reasoning off. Each launched an independent local server in sequence, 2.1 first. The original official Spark weights and Harness were unchanged. [2.1 runtime](../trials/external/v21/runtime.json) · [3.0 runtime](../trials/external/v3/runtime.json)

## Why the five-field and eight-field gains differ

The primary gain was one complete semantic row and four complete eight-field rows. In the delivered files, notices 5 and 19 illustrate the difference. Both hosts identified the change, but only 3.0 filled both ends of the updated interval. Notice 20 still had blank times. A correct intent alone does not make a usable calendar entry.

## Development results have different denominators

On two known development panels with eight fields, 1.0 reached 20/46, 2.0 and 2.1 reached 28/46, and 3.0 reached 45/46. An additional historical comparison had only five labels and rose from 27/33 to 31/33. [Release comparison and ablation](advanced.md#release-comparison) explain the design choices. None of those examples count toward the independent 24. A single external bulletin and one timing per arm do not establish statistical significance or general performance.

## Chain of evidence

The evaluator reported that the SHA-256 commitments for **input.txt, key.json and calendar.json** were recorded before inference and verified later. There was **no external pre-inference record for the digest of lock.json itself**. A later match to that wrapper cannot establish when its bytes were fixed. The operator had the input hash and no answers. Each prediction bundle was sealed separately before grading. Hashes detect changes and do not authenticate an author or a timestamp.

The [manifest](../trials/external/manifest.json) binds the product to its [original freeze](../lab/frozen.json) and records the input and prediction digests. [Evidence and audit instructions](external-evidence.md) distinguish public checks from the evaluator-only grade. No new inference, changes to the model, or post-test product changes were made for this publication.
