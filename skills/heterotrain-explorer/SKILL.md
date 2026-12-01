---
name: heterotrain-explorer
description: Inspect TianBao HeteroTrain training evidence, calculate memory and KV budgets, analyze rank events and benchmark comparability, and produce evidence-grounded AI Infra explanations without launching experiments.
---

# HeteroTrain Explorer

Use when asked to explain a training pipeline, verify a final evidence archive, diagnose a failed run, plan theoretical capacity, compare metrics, or review release candidates. Do not use to start, resume, kill, delete or publish jobs. The project is frozen at Step2516.

## Workflow

1. Establish scope: exact source name, run ID, step, workload, dtype, world size, placement, real-vs-synthetic, evidence availability. Read current source/report, not stale summaries. Keep private archive outside the Git repo.
2. From repository root, run `python heterotrain_explore.py verify /path/to/private.tar.gz` when archive supplied. This verifies included file bytes only; actual model weights are absent. Never extract untrusted tar members blindly.
3. Use `python heterotrain_explore.py metrics` for the published aggregate candidate; `budget` for theoretical static state; `compare BASELINE CANDIDATE` for same-workload times; `events LOG` for coverage (not pass/fail). All are CPU-only standard library.
4. Check independent per-rank events, optimizer coverage, successful markers, exit status, failure class, commit manifest, hash and scope. A missing marker can be parser failure, not failed computation; guard exit is not OOM. No active process does not mean success.
5. Separate A (direct final file), H (historical ledger), D (derived), N (not implemented/verified). Distinguish allocation/reservation/driver free; no physical residence claim without independent evidence. Distinguish step/native/optimizer/eval latency; use input vs supervised tokens correctly.
6. Output: facts table, sources (relative path plus hash where possible), comparison limitations, next read-only check. If absent, state missing source; do not invent kernels or claim full-model multimodal training. Never automatically promote model quality.
7. For publication, use `docs/PUBLISH.md`. No raw prompts, token arrays, checkpoint states, logs, private archives, UUIDs, model shards or credentials in Git. Ask for rights/target repo approval before push.

## Reference

`references/FACTS.md` freezes claims and limitations. Historical training sources are maintained separately and are not included in this toolkit. `demo/index.html` offers a local interactive budget explorer. `data/recorded_metrics.json` is aggregate evidence. See `docs/PUBLISH.md` for release procedure.

## v0.2 local research workspace

Run `python launch_demo.py` from the repository root for the browser workspace. The owner may open the printed local URL. Treat new communication and overlap calculators as teaching estimates, not measured GPU results. Archive verification is loopback-only; never send private evidence to a remote service. See `docs/EXPLORER_V02.md`.
