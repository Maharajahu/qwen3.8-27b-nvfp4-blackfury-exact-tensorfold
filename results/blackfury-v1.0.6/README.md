# v1.0.6 measurement files

[Benchmark guide and animated charts](../../docs/benchmarks-v1.0.6.md) · [Installation](../../README.md#run-on-windows) · [Checkpoints and revisions](../../models-manifest.json)

From the repository root, run `python scripts/verify_v106_results.py` to recompute the main statistics from these files using the Python standard library. This checks the published summaries against the individual runs and timestamps without starting the model.

## Release comparison

| File | Contents | Figures |
|---|---|---|
| [full-window-comparison.json](full-window-comparison.json) | Cold SQLite and prose requests for v1.0.2 and v1.0.6. Per-run native decode, fresh prefill, time to first token, timed visible tokens, delivery duration, output signatures and medians. | 1, 2, 4, 5 |
| [verified-benchmarks.json](verified-benchmarks.json) | All 12 short-prompt pairs, time-weighted rates by workload, measured executable identities, 64K session summary and native 256K summary. | 3, 4, 7, 9 |
| [runtime-benchmarks.json](runtime-benchmarks.json) | Benchmark snapshot included in the Windows runtime ZIP, including v1.0.6 output rates and the isolated verification-head comparison. | 1, 5, 8 |
| [verification-head.json](verification-head.json) | Two repeats per prompt and switch setting, on the same v1.0.6 executable. `on` enables the fused W10 greedy verification head. Both settings use the ByteHinge profile. | Engineering detail |

The two full-window workloads each contain 129,024 fresh input tokens and request 2,048 generated tokens at temperature 0, seed 42 and low reasoning effort. Each workload's normalized request digest excludes only the model routing name. Output signatures record SHA-256 of comma-separated decimal token IDs and of the UTF-8 answer and reasoning. The per-workload medians describe separate cold runs on the same machine.

The [six short-prompt fixtures](../blackfury-v1.0.2/prose-code-prompts.json) cover three code and three prose tasks, with 1,024 generated tokens per request. Totals and timings in `short_prompt_runs` reproduce the weighted rates. [Previous release results](../blackfury-v1.0.2/prose-code-comparison.json)

For the separate upstream comparison, [four cold SQLite run records](tensorfold-137-sqlite-runs.json) give the build hashes, settings, per-run timings and output hashes for TensorFold v1.3.7 and BLACKFURY Exact v1.0.6. [TensorFold issue #6073](https://github.com/ashhart/TensorFold/issues/6073) explains the differences in serving configuration and output.

### Replay the cold 128K requests

Run these commands from the root of a checkout of the current `main` branch. The SQLite command sets the archived request's model ID to the one accepted by the release. The prose generator downloads three pinned books from the [PG-19 test set](https://github.com/google-deepmind/pg19), verifies their hashes, rebuilds the original literary excerpts and essay prompt, and checks the request against the published benchmark digest.

```powershell
python -c "import json,pathlib; p=json.loads(pathlib.Path('results/blackfury-stage44/request-template.json').read_bytes()); p['model']='blackfury-beta'; pathlib.Path('sqlite-128k.json').write_text(json.dumps(p), encoding='utf-8')"
python scripts/make_v106_prose_request.py prose-128k.json
```

Start the [v1.0.6 server](../../README.md#run-on-windows) at its default 128K window. From a second PowerShell, send SQLite as the first generation request after startup. This saves the streamed response and final usage record.

```powershell
curl.exe --fail --show-error --silent -H "Content-Type: application/json" --data-binary "@sqlite-128k.json" -o sqlite-128k.sse http://127.0.0.1:18830/v1/chat/completions
```

For a separate cold prose measurement, stop the server with Ctrl+C in its terminal, relaunch it with the same settings, and wait for readiness. From the second PowerShell run the prose request.

```powershell
curl.exe --fail --show-error --silent -H "Content-Type: application/json" --data-binary "@prose-128k.json" -o prose-128k.sse http://127.0.0.1:18830/v1/chat/completions
```

The generated `prose-128k.json` is **511,381 bytes**. Its file SHA-256 is `f8a18d67259dbecb2f553c57e7745f85d7c80a800d0f509ef8e4f80dce2d7686`. The normalized digest in the [comparison data](full-window-comparison.json) is `f0f02d05cf2830d0321e28740006c98f1617e63ed94ac6e23b6ed2141499bcfc`. The release's visible-answer timing used client-side arrival timestamps, available in [visible-answer-chunks.csv](visible-answer-chunks.csv).

## Memory and runtime

| File | Contents | Figures |
|---|---|---|
| [bytehinge-measurements.json](bytehinge-measurements.json) | BF16 embedding bytes before and after packing, rows verified on the GPU, feed-forward scale banks shared between prefill and decode, and rounded stream-admission budgets. | 6, 7 |
| [native-256k.json](native-256k.json) | One full 256K request, both rejected control starts, cache settings, request hashes, VRAM sampling and the exact profile switches compared. | 7 |
| [native-256k-vram.csv](native-256k-vram.csv) | 671 driver samples of free VRAM in GiB, timed from the first sample in the 256K run. | 7, animation |
| [visible-answer-chunks.csv](visible-answer-chunks.csv) | Client delivery timestamps and cumulative timed answer tokens for each prompt’s first v1.0.6 run. Each series starts at the first visible chunk. | 5, animation |
| [runtime-profile.json](runtime-profile.json) | Packaged configuration, binary and grammar checksums, CUDA settings, context and serving defaults. | All |
| [runtime-check.json](runtime-check.json) | Package verification and observed 128K server health, plain-text and JSON Schema responses. | Runtime validation |

## OMP session

All elapsed times use seconds relative to the same session-telemetry origin. Rates use tokens per second. The CSVs contain numeric telemetry and output categories.

| File | Rows | Contents |
|---|---:|---|
| [omp-windows.csv](omp-windows.csv) | 315 | Observed delivery windows with request ID, workload type and rate, used in figure 8. Native-buffered estimates are excluded. |
| [omp-requests.csv](omp-requests.csv) | 113 | Foreground model requests with input, cached and generated tokens, peak sequence length and phase durations, used in figure 9. |
| [omp-compactions.csv](omp-compactions.csv) | 13 | Compaction timestamps for the markers in figure 9. |

Across the foreground requests, native decode equals `sum(output_tokens - 1) / sum(decode_seconds)`. Fresh prefill equals `sum(prompt_tokens - cached_tokens) / sum(prefill_seconds)`. Code and prose values in figure 8 are medians within each observed window type.

## Executable identities

| Windows build | SHA-256 of `tensorfold-native.exe` |
|---|---|
| v1.0.2 | `0742736bdb430e5a4d25cc300beee759a79278b62d406a2fc9331972ea98a5bf` |
| v1.0.6 | `688363ede68abc059566fd0ebcbbd56d6590a32911765b8ae498438c12e4f7f1` |

The ZIP checksum covers the complete distributed archive. The executable checksum above covers the file inside it. [Release checksums](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/SHA256SUMS-credits.txt)
