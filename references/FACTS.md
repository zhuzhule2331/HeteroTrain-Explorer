# Evidence scope / 事实合同

- 2516 committed experimental SFT steps, 8,189,195,264 language parameters; 7939-token maximum real sequence in final committed report; no full-corpus epoch or production promotion.
- H: strict 8K fixed-sample historical ABBA 141.653759→265.394299 input tok/s; 16371 inputs and 17 targets; not a full real-corpus speedup.
- A: 32K synthetic one-step P10 BF16 + activation offload (reset optimizer), not real 32K training. 40K synthetic split-layer BF16 KV cache capacity passed, not 40K training. Physical residency not established. Real-long lab interrupted in PREFLIGHT; Chunked MLP GPU validation absent.
- A: 189 short evaluation cases DP1→DP2 wall 216.854→113.247 s, 1.914873×, 189 identical answers and reference NLL sum delta 0. Long DP1 interrupted; no long speedup claim.
- A: CPU thread search 12 threads/rank best sampled steady step 40.658s, not production replacement. 2-thread overlap native 10.45→8.47s; full step 41.33→40.74s. Small sample.
- Archive 339 inventory files verified, final server integrity recorded true. Binary training state and weights absent; native .cu/.cpp absent. Raw public-candidate license and semantic quality unverified.
