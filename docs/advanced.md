# When two answers both appear in the notice

A visitor needs to know what to pack. “Papel fornecido. Traga lápis.” contains two perfectly valid nouns. The first reading selected the paper. The [new desk](../trials/advanced/contrast/adaptive/review.html) asks specifically about the instruction to the visitor. On notice 8 it selects lápis. The source, question and answer remain available before approval.

[Full paired tables](../trials/advanced/scores.md) · [Reproduction](reproduce.md) · [External grading contract](external.md)

## Development decision

These development results led to a freeze of the adaptive desk. The [subsequent independent evaluation](independent.md) used a new bulletin and supported release of 3.0. The controlled live run found one heading mismatch in the contrast panel. It kept “Oficina de Tecelagem” where the key asked for “Tecelagem”. We kept the label and the error. A blanket prefix removal could damage genuine names such as “Oficina de Papel” in the historical sample.

## Release comparison

The first two tables use known development data. The 28-notice bulletin was initially reserved and became known when its results informed later design. Only the third table uses the subsequent independent bulletin. [Development records](../trials/advanced/scores.md) and [independent grading](independent.md) have different scopes.

**Read each column down.** Exact counts are out of the panel size. Five fields cover intent, title, venue, instructor and attendee material. Eight adds date, start and end. Rows needing correction are the complement of eight-field matches, including blocked rows. Calendar denominators count intended events.

**Content** covers the four text fields excluding intent. Precision and recall share a numerator of exact populated matches. Denominators are proposed and expected populated fields respectively. An omission leaves a required field blank. A spurious value fills an expected blank. A wrong nonempty replacement hurts both ratios but counts as neither a blank nor an extra field.

**Links** count distinct pairs from a later notice to an earlier one, collapsing repeated warnings. Development false links here mean pairs outside the declared parent set, based on the archived browser audit files. They do not count every warning. External link counts follow Gemini’s original grading.

**Cost** uses prompt tokens including cached tokens once, plus generated tokens. Divide the total by eight-field matches for tokens per exact row. Multiply matches by 60 and divide by batch seconds for throughput. Times cover server launch through delivery checks. Peak memory is the server working set. Each timing is one observation.

### 18 contrasts · development

| Measure | 1.0 | 2.0 | 2.1 | Control | 3.0 |
|---|---:|---:|---:|---:|---:|
| Exact rows · five / eight | 10 / 8 | 11 / 9 | 11 / 9 | 12 / 10 | 17 / 17 |
| Precision · recall | 44/50 · 44/48 | 45/50 · 45/48 | 45/50 · 45/48 | 46/50 · 46/48 | 47/48 · 47/48 |
| Omissions / spurious values | 0 / 2 | 0 / 2 | 0 / 2 | 0 / 2 | 0 / 0 |
| References found · false links | 0/2 · 0 | 2/2 · 0 | 2/2 · 0 | 2/2 · 0 | 2/2 · 0 |
| Rows needing correction | 10 | 9 | 9 | 8 | 1 |
| Exact ICS / intended | 1/5 | 2/5 | 2/5 | 2/5 | 5/5 |
| Calls | 18 | 18 | 18 | 18 | 25 |
| Total tokens | 4,430 | 4,430 | 4,430 | 4,430 | 6,112 |
| Tokens / exact row | 553.75 | 492.22 | 492.22 | 443.00 | 359.53 |
| Batch seconds | 83.064 | 99.360 | 81.385 | 82.947 | 109.123 |
| Exact rows / min | 5.78 | 5.43 | 6.64 | 7.23 | 9.35 |
| Peak server MiB | 1,404.6 | 1,404.4 | 1,404.8 | 1,404.7 | 1,439.4 |

### 28 formerly reserved notices · development

| Measure | 1.0 | 2.0 | 2.1 | Control | 3.0 |
|---|---:|---:|---:|---:|---:|
| Exact rows · five / eight | 12 / 12 | 19 / 19 | 19 / 19 | 17 / 17 | 28 / 28 |
| Precision · recall | 48/61 · 48/68 | 60/66 · 60/68 | 60/66 · 60/68 | 56/62 · 56/68 | 68/68 · 68/68 |
| Omissions / spurious values | 9 / 2 | 4 / 2 | 4 / 2 | 8 / 2 | 0 / 0 |
| References found · false links | 2/4 · 0 | 4/4 · 0 | 4/4 · 0 | 4/4 · 0 | 4/4 · 0 |
| Rows needing correction | 16 | 9 | 9 | 11 | 0 |
| Exact ICS / intended | 2/6 | 4/6 | 4/6 | 4/6 | 6/6 |
| Calls | 28 | 34 | 34 | 28 | 43 |
| Total tokens | 6,746 | 7,940 | 7,940 | 6,746 | 10,038 |
| Tokens / exact row | 562.17 | 417.89 | 417.89 | 396.82 | 358.50 |
| Batch seconds | 116.883 | 130.781 | 131.994 | 117.197 | 161.683 |
| Exact rows / min | 6.16 | 8.72 | 8.64 | 8.70 | 10.39 |
| Peak server MiB | 1,388.6 | 1,440.5 | 1,440.9 | 1,388.6 | 1,442.8 |

### 24 independent notices · original key

| Measure | 2.1 | 3.0 |
|---|---:|---:|
| Exact rows · five / eight | 17 / 12 | 18 / 16 |
| Precision · recall | — | — |
| Omissions / spurious values | — | — |
| References found · false links | 4/5 · 3 | 4/5 · 1 |
| Rows needing correction | 12 | 8 |
| Exact ICS / intended | 3/6 | 4/6 |
| Calls | 27 | 33 |
| Total tokens | 6,711 | 8,338 |
| Tokens / exact row | 559.25 | 521.13 |
| Batch seconds | 128.840 | 142.991 |
| Exact rows / min | 5.59 | 6.71 |
| Peak server MiB | 1,442.8 | 1,444.9 |

Dashes mean the independent excerpt did not report aggregate content precision, recall, omissions or spurious values. The 3.0 materials-only result was 100% precision and recall on this bulletin. The private key is unavailable for a public recomputation. External timing and usage come from the [2.1](../trials/external/v21/runtime.json) and [3.0](../trials/external/v3/runtime.json) records.

### Ablation · what changed when Spark could ask again?

The control retained deterministic field repairs. Switching on selective questions raised exact rows by seven on the contrasts and eleven on the earlier bulletin. The control used an earlier snapshot with the same field repairs and different warning logic. This comparison measures extraction with those repairs in place. It cannot isolate changes to approval policy or assign an independent effect to every prompt.

The 18-case panel had 9/9 complete English notices and 8/9 Portuguese. In the 28-case panel both languages reached 14/14. Across these two known panels, classification was 46/46 and both nonempty precision and recall were 115/116. All proposed values and expected nonempty values count, including those outside the release slate. Initially approvable rows containing an error fell from four to zero. No previously correct field became wrong relative to 2.1. The candidate did not abstain on either panel. These small intentionally diagnostic samples have been used during development. The results cannot establish safety on unseen bulletins.

On the 18 contrasts, the two updated ranges account for four time fields. The remaining five corrected values relative to that control were two classifications and three materials. On the 28 earlier notices, eight previously blank delivered fields were recovered. No notes or human edits contributed to these scores.

The adaptive route used 25 and 43 calls versus 31 and 45 for the hints experiment. It skipped six checks in the contrast bulletin, including already supported destination and instructor choices. The model confirmed the new time in each ordering. The material question selects an instruction or classifies responsibility. It cleared organizer supplies for notices 7 and 10 of the contrast panel and recovered the requested pencil in 8. In the [28-message desk](../trials/advanced/sealed/adaptive/review.html), the old room on 24 was replaced with Sala Coral and the intent changed to change. The notice still requires explicit verification.

Both desks showed all six predeclared reference targets (two and four). The browser check counts whether an alert links to the intended earlier notice. It does not measure the precision of every alert. The separate Clay Time regression test checks one false link directly. On the calendar slate, 2.1 exported ten of eleven events, four with wrong material instructions. The omitted event had incorrect fields. Neither version prevented approval of a fully correct event on this slate.

## Cost and remaining errors

Across the two panels, 28 of 46 notices were fully correct in 2.1 and 45 in 3.0. Eight previously missing values were restored relative to 2.1, including four time endpoints. These are paired changes, separate from the comparison to the first-pass control. Only four required materials were present in the two keys combined. The nonempty precision and recall above cover title, room, instructor and attendee material. The tables report intent and schedule fields separately.

Moving from 2.1 to the adaptive desk increased calls from 52 to 68, prompt tokens from 11,127 to 14,772 and generated tokens from 1,243 to 1,378. Combined time rose from 213.379 to 270.806 seconds (27%). The highest observed server working set rose from 1,440.9 to 1,442.8 MiB. For this workflow, 17 fewer rows needing a content correction and five more correct calendar entries justify the extra minute. Every row still needs review.

In a **separate** comparison with five labels, 27/33 older notices were correct in 2.1 and 31/33 in 3.0. The [historical records](../trials/advanced/historical.json) include one regression. In [notice 6](../trials/advanced/tour/holdout/review.html), the first reading classified a doors-open and free-coffee message as tentative. The earlier desk asked again and recovered “other”. The adaptive route skipped that check. In notice 8, both versions left Kim blank in “Kim has not replied.” The historical answer expects Kim despite the uncertain role. We scored both as errors and left the product frozen. Cases like these should test the cost of selective routing on new data.

## Why the earlier desk failed

| Observed problem | Diagnostic evidence | Product response |
|---|---|---|
| Stale but literal venue | Notice 24 on the 28-message panel had a plausible old room. The 2.1 warning held approval but left the room wrong. | Detect a candidate conflict even with a nonempty field. Ask which destination applies. Review changes individually. |
| Missing place | Red Studio was joined to the date, Varanda lacked a preposition and West Shed appeared without a repeated title. | Offer delimited places, two-part venues and destinations even on a nameless change. Keep the literal line offsets. |
| Instructors and senders | “Sara conduz” includes a verb. “Quem ministra” starts like a personal name. Teacher extraction sometimes abstained on cancellations. | Challenge suspect spans, ask about the named teacher even on withdrawals and retain the first reading for comparison. |
| Two times | The old parser left both fields blank even when one range explicitly replaced another. | Offer complete literal ranges, never separately sampled endpoints. Keep alternatives unresolved and require verification of selected revisions. |
| Materials | Copying from the notice preserves words while reversing who supplies them. | If supplies are mentioned but there is no request, ask who provides them. If there is also an instruction, offer the phrase after that instruction or a blank. |
| Intent | Negative instructions and a cancellation that was only discussed can look like actual bookings or cancellations. | Ask a bounded intent question on conflicting cues. Preserve the independent withdrawal and instruction warnings. |
| False relation | “Take it off” in the named Clay Time cancellation used to block Paper Fold merely because they shared a room and date. | A named class with an incidental pronoun no longer creates that link. Exact title references, actual overlap and explicit references to a prior class remain visible. |

## How to interpret the comparisons

The [plan and examples](../lab/advanced.md) were recorded before running the new contrast panel. The 18 cases were written to expose failure modes, then inspected during development. The 28 formerly reserved examples and the earlier 33 historical notices are also development data. The subsequent blind test is reported separately. The 18 and 28 panels have eight labels, the older 33 have five. Do not combine their denominators.

The comparison uses XHToken/Spark-X2.6-1.7B-GGUF at 547ea7e236a6021ff027eab8e393f1bc38b6de81, Q4_K_M, llama.cpp b13704 CPU, Xeon E5-2690 v2, eight threads, one slot, 4096 context, no GPU, seed 17, temperature zero and thinking disabled. All measured predictions came from real local requests. Run folders contain input, trace, server log, both Harness receipts and delivered files. The script verifies input bytes, runtime controls, initial prompt, schema, raw labels, executor and asset digests. V1, V2 and 2.1 ran fresh on the 18 examples. On the 28 examples we used the previously measured matched baselines and fresh experimental runs. Their archived results are for comparison only. No prediction is fed back as an inference response.

| Comparison | What it measures |
|---|---|
| V1, V2, 2.1 | Historical products with their own desk rules. The [2.1 report](integrity.md) isolates its integrity changes. |
| Direct questions (035ef00) | Expanded routing and candidates, constrained span or label selection, whole ranges, plus heading restoration. |
| Role hints (b90dcbb) | Same initial readings, routing, options and specialist system prompt as direct. Only the contextual clues in the user request change. |
| First pass + repairs (cb1fe28 with routing disabled) | Actual fresh Spark first pass, heading and source boundary repairs. The [control patch](../lab/ablate.py) disables only the shared question generator. |
| Adaptive (440c3f2) | The same delivered-field repairs plus selective follow-ups. Warning logic also differs. Compare field outcomes to the control separately from holds. |

The [18-case data](../trials/advanced/contrast/scores.json) and [28-case data](../trials/advanced/sealed/scores.json) show raw first readings, accepted follow-ups before repairs, final fields and transitions. The intermediate five-field metric excludes selected time intervals. Eight-field changes appear in pairedEffects. A selected PROVIDED answer is an explicit semantic decision to clear the attendee field. A blank answer is an abstention. Neither is a correct filled hit. Correctly absent fields count toward exact matches only.

## Negative findings and interactions

* With direct questions, both revised time pairs and the reinstatement were recovered, yet all three supplied-material errors persisted on the contrast slate. A heading extension incorrectly introduced “The” into Dye Lab. The candidate skips automatic expansion after generic introductory articles.
* Adding role hints to all disputed choices improved the contrast panel from 13 to 15 complete rows. It hurt the 28-message panel, from 27 to 26. In notice 25 the pattern marked Quem as a possible teacher and Spark replaced Vitória. The product keeps full names in the source, avoids injecting those teacher hints into the question and can skip a second query for an already corroborated value.
* The final comparison against the live first-pass control measures the combined effect of asking questions with boundary repair enabled. A recovered teacher can also let a title lose a teacher suffix. That is an interaction. Do not add these gains to those of the intermediate five-field score. The material task, option list and routing changed together. Their individual causal effects cannot be inferred from this comparison.
* [Earlier longer prompts and open extraction](experiments.md) had already reduced accuracy or introduced overlong spans. Repeated identical greedy readings offered no observed diversity in earlier repeats. Stochastic voting and reasoning were not benchmarked here. The pinned server exposes reasoning switches, but the measured non-streaming request path uses no thinking. Changing that condition would require a separate trial. No improvements are claimed for untested modes.

## Native integration

The host uses the [pinned upstream executor](https://github.com/XHToken/spark-ace-harness/blob/241b2d51e9c5c8c6a12287e90ab6e1eddf0f18a6/packages/core/src/skills/structured-executor.js) to describe the skill and verify its fixed parameter names and file targets before starting inference. Its contract view is recorded in run.json. The same executor authorizes actual reads and writes, prepares snapshots and checks the two operations. The edge gateway now receives the cancellation signal too. Every follow-up and every first pass goes through that gateway. Delivery reconstructs the option list and prompt before accepting a response. This detects a missing or inconsistent request. It cannot prove that a literal selection is correct. The host independently checks hashes, CSV delivery and dates.

The native skill router selects among different skills. Here there is one fixed workshop skill. The native spreadsheet arithmetic check only applies to XLSX, and the gateway's streaming loop watcher is inactive on this JSON path. None were added as sources of semantic credit. All first readings run before focused questions so repeated prefixes can be cached. Cached tokens are included once in prompt totals.

## Limits and next test

The calendar reader compares actual downloaded events, including descriptions, against preselected source IDs. Browser actions are scripted with no edits or notes. The separate studio demonstration includes scripted decisions and notes. An enabled Approve button means an operator can act. It never publishes. A correct row may still need a decision about conflicting versions. Each batch was timed once on a shared machine with other checks running intermittently. Peak working set covers the server only. Latency starts at process creation and excludes the initial model checksum, human work and readback. No real labor-time savings are claimed.

Capitalization and punctuation influence candidate coverage. Distinct names can collapse under accent folding. A supplied item and a required item in the same complicated clause may be misclassified. Multiple dates, time zones, overnight sessions, references several paragraphs away, aliases without a shared name and several classes in one paragraph need human interpretation. Avoid implicit inheritance. The evaluator should include unseen paraphrases, unrelated names, partial cancellations and cases where a plausible cue is actually negated. Keep answers outside the operator environment until predictions have been sealed.
