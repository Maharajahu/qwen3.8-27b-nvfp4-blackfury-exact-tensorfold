<h1 align="center">BLACKFURY Exact v1.0.6</h1>
<p align="center"><strong>Qwen3.8-27B NVFP4 on one RTX 5090</strong><br>Windows x64 · TensorFold CUDA · DFlash2 · ByteHinge</p>

<p align="center"><a href="https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/blackfury-exact-v1.0.6-windows-x64-sm120a-credits.zip"><strong>Download Windows runtime</strong></a> · <a href="#run-on-windows">Quickstart</a> · <a href="#performance-at-128k">Benchmarks</a> · <a href="#bytehinge-and-native-256k">ByteHinge and 256K</a> · <a href="#omp-agent-session">OMP session</a> · <a href="results/blackfury-v1.0.6/README.md">Measurement data</a> · <a href="https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/tag/v1.0.6">Release notes</a></p>

<p align="center"><img src="assets/blackfury-exact-logo.png" width="470" alt="BLACKFURY Exact"></p>

BLACKFURY Exact serves Qwen locally through an OpenAI-compatible API. With the **131,072-token window full**, v1.0.6 streamed the visible SQLite answer at **387.91 tok/s**, up from **351.82 tok/s** in v1.0.2. Full decode, including reasoning, rose from **333.30 to 364.00 tok/s**.

I built BLACKFURY Exact on TensorFold and developed **ByteHinge** to fit more of Qwen's working data in GPU memory. In v1.0.6, ByteHinge packs the token embeddings and lets prefill and decode share storage for the feed-forward scales. The release also includes a fused vocabulary projection for eligible greedy DFlash2 verification steps. On the two cold 128K prompts and all 12 short-prompt pairs, v1.0.2 and v1.0.6 produced identical token IDs, answer bytes and reasoning bytes. [Per-run measurements and parity evidence](results/blackfury-v1.0.6/README.md)

## Performance at 128K

With the model already loaded, each cold request processed 129,024 fresh input tokens and generated 2,048 tokens on one stream at temperature 0 and low reasoning effort. Values are medians across runs. [Reproduce the SQLite and prose requests](results/blackfury-v1.0.6/README.md#replay-the-cold-128k-requests)

[![Animated cold 128K comparison of SQLite code and English prose on v1.0.2 and v1.0.6.](assets/blackfury-v1.0.6/motion/01-full-window.gif)](docs/benchmarks-v1.0.6.md#full-window-decode)

[Chart downloads in 4K, SVG and MP4, with source data and measurement notes](docs/benchmarks-v1.0.6.md)

| v1.0.6 on one RTX 5090 | SQLite code | English prose |
|---|---:|---:|
| Full native decode, including reasoning | 364.00 tok/s | 190.53 tok/s |
| Visible answer, first to last streamed chunk | 387.91 tok/s | 173.51 tok/s |
| Fresh prefill | 2,798.92 tok/s | 2,787.99 tok/s |
| Time to first token | 46.13 s | 46.34 s |

### Time to first token and visible answer speed

[![Cold SQLite request at 128K. Prefill and time to first token for v1.0.2 and v1.0.6.](assets/blackfury-v1.0.6/motion/02-cold-sqlite.gif)](docs/benchmarks-v1.0.6.md#2-waiting-for-the-first-sqlite-token)

[![Token counts, streaming duration and delivery rate for the visible SQLite and prose answers at 128K.](assets/blackfury-v1.0.6/motion/05-code-and-prose.gif)](docs/benchmarks-v1.0.6.md#5-timing-the-answer-the-user-sees)

### How prompt length changes performance

Across six short prompts, code and prose decode both improved. Fresh prefill fell from 3,823.01 to 3,634.22 tok/s on those prompts and improved on the long SQLite request.

[![Code and prose decode speeds across six short prompts on both releases.](assets/blackfury-v1.0.6/motion/03-short-decode.gif)](docs/benchmarks-v1.0.6.md#3-decode-across-six-short-prompts)

[![Fresh prefill throughput for short prompts and the long SQLite request on both releases.](assets/blackfury-v1.0.6/motion/04-fresh-prefill.gif)](docs/benchmarks-v1.0.6.md#4-prefill-by-prompt-length)

## ByteHinge and native 256K

I keep the BF16 token embedding table packed in VRAM and reconstruct only the rows a lookup requests. On Qwen3.8-27B NVFP4 the table went from 2,425 MiB to 1,748 MiB, saving **677 MiB** including the row directory. I checked all **248,320 rows** against the original BF16 bytes. The checkpoint and its FP4 weight codes stay unchanged.

In the feed-forward layers, prefill and decode reuse the same GPU addresses for all 128 gate/up scale banks and 51 of the 64 down banks. The remaining 13 down banks keep their original layout. Reusing those addresses avoids a second set of buffers for the packed scales. [Memory breakdown](docs/benchmarks-v1.0.6.md#6-what-bytehinge-compresses) · [Measured bank counts and embedding sizes](results/blackfury-v1.0.6/bytehinge-measurements.json)

[![ByteHinge embedding-table compression and storage reuse across feed-forward scale banks.](assets/blackfury-v1.0.6/motion/06-bytehinge.gif)](docs/benchmarks-v1.0.6.md#6-what-bytehinge-compresses)

The default window is 128K. With `--context 262144`, temperature 1.0 and xhigh reasoning effort, the same executable processed **260,096 fresh input tokens and 2,048 reasoning tokens** in a single stream, leaving **1.31 GiB** free at the lowest sampled point. Two attempts with the full ByteHinge profile disabled stopped at the memory admission check. [Memory measurements and admission budgets](docs/benchmarks-v1.0.6.md#memory-and-context)

[![Native 256K run on one RTX 5090. Prompt size, generated tokens and available VRAM with ByteHinge.](assets/blackfury-v1.0.6/motion/07-native-256k.gif)](docs/benchmarks-v1.0.6.md#7-filling-the-native-256k-window)

## OMP agent session

In Oh My Pi (OMP), the agent built TraceLens, an offline timeline debugger, and tested it in Chromium. The coding video replays the recorded terminal, telemetry and browser activity at original speed. The walkthrough shows the finished application.

| [Full coding session · 34:17 · MP4](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/tracelens-omp-64k-coding-1080p60.mp4) | [Interactive demo · 0:30 · MP4](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/tracelens-interactive-demo-1080p60.mp4) |
|:---:|:---:|
| [![OMP terminal and live decode telemetry](assets/blackfury-v1.0.6/tracelens-coding.jpg)](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/tracelens-omp-64k-coding-1080p60.mp4) | [![TraceLens timeline and selected job in the inspector](assets/blackfury-v1.0.6/tracelens-demo.jpg)](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/tracelens-interactive-demo-1080p60.mp4) |

Across **113 foreground requests**, the agent generated **178,476 tokens**, filled its **64K context** and compacted it **13 times**. The engine averaged **256.90 tok/s native decode** and **3,219.71 tok/s fresh prefill**, each weighted by time in that phase. On the client, median visible delivery was **388.21 tok/s across 299 code samples** and **209.79 tok/s across 16 prose samples**. Each sample spanned 0.45–1.4 seconds.

[![Distribution of code and prose streaming speeds during the TraceLens build.](assets/blackfury-v1.0.6/motion/08-omp-streaming.gif)](docs/benchmarks-v1.0.6.md#8-code-and-prose-during-the-tracelens-build)

[![Context usage at each foreground request during the OMP session, with recorded compactions marked.](assets/blackfury-v1.0.6/motion/09-omp-timeline.gif)](docs/benchmarks-v1.0.6.md#9-context-use-over-the-session)

## Run on Windows

Use Windows x64, an RTX 5090 with 32 GB VRAM, a compatible NVIDIA driver and Python 3.11 or later. The first-install commands for downloading the checkpoints also use Git.

1. Download the [Windows runtime ZIP](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/blackfury-exact-v1.0.6-windows-x64-sm120a-credits.zip). Compare its SHA-256 with [SHA256SUMS-credits.txt](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/SHA256SUMS-credits.txt), then extract the entire archive.
2. Download the pinned [target and drafter checkpoints](models-manifest.json). The first-install instructions below automate the download and verify the file hashes.
3. Open PowerShell in the extracted directory containing `launch.py`. Point it at the two checkpoint directories.

```powershell
python launch.py --model-path 'C:\models\Qwen3.8-27B-NVFP4' --drafter-path 'C:\models\Qwen3.8-27B-DFlash2'
```

To verify the runtime binaries and both configuration paths before loading the model, append `--check` to that command.

<details>
<summary>First install: fetch and verify both checkpoints (about 24 GiB)</summary>

From that same directory, run:

```powershell
git clone --depth 1 --branch v1.0.6 https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold.git model-setup
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\model-setup\requirements.txt
.\.venv\Scripts\python.exe .\model-setup\scripts\setup.py models
$models = (Resolve-Path '.\model-setup\.runtime\models').Path
.\.venv\Scripts\python.exe .\launch.py --model-path "$models\Qwen3.8-27B-NVFP4" --drafter-path "$models\Qwen3.8-27B-DFlash2"
```

</details>

Leave the server running. Open a **second PowerShell window** and send a first request once the health endpoint reports ready.

```powershell
Invoke-RestMethod http://127.0.0.1:18830/health
$body = @{
    model = 'blackfury-beta'
    messages = @(@{ role = 'user'; content = 'Reply with exactly the word ready.' })
    temperature = 0
    stream = $false
} | ConvertTo-Json -Depth 5
$reply = Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:18830/v1/chat/completions' -ContentType 'application/json' -Body $body
$reply.choices[0].message.content
```

The final line prints the model's answer. For other clients use base URL `http://127.0.0.1:18830/v1` and model ID **`blackfury-beta`**. The release defaults are temperature 1.0, low reasoning effort, FP8 KV and one stream. [Exact runtime settings](results/blackfury-v1.0.6/runtime-profile.json)

## Project and previous releases

- [v1.0.2 documentation and Codex CLI recording](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/blob/1640e156704afe7545bf0c2d67b23bebe714ab88/README.md) · [v1.0.1 benchmarks and demos](README-v1.0.1.md)
- [Historical source variants](engine-manifest.json) · [Twelve-branch experiments](variants/experimental12/README.md) · [Shared-context agent](variants/shared-context/demo/README.md)
- Built on [TensorFold](https://github.com/ashhart/TensorFold) by Ash and its contributors. [ByteHinge authorship and runtime credits](CREDITS.md) · [Project license](LICENSE) · [Upstream TensorFold notices](licenses/TensorFold) · [Support the project](https://buymeacoffee.com/dumitrescup)
