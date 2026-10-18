# P2-11 — CPU runtime and output footprint

Measured 2026-10-18 in the managed Linux x86_64 workspace, 5 online vCPUs
reported as **AMD EPYC 9V74 80-Core Processor**, Python 3.12.14,
FFmpeg/FFprobe 7.1.5, Ultralytics 8.4.182, PyTorch 2.5.1+cpu. YOLO11n-pose
ran with `device=cpu`, `imgsz=640`, detection confidence 0.25, at **3
samples/s**. Timings below are end-to-end CLI wall time after Python startup
through input hashing/probing, decoding, inference, artifacts and manifest.
The cold and warm benchmark runs were sequential, using an isolated ignored
cache directory and otherwise the pinned observation configuration.

| Run | Input duration / samples | Cache | End-to-end CLI time | Measured inference+decode+observation inside cold run | Peak process RSS | Bundle size |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Reference cold | 34.066667 s / 103 | miss | 12.075 s | 7.433 s | 490.4 MiB | 6,918,446 bytes |
| Reference warm | 34.066667 s / 103 | hit | 3.254 s | no inference; cached metadata still records cold 7.433 s | not independently measured | 6,918,445 bytes |
| Execution full, earlier sequential run | 19.8 s / 60 | miss | 7.953 s | 5.097 s | 465.2 MiB | 4,060,740 bytes |

Reference cold and warm bundles are
`.artifacts/phaselens/runs/p2-benchmark-cold/` and
`.artifacts/phaselens/runs/p2-benchmark-warm/`. The warm bundle copies
`metadata.json` from the cold run as semantic cache data, so its stored
`processing_seconds` and RSS are **not warm-run measurements**. The CLI
`wall_seconds` is freshly timed for every invocation. `ru_maxrss` is the
whole-process peak, not an attribution to just the model. Source frame
probing and SHA-256 checks explain much of the nonzero cache-hit time.

The final reference/execution gate jobs were deliberately started in
parallel and took 43.2/37.3 s under shared CPU contention; those numbers are
not used as the sequential baseline. These are batch CPU measurements, not
a camera-to-feedback latency benchmark or evidence of real-time behavior.
The [draft observation-method chapter](../thesis/03-observation-pipeline.md)
states the estimator and uncertainty assumptions.
