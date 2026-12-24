# What happens when a pending notice changes?

Open the [current review desk](../trials/maintenance/studio/review.html) from an extracted copy and restore [the scripted decisions](../trials/maintenance/exports/decisions.json). Select the pending Book Arts notice and give it Studio A from 09:00 to 10:00. Ink Lab had that room. Its approval returns to review immediately. Paper Fold and Screen Print can still be exported. Save the journal and open it again to continue resolving the conflict.

![A new room collision sends notice 1 back to review while the other two approvals remain valid](../trials/maintenance/images/revoked.png)

## Decisions and conflict checks

| Offline browser exercise | V2.0 | V2.1 |
|---|---|---|
| Edit notice 5 to overlap notice 1 | Stale approval | 1 returns to pending |
| Reset a pending title into a conflict | Stale approval | 1 returns to pending |
| Export after either collision | Disabled | Only 3 and 6 |
| Save and restore after either collision | Journal rejected | Both round trips match |

The [browser regression](../lab/journal.mjs) repeats both failures in the archived desk and checks the new release. Reset uses a separate scenario in which a reviewer corrected the title of notice 1, then restored the original title of 5. Revocation retains edits and notes. Removing a collision never grants approval automatically. Inconsistent journals are still rejected without replacing the current review. [Observed results](../trials/maintenance/journal.json)

The desk compares names without diacritics for conflicts and cross-references. The original spelling stays in the source, highlighted spans, model output and public programme. A change or withdrawal warning can now connect notices even if Spark says confirmed. For example, [the Portuguese desk](../trials/maintenance/oficinas/review.html) links Foto to Fotografia and identifies the change language in notice 7. Accent folding may also conflate distinct names. Verify the actual identity before excluding a notice.

The [Portuguese browser check](../trials/maintenance/comparison.json) compares two runs of the early desk before the alias fix with two fresh 2.1 runs. First readings match. The old desk blocked 9 of 10 notices and the current one blocks all 10. **V1 already caught that alias after its original fix.** The new regression tests cover disagreement between status and alerts and accented references. No extraction gain is claimed for the earlier alias fix.

## Separating the interventions

**Integrity.** A fresh run on the same 28 inputs repeated all 28 first readings and six follow-up answers from V2.0. All delivered values matched. Notices 16, 24 and 26 gained change warnings. The number initially held went from 22 to 23. In [notice 24](../trials/maintenance/choice/review.html) Spark still proposes Sala 7 instead of Sala Coral. A note is now required to approve it. That changed gate earns no extraction credit. Both desks exported five of the six preselected events without edits. Four matched completely, notice 23 was missing and 28 still asked attendees to bring supplies already provided.

**Extra Spark calls.** We also ran a [live first-pass-only control](../trials/maintenance/single/trace.json) and the [full host](../trials/maintenance/choice/trace.json) on the same machine. Both used the official Harness and identical first readings, guards, candidate validation and field reconciliation. The control disables the question generator in a separate staged skill. Neither arm reads archived responses. The scorer verifies the skill and UI digests against the delivered files.

| Known bilingual input | Single reading + field repairs | Full release |
|---|---:|---:|
| Entirely correct notices | 17/28 | 19/28 |
| Correct among proposed content values | 55/62 | 60/66 |
| Correct among required content values | 55/68 | 60/68 |
| Required values left blank | 8 | 4 |
| Requests | 28 | 34 |
| Prompt tokens including cached prefix | 6,013 | 7,166 |
| Cached tokens | 4,671 | 5,351 |
| Generated tokens | 733 | 774 |
| Batch seconds | 111.171 | 131.994 |
| Peak server working set in MiB | 1,389.4 | 1,440.9 |

Four recovered spans enabled five correct field changes overall. In notice 5, recovering the instructor also let the boundary check separate the name from the title. No correct field regressed. The targeted questions improved two complete notices with reconciliation enabled. The earlier analysis measured one additional complete notice before reconciliation. These effects overlap. Neither intervention improved the calendar on this particular six-ID slate.

Both runs used the same CPU, model, quantization, runtime and sampler as the [original comparison](measurement.md). The full product ran first. A single timed batch per arm on a shared workstation, with other checks running intermittently, cannot establish a stable latency difference.

The 28 synthetic examples were reserved for the original comparison and have since been inspected. These later runs are replications on known inputs. No new generalization or labor-saving claim follows. The [plan](../lab/maintenance.md), [raw first-pass audit](../trials/maintenance/first-pass.json) and [comparison data](../trials/maintenance/integrity.json) keep these results separate from the [V2 measurements](measurement.md). The first-pass audit reports only initial response tokens. Use the comparison data for complete request costs.

## Delivery and setup

* The iCalendar writer removes forbidden ASCII controls from text before escaping and UTF-8 folding. Offline tests include a manually edited journal. This is an export safeguard and leaves the recorded suggestions intact.
* Rerunning setup retries a failed first fetch in an empty Harness checkout. It refuses to replace a different revision or an occupied, uninitialized working tree. [Offline installation test](../test/setup.ps1)
* The current bundle advertises HEAD and historical branches and tags. The [bundle check](../tools/bundle.py) performs a default clone, verifies the checked-out revision and checks Git objects and rollback points. Use the new archive for a default clone. Earlier packages remain byte-for-byte unchanged.
* Chrome or Edge is needed for the browser walkthrough. The Apache license retains the standard appendix. See [reproduction](reproduce.md) for setup and checks.

The independent review by Gemini Neon Alto addressed the original project. The post-review regression tests and measurements here are project checks, with no second external sign-off.
