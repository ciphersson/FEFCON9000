<div align="center">

# FEFCON9000

**Experimental Pure-[FEF9](https://github.com/ciphersson/FEF9) Lossless Compressor & AI-Native Container Research Project**

[![CI (Linux)](https://github.com/ciphersson/FEFCON9000/actions/workflows/ci.yml/badge.svg)](https://github.com/ciphersson/FEFCON9000/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/release-v0.2.0--alpha-f59e0b?style=flat-square)](https://github.com/ciphersson/FEFCON9000/releases/tag/v0.2.0-alpha)
[![License: MIT](https://img.shields.io/badge/License-MIT-00c86e?style=flat-square)](LICENSE)
[![Language](https://img.shields.io/badge/written%20in-100%25%20Pure%20FEF9-10b981?style=flat-square)](https://github.com/ciphersson/FEF9)
[![Self-Test](https://img.shields.io/badge/selftest-42%2F42%20passing-059669?style=flat-square)](#verification)

[Downloads](#downloads) · [Real Model Benchmarks](#1-real-open-weights-hugging-face-model-benchmarks) · [Domain Rivals](#2-multi-mb-domain-rivals--v020-fixes) · [Quick Start](#quick-start) · [MCP Server](#ai--mcp-server) · [Known Issues](#known-issues--v030-roadmap)

</div>

---

> [!WARNING]
> **Early Experimental `v0.2.0-alpha` Release — Read Before Using**
>
> **FEFCON9000** is an **experimental research prototype** written 100% from scratch in the [FEF9](https://github.com/ciphersson/FEF9) programming language with **zero external C compression or cryptography libraries**.
>
> - **Always keep original backups.** Do not rely on `v0.2.0-alpha` as your sole copy of important data.
> - **Cryptography is unaudited.** Default KDF is **`pbkdf2-sha512`**. All ciphers pass NIST/RFC test vectors (`42/42` self-test), but **none have undergone an independent security audit**. Exotic ciphers (`serpent256`, `twofish256`, `camellia256`, `cascade`) and `argon2id-fef` are experimental.
> - **GPU offload is OFF by default.** OpenCL 1.2 kernels are PCIe-transfer-bound and slower than AVX2 CPU on most workloads (see [GPU Reality Check](#gpu-reality-check)).

---

## What's New in `v0.2.0-alpha`

1. **Real Hugging Face LLM Model Benchmarks (611 MB):** Benchmarked Apache-2.0 `SmolLM2-135M-Instruct` (`.safetensors`, `Q8_0.gguf`, `Q4_0.gguf`, `Q4_K_M.gguf`) against `lz4`, `zstd-3`, `zstd-19`, and C-`Blosc2`.
2. **Striped Adaptive 4-Way 32-Bit `FEF-RANS` v2 + `--profile=ai-fast`:** 16 KB sub-blocks with raw verbatim `memcpy` bypass on incompressible planes (zero expansion, fast decode). Backwards-compatible with v1 streams.
3. **Format-Aligned Multi-Chunk Planner (`src/chunk_planner.fef9`):** Slices multi-MB WAV, 24-bit BMP, `.safetensors`, `.gguf` (v2/v3), and raw `.q8`/`.q4` files cleanly on natural record/tensor/frame boundaries so transforms fire across **every chunk**.
4. **Added GGUF `Q4_K` (144 B) & `Q6_K` (210 B) Transforms:** Extended `F9QT` with forced-mode `mode 4` (`Q4_K`) and `mode 5` (`Q6_K`) + 3 new self-tests (**42/42 passing**).
5. **Fixed Both `v0.1.0-alpha` Multi-Chunk Regressions:** 4 MiB stereo WAV dropped from `79.3%/90.2%` to **`27.7%/28.2%`** (~20× faster decode); 4 MiB raw `GGUF Q8_0`/`Q4_0` dropped from `100.0%/98.2%` to **`89.1%/84.5%`** (beating `lzma-6` and `zstd-19`).

---

## Downloads

Prebuilt binaries and installers are published on **[GitHub Releases (`v0.2.0-alpha`)](https://github.com/ciphersson/FEFCON9000/releases/tag/v0.2.0-alpha)** — **not** committed into git.

| Release Asset | Platform | Notes |
|---|---|---|
| `FEFCON9000_Setup_v0.2.0-alpha.exe` | Windows x64 | Inno Setup 6 — GUI + CLI, CLI-only, or Custom |
| `FEFCON9000_CLI_Setup_v0.2.0-alpha.exe` | Windows x64 | Standalone CLI & MCP server installer |
| `fefcon9000.exe` | Windows x64 AVX2/BMI2 | Standalone CLI, local HTTP GUI server, & MCP server |
| `FEFCON9000_GUI.exe` | Windows x64 AVX2/BMI2 | Zero-console desktop GUI launcher |
| `fefcon9000-linux` | Linux x86-64-v3 ELF | Native PIE binary (glibc-only; zero external deps) |
| `FEFCON9000_Technical_Report.pdf` | PDF (4 pages) | Honest `v0.2.0-alpha` technical report generated live from `bench/*.json` |

---

## Benchmarks

Every benchmark below is reproducible via `bench/` and **100% SHA-256 bit-exact verified** on every decompressed output. Lower ratio `%` = smaller output. **We report every loss alongside every win.**

### 1. Real Open-Weights Hugging Face Model Benchmarks

Measured with [bench/real_model_bench.py](bench/real_model_bench.py) on **611.2 MB** of real Apache-2.0 **SmolLM2-135M-Instruct** weights. Full JSON with URLs & hashes: [bench/real_model_results.json](bench/real_model_results.json).

#### `SmolLM2-135M-Instruct` BF16 `model.safetensors` (`269,060,552 B` / `256.60 MiB`)
*SHA-256: `5af571cbf074e6d21a03528d2330792e532ca608f24ac70a143f6b369968ab8c`*

| Compressor | Comp Bytes | Ratio | Enc (ms) | Enc MB/s | Dec (ms) | Dec MB/s |
|---|---:|---:|---:|---:|---:|---:|
| `blosc2-zstd9(2B)` | 186,389,956 | **69.27%** | 42,180.2 | 6.1 | 306.4 | **837.5** |
| **`FEF-BALANCED (6T)`** | 190,009,040 | 70.62% | 13,712.0 | 18.7 | 612.0 | 419.3 |
| **`FEF-AI-FAST (6T)`** | **190,044,552** | **70.63%** | **928.0** | **276.5** | **633.0** | **405.4** |
| `zstd-19` | 207,284,728 | 77.04% | 94,817.8 | 2.7 | 819.8 | 313.0 |
| `zstd-3` | 210,426,555 | 78.21% | 519.4 | 494.0 | 405.1 | 633.4 |
| `lz4` | 269,040,874 | 99.99% | 170.9 | 1,501.8 | 114.8 | 2,235.4 |

> On the real 256.6 MiB `.safetensors` model, **`FEF-AI-FAST (6T)`** encodes **45.5× faster than `blosc2-zstd9`** (`276.5` vs `6.1 MB/s`) and **beats `zstd-19` on size (`-6.41 pp`, `17.2 MB` smaller), encode speed (`102×` faster), AND decode speed (`1.3×` faster)**. `Blosc2` remains smallest (`69.27%`) and fastest to decode (`837.5 MB/s`).

#### `SmolLM2-135M-Instruct` Real GGUF Quantizations (`Q8_0`, `Q4_0`, `Q4_K_M`)

| Model (Size) | `lz4` | `zstd-3` | `zstd-19` | **`FEF-AI-FAST (6T)`** | **`FEF-BALANCED (6T)`** |
|---|---:|---:|---:|---:|---:|
| **`Q8_0.gguf`** (`138.1 MiB`) | 99.30% *(1,465/2,266)* | 94.83% *(370/742)* | 94.73% *(4.5/666)* | 97.20% *(203/407 MB/s)* | **94.37%** *(14.8/70.2 MB/s)* |
| **`Q4_0.gguf`** (`87.6 MiB`) | 98.90% *(1,441/2,226)* | 93.17% *(389/715)* | 93.11% *(4.5/634)* | 95.63% *(202/370 MB/s)* | **92.29%** *(17.6/69.2 MB/s)* |
| **`Q4_K_M.gguf`** (`100.6 MiB`) | 99.04% *(1,459/2,224)* | 96.79% *(316/1,413)* | 96.67% *(4.6/1,368)* | 97.88% *(225/457 MB/s)* | **96.39%** *(17.4/125.6 MB/s)* |

*SHA-256 hashes:* `Q8_0` `5a1395716f7913741cc51d98581b9b1228d80987a9f7d3664106742eb06bba83` · `Q4_0` `bcc3af2849ad6095af57e9b5cd43775256efdc66e306acb529172f92d0c04b03` · `Q4_K_M` `2e8040ceae7815abe0dcb3540b9995eaa1fa0d2ca9e797d0a635ae4433c68c2d`.

> **`FEF-BALANCED (6T)` achieves #1 smallest ratio on ALL THREE real GGUF models** and encodes **3.3×–3.9× faster than `zstd-19`**. **Honest trade-off:** `zstd-19` decodes **9×–11× faster** (`634–1,368 MB/s` vs `69–126 MB/s`).

### 2. Multi-MB Domain Rivals & `v0.2.0` Fixes

Measured with [bench/domain_rivals_bench.py](bench/domain_rivals_bench.py) ([bench/domain_rivals_results.json](bench/domain_rivals_results.json)):

| Workload | `v0.1.0` *(before)* | Domain Rival | **`FEF-AI-FAST (6T)`** | **`FEF-HYPER (6T)`** | **`FEF-AI / MEDIA (6T)`** |
|---|---:|---:|---:|---:|---:|
| **Safetensors 8 MiB** | 76.66% | `blosc2-zstd9`: 78.77% *(1,064/8 ms)*<br>`shuf+zstd-19`: 78.05% *(1,832/24 ms)* | **77.78%** *(33/20 ms)* | **77.78%** *(513/65 ms)* | **76.85%** *(2,918/2,348 ms)* |
| **BF16 8 MiB** | 68.82% | `shuf+zstd-19`: **68.29%**<br>`blosc2-zstd9`: 68.97% | 70.37% *(27/19 ms)* | 70.37% *(484/65 ms)* | 68.82% *(2,810/2,224 ms)* |
| **FP32 8 MiB** | 84.89% | `shuf+zstd-19`: **83.52%**<br>`blosc2-zstd9`: 84.64% | 85.19% *(31/19 ms)* | 85.19% *(523/63 ms)* | 84.89% *(3,080/2,514 ms)* |
| **GGUF Q8_0 4 MiB** | ~~100.01%~~ | `lzma-6`: 90.98% / `zstd-19`: 91.38% | 92.06% *(17/12 ms)* | **89.23%** *(281/97 ms)* | **89.10%** *(1,562/1,238 ms)* |
| **GGUF Q4_0 4 MiB** | ~~98.19%~~ | `lzma-6`: 87.29% / `zstd-19`: 88.93% | **87.12%** *(17/13 ms)* | **84.53%** *(260/93 ms)* | **84.71%** *(1,563/1,161 ms)* |
| **WAV 16-bit 4 MiB** | ~~79.26%~~ | **`FLAC`: 25.94%** *(99/21 ms)* | — | — | **27.72%** *(327/53 ms)* |
| **WAV 24-bit 4 MiB** | ~~90.16%~~ | **`FLAC`: 24.63%** *(75/17 ms)* | — | — | **28.20%** *(336/65 ms)* |
| **BMP 24b 4 MiB** | 8.82% *(1,225 ms dec)* | `PNG-9 opt`: 17.18% *(1,707/22 ms)*<br>`lzma-6`: **9.51%** *(2,334/74 ms)* | — | — | **12.01%** *(326/53 ms)* |

### 3. Official 212 MB Silesia Corpus (`--fast-hash` End-to-End)

| Compressor (`211,938,580 B`) | Comp Bytes | Ratio | Enc (ms) | Enc MB/s | Dec (ms) | Dec MB/s |
|---|---:|---:|---:|---:|---:|---:|
| **`FEF-STREAM` *before* (full hash, 6T)** | 100,039,619 | 47.20% | 2,553.0 | 79.2 | 1,520.0 | 133.0 |
| **`FEF-STREAM --fast-hash` (6T)** | **100,038,628** | **47.20%** | **592.0** | **341.4** | **377.0** | **536.1** |
| `lz4` | 100,914,799 | 47.62% | 413.6 | 488.7 | 142.4 | 1,419.7 |
| `zstd-1` | 73,229,468 | 34.55% | 617.1 | 327.6 | 259.5 | 779.0 |
| `zlib-1` | 77,246,811 | 36.45% | 2,960.0 | 68.3 | 712.5 | 283.7 |

*Full Silesia/Calgary high-ratio archive comparisons ([bench/corpora_results.json](bench/corpora_results.json)):* `7z-lzma2 -mx=9` leads Silesia (`23.01%` vs `FEF-HYPER 4MB` `27.64%`, 64 MB vs 4 MB window); on 3.10 MiB Calgary, `bz2-9` is `26.65%` vs `FEF -mx=8` `26.82%` (slow `1.9 MB/s` dec vs `zstd-19`'s `407.4 MB/s`).

### GPU Reality Check

Measured on NVIDIA GeForce RTX 2060 (34 CU, OpenCL 1.2 delay-loaded `OpenCL.dll`, all `bit_exact: true`):

| Benchmark | CPU (AVX2) | GPU (incl. PCIe) | Verdict |
|---|---:|---:|---|
| 16 MiB `BEMT32` | **4 ms** | 10 ms | CPU wins 2.5× |
| 32 MiB `FEF-STREAM` | **4 ms** | 34 ms | CPU wins 8.5× |
| 32 MiB fused `BEMT32+Delta+Stream` | 44 ms | **39 ms** | ~11% faster only when VRAM-fused |

---

## Single Unified Container & Architecture

- **One Container Format (`.feff`):** Header byte `container_type` selects presets; optional extensions (`.fefAI`, `.fefM`, `.fefV`, `.fefI`, `.fefD`, `.fefX`) are just convenience hints. Legacy `.zip`/`.gz` are read-only via pure-FEF9 Inflate.
- **27 Modular `.fef9` Files:** `src/main.fef9` (41 lines) & `src/main_linux.fef9` (41 lines) are thin shims sharing **`src/cli_app.fef9`** (402 lines). New in `v0.2.0-alpha`: **`src/chunk_planner.fef9`** for format-aligned multi-chunk slicing across WAV, BMP, `.safetensors`, `.gguf` (v2/v3), and raw `.q8`/`.q4`.

---

## Quick Start

```powershell
# Verify all 42 crypto, codec, transform, Bloom-128 & GF(256) RS self-tests
.\fefcon9000.exe selftest

# Fast LLM / tensor checkpoint packing (Striped 4-Way FEF-RANS + --fast-hash)
.\fefcon9000.exe a --profile=ai-fast -mmt=6 model.feff SmolLM2-135M-Instruct.safetensors
.\fefcon9000.exe x -mmt=6 model.feff -o./restored

# Max-ratio GGUF repacking (beats zstd-19 on Q8_0 / Q4_0 / Q4_K_M)
.\fefcon9000.exe a -mbalanced --fast-hash --block=1048576 -mmt=6 model.feff model-Q4_0.gguf

# Fast streaming (auto-enables --fast-hash XXH64-only; ~341/536 MB/s on Silesia)
.\fefcon9000.exe a -mstream -mmt=6 fast.feff ./big_folder

# Fast streaming WITH Bloom-128 zero-unpack RAG search index
.\fefcon9000.exe a -mstream --ai-index --block=65536 corpus.feff ./docs.jsonl
.\fefcon9000.exe search corpus.feff "query phrase"

# FastCDC dedup + GF(256) Reed-Solomon self-healing recovery
.\fefcon9000.exe a --dedup --recovery=15 --full-hash archive.feff ./data
.\fefcon9000.exe repair damaged.feff -orepaired.feff

# Desktop GUI (offline localhost web UI; GPU checkbox defaults OFF)
.\FEFCON9000_GUI.exe
```

### AI / MCP Server
Expose `fefcon_inspect`, `fefcon_read_chunk`, `fefcon_search`, `fefcon_compress`, `fefcon_extract`, `fefcon_hash`, and `fefcon_repair` via stdio JSON-RPC 2.0:
```json
{
  "mcpServers": {
    "fefcon9000": { "command": "fefcon9000.exe", "args": ["mcp"] }
  }
}
```

---

## Verification

- **GitHub Actions CI ([ci.yml](.github/workflows/ci.yml)):** Builds `fef9c` from [`ciphersson/FEF9`](https://github.com/ciphersson/FEF9) on `ubuntu-latest`, checks/lints, builds `dist/linux/fefcon9000-linux`, and verifies **42/42 selftest**, `--fast-hash`, Bloom-128 RAG, FastCDC dedup, GF(256) RS repair, multi-chunk `Q8_0`, and multi-chunk `WAV` (`FCA2`).
- **Local `v0.2.0-alpha` verification:** `fef9c check` 0 errors (`main.fef9` 526 fns, `gui_launcher.fef9` 516 fns, `main_linux.fef9` 521 fns), `fef9-lint 1.1.0` 0 findings, Windows selftest **42/42 in 62 ms**, Linux WSL ELF selftest **42/42 in 73 ms**.

### Reproduce Benchmarks
```bash
python bench/real_model_bench.py         # Real SmolLM2-135M-Instruct (Hugging Face)
python bench/domain_rivals_bench.py      # Multi-MB Blosc2, FLAC, PNG-9 & Silesia --fast-hash
python bench/run_corpora_bench.py        # Official Calgary + Silesia corpora
python docs/generate_academic_pdf.py     # Regenerate honest 4-page PDF report
```

---

## Known Issues & `v0.3.0` Roadmap

1. **GGUF decode speed:** `FEF-BALANCED` wins ratio on real `Q8_0`/`Q4_0`/`Q4_K_M`, but decodes 9×–11× slower than `zstd-19` (`69–126 MB/s` vs `634–1,368 MB/s`).
2. **4 MB vs 64 MB dictionary window:** Closes the Silesia gap with `7-Zip -mx=9` (`27.64%` vs `23.01%`).
3. **Calgary `-mx=8` decode speed:** Currently `1.9 MB/s` vs `zstd-19`'s `407.4 MB/s`.
4. **Dominant-chunk reporting quirk:** On `Q4_K_M.gguf`, `codec+xform` reports `store+none` when >50% of chunks store verbatim even though compressible chunks still beat `zstd-19` (`96.39%` vs `96.67%`).
5. **Crypto surface reduction & audit:** Evaluate pruning exotic unaudited ciphers/KDF down to a single audited AEAD + standard KDF.
6. **Natural photo / lossless JXL/WebP comparisons:** Image benchmarks currently use a synthetic 4 MiB BMP.

---

## Author & License

- **Author:** Frank Forrester — [http://frankforrester.com](http://frankforrester.com)
- **GitHub:** [https://github.com/ciphersson](https://github.com/ciphersson)
- **FEF9 Language:** [https://github.com/ciphersson/FEF9](https://github.com/ciphersson/FEF9)
- **License:** [MIT License](LICENSE)

*Experimental research project built in 100% pure FEF9.*
