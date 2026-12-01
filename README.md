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
