# Development measurements

Exact includes correctly absent fields. Precision and recall cover populated title, room, teacher and attendee material only. Eight includes status, date, start and end. A correction candidate has at least one wrong value. Holds refer to initial approval state. All rows still require a decision.

## Direction and responsibility

[Details and paired changes](contrast/scores.json)

| Host | Intent | Five exact | Eight exact | Precision | Recall | Rows to fix | Holds | Wrong but ready | ICS exact / exported / intended |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.0 | 16/18 | 10/18 | 8/18 | 44/50 | 44/48 | 10 | 11 | 6 | 1/5/5 |
| 2.0 | 16/18 | 11/18 | 9/18 | 45/50 | 45/48 | 9 | 13 | 3 | 2/5/5 |
| 2.1 | 16/18 | 11/18 | 9/18 | 45/50 | 45/48 | 9 | 13 | 3 | 2/5/5 |
| Direct questions | 18/18 | 13/18 | 13/18 | 45/50 | 45/48 | 5 | 13 | 3 | 2/5/5 |
| Role hints | 18/18 | 15/18 | 15/18 | 46/49 | 46/48 | 3 | 13 | 1 | 4/5/5 |
| First pass + repairs | 16/18 | 12/18 | 10/18 | 46/50 | 46/48 | 8 | 13 | 3 | 2/5/5 |
| 3.0 adaptive | 18/18 | 17/18 | 17/18 | 47/48 | 47/48 | 1 | 13 | 0 | 5/5/5 |

| Host | Calls | Prompt | Cached | Generated | Tokens | Batch s | Server MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1.0 | 18 | 3961 | 2941 | 469 | 4430 | 83.064 | 1404.6 |
| 2.0 | 18 | 3961 | 2941 | 469 | 4430 | 99.360 | 1404.4 |
| 2.1 | 18 | 3961 | 2941 | 469 | 4430 | 81.385 | 1404.8 |
| Direct questions | 31 | 6807 | 4573 | 586 | 7393 | 147.161 | 1439.6 |
| Role hints | 31 | 7108 | 4573 | 585 | 7693 | 131.991 | 1518.1 |
| First pass + repairs | 18 | 3961 | 2941 | 469 | 4430 | 82.947 | 1404.7 |
| 3.0 adaptive | 25 | 5575 | 3757 | 537 | 6112 | 109.123 | 1439.4 |

| Field | 2.1 exact | 3.0 exact | 3.0 precision | 3.0 recall |
|---|---:|---:|---:|---:|
| status | 16/18 | 18/18 | 18/18 | 18/18 |
| title | 16/18 | 17/18 | 14/15 | 14/15 |
| room | 18/18 | 18/18 | 16/16 | 16/16 |
| host | 18/18 | 18/18 | 15/15 | 15/15 |
| bring | 15/18 | 18/18 | 2/2 | 2/2 |
| date | 18/18 | 18/18 | 16/16 | 16/16 |
| start | 16/18 | 18/18 | 16/16 | 16/16 |
| end | 16/18 | 18/18 | 16/16 | 16/16 |

## Formerly reserved bilingual bulletin

[Details and paired changes](sealed/scores.json)

| Host | Intent | Five exact | Eight exact | Precision | Recall | Rows to fix | Holds | Wrong but ready | ICS exact / exported / intended |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.0 | 26/28 | 12/28 | 12/28 | 48/61 | 48/68 | 16 | 20 | 5 | 2/5/6 |
| 2.0 | 26/28 | 19/28 | 19/28 | 60/66 | 60/68 | 9 | 22 | 2 | 4/5/6 |
| 2.1 | 26/28 | 19/28 | 19/28 | 60/66 | 60/68 | 9 | 23 | 1 | 4/5/6 |
| Direct questions | 28/28 | 27/28 | 27/28 | 68/69 | 68/68 | 1 | 22 | 1 | 5/6/6 |
| Role hints | 28/28 | 26/28 | 26/28 | 67/69 | 67/68 | 2 | 22 | 2 | 4/6/6 |
| First pass + repairs | 26/28 | 17/28 | 17/28 | 56/62 | 56/68 | 11 | 23 | 1 | 4/5/6 |
| 3.0 adaptive | 28/28 | 28/28 | 28/28 | 68/68 | 68/68 | 0 | 22 | 0 | 6/6/6 |

| Host | Calls | Prompt | Cached | Generated | Tokens | Batch s | Server MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1.0 | 28 | 6013 | 4671 | 733 | 6746 | 116.883 | 1388.6 |
| 2.0 | 34 | 7166 | 5351 | 774 | 7940 | 130.781 | 1440.5 |
| 2.1 | 34 | 7166 | 5351 | 774 | 7940 | 131.994 | 1440.9 |
| Direct questions | 45 | 9559 | 6847 | 857 | 10416 | 171.253 | 1442.8 |
| Role hints | 45 | 9772 | 6847 | 857 | 10629 | 175.549 | 1443.4 |
| First pass + repairs | 28 | 6013 | 4671 | 733 | 6746 | 117.197 | 1388.6 |
| 3.0 adaptive | 43 | 9197 | 6575 | 841 | 10038 | 161.683 | 1442.8 |

| Field | 2.1 exact | 3.0 exact | 3.0 precision | 3.0 recall |
|---|---:|---:|---:|---:|
| status | 26/28 | 28/28 | 28/28 | 28/28 |
| title | 26/28 | 28/28 | 22/22 | 22/22 |
| room | 24/28 | 28/28 | 22/22 | 22/22 |
| host | 26/28 | 28/28 | 22/22 | 22/22 |
| bring | 26/28 | 28/28 | 2/2 | 2/2 |
| date | 28/28 | 28/28 | 20/20 | 20/20 |
| start | 28/28 | 28/28 | 16/16 | 16/16 |
| end | 28/28 | 28/28 | 16/16 | 16/16 |

## Older bulletins, separate runs

Only five-field labels exist here. V1 archives use a different Python patch version and the V2.0 development run combined the inputs. Both are omitted from this split comparison. [Per-notice outcomes](historical.json)

| Input | V2.1 | V3.0 | V3.0 calls | V3.0 s |
|---|---:|---:|---:|---:|
| studio | 6/7 | 7/7 | 10 | 55.274 |
| holdout | 13/16 | 14/16 | 19 | 85.175 |
| oficinas | 8/10 | 10/10 | 13 | 59.82 |
