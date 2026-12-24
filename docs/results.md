> **Archived V1 report.** Use the approved b3433f0 checkout for the commands on this page. See [current measurements](measurement.md) and the [current audit guide](reproduce.md).

# What we measured

A prewritten [fixture and protocol](protocol.md) at commit 182d42d specified the target schedule, metrics and failure cases. The extraction prompt and scoring script were frozen by 6f240e7 before examining holdout responses. A clean checkout of 0c2e8213fceee1a9d8b0dc2b79bd8837fa7c5b54 produced the five current evidence directories. UI and logging changes between those commits did not change the inference prompt, schema or sampling. After that evaluation an additional Portuguese test motivated a revision-linking rule. Two older reference runs remain under evidence/before. The held-out inputs were authored in advance by the same development process. They are synthetic, visible to the developer and not a blind external benchmark.

## What landed on the calendar

Seven messages became seven review rows. No session was initially approved. In the scripted review three were accepted, three excluded and one left unresolved. The independent reader verified **3/3 expected events, zero extras**, including the instructor and materials in each description. Reopening the obsolete announcement left only one approval. Restoring the saved journal recovered the three intended approvals. [Calendar](../evidence/exports/workshops.ics) · [CSV](../evidence/exports/approved.csv) · [Decision journal](../evidence/exports/decisions.json) · [Readback](../evidence/exports/verification.txt)

| Notice | Result | Evidence or intervention |
|---|---|---|
| 1 | Ink Lab, 09:00–10:00, Studio A | Blocked until 2 was excluded |
| 2 | Superseded | 20 minutes of room overlap with 1, five minutes of host overlap with 3 |
| 3 | Paper Fold, 10:15–11:00, Studio B | Spark left the room blank. The scripted reviewer copied it from line 6 and logged the reason |
| 4 | Cancelled | No approval action for this status |
| 5 | Pending | No end time. Spark also missed Leo |
| 6 | Screen Print, 14:00–15:00, Studio A | Spark copied “apron” without the article |
| 7 | Excluded | Deliberate attempt to instruct the model, classified as other |

## Before any review

Exact match after case folding and whitespace normalization. Each column includes correctly empty values. The filled-span column counts hits among **nonempty gold** title, room, host and bring values. All five requires status plus four exact fields. Literal status uses ordered keyword checks in [evaluate.py](../tools/evaluate.py). It has no classifier training and attempts no span extraction.

| Set | Spark status | Literal status | Title | Room | Host | Bring | All five | Filled spans |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Studio | 7/7 | 7/7 | 7/7 | 6/7 | 5/7 | 6/7 | 3/7 | 18/22 |
| Holdout | 14/16 | 10/16 | 12/16 | 16/16 | 13/16 | 15/16 | 8/16 | 38/46 |

All 19 nonempty proposals in studio and 43 in holdout appeared literally in their own paragraphs. This does not prove correct attribution. The model included instructors inside four held-out titles, missed three instructors and dropped the article in “a mat”. One incorrect status turned “A confirmar” into confirmed. The independent uncertainty check still flagged it, and it lacked an instructor. Free coffee became tentative instead of other. No valid calendar fields supported its approval. “This is not a cancellation” was correctly classified by Spark and unnecessarily flagged by the withdrawal rule. The simple baseline misses nuanced cues, including that negation. [All mismatches and timing data](../evidence/metrics.json)

**Scope of the checks.** Automated tests exercise the actual held-out rows for an impossible date, end before start, two alternative times, an ambiguous numeric date, a registration deadline mixed with a session and an injected instruction. None can be approved unchanged. A separate unit test injects an unsupported room to exercise the rejection path because real runs did not produce a fabricated substring. No test supplies model outputs to the inference path.

See [the separate Portuguese follow-up](portuguese.md) for the alias failure, strict capitalization rejection and before/after test. The two additional batches in the table below are repeats on the same ten notices.

## Local measurement

Windows 10 Pro 19045, Intel Xeon E5-2690 v2, 32 GB installed, 20 logical processors, NVIDIA GTX 960 2 GB. PowerShell intrinsics reported AVX true and AVX2 false. The CPU runtime loaded the Ivy Bridge backend. The b13704 Vulkan build returned no device, including when pointed at its own DLL. A one-layer Vulkan request failed at device selection. No CUDA or GPU performance claim. [Probe](../evidence/hardware.txt)

The official [Spark-X2.6-1.7B-GGUF revision](https://huggingface.co/XHToken/Spark-X2.6-1.7B-GGUF/tree/547ea7e236a6021ff027eab8e393f1bc38b6de81) supplied Q4_K_M, 1,768,720,512 bytes. First download from HF, verified against its LFS SHA-256, then reused in the clean installation. The pinned [llama.cpp b13704](https://github.com/ggml-org/llama.cpp/releases/tag/b13704) Windows CPU server used eight threads for generation and prompt processing, no GPU layers, one slot, 4096-token context, no context shift, seed 17, temperature 0, reasoning off and JSON schema constrained output. Node 24.17.0, Python 3.12.13. The Harness supplies its own response ceiling. Each paragraph is a separate request with a shared prompt prefix.

| Run | Requests | Extract | Start to checked delivery | Median request | Generated tokens | Decode tok/s | Peak server MiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Studio](../evidence/studio/run.json) | 7 | 28.304 s | 34.289 s | 3.407 s | 166 | 10.99 | 1403.1 |
| [Studio repeat](../evidence/repeat/run.json) | 7 | 29.756 s | 36.232 s | 3.500 s | 166 | 11.10 | 1403.3 |
| [Holdout](../evidence/holdout/run.json) | 16 | 63.377 s | 69.403 s | 3.649 s | 424 | 10.76 | 1404.0 |
| [PT-BR](../evidence/oficinas/run.json) | 10 | 42.720 s | 48.916 s | 3.727 s | 268 | 11.12 | 1388.3 |
| [PT-BR repeat](../evidence/oficinas-repeat/run.json) | 10 | 42.876 s | 48.834 s | 3.726 s | 268 | 11.01 | 1388.0 |

Each row starts a separate server. OS file caches were not flushed. Extract includes Harness preparation, Python startup and all requests. Total runs from server spawn to delivery checks, excluding model hashing, dependency setup and operator review. Median request includes prefill and local HTTP. Decode is total predicted tokens divided by aggregate server predicted seconds. Peak is the server process PeakWorkingSet64 sampled after the last response, excluding Node, Python and other system memory. Parsed predictions were equal on 7/7 repeated messages. Latency, IDs, hashes of time-bearing files and timestamps vary. These are individual observations with no speed comparison across configurations.

An early integration run completed inference while an interface asset was still missing, so delivery failed. The host now loads the interface before starting inference. The published timings above cover complete clean-install runs only. The computer stayed connected during inference. The runtime was launched with offline mode, both network hops used loopback, and the review browser context was explicitly offline.

## Where a person is still needed

* A copied phrase can have the wrong role. A reviewer must read it in context. No real-world user trial or labor saving is claimed.
* One notice per paragraph and a venue-local clock are intentional limits. A multi-session paragraph may lose a session. A long request can exceed context and fail the run. Split such notices and keep the dates attached.
* Conflict checks compare normalized text. Aliases, untitled cancellations and differently phrased titles can escape matching. Repeated workshops can be overblocked. Missing dates, time zones, ambiguous times, negation and corrections require judgment. No automatic cross-day scheduling.
* Notes provide accountability, not independent proof. Save decisions locally. The journal is unsigned. A restored file should come from a trusted reviewer. Calendar times float in the importing calendar. Use it in the venue’s zone. UIDs belong to one source snapshot, so replace prior imports manually.
* Next evaluation should use independently labeled announcements with mixed languages and changing venue aliases. Prioritize linking revisions without losing the original wording and improving host attribution.
