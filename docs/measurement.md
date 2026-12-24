# What still needs a coordinator?

**V2.0 evaluation.** The links here open the measured versions. [V2.1 replication and live control](integrity.md) show how the current desk handles the same suggested values.

In a new bilingual bulletin, 19 of 28 notices arrived with all eight values correct, up from 12. The largest gain was in workshop titles. A coordinator would still need to check all 28 notices. In particular, **notice 24 offers the old room for approval**. Try it in the [new desk](../trials/sealed/choice/review.html) and compare with the [original desk](../trials/sealed/base/review.html).

[Field scores and costs](../trials/sealed/scores.md) · [Exact errors, transitions and controls](../trials/sealed/metrics.json) · [Reproduction](reproduce.md) · [Design experiments](experiments.md)

## Where the improvement came from

| Before any decision | Approved V1 | V2 |
|---|---:|---:|
| All five semantic labels correct | 12/28 | 19/28 |
| All five plus date, start and end correct | 12/28 | 19/28 |
| English / Portuguese, complete notices | 6/14 and 6/14 | 9/14 and 10/14 |
| Intent correct | 26/28 | 26/28 |
| Correct among proposed content values | 48/61 | 60/66 |
| Correct among required content values | 48/68 | 60/68 |
| Required values left empty | 9 | 4 |
| Notices with a semantic mismatch | 16 | 9 |
| Approve button initially disabled | 20 | 22 |

The [first responses](../trials/sealed/choice/trace.json) produced identical five-field predictions across versions. The model first got 12 whole rows and 48 populated content fields right. Six more Spark decisions recovered André, Paula, Elisa and Pátio. One instructor question returned blank, and the intent check repeated an incorrect confirmation. Applying only the accepted answers to the raw readings gives **13 whole rows and 52 populated hits**. The final desk reaches **19 and 60** after source checks, separating roles, shortening spans and restoring material wording. This stage breakdown replays recorded field transitions for scoring. It does not establish how a different combination of interventions would perform.

Compared with V1 delivery, V2 fixed 12 values, including five of nine omissions. No previously correct value became wrong in this sample. One incorrect first-pass venue became a blank during validation. A blank where a venue was required remains an error. The scorer counts correctly absent values toward exact matches only. Content includes title, room, instructor and attendee material. Intent is separate. Exact matching ignores case and repeated whitespace. Literal date and clock parsing matched this fixture, including expected blanks for ambiguity.

## What can go wrong

* **Old versus new.** Notice 24 says “de Sala 7 para Sala Coral”. Both versions take Sala 7 and label the change confirmed. V2 allows approval. This row was outside the calendar test. A matching source span alone cannot establish its role.
* **Wrong subject.** In notice 7 Spark merges the instructor into a cancelled title. In 15 it attaches a verb to Sara. Notice 14 loses part of its title despite two recovered fields. In 6 and 18 the room remains missing.
* **Instructions inside a notice.** In 10 a non-event is classified as confirmed twice. The desk flags instruction-like text and missing evidence. This is a classification failure even though approval was blocked.
* **References.** The desk linked 4/4 specified preceding notices, up from 2/4. This measures target coverage only. The [studio demo](walkthrough.md) shows a false link to Clay Time. Links prompt comparison, never automatic inheritance.
* **Review effort.** Fewer rows differ from the key, yet more approvals start disabled. Neither count estimates person-hours or the number of meetings a person should publish. Some notices are deliberate withdrawals.

## Calendar handoff

The offline browser tried only the [six preselected IDs](../lab/sealed/calendar.json), with no typed fields or notes. The [independent reader](../lab/readback.py) checked IDs, uniqueness, line lengths, floating times, date, title, location and description in the downloaded files. [Readback details](../trials/sealed/readback.json)

| Outcome | [V1 calendar](../trials/sealed/base/audit.ics) | [V2 calendar](../trials/sealed/choice/audit.ics) |
|---|---:|---:|
| Exported / intended | 5/6 | 5/6 |
| Exact / exported | 2/5 | 4/5 |
| Exact / intended | 2/6 | 4/6 |
| Unexpected IDs | 0 | 0 |

Both omit 23 because Varanda was missed. Both treat included supplies as an attendee requirement in 28. V2 fixes the descriptions or title in 3 and 13. The test exercises a known slate. It cannot establish that every possible approval would be safe.

**Separate exercise after scoring.** A scripted reviewer supplied Varanda and cleared the two supplied-material claims in 23 and 28, with reasons. These three known edits produced six correct entries. They contribute zero credit to the inference scores. [Decision history](../trials/sealed/assisted/decisions.json) · [CSV](../trials/sealed/assisted/approved.csv) · [Calendar](../trials/sealed/assisted/audit.ics)

## Experimental boundaries

The [protocol](../lab/protocol.md) was committed at 9a6b2c1. We used all earlier 33 messages for development. The selected product froze at 7555a87. A [separate generator](../lab/make_bank.py) then created the bilingual synthetic bulletin, role labels and calendar expectations. Commit fe6af31 fixed the [digests and seed](../lab/sealed/lock.json) before either run. Hosts were staged from b3433f0 and 7555a87 with only the bulletin as task input. The generator and evaluator were separate processes with the same author. There was no independent human labeling or real customer traffic. The 14 examples per language share patterns. Results are descriptive. This bank is now public within the project and can only support replication in future work.

Both fresh processes used the same Windows Xeon E5-2690 v2, eight CPU threads, no GPU, llama.cpp b13704, official Spark-X2.6-1.7B Q4_K_M at 547ea7e236a6021ff027eab8e393f1bc38b6de81 and SparkACEHarness at 241b2d51e9c5c8c6a12287e90ab6e1eddf0f18a6. One slot, 4096 context, seed 17, temperature zero, reasoning off. The intervention changes follow-up requests and their schemas, field reconciliation and context links. [Baseline receipts](../trials/sealed/base/run.json) · [Candidate receipts](../trials/sealed/choice/run.json)

Calls rose from 28 to 34. Prompt plus generated tokens rose from 6,746 to 7,940, counting cached prompt tokens once. Batch time rose from 116.883 to 130.781 seconds, measured from process launch through delivery checks, excluding the initial weight hash and review. Peak server working set rose from 1,388.6 to 1,440.5 MiB. This excludes other processes. One observation per arm, baseline first, no cache flush. No claim about other hardware, repeat-run variance or production savings.
