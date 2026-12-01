# HeteroTrain Explorer

**An evidence-driven AI infrastructure toolkit for distributed LLM training.**

面向 AI Infra 的训练容量规划、性能归因、分布式事件解析、证据校验与 Agent Skill。Derived from the TianBao heterogeneous training research on dual RTX 3090 GPUs. Runs locally on CPU, without model weights or a GPU.

## What you can explore

| Tool | Purpose |
|---|---|
| Capacity Explorer | Static CPU/GPU training-state and inference KV-cache budgeting |
| Benchmark Comparator | Same-workload speedup and latency reduction |
| Event Inspector | Rank/step coverage and concatenated JSON log parsing |
| Evidence Verifier | Read-only inventory, size and SHA-256 checks for private archives |
| Agent Skill | Evidence-first diagnosis, analysis and claim review |
| Browser Demo | Interactive capacity and recorded benchmark exploration |

## Research evidence

| Observation | Scope |
|---|---|
| 2,516 committed SFT steps | 8.19B language-backbone parameters; longest real sequence 7,939 tokens |
| 141.65 → 265.39 input tok/s | Historical fixed-sample 8K ABBA; not an end-to-end real-corpus speedup |
| 32K training capacity | Synthetic single update, reset BF16 AdamW, activation offload |
| 40K inference capacity | Synthetic split-layer BF16 KV-cache experiment; eight decode steps |
| 1.915× evaluation speedup | 189 short cases, DP1 → DP2; 189 identical answers, NLL-sum delta 0 |

See [evidence scope](references/FACTS.md) and [recorded metrics](data/recorded_metrics.json). The long real-corpus lab was interrupted before training. No production promotion or 40K training success is claimed.

## Quick start

### One-click research workspace (v0.2)

```bash
python launch_demo.py
```

The launcher automatically selects a free loopback port, prints a clickable URL and tries to open the default browser. Open the printed link if WSL/browser integration cannot start it. Press Ctrl+C to stop. Optional flags: `--no-browser`, `--port 0` (OS assigned), `--port 9000` (explicit).

The new browser workspace includes training-state breakdown, KV cache, DP/FSDP/TP/PP/CP communication estimates, optimizer overlap, benchmark statistics, multi-rank log inspection, local evidence verification, and project case studies. The new communication/optimizer models are educational assumptions, not historical implementations or GPU measurements. The original CLI remains compatible. Archive verification in the browser requires the local launcher; static HTML remains usable for all other tools. See [v0.2 guide](docs/EXPLORER_V02.md).

### CLI (unchanged)


Python 3.10+; standard library only.

```bash
python heterotrain_explore.py budget
python heterotrain_explore.py budget --resident 964732160 --no-master --context 32768
python heterotrain_explore.py compare 216.85394798405468 113.24716718296986
python heterotrain_explore.py events examples/interleaved_demo.log
python heterotrain_explore.py metrics
python -m unittest discover -s tests -v
```

Open [`demo/index.html`](demo/index.html) in a browser. No server or network is required. For local private evidence, run `python heterotrain_explore.py verify /path/to/private.tar.gz`. Verification covers included archive bytes, not absent model weights.

## Agent Skill

[`skills/heterotrain-explorer/SKILL.md`](skills/heterotrain-explorer/SKILL.md) defines a reusable evidence-first workflow. Load it in a compatible agent environment and point the agent to this repository. It does not grant GPU execution, publication or server access. Keep evidence outside the repository.

## Repository layout

```text
heterotrain_explore.py   # CPU-only CLI
data/                   # aggregate metrics
demo/                   # browser demo
examples/               # small teaching fixtures
skills/                 # agent workflow
references/             # scope of claims, not raw source
tests/                  # CPU unit tests
docs/                   # validation and publication guide
.github/workflows/      # CPU CI
```

## Boundaries

Static budgets exclude activations, communication buffers and transient tensors. Allocated/reserved memory does not prove physical residency. Event coverage does not prove a successful training step. The toolkit never launches, resumes or kills training jobs. It is not a portable training engine.

The separate training-system repository is [TianBao-HeteroTrain](https://github.com/zhuzhule2331/TianBao-HeteroTrain). It contains curated historical source references and training-system documentation; this Explorer repository does not duplicate private source material. Model weights, private logs, prompts, token arrays and raw corpora are not included. Original Explorer code and documentation use the Non-Commercial Research and Portfolio License; third-party terms remain unchanged.
