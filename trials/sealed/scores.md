# Paired field and delivery scores

Exact match after case folding and whitespace normalization. Precision counts correct nonempty values divided by all proposed values. Recall counts them against all expected nonempty values. Exact includes correctly absent values. Date and time are literal parser values. No review edits enter these scores.

| Field | V1 exact | V2 exact | V1 precision | V2 precision | V1 recall | V2 recall |
|---|---:|---:|---:|---:|---:|---:|
| status | 26/28 (92.9%) | 26/28 (92.9%) | 26/28 (92.9%) | 26/28 (92.9%) | 26/28 (92.9%) | 26/28 (92.9%) |
| title | 20/28 (71.4%) | 26/28 (92.9%) | 14/21 (66.7%) | 20/22 (90.9%) | 14/22 (63.6%) | 20/22 (90.9%) |
| room | 23/28 (82.1%) | 24/28 (85.7%) | 17/18 (94.4%) | 18/19 (94.7%) | 17/22 (77.3%) | 18/22 (81.8%) |
| host | 23/28 (82.1%) | 26/28 (92.9%) | 17/18 (94.4%) | 20/21 (95.2%) | 17/22 (77.3%) | 20/22 (90.9%) |
| bring | 24/28 (85.7%) | 26/28 (92.9%) | 0/4 (0.0%) | 2/4 (50.0%) | 0/2 (0.0%) | 2/2 (100.0%) |
| date | 28/28 (100.0%) | 28/28 (100.0%) | 20/20 (100.0%) | 20/20 (100.0%) | 20/20 (100.0%) | 20/20 (100.0%) |
| start | 28/28 (100.0%) | 28/28 (100.0%) | 16/16 (100.0%) | 16/16 (100.0%) | 16/16 (100.0%) | 16/16 (100.0%) |
| end | 28/28 (100.0%) | 28/28 (100.0%) | 16/16 (100.0%) | 16/16 (100.0%) | 16/16 (100.0%) | 16/16 (100.0%) |

## Error attribution

Five labels = status, title, room, host and attendee material. The middle stage applies accepted Spark answers to the first pass, before deterministic boundary work. Eight values include the date and time pair. A title that is absent in an implicit update should stay blank. Context links are scored separately.

| Stage | Five correct | Content precision | Content recall | Missing expected spans |
|---|---:|---:|---:|---:|
| Original first pass | 12/28 | 48/63 (76.2%) | 48/68 (70.6%) | 7 |
| V1 delivered | 12/28 | 48/61 (78.7%) | 48/68 (70.6%) | 9 |
| V2 first pass | 12/28 | 48/63 (76.2%) | 48/68 (70.6%) | 7 |
| With Spark follow-ups | 13/28 | 52/67 (77.6%) | 52/68 (76.5%) | 3 |
| V2 delivered | 19/28 | 60/66 (90.9%) | 60/68 (88.2%) | 4 |

| Batch | Five correct | Eight correct | Needs a content correction (five) | Initial gate holds |
|---|---:|---:|---:|---:|
| V1 | 12/28 | 12/28 | 16 | 20 |
| V1 EN | 6/14 | 6/14 | 8 | — |
| V1 PT | 6/14 | 6/14 | 8 | — |
| V2 | 19/28 | 19/28 | 9 | 22 |
| V2 EN | 9/14 | 9/14 | 5 | — |
| V2 PT | 10/14 | 10/14 | 4 | — |

## Resource use

| Version | Model calls | Prompt tokens | Cached prefix | Generated | Prompt + generated | Extraction s | Total s | Peak server MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 | 28 | 6013 | 4671 | 733 | 6746 | 110.904 | 116.883 | 1388.6 |
| V2 | 34 | 7166 | 5351 | 774 | 7940 | 124.569 | 130.781 | 1440.5 |

## Calendar readback

The scripted reader clicks only predeclared source IDs with approval enabled. It never edits content or bypasses a warning. No account, invitation or live import. Exact counts require all expected fields, including the description.

| Version | Expected | Exported | Exact | Omitted | Unexpected | Wrong field IDs | Linked prior notices |
|---|---:|---:|---:|---|---|---|---:|
| V1 | 6 | 5 | 2 | [23] | [] | ['13', '28', '3'] | 2/4 |
| V2 | 6 | 5 | 4 | [23] | [] | ['28'] | 4/4 |

Linked prior notices count expected targets present among conflict links. A link is a review prompt, not a correct inheritance decision. All claims still require human review. [Detailed transitions](metrics.json) · [Independent calendar checks](readback.json)
