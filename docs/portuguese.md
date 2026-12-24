> **Archived V1 report.** Use the approved b3433f0 checkout for the commands on this page. See [current measurements](measurement.md) and the [current audit guide](reproduce.md).

# When Foto means Fotografia

A volunteer has two notices for Caio. One offers **Fotografia** at 14:00. The next changes **Foto** to 16:00 and explicitly calls it a nickname for Fotografia. There is no time overlap. A calendar with both slots might look plausible.

The ten-notice [Portuguese bulletin](../examples/oficinas.txt) and [expected labels](../examples/oficinas-gold.json) were fixed in 2742e8b before this follow-up. This is a targeted development set, separate from the initial sixteen held-out messages. The English keyword baseline is a particularly weak comparator for Portuguese. No claim about general bilingual performance follows.

## Before

The first version compared normalized titles and overlapping intervals. It showed notice 6 as ready to approve even though 7 moved it. No auto-approval occurred. An operator could nevertheless accept the stale slot. Try the [original file](../evidence/before/oficinas/review.html) locally.

![Earlier desk showing notice 6 as ready](../evidence/images/alias-before.png)

## After

The rule now tests whether a change or cancellation quotes the complete earlier title as a sequence of words, ignoring case and punctuation. A potential match blocks both claims until a person resolves one. The system does not silently merge them. Select the linked notice in the [revised desk](../evidence/oficinas/review.html).

![A source reference now links the differently named sessions](../evidence/images/alias-after.png)

## Did the model change?

The local Spark responses were identical across **four real inference runs** on the same ten paragraphs. Two runs used the original desktop (6d74e03), two used the revision (0c2e821). The [browser comparison](../tools/compare.mjs) checks model digest and revision, runtime executable hash, Harness commit, machine CPU, sampler, launch options except for ephemeral port, prompt, schema, notice text and raw output. It inspects the live approval button on every notice in each downloaded file. In each original run 9/10 were blocked on first inspection, including the duplicate and the withdrawal. In each revised run 10/10 were blocked, including notice 6. This targeted set intentionally contains no safe standalone entry. The difference is one newly caught stale claim per run. [Recorded decisions before any operator action](../evidence/comparison.json).

Spark matched 9/10 statuses and 29/33 expected nonempty field spans. Six rows matched all five labels. It missed the Ateliê and omitted Bia from the cancellation. It classified a tentative session as confirmed. The clock check flagged the UTC session, and the missing date and alternative times remained unresolved.

A separate trade-off appears in notice 3. Spark returned “Oficina Gravura”. The source contains “oficina Gravura” with a lowercase initial. The strict span check rejected one of 31 nonempty proposals because its capitalization differed. That is a literal mismatch, not evidence of fabricated meaning. A reviewer can type Gravura, document the correction and exclude the two obsolete copies. This makes the precision cost visible.

The link rule can overblock generic names. It will miss a nickname that never mentions the original title. Always check identity with the organizer. The extra rule was developed after seeing these inputs. It needs independent validation on new examples.

### Recheck

Run the commands in [the audit guide](review.md) with both Portuguese batches. The included before files are the historical controls. To regenerate the controls in a separate checkout use the Git bundle at 6d74e03 with copies of the current oficinas.txt file. Save each run to a distinct output folder. Pass the new and control parent folders to `node tools/compare.mjs NEW BEFORE`.
