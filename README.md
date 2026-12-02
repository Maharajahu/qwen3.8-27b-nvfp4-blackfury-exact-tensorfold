<h1 align="center">BLACKFURY Exact v1.0.6</h1>
<p align="center"><strong>Qwen3.8-27B NVFP4 on one RTX 5090</strong><br>Windows x64 · TensorFold CUDA · DFlash2 · ByteHinge</p>

<p align="center"><a href="https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/blackfury-exact-v1.0.6-windows-x64-sm120a.zip"><strong>Download Windows runtime</strong></a> · <a href="#run-on-windows">Quickstart</a> · <a href="docs/benchmarks-v1.0.6.md">Benchmarks and charts</a> · <a href="results/blackfury-v1.0.6/README.md">Measurement data</a> · <a href="https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/tag/v1.0.6">Release notes</a></p>

<p align="center"><img src="assets/blackfury-exact-logo.png" width="470" alt="BLACKFURY Exact"></p>

BLACKFURY Exact serves a local model through an OpenAI-compatible API. With the **131,072-token window full**, v1.0.6 streamed the visible SQLite answer at **387.91 tok/s**, up from **351.82 tok/s** in v1.0.2. Full decode, including reasoning, rose from **333.30 to 364.00 tok/s**. Both releases produced the same 2,048 token IDs on this prompt.

## Performance at 128K

Each cold request processed 129,024 fresh input tokens and generated 2,048 tokens on one stream. The two prompts exercise different workloads. Values are medians across runs.

[![Animated cold 128K comparison of SQLite code and English prose on v1.0.2 and v1.0.6.](assets/blackfury-v1.0.6/motion/01-full-window.gif)](docs/benchmarks-v1.0.6.md#full-window-decode)

[Open the still image in 4K](assets/blackfury-v1.0.6/01-full-window.png) · [Browse all nine animated charts](docs/benchmarks-v1.0.6.md)

| v1.0.6 on one RTX 5090 | SQLite code | English prose |
|---|---:|---:|
| Full native decode, including reasoning | 364.00 tok/s | 190.53 tok/s |
| Visible answer, first to last streamed chunk | 387.91 tok/s | 173.51 tok/s |
| Fresh prefill | 2,798.92 tok/s | 2,787.99 tok/s |
| Time to first token | 46.13 s | 46.34 s |

Workload length matters. Across six short prompts, code and prose decode both improved, while fresh prefill fell from 3,823.01 to 3,634.22 tok/s. In a separate 64K OMP coding session, median delivery over short client windows was 388.21 tok/s for code and 209.79 tok/s for prose. The [benchmark guide](docs/benchmarks-v1.0.6.md) shows the sample counts, timing boundaries and results for both releases.

## ByteHinge and native 256K

ByteHinge reduced the token embedding table from 2,425 MiB to 1,748 MiB, saving **677 MiB**. The GPU reconstructed all 248,320 rows byte for byte. Separately, 179 of 192 feed-forward scale banks reused existing storage.

The default window is 128K. With `--context 262144`, the same executable processed **260,096 fresh input tokens and 2,048 reasoning tokens** in a single stream, leaving **1.31 GiB** free at the lowest sampled point. Two attempts with the full ByteHinge profile disabled stopped at the memory admission check. [Memory measurements and admission budgets](docs/benchmarks-v1.0.6.md#memory-and-context)

## Run on Windows

Use Windows x64, an RTX 5090 with 32 GB VRAM, a compatible NVIDIA driver and Python 3.11 or later.

1. Download the [Windows runtime ZIP](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/blackfury-exact-v1.0.6-windows-x64-sm120a.zip). Compare its SHA-256 with [SHA256SUMS.txt](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/releases/download/v1.0.6/SHA256SUMS.txt), then extract the entire archive.
2. Download the pinned [target and drafter checkpoints](models-manifest.json). The first-install instructions below automate the download and verify the file hashes.
3. Open PowerShell in the extracted directory containing `launch.py`. Point it at the two checkpoint directories.

```powershell
python launch.py --model-path 'C:\models\Qwen3.8-27B-NVFP4' --drafter-path 'C:\models\Qwen3.8-27B-DFlash2'
```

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

Check readiness with `Invoke-RestMethod http://127.0.0.1:18830/health`. Set your client’s base URL to `http://127.0.0.1:18830/v1` and its model ID to **`blackfury-beta`**. The release profile uses temperature 1.0, low reasoning, FP8 KV and one stream. The deterministic comparisons above set temperature 0 in the request. [Exact runtime settings](results/blackfury-v1.0.6/runtime-profile.json)

## Project and previous releases

- [v1.0.2 documentation and Codex CLI recording](https://github.com/Maharajahu/qwen3.8-27b-nvfp4-blackfury-exact-tensorfold/blob/1640e156704afe7545bf0c2d67b23bebe714ab88/README.md) · [v1.0.1 benchmarks and demos](README-v1.0.1.md)
- [Historical source variants](engine-manifest.json) · [Twelve-branch experiments](variants/experimental12/README.md) · [Shared-context agent](variants/shared-context/demo/README.md)
- Built on [TensorFold](https://github.com/ashhart/TensorFold) by Ash and its contributors. [Credits](CREDITS.md) · [License](LICENSE) · [Third-party notices](licenses/TensorFold) · [Support the project](https://buymeacoffee.com/dumitrescup)
