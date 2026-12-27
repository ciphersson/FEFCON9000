<div align="center">

# FEFCON9000

**Experimental Pure-[FEF9](https://github.com/ciphersson/FEF9) Lossless Compressor & AI-Native Container Research Project**

[![CI (Linux)](https://github.com/ciphersson/FEFCON9000/actions/workflows/ci.yml/badge.svg)](https://github.com/ciphersson/FEFCON9000/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/release-v0.1.0--alpha-f59e0b?style=flat-square)](https://github.com/ciphersson/FEFCON9000/releases/tag/v0.1.0-alpha)
[![License: MIT](https://img.shields.io/badge/License-MIT-00c86e?style=flat-square)](LICENSE)
[![Language](https://img.shields.io/badge/written%20in-100%25%20Pure%20FEF9-10b981?style=flat-square)](https://github.com/ciphersson/FEF9)
[![Self-Test](https://img.shields.io/badge/selftest-39%2F39%20passing-059669?style=flat-square)](#verification)

[Downloads](#downloads) · [Honest Benchmarks](#benchmarks) · [Architecture](#architecture) · [Quick Start](#quick-start) · [MCP Server](#ai--mcp-server) · [Known Issues & Roadmap](#known-issues--v020-roadmap)

</div>

---

> [!WARNING]
> **Early Experimental `v0.1.0-alpha` Release — Read Before Using**
>
> **FEFCON9000** is an **experimental research prototype** written 100% from scratch in the [FEF9](https://github.com/ciphersson/FEF9) programming language with **zero external C compression or cryptography libraries**. Its primary purpose is exercising FEF9 on a large cross-platform systems project and exploring AI-native container ideas (`.safetensors`/`BF16` repacking, `Bloom-128` zero-unpack RAG search, `FastCDC` dedup, `GF(256)` Reed-Solomon recovery, and a stdio MCP server).
>
> - **Always keep original backups.** Do not rely on `v0.1.0-alpha` as your sole copy of important data.
> - **Cryptography is unaudited.** Default KDF is standardized to **`pbkdf2-sha512`**. All ciphers pass NIST/RFC test vectors (`39/39` self-test), but **none have been independently audited**. Exotic ciphers (`serpent256`, `twofish256`, `camellia256`, `cascade`) and `argon2id-fef` are experimental and should **not** be relied upon for sensitive security.
> - **GPU offload is OFF by default.** OpenCL 1.2 kernels are PCIe-transfer-bound and slower than CPU on most workloads (see [GPU Reality Check](#gpu-reality-check)).
> - **Re-versioned honestly:** An earlier single-commit prototype was labeled `v3.0.0`. This release resets to **`v0.1.0-alpha`**, removes prebuilt binaries from git history, deduplicates the Windows/Linux CLI, fixes the end-to-end streaming hash bottleneck, adds GitHub Actions CI, and publishes real domain-rival benchmarks (including losses and bugs).

---

## Downloads

Prebuilt binaries and installers are published on **[GitHub Releases (`v0.1.0-alpha`)](https://github.com/ciphersson/FEFCON9000/releases/tag/v0.1.0-alpha)** — **not** committed into the git repository.

| Release Asset | Platform | Size | Notes |
|---|---|---:|---|
| `FEFCON9000_Setup_v0.1.0-alpha.exe` | Windows x64 | 2.21 MB | Inno Setup 6 — GUI + CLI, CLI-only, or Custom |
| `FEFCON9000_CLI_Setup_v0.1.0-alpha.exe` | Windows x64 | 2.18 MB | Standalone CLI & MCP server installer |
| `fefcon9000.exe` | Windows x64 AVX2/BMI2 | 831 KB | Standalone CLI, local HTTP GUI server, & MCP server |
| `FEFCON9000_GUI.exe` | Windows x64 AVX2/BMI2 | 805 KB | Zero-console desktop GUI launcher |
| `fefcon9000-linux` | Linux x86-64-v3 ELF | 634 KB | Native PIE binary (glibc-only; zero external deps) |
| `FEFCON9000_Technical_Report.pdf` | PDF (9 pages) | 141 KB | Early write-up by Frank Forrester (predates `v0.1.0-alpha` re-scoping) |

---

## Single Unified Container Format

FEFCON9000 uses **one binary container format (`.feff`)** with a `container_type` byte in its 136-byte fixed header.

Optional extensions such as `.fefAI`, `.fefM`, `.fefV`, `.fefI`, `.fefD`, and `.fefX` are **not** separate incompatible formats — they are simply convenience filename hints that pick a default preset (codec, transform, or encryption header mode). Any extension can be opened and extracted identically.

Legacy `.zip` and `.gz` files are supported read-only (`l`, `t`, `x`) via a pure-FEF9 RFC 1951 Inflate reader with CRC32 verification and path-traversal guards.

---

## Benchmarks

Every benchmark below is reproducible via `bench/` and **100% SHA-256 bit-exact verified** on every decompressed output. Lower ratio `%` = smaller output. **We report every loss and bug alongside every win.**

### 1. Multi-MB AI Tensors vs Real `byte-shuffle + zstd-19` & C-`Blosc2`

Measured with [bench/domain_rivals_bench.py](bench/domain_rivals_bench.py) (`blosc2 4.18.0`, `zstandard 0.26.0`, Python `lzma`). Full JSON: [bench/domain_rivals_results.json](bench/domain_rivals_results.json).

| Workload | `zstd-3` | `zstd-19` | `shuf+zstd-19` | `blosc2-zstd9` | `lzma-6` | **`FEF-HYPER (6T)`** | **`FEF-AI (6T)`** |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Safetensors 8 MiB** *(F32+BF16)* | 85.30% | 85.27% | 78.05% | 78.77% | 81.66% | 79.49% *(497/173 ms)* | **76.66%** *(3,194/2,274 ms)* |
| **BF16 8 MiB** | 77.94% | 76.61% | **68.29%** | 68.97% | 70.90% | 71.76% *(496/164 ms)* | 68.82% *(3,005/2,405 ms)* |
| **FP32 8 MiB** | 92.66% | 92.62% | **83.52%** | 84.64% | 92.11% | 86.60% *(519/188 ms)* | 84.89% *(3,541/2,818 ms)* |
| **GGUF Q8_0 4 MiB** *(known bug)* | 91.35% | 91.38% | — | — | **90.98%** | 100.01% *(store)* | 100.01% *(store)* |
| **GGUF Q4_0 4 MiB** *(known bug)* | 89.96% | 88.93% | — | — | **87.29%** | 98.02% | 98.19% |

**Honest takeaway on AI tensors:**
- On **8 MiB `.safetensors`**, `FEF-AI (6T)` achieves the smallest output (**`76.66%`**), beating both `shuf(2B)+zstd-19` (`78.05%`) and `blosc2-zstd9(2B)` (`78.77%`).
- On **8 MiB `BF16`**, `FEF-AI (6T)` (`68.82%`) edges out `blosc2-zstd9(2B)` (`68.97%`) and trails `shuf(2B)+zstd-19` (`68.29%`).
- On **8 MiB `FP32`**, `shuf(4B)+zstd-19` (`83.52%`) and `blosc2-zstd9(4B)` (`84.64%`) both beat `FEF-AI` (`84.89%`).
- **Decode speed trade-off:** C-`Blosc2` decodes 8 MiB tensors in **6.5–10.0 ms**, whereas `FEF-AI` takes **2.3–2.8 s** (and `FEF-HYPER` takes **164–188 ms**). For fast model loading, `Blosc2` / `byte-shuffle+zstd` is dramatically faster.
- **Known bug on 4 MiB raw `GGUF Q8_0` / `Q4_0`:** Our `F9QT` transform regressed to `100.01%` (`store+none`) / `98.19%` on 4 MiB multi-chunk `.q8`/`.q4` files because chunk boundaries do not preserve 34 B / 18 B quant-block alignment and auto-detection misses the raw layout. Tracked for `v0.2.0`.

### 2. Official 212 MB Silesia Corpus — `--fast-hash` End-to-End Fix

Previously, `-mstream` computed SHA-256 + BLAKE3 + XXH64 + Bloom-128 on every chunk, collapsing end-to-end throughput to `79.2 MB/s` enc / `133.0 MB/s` dec. In `v0.1.0-alpha`, `-mstream` and `--profile=realtime` automatically enable **`--fast-hash`** (per-chunk XXH64 integrity only; pass `--full-hash` or `--ai-index` to opt back in):

| Compressor (211,938,580 B / 202.12 MiB) | Comp Bytes | Ratio | Enc (ms) | Enc MB/s | Dec (ms) | Dec MB/s |
|---|---:|---:|---:|---:|---:|---:|
| **`FEF-STREAM` *before* (full hash, 6T)** | 100,039,619 | 47.20% | 2,553.0 | 79.2 | 1,520.0 | 133.0 |
| **`FEF-STREAM --fast-hash` (6T, `v0.1.0-alpha`)** | **100,038,628** | **47.20%** | **597.0** | **338.6** | **377.0** | **536.1** |
| `lz4` | 100,914,799 | 47.62% | 404.7 | 499.4 | 143.4 | 1,409.4 |
| `zstd-1` | 73,229,468 | 34.55% | 617.0 | 327.6 | 257.4 | 785.4 |
| `zlib-1` | 77,246,811 | 36.45% | 2,952.8 | 68.5 | 706.9 | 285.9 |

**Result:** **4.28× faster encode** and **4.03× faster decode** end-to-end on real disk files. `FEF-STREAM --fast-hash (6T)` produces smaller output than `lz4` (`47.20%` vs `47.62%`) and encodes slightly faster than single-threaded `zstd-1` (`338.6` vs `327.6 MB/s`), while `lz4` remains faster on both encode (`499.4 MB/s`) and decode (`1,409.4 MB/s`), and `zstd-1` achieves a far better ratio (`34.55%`).

#### Full Silesia (202.12 MiB) & Calgary (3.10 MiB) Ratio Comparison

From [bench/corpora_results.json](bench/corpora_results.json) (prior run before `--fast-hash`; `FEF-HYPER` ratios are unchanged):

| Compressor | Silesia Ratio | Silesia Enc / Dec MB/s | Calgary Ratio | Calgary Enc / Dec MB/s |
|---|---:|---:|---:|---:|
| `7z-lzma2 (-mx=9)` | **23.01%** | 4.0 / 102.5 | 27.28% | 3.2 / 8.4 |
| `lzma-6` | 23.23% | 2.6 / 67.9 | 27.24% | 2.7 / 53.0 |
| `zstd-19` | 24.96% | 2.5 / 642.5 | 28.33% | 2.7 / **407.4** |
| `bz2-9` | 25.72% | 12.8 / 35.6 | **26.65%** | 13.8 / 31.5 |
| **`FEFCON9000 -mx=8 (6T)`** | — | — | 26.82% | 0.8 / **1.9** |
| **`FEF-HYPER 4MB (6T)`** | 27.64% | 10.7 / 69.4 | — | — |
| **`FEF-HYPER 256K (6T)`** | 29.47% | 20.6 / 85.1 | 30.64% | 6.6 / 36.1 |
| `zstd-3` | 31.21% | 191.7 / 674.9 | 32.60% | 147.4 / 593.2 |
| `zlib-9` | 31.92% | 10.6 / 299.2 | 32.59% | 7.7 / 210.9 |

*Why `7z-9` beats `FEF-HYPER` on Silesia:* `7-Zip` uses a 64 MB dictionary window; `FEF-HYPER` currently caps at 4 MB. On Calgary, `FEFCON9000 -mx=8` reaches `26.82%`, but decodes at only **1.9 MB/s** vs `zstd-19`'s **407.4 MB/s** — unacceptable for large backup restores.

### 3. Lossless Audio vs Real `FLAC` & Image vs Real `PNG-9 opt` (4 MiB)

| Workload | Domain Rival | `zstd-19` | `lzma-6` | **`FEF-MEDIA (6T)`** |
|---|---|---:|---:|---:|
| **WAV 16-bit 4 MiB** | **`FLAC`: 25.94%** *(100 / 21 ms)* | 91.76% *(658 / 13 ms)* | 80.78% *(871 / 192 ms)* | **79.26%** *(1,497 / 1,253 ms)* — *loses badly* |
| **WAV 24-bit 4 MiB** | **`FLAC`: 24.63%** *(76 / 18 ms)* | 98.26% *(490 / 6 ms)* | 92.65% *(814 / 198 ms)* | **90.16%** *(1,537 / 1,282 ms)* — *loses badly* |
| **BMP 24b 4 MiB** | `PNG-9 opt`: 17.18% *(1,732 / 21 ms)* | 14.30% *(1,560 / 5 ms)* | 9.51% *(2,309 / 74 ms)* | **8.82%** *(1,405 / 1,225 ms)* — *ratio win, slow dec* |

**Honest takeaway on media:**
- **Use FLAC for lossless audio.** On multi-MB WAV files, our chunk-0-only `RIFF/WAVE` header check leaves chunks 1..N untransformed (`pipeline: fef-media+none`), so real `libFLAC` crushes us by more than **3× on size** and **60× on decode speed**.
- On the 4 MiB 24-bit BMP image, `FEF-MEDIA` achieves the smallest size (`8.82%` vs `PNG-9 opt` `17.18%`), **but `PNG-9` decodes 58× faster (21 ms vs 1,225 ms) and `zstd-19` decodes 245× faster (5 ms)**. (Note: synthetic gradient+noise BMP; natural photographic PNG/JXL comparisons are not yet included.)

### GPU Reality Check

Measured on NVIDIA GeForce RTX 2060 (34 CU, OpenCL 1.2 delay-loaded `OpenCL.dll`, all `bit_exact: true`):

| Benchmark | CPU | GPU (incl. PCIe) | Verdict |
|---|---:|---:|---|
| 16 MiB `BEMT32` | **4 ms** (4,000 MB/s) | 12 ms (1,333 MB/s) | CPU wins 3× |
| 32 MiB `FEF-STREAM` | **4 ms** (8,000 MB/s) | 35 ms (914 MB/s) | CPU wins 8.75× |
| 32 MiB fused `BEMT32+Delta+Stream` | 43 ms (744 MB/s) | **39 ms** (821 MB/s) | ~10% faster only when VRAM-fused |

Because PCIe transfer overhead makes OpenCL slower than AVX2 CPU on most workloads, **GPU offload is OFF by default** and labeled experimental.

### Reproduce Benchmarks
```bash
python bench/domain_rivals_bench.py      # Multi-MB Blosc2, FLAC, PNG & Silesia --fast-hash
python bench/run_corpora_bench.py        # Official Calgary + Silesia corpora
```

---

## Architecture

The codebase is split into **26 modular `.fef9` files** under `src/` with **zero duplicated CLI logic** across Windows and Linux:

- **Thin Platform Entrypoints:** `src/main.fef9` (41 lines, Windows) and `src/main_linux.fef9` (41 lines, Linux) include their GPU backend (`gpu_opencl.fef9` vs `gpu_opencl_linux.fef9` stub) and delegate directly to shared **`src/cli_app.fef9`** (402 lines). `src/gui_launcher.fef9` is 55 lines.
- **Core Compression & Transforms:** `stream_codec.fef9`, `codecs.fef9`, `range_coder.fef9`, `rans.fef9`, `transforms.fef9`, `ai_tensors.fef9`, `ai_dict.fef9`, `media_codecs.fef9`, `parallel.fef9`.
- **Container, Recovery & Legacy Read:** `container.fef9`, `fec_recovery.fef9` (GF(256) Cauchy Reed-Solomon), `compat_zip_gz.fef9` (read-only RFC 1951 Inflate).
- **Cryptography & Hashing (Unaudited):** `crypto_ext.fef9` (default KDF `pbkdf2-sha512`), `x25519.fef9`, `hash.fef9`.
- **UI, MCP & Self-Test:** `gui_server.fef9`, `gui_assets.fef9`, `mcp_server.fef9`, `selftest.fef9`, `util.fef9`.

---

## Quick Start

```powershell
# Run all 39 crypto, codec, transform, Bloom-128 & GF(256) RS self-tests
.\fefcon9000.exe selftest

# Everyday archive & extract (unified .feff container)
.\fefcon9000.exe a backup.feff ./my_folder
.\fefcon9000.exe x backup.feff -o./restored

# Fast streaming (auto-enables --fast-hash XXH64-only; ~339/536 MB/s on Silesia)
.\fefcon9000.exe a -mstream -mmt=6 fast.feff ./big_folder

# Force full SHA-256 + BLAKE3 verification even with -mstream
.\fefcon9000.exe a -mstream --full-hash -mmt=6 checked.feff ./big_folder

# Fast streaming WITH Bloom-128 zero-unpack RAG search index
.\fefcon9000.exe a -mstream --ai-index --block=65536 corpus.feff ./docs.jsonl
.\fefcon9000.exe search corpus.feff "query phrase"

# FastCDC dedup + GF(256) Reed-Solomon self-healing recovery record
.\fefcon9000.exe a --dedup --recovery=15 --full-hash archive.feff ./data
.\fefcon9000.exe repair damaged.feff -orepaired.feff

# Encrypted archive (default KDF: pbkdf2-sha512; unaudited experimental crypto)
.\fefcon9000.exe a -caes256-gcm --kdf=pbkdf2-sha512 -mhe=on -p"pass" vault.feff ./files

# Desktop GUI (offline localhost web UI; GPU checkbox defaults OFF)
.\FEFCON9000_GUI.exe
```

### Linux (Zero-Root Install)
```bash
chmod +x fefcon9000-linux scripts/install_linux.sh
./scripts/install_linux.sh
fefcon9000 selftest
```

---

## AI / MCP Server

Stdio JSON-RPC 2.0 server exposing `fefcon_inspect`, `fefcon_read_chunk`, `fefcon_search`, `fefcon_compress`, `fefcon_extract`, `fefcon_hash`, and `fefcon_repair`:

```json
{
  "mcpServers": {
    "fefcon9000": {
      "command": "fefcon9000.exe",
      "args": ["mcp"]
    }
  }
}
```

---

## Verification

- **GitHub Actions CI ([ci.yml](.github/workflows/ci.yml)):** Builds `fef9c` from [`ciphersson/FEF9`](https://github.com/ciphersson/FEF9) on `ubuntu-latest`, runs `fef9c check` and `fef9c lint`, compiles `dist/linux/fefcon9000-linux`, and executes 5 end-to-end checks (39/39 selftest, `--fast-hash` stream round-trip, `--ai-index` Bloom-128 RAG search, FastCDC dedup, and GF(256) RS corruption repair).
- **Local `v0.1.0-alpha` verification:**
  - `fef9c check`: 0 errors on `main.fef9` (510 fns), `gui_launcher.fef9` (500 fns), `main_linux.fef9` (505 fns); `fef9c lint`: 0 findings.
  - Self-test: **39/39 PASS** (Windows x64 AVX2: **89 ms**; Linux x86-64-v3 ELF via WSL: **100 ms**).
  - Feature suite: FastCDC dedup (5 chunks / 155,549 B saved), Bloom-128 RAG (`12/13` chunks skipped in **374 µs** Win / Linux PASS), GF(256) RS repair (1 corrupted stripe reconstructed + SHA-256 verified), GUI HTTP API PASS.

---

## Building from Source

Requires the [FEF9 compiler (`fef9c`)](https://github.com/ciphersson/FEF9) and LLVM 20 (`clang`).

**Linux (x86-64-v3 ELF, zero external deps):**
```bash
./scripts/build_linux.sh
```

**Windows (x64 AVX2/BMI2, delay-loaded OpenCL):**
```powershell
fef9c emit-ir src\main.fef9 -o fefcon9000.ll
clang -O3 -march=native -mavx2 -mbmi2 -funroll-loops -ffp-contract=fast -fno-math-errno -Wno-override-module `
    fefcon9000.ll assets\app_res.o assets\OpenCL.lib delayimp.lib "-Wl,/DELAYLOAD:OpenCL.dll" `
    -o fefcon9000.exe -lbcrypt -lws2_32 -lwinhttp

fef9c emit-ir src\gui_launcher.fef9 -o FEFCON9000_GUI.ll
clang -O3 -march=native -mavx2 -mbmi2 -funroll-loops -ffp-contract=fast -fno-math-errno -Wno-override-module `
    FEFCON9000_GUI.ll assets\app_res.o assets\OpenCL.lib delayimp.lib "-Wl,/DELAYLOAD:OpenCL.dll" `
    -o FEFCON9000_GUI.exe "-Wl,/SUBSYSTEM:WINDOWS,/ENTRY:mainCRTStartup" -lbcrypt -lws2_32 -lwinhttp
```

---

## Known Issues & `v0.2.0` Roadmap

1. **Multi-chunk WAV & `GGUF Q8_0`/`Q4_0` alignment:** Header/format detection runs per chunk, causing chunks 1..N of 4 MiB WAV files to miss `audio-ms-lpc` (losing to `FLAC` `25.9%` vs `79.3%`) and raw 4 MiB `.q8`/`.q4` files to fall back to `store+none` / `98.2%`. Fix by propagating detected stream metadata & aligning chunk sizes to block strides.
2. **Decode speed on high-ratio modes:** `FEF-AI` (`2.3–2.8 s` per 8 MiB) and `-mx=8` (`1.9 MB/s` on Calgary) are orders of magnitude slower to decode than `Blosc2` / `zstd-19`.
3. **4 MB vs 64 MB dictionary window:** Closes the Silesia gap with `7-Zip -mx=9` (`27.64%` vs `23.01%`) on large files.
4. **Real multi-GB LLM checkpoint benchmarks:** Benchmark directly on real downloaded GGUF/safetensors models (e.g. Qwen/Llama) instead of synthetic 4–8 MiB tensors.
5. **Crypto surface reduction & audit:** Evaluate pruning exotic ciphers (`serpent256`, `twofish256`, `camellia256`, `cascade`) and custom `argon2id-fef` down to a single audited AEAD + standard KDF.
6. **Large-file splitting & streaming I/O:** Avoid holding full files in RAM for very large datasets.

---

## Author & License

- **Author:** Frank Forrester — [http://frankforrester.com](http://frankforrester.com)
- **GitHub:** [https://github.com/ciphersson](https://github.com/ciphersson)
- **FEF9 Language:** [https://github.com/ciphersson/FEF9](https://github.com/ciphersson/FEF9)
- **License:** [MIT License](LICENSE)

*Experimental research project built in 100% pure FEF9.*
