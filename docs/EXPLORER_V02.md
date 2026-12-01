# Explorer v0.2 — Local research workspace

Run from the repository root, Python 3.10+:

```sh
python launch_demo.py
```

The launcher binds only `127.0.0.1`, chooses the first free port in 8765–8784, prints a clickable address and tries to open the default browser. Windows/WSL browser opening is best effort; use the printed URL if automatic opening fails. Stop with Ctrl+C. Use `--port 0` for an OS-assigned port, `--port 9000` for an explicit port, or `--no-browser` to disable auto-open. No dependency installation, GPU, model, credential or cloud service is required. The launcher serves only the reviewed HTML and two local API endpoints; it is not a general file server.

Opening `demo/index.html` directly remains supported. Static hosting is also possible, but archive verification is disabled there; it requires the local launcher or the existing CLI. No Pages deployment is performed.

## Tools and assumptions

| Tool | Calculation or action | Boundary |
|---|---|---|
| Training memory | BF16 weights, gradients, two moments; optional CPU FP32 master; local resident shard count | Static only, excludes activations, communication, temporary allocations, allocator and driver residency |
| KV Cache | 2 × batch × sequence × layers × KV heads × head_dim × bytes | Ideal dense tensor; split by layer; excludes metadata and quantization scales |
| Communication | DP ring all-reduce; FSDP full-shard; classic TP; adjacent PP boundary; CP forward KV ring | Logical sends and assumed bandwidth; not measured time, topology model or implementation claim |
| Optimizer | Serial C+G vs ideal max(C,G)+overhead; recorded serial/overlap comparison | No shared-bandwidth model; native and full-step scope separate |
| Benchmark | Median, nearest-rank P95, speedup, warmup exclusion | User must ensure identical workload and correctness; no statistical inference |
| Logs | Local browser parsing, concatenated JSON, observed step/rank coverage, duplicates and malformed fragments | Not training success; expected step list is not inferred; max 2 MiB |
| Evidence | Existing inventory verifier with bounded gzip input and a local API | 16 MiB compressed, 128 MiB expanded, 10,000 members; internal hashes are not an authenticity signature |
| Cases & Skill | Frozen aggregate evidence, local Skill setup | No new GPU measurements or changes to the training engine |

All browser metrics are embedded from `data/recorded_metrics.json`; `test_embedded_metrics_match` checks exact semantic equality. The v0.1 CLI and frozen claims are unchanged. Communication and scheduling tools are new browser-only educational calculators.

## Local archive handling

The verifier sends the user-selected gzip bytes only to the same-origin loopback server, limits request size, bounds decompression, uses a temporary directory, rejects unsafe members through the existing verifier and does not extract member files or execute archive contents. The temporary compressed/uncompressed container files are removed when the request finishes normally or with a caught error; abrupt process termination can leave temporary files. The UI compares the archive SHA256 against the known official archive hash. No arbitrary local path API, no directory listing, no CORS, and no persistent private request log. This is a local tool, not a hardened multi-user service; do not expose it publicly or use it behind a public proxy.

## Validation

```sh
python -m unittest discover -s tests -v
python heterotrain_explore.py budget
python launch_demo.py --help
```

Optional browser smoke test (requires Playwright and installed Chromium, not a runtime dependency):

```sh
python tests/browser_smoke.py
# Optional: also verify the original private archive, kept outside Git.
python tests/browser_smoke.py --archive /path/to/private.tar.gz
```

Use `CHROMIUM_PATH=/path/to/chromium` for a system Chromium. `--static` tests the UI in a blank browser page without the HTTP integration. Tests cover navigation, presets, invalid inputs, all communication strategies, benchmark samples, malformed/concatenated logs, narrow viewport, and no external page requests. In local HTTP mode the optional archive check expects the official 339-file TianBao package.

The development environment's Chromium policy blocked direct loopback/file navigation. Static Chromium UI tests and real HTTP API tests were run separately; Windows/WSL auto-open and the combined browser-to-server upload flow need owner acceptance. No GPU tests or remote deployment were performed.
