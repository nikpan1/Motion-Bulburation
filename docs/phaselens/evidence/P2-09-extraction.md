# P2-09 — CLI, cache and failure provenance

The [extraction guide](../observation-extraction.md) gives the local install,
weight verification and two actual manifest-backed CLI commands. An output
directory contains canonical `pose.json`, raw detector outputs, source-frame
mapping, quality/normalization/biomechanical and optional correction views,
`metadata.json`, a contact-sheet PNG and `run-manifest.json`. `success.json`
hashes each semantic artifact. The content-addressed cache key includes
video SHA-256, source crop, chosen indices, full configuration, model weight
SHA-256, pipeline version and source-code digest. A hit verifies all artifact
hashes and the local pinned model before copying to a fresh run directory;
the new run manifest records `cache_hit=true`.

Real reference gate run: key
`941575fd8c3d9b8f0750d1fe43d2cde217b37009b30eca771530397dc2326c9f`,
`cache_hit=false`. Same input to `p2-reference-gate-warm` produced the same
key, `cache_hit=true`, and a new run ID. Changing `min_joint_score` from
0.30 to 0.40 on the execution produced key
`08f15453f3645a77a3cb19a250da9a599b20385bb3ff5ab6d71b06f187cc6346`
and `cache_hit=false`; observed slots fell from 900 to 880. The synthetic
CLI integration test also changes sample FPS and verifies a cache miss.

`p2-missing-model` reports `unsupported_input/BackendError`; `p2-empty-video`
reports `unsupported_input/VideoDecodeError`. Both retain only a diagnostic
and non-OK manifest, without `pose.json` or `success.json`. A previous
full-video decoder failure likewise retained a diagnostic and prompted the
P2-01 repair. No failure is inserted into the success cache. The package
version and weight SHA are checked; there is no silent model download or
substitution. A cache hit still spends time hashing/probing the source and
validating hashes, so it is faster but not instantaneous.
