# When two answers both appear in the notice

A visitor needs to know what to pack. “Papel fornecido. Traga lápis.” contains two perfectly valid nouns. The first reading selected the paper. The [new desk](../trials/advanced/contrast/adaptive/review.html) asks specifically about the instruction to the visitor. On notice 8 it selects lápis. The source, question and answer remain available before approval.

[Full paired tables](../trials/advanced/scores.md) · [Reproduction](reproduce.md) · [External grading contract](external.md)

## Development decision

These development results led to a freeze of the adaptive desk. The [subsequent independent evaluation](independent.md) used a new bulletin and supported release of 3.0. The controlled live run found one heading mismatch in the contrast panel. It kept “Oficina de Tecelagem” where the key asked for “Tecelagem”. We kept the label and the error. A blanket prefix removal could damage genuine names such as “Oficina de Papel” in the historical sample.

| Development panel | 2.1 complete | Adaptive complete | Initial holds | Exact ICS events / intended | Batch seconds |
|---|---:|---:|---:|---:|---:|
| 18 contrasts | 9/18 | 17/18 | 13 → 13 | 2/5 → 5/5 | 81.4 → 109.1 |
| 28 earlier examples | 19/28 | 28/28 | 23 → 22 | 4/6 → 6/6 | 132.0 → 161.7 |

The 18-case panel had 9/9 complete English notices and 8/9 Portuguese. In the 28-case panel both languages reached 14/14. Across these two known panels, classification was 46/46 and both nonempty precision and recall were 115/116. All proposed values and expected nonempty values count, including those outside the release slate. Initially approvable rows containing an error fell from four to zero. No previously correct field became wrong relative to 2.1. The candidate did not abstain on either panel. These small intentionally diagnostic samples have been used during development. The results cannot establish safety on unseen bulletins.

The no-follow-up control reached 10/18 and 17/28 complete rows. With the same field repairs, targeted questions added seven and eleven complete rows, respectively. On the 18 contrasts, the two updated ranges account for four time fields. The remaining five corrected values relative to that control were two classifications and three materials. On the 28 earlier notices, eight previously blank delivered fields were recovered. No notes or human edits contributed to these scores.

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
