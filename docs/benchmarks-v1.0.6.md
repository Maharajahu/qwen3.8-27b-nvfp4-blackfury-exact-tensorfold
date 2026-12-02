# BLACKFURY Exact v1.0.6 benchmarks

[Windows quickstart](../README.md#run-on-windows) · [Download the graphics](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/blackfury-exact-v1.0.6-graphics-4k.zip) · [Download all nine MP4s](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/blackfury-exact-v1.0.6-motion.zip) · [Measurement files](../results/blackfury-v1.0.6/README.md)

All figures use Qwen3.8-27B NVFP4 with DFlash2 on one 32 GB RTX 5090. Figures 1–4 compare **v1.0.2**, the previous public release, with **v1.0.6**. Figures 5–7 examine the new runtime. Figures 8–9 follow a 64K coding session in Oh My Pi (OMP). Each animation presents recorded measurements on a shortened playback timeline and ends on the full chart. MP4s and full-resolution stills are linked below each preview.

[Full-window decode](#full-window-decode) · [Prefill and short prompts](#prefill-and-short-prompts) · [Visible output](#visible-output) · [Memory and context](#memory-and-context) · [Agent session](#agent-session)

## Full-window decode

### 1. Code and prose at 128K

| Median rate in tok/s | v1.0.2 | v1.0.6 | Change |
|---|---:|---:|---:|
| SQLite code, visible answer | 351.82 | **387.91** | +10.3% |
| SQLite code, full decode | 333.30 | **364.00** | +9.2% |
| English prose, visible answer | 157.75 | **173.51** | +10.0% |
| English prose, full decode | 174.41 | **190.53** | +9.2% |

Each input had 129,024 fresh tokens and generated 2,048 on one stream. SQLite has three cold runs for v1.0.2 and two for v1.0.6. Prose has two per version. Within each prompt, every run produced identical token IDs, answer text and reasoning. Versions were measured on separate occasions, with greedy sampling, low reasoning effort and FP8 KV.

![Release comparison of full decode and visible answer speeds for SQLite code and English prose.](../assets/blackfury-v1.0.6/motion/01-full-window.gif)

[MP4](https://raw.githubusercontent.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/v1.0.6/assets/blackfury-v1.0.6/motion/01-full-window.mp4) · [4K PNG](../assets/blackfury-v1.0.6/01-full-window.png) · [SVG](../assets/blackfury-v1.0.6/01-full-window.svg) · [Data](../results/blackfury-v1.0.6/full-window-comparison.json)

### 2. Waiting for the first SQLite token

Median cold prefill took **48.48 s → 46.10 s**. Including the remaining time before the first output token, the wait fell from **48.51 s to 46.13 s**. The timer starts with the model already loaded. It excludes reading checkpoint files into GPU memory.

![Cold prefill and time to first token for the SQLite request.](../assets/blackfury-v1.0.6/motion/02-cold-sqlite.gif)

[MP4](https://raw.githubusercontent.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/v1.0.6/assets/blackfury-v1.0.6/motion/02-cold-sqlite.mp4) · [4K PNG](../assets/blackfury-v1.0.6/02-cold-sqlite.png) · [SVG](../assets/blackfury-v1.0.6/02-cold-sqlite.svg) · [Data](../results/blackfury-v1.0.6/full-window-comparison.json)

## Prefill and short prompts

### 3. Decode across six short prompts

Three code prompts and three prose prompts ran twice per version. Each used 1,992–2,001 input tokens and generated 1,024. Time-weighted full decode improved from **359.81 to 366.10 tok/s** for code and from **224.73 to 228.80 tok/s** for prose. Output token IDs, answers and reasoning matched on all 12 paired requests. [Short-prompt texts](../results/blackfury-v1.0.2/prose-code-prompts.json)

![Short-prompt native decode across two runs each of six prompts.](../assets/blackfury-v1.0.6/motion/03-short-decode.gif)

[MP4](https://raw.githubusercontent.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/v1.0.6/assets/blackfury-v1.0.6/motion/03-short-decode.mp4) · [4K PNG](../assets/blackfury-v1.0.6/03-short-decode.png) · [SVG](../assets/blackfury-v1.0.6/03-short-decode.svg) · [Data](../results/blackfury-v1.0.6/verified-benchmarks.json)

### 4. Prefill by prompt length

The longer SQLite input improved from **2,661.41 to 2,798.92 fresh tok/s** (+5.2%). The six short prompts moved from **3,823.01 to 3,634.22 fresh tok/s** (−4.9%). The short-prompt value weights by total prefill time. The full-window comparison uses the median of independent cold requests.

![Fresh prefill gets faster on the long SQLite workload and slower on short prompts.](../assets/blackfury-v1.0.6/motion/04-fresh-prefill.gif)

[MP4](https://raw.githubusercontent.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/v1.0.6/assets/blackfury-v1.0.6/motion/04-fresh-prefill.mp4) · [4K PNG](../assets/blackfury-v1.0.6/04-fresh-prefill.png) · [SVG](../assets/blackfury-v1.0.6/04-fresh-prefill.svg) · [Data](../results/blackfury-v1.0.6/verified-benchmarks.json)

## Visible output

### 5. Timing the answer the user sees

For the SQLite answer, 1,639 token intervals arrived between the first and last visible chunks in about **4.23 seconds**. For English prose, 1,284 intervals took **7.40 seconds**. This client-side timer starts at the first answer chunk. Native decode times all generated output after the first token, including reasoning. The timings cover different parts of the same request.

![Visible answer token counts, timing and delivery rate for the two 128K prompts.](../assets/blackfury-v1.0.6/motion/05-code-and-prose.gif)

[MP4](https://raw.githubusercontent.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/v1.0.6/assets/blackfury-v1.0.6/motion/05-code-and-prose.mp4) · [4K PNG](../assets/blackfury-v1.0.6/05-code-and-prose.png) · [SVG](../assets/blackfury-v1.0.6/05-code-and-prose.svg) · [Data](../results/blackfury-v1.0.6/full-window-comparison.json)

## Memory and context

### 6. What ByteHinge compresses

I measured two changes to GPU memory use in v1.0.6.

- **Token embeddings.** ByteHinge stores each BF16 value's sign and mantissa, packs common exponents into three or four bits, and keeps the original bits for exceptions. It reconstructs the selected rows during lookup. The table occupied **1,748 MiB** including its row directory, down from **2,425 MiB**. All 248,320 rows matched the checkpoint byte for byte on the GPU.
- **Feed-forward scales.** Prefill and decode reuse the same addresses for 128 gate/up and 51 down scale banks. At 4,177,920 bytes per packed bank, this eliminates **713.2 MiB of duplicate scale buffers**. The remaining 13 down banks use the original representation. This figure counts allocations the engine avoided. The 677 MiB embedding saving above comes from the measured difference in table size.

![Embedding-table compression and storage reuse across feed-forward scale banks.](../assets/blackfury-v1.0.6/motion/06-bytehinge.gif)

[MP4](https://raw.githubusercontent.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/v1.0.6/assets/blackfury-v1.0.6/motion/06-bytehinge.mp4) · [4K PNG](../assets/blackfury-v1.0.6/06-bytehinge.png) · [SVG](../assets/blackfury-v1.0.6/06-bytehinge.svg) · [Data](../results/blackfury-v1.0.6/bytehinge-measurements.json)

### 7. Filling the native 256K window

With ByteHinge on, one cold request processed **260,096 fresh input tokens** and generated **2,048 reasoning tokens** at xhigh, exactly filling the 262,144-token window. Fresh prefill was **1,672.29 tok/s**, time to first token **155.54 s**, and reasoning decode **129.37 tok/s**. Minimum sampled free VRAM was **1.31 GiB**.

With a 0.5 GiB reserve, the planner reported 8.70 GiB available for a stream that needed 8.57 GiB. Both ByteHinge-off starts reported 8.44 GiB and declined the request before generation. This experiment establishes a capacity difference. A 256K off/on speed ratio cannot be calculated from it.

![One native 256K stream with the ByteHinge profile enabled.](../assets/blackfury-v1.0.6/motion/07-native-256k.gif)

[MP4](https://raw.githubusercontent.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/v1.0.6/assets/blackfury-v1.0.6/motion/07-native-256k.mp4) · [4K PNG](../assets/blackfury-v1.0.6/07-native-256k.png) · [SVG](../assets/blackfury-v1.0.6/07-native-256k.svg) · [Data](../results/blackfury-v1.0.6/native-256k.json)

## Agent session

### 8. Code and prose during the TraceLens build

The agent built an offline timeline debugger and exercised it in Chromium. We measured delivery in short client windows (0.45–1.4 s). Median delivery was **388.21 tok/s across 299 code windows** and **209.79 tok/s across 16 prose windows**. These are samples from the 64K agent session. The fixed 128K SQLite benchmark above times the entire visible answer.

![Distribution of observed client delivery windows for code and prose.](../assets/blackfury-v1.0.6/motion/08-omp-streaming.gif)

[MP4](https://raw.githubusercontent.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/v1.0.6/assets/blackfury-v1.0.6/motion/08-omp-streaming.mp4) · [4K PNG](../assets/blackfury-v1.0.6/08-omp-streaming.png) · [SVG](../assets/blackfury-v1.0.6/08-omp-streaming.svg) · [Data](../results/blackfury-v1.0.6/omp-windows.csv)

### 9. Context use over the session

Across **113 foreground model requests**, the agent generated **178,476 tokens**, filled the **65,536-token** window and compacted context **13 times**. Full native decode was **256.90 tok/s** across 178,363 timed token intervals in 694.303 seconds. Fresh prefill was **3,219.71 tok/s** weighted by prefill time. Shell, browser, and other tool execution contribute to session wall time and fall outside these model timers. [Compaction timestamps](../results/blackfury-v1.0.6/omp-compactions.csv)

![Context per foreground request, with markers for recorded compactions.](../assets/blackfury-v1.0.6/motion/09-omp-timeline.gif)

[MP4](https://raw.githubusercontent.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/v1.0.6/assets/blackfury-v1.0.6/motion/09-omp-timeline.mp4) · [4K PNG](../assets/blackfury-v1.0.6/09-omp-timeline.png) · [SVG](../assets/blackfury-v1.0.6/09-omp-timeline.svg) · [Data](../results/blackfury-v1.0.6/omp-requests.csv)

## Measurement definitions

- **Full native decode** counts output-token intervals after the first generated token and includes reasoning. For multiple requests, the weighted rate is the sum of those intervals divided by total native decode seconds.
- **Visible answer delivery** uses the first and last visible answer chunks received by the client. Only complete answer-token intervals between those boundaries enter the rate.
- **Fresh prefill** divides newly processed input tokens by the engine's prefill time. Cached prefix tokens are excluded.
- **Time to first token** measures from the model request to its first token, which may be a reasoning token. Startup is measured separately when reported.
- **Parity** checks token IDs, UTF-8 answer bytes and reasoning bytes on the tested prompts. The long comparison includes per-run hashes. The sample sizes support a description of these workloads, rather than a population-wide speed estimate.

The [measurement index](../results/blackfury-v1.0.6/README.md) maps every figure to its JSON or CSV and records the executable hashes.
