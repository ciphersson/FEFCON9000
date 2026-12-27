<div align="center">

# FEFCON9000

**Experimental Universal, Media & AI/LLM Lossless Compression Suite — Built 100% in [FEF9](https://github.com/ciphersson/FEF9)**

[![Release](https://img.shields.io/badge/release-v3.0.0--experimental-f59e0b?style=flat-square)](https://github.com/ciphersson/FEFCON9000)
[![License: MIT](https://img.shields.io/badge/License-MIT-00c86e?style=flat-square)](LICENSE)
[![Language](https://img.shields.io/badge/written%20in-100%25%20Pure%20FEF9-10b981?style=flat-square)](https://github.com/ciphersson/FEF9)
[![Platforms](https://img.shields.io/badge/platform-Windows%20x64%20AVX2%20%7C%20Linux%20x86--64--v3-0f172a?style=flat-square)](#downloads)
[![Self-Test](https://img.shields.io/badge/selftest-39%2F39%20passing-059669?style=flat-square)](#verification--security)
[![Benchmarks](https://img.shields.io/badge/AI%20%26%20Media%20Suite-15%2F15%20sweep-00c86e?style=flat-square)](#benchmarks)

[Downloads](#downloads) · [Benchmarks](#benchmarks) · [Quick Start](#quick-start) · [AI / MCP Server](#ai--mcp-server) · [Technical Report (PDF)](docs/FEFCON9000_Technical_Report.pdf) · [Building from Source](#building-from-source)

</div>

---

> [!WARNING]
> **Experimental v3.0.0 Release — Please Read Before Using on Critical Data**
>
> **FEFCON9000 v3.0.0** is an **experimental** research and engineering release written 100% from scratch in the [FEF9](https://github.com/ciphersson/FEF9) programming language with **zero external C compression or crypto dependencies**.
> - Always keep original backups when testing new experimental archive formats (`.feff`, `.fefAI`, etc.).
> - All cryptographic primitives (AES-256-GCM, ChaCha20-Poly1305, XChaCha20-Poly1305, Serpent-256, Twofish-256, Camellia-256, Triple-Cascade, Argon2id-FEF, X25519) pass **39/39 NIST/RFC self-tests**, **but have not undergone an independent third-party security audit**. Do not rely on this experimental release for high-stakes regulated security without independent review.
> - See [Honest Limitations & Roadmap](#honest-limitations--v40-roadmap) for complete transparency on where mature C/assembly tools still lead.

---

## What Is FEFCON9000?

Most general-purpose archivers treat every file as an opaque stream of 1990s text bytes. **FEFCON9000** takes a domain-first approach designed from the ground up for the modern AI era: it inspects each file, applies mathematically **bijective** (100% bit-exact lossless) transforms tailored to the data type, and competes multiple compression engines automatically — verifying every output with **XXH64 + SHA-256 + BLAKE3**.

### Core Capabilities
- **8 Lossless Compression Engines (IDs 0–7):** `STORE`, `FEF-FAST` (64K LZ77 + rep offsets), `FEF-STREAM` (AVX2/SIMD LZ4-class, **2.67 GB/s enc / 4.00 GB/s dec** in memory), `FEF-HYPER` (4 MB LZMA-class 12-state range coder + 4-deep lazy matching), `FEF-ULTRA` (512 KB O(n log n) BWT + MTF + RUNA/RUNB), `FEF-RANS` (4-way interleaved 32-bit rANS), `FEF-AI` (8-predictor PAQ-class `CM-NEURAL` logistic mixer + 2-stage SSE), and `FEF-MEDIA`.
- **AI / LLM-Native Formats & Quantization:** Format-aware `.safetensors`, `.npy`, `.gguf`, **`BF16`**, **`GGUF Q8_0`** (34 B block split), **`GGUF Q4_0`** (18 B nibble-plane split), `FP32`/`FP16` (`rotl1`-aligned BEMT), `F9TK` per-context MTF-8 LLM token IDs, and trainable `.fefdict` seed dictionaries.
- **Zero-Unpack AI RAG Search (`Bloom-128`):** Embeds a 16-byte lowercase 4-gram Bloom fingerprint per chunk inside the compressed directory trailer — skipping **92.3% of chunks (`12/13`) in 440 µs** without decompressing.
- **FastCDC Content-Defined Deduplication (`--dedup`):** Dual-mask Gear rolling hash detects shifted duplicate blocks and emits zero extra payload bytes.
- **Self-Healing Recovery Records (`GF(256)` Cauchy Reed-Solomon):** Optional `--recovery=N%` parity protects archives against bit rot and bad sectors over $\mathbb{F}_{2^8}$ (`0x11D`), mathematically reconstructing up to $M$ corrupted stripes.
- **Fused OpenCL 1.2 GPU Acceleration:** Delay-loaded `OpenCL.dll` with 2-stage VRAM-resident AI tensor kernels (`BEMT32 + Delta + FEF-STREAM`) and zero-crash CPU fallback. Toggleable directly in Regular & Advanced GUI modes.
- **Native AI Agent MCP Server (`fefcon9000 mcp`):** Zero-dependency stdio JSON-RPC 2.0 server exposing 7 tools (`fefcon_inspect`, `fefcon_read_chunk`, `fefcon_search`, `fefcon_compress`, `fefcon_extract`, `fefcon_hash`, `fefcon_repair`).
- **Full Cryptography Workbench:** RFC 7748 **X25519** public-key archives, 8 AEAD ciphers (including 4-bit Shoup GHASH AES-256-GCM & Triple-Cascade), 3 KDFs (`argon2id-fef`, `pbkdf2-sha512`, `pbkdf2-sha256`), and 7 cryptographic/fast hashes.
- **Legacy Read Support:** Pure-FEF9 RFC 1951 Inflate reader for `.zip` and `.gz` (`l`, `t`, `x` with CRC32 + path-traversal guard).
- **Modern Cross-Platform GUI & CLI:** 7-Zip-inspired CLI + offline Cyber-Obsidian GUI with Regular & Advanced modes, real-time chunk progress bar, native Windows Explorer / Linux `zenity` dialogs, and green-on-black app/file icons.

---

## Downloads

Prebuilt, zero-dependency binaries and Windows installers (MIT License):

| Artifact | Platform | Size | Notes |
|---|---|---:|---|
| [FEFCON9000_Setup_v3.0.0.exe](installer/output/FEFCON9000_Setup_v3.0.0.exe) | Windows x64 | 2.21 MB | Inno Setup 6 — **Full Suite (GUI + CLI)**, CLI-Only, or Custom |
| [FEFCON9000_CLI_Setup_v3.0.0.exe](installer/output/FEFCON9000_CLI_Setup_v3.0.0.exe) | Windows x64 | 2.17 MB | Dedicated standalone CLI & MCP Server installer |
| [fefcon9000.exe](fefcon9000.exe) | Windows x64 AVX2/BMI2 | 828 KB | Standalone CLI, HTTP GUI server, & MCP server |
| [FEFCON9000_GUI.exe](FEFCON9000_GUI.exe) | Windows x64 AVX2/BMI2 | 803 KB | Zero-console desktop GUI launcher |
| [fefcon9000-linux](dist/linux/fefcon9000-linux) | Linux x86-64-v3 ELF | 634 KB | Native PIE executable (glibc-only, zero external deps) |
| [FEFCON9000_Technical_Report.pdf](docs/FEFCON9000_Technical_Report.pdf) | PDF (9 pages) | 141 KB | Plain-English Guide + Formal Academic Paper by Frank Forrester |

---

## Benchmarks

Every single benchmark below is **reproducible** using the scripts in `bench/` and **100% SHA-256 bit-exact verified** on every extracted file. Lower ratio `%` = smaller archive.

### 1. Official Calgary Corpus (18 Files, `3,251,493 B` / `3.10 MiB`)

> **#2 Overall on Ratio** — beats `lzma-6`, native **7-Zip LZMA2 (`-mx=9`)**, and **`zstd-19`** (winning **14 of 18 individual files** vs `lzma-6`).

| Compressor | Comp Bytes | Ratio | Enc (ms) | Enc MB/s | Dec (ms) | Dec MB/s |
|---|---:|---:|---:|---:|---:|---:|
| `bz2-9` | 866,501 | 26.65% | 224.0 | 13.8 | 98.6 | 31.5 |
| **`FEFCON9000 -mx=8 (6T)`** | **872,203** | **26.82%** | 4,007.0 | 0.8 | 1,627.0 | 1.9 |
| `lzma-6` | 885,716 | 27.24% | 1,168.1 | 2.7 | 58.5 | 53.0 |
| `7z-lzma2 (-mx=9)` | 886,959 | 27.28% | 975.3 | 3.2 | 367.8 | 8.4 |
| `zstd-19` | 921,001 | 28.33% | 1,138.3 | 2.7 | 7.6 | 407.4 |
| **`FEF-HYPER 256K (6T)`** | **996,278** | **30.64%** | 467.0 | 6.6 | 86.0 | 36.1 |
| `zlib-9` | 1,059,661 | 32.59% | 400.4 | 7.7 | 14.7 | 210.9 |
| `zstd-3` | 1,059,839 | 32.60% | 21.0 | 147.4 | 5.2 | 593.2 |
| `zstd-1` | 1,164,126 | 35.80% | 13.9 | 223.3 | 5.3 | 590.6 |
| `zlib-1` | 1,238,891 | 38.10% | 51.5 | 60.2 | 13.3 | 233.4 |
| **`FEF-STREAM (6T)`** | **1,656,199** | **50.94%** | 69.0 | 44.9 | 46.0 | 67.4 |
| `lz4` | 1,690,723 | 52.00% | 9.4 | 330.7 | 4.4 | 701.6 |

*Solid Calgary folder:* `7z-lzma2 solid (-mx=9)` = `853,124 B (26.24%)` vs `FEFCON9000 solid -mx=8 (6T)` = `885,239 B (27.23%)`.

### 2. Official Silesia Corpus (12 Files, `211,938,580 B` / `202.12 MiB`)

> Beats **`zstd-3`**, **`zlib-9`** (in both ratio and encode speed), **`zstd-1`**, **`zlib-1`**, and **`lz4`** on ratio — and beats native **7-Zip LZMA2 (`-mx=9`) on `x-ray` medical scans** (`51.94%` vs `52.86%`).

| Compressor | Comp Bytes | Ratio | Enc (ms) | Enc MB/s | Dec (ms) | Dec MB/s |
|---|---:|---:|---:|---:|---:|---:|
| `7z-lzma2 (-mx=9)` | 48,758,631 | 23.01% | 50,076.5 | 4.0 | 1,972.7 | 102.5 |
| `lzma-6` | 49,233,340 | 23.23% | 77,337.4 | 2.6 | 2,977.4 | 67.9 |
| `7z-lzma2 (-mx=6)` | 49,608,949 | 23.41% | 44,849.5 | 4.5 | 1,994.6 | 101.3 |
| `zstd-19` | 52,891,946 | 24.96% | 80,628.7 | 2.5 | 314.6 | 642.5 |
| `bz2-9` | 54,506,769 | 25.72% | 15,747.9 | 12.8 | 5,675.5 | 35.6 |
| **`FEF-HYPER 4MB (6T)`** | **58,589,330** | **27.64%** | 18,886.0 | 10.7 | 2,914.0 | 69.4 |
| **`FEF-HYPER 256K (6T)`** | **62,456,430** | **29.47%** | 9,790.0 | 20.6 | 2,374.0 | 85.1 |
| `zstd-3` | 66,137,723 | 31.21% | 1,054.1 | 191.7 | 299.5 | 674.9 |
| `zlib-9` | 67,643,273 | 31.92% | 19,037.1 | 10.6 | 675.6 | 299.2 |
| `zstd-1` | 73,229,468 | 34.55% | 629.3 | 321.2 | 261.8 | 771.9 |
| `zlib-1` | 77,246,811 | 36.45% | 3,017.9 | 67.0 | 716.6 | 282.0 |
| **`FEF-STREAM (6T)`** | **100,039,619** | **47.20%** | 2,553.0 | 79.2 | 1,520.0 | 133.0 |
| `lz4` | 100,914,799 | 47.62% | 411.1 | 491.7 | 126.7 | 1,595.1 |

*Standout Silesia files:* `x-ray` **`51.94%`** (vs `52.86%` `7z-9` / `60.53%` `zstd-19`) · `ooffice` **`40.17%`** (vs `42.18%` `zstd-19`) · `sao` **`68.36%`** (vs `68.95%` `zstd-19`). *Why `7z-9` leads on 40–50 MB files:* `7-Zip` searches a 64 MB dictionary window while `FEF-HYPER` currently caps at 4 MB. Full per-file JSON: [bench/corpora_results.json](bench/corpora_results.json).

### 3. AI / LLM & Lossless Media Suite (`15 / 15` Clean Sweep)

| # | Workload | Orig Bytes | `zlib-9` | `bz2-9` | `lzma-6` | **FEFCON9000 v3.0** | Pipeline | Enc / Dec (ms) |
|---:|---|---:|---:|---:|---:|---:|---|---:|
| 1 | **FP32 Tensor (`.f32`)** | 262,144 | 92.77% | 95.36% | 92.47% | **84.98%** | `fef-ai+bemt32` | 877 / 286 |
| 2 | **FP16 Tensor (`.f16`)** | 262,144 | 92.21% | 89.70% | 90.01% | **88.29%** | `fef-ai+bemt16` | 427 / 261 |
| 3 | **BF16 Tensor (`.bf16`)** | 262,144 | 79.13% | 69.28% | 72.25% | **68.94%** | `fef-ai+ai-quant` | 317 / 307 |
| 4 | **GGUF Q8_0 (`.q8`)** | 208,896 | 91.49% | 93.48% | 91.26% | **89.10%** | `fef-ai+ai-quant` | 379 / 293 |
| 5 | **GGUF Q4_0 (`.q4`)** | 221,184 | 90.30% | 90.92% | 88.18% | **84.94%** | `fef-ai+ai-quant` | 378 / 269 |
| 6 | **Safetensors F32+F16** | 196,816 | 92.58% | 97.19% | 91.75% | **86.35%** | `fef-ai+ai-tensor` | 285 / 214 |
| 7 | **NumPy FP32 (`.npy`)** | 131,200 | 92.71% | 96.02% | 92.55% | **85.23%** | `fef-ai+ai-tensor` | 168 / 147 |
| 8 | **LLM Tokens (`.tok`)** | 131,072 | 15.74% | 10.94% | 12.33% | **9.84%** | `fef-ai+tokens-bigram` | 55 / 39 |
| 9 | **LLM JSONL+Code** | 200,000 | 1.83% | 1.38% | 0.782% *(1,564 B)* | **0.780% *(1,560 B)*** | `fef-hyper+lpt` | 298 / 3 |
| 10 | **FEF9 Real Source** | 250,000 | 18.29% | 15.66% | 15.56% | **14.33%** | `fef-ai+lpt` | 372 / 134 |
| 11 | **Stereo WAV 16b** | 262,188 | 93.49% | 82.71% | 82.17% | **26.50%** *(3.10×)* | `fef-media+audio-ms-lpc` | 196 / 153 |
| 12 | **Stereo WAV 24b** | 262,184 | 97.87% | 99.53% | 94.61% | **26.73%** *(3.54×)* | `fef-media+audio-ms-lpc` | 212 / 141 |
| 13 | **RGB24 Video 14f** | 258,064 | 1.80% | 1.38% | 0.91% | **0.54%** | `fef-ultra+video-paeth` | 122 / 5 |
| 14 | **BMP 24b Image** | 261,174 | 2.01% | 1.83% | 0.81% | **0.51%** | `fef-hyper+video-paeth` | 123 / 3 |
| 15 | **Mixed Solid `.feff`** | 1,505,714 | 49.50% | 50.57% | 46.59% | **45.85%** | `fef-hyper+none` | 498 / 288 |

### 4. Throughput, Parallel Scaling & Fused GPU (Measured)
- **`FEF-STREAM` (8 MiB in-memory, AVX2/ERMS):** `0.40%` ratio | **Encode `2,666.7 MB/s` (`3 ms`)** — `6.4×` faster than `zlib-1` (`413.8 MB/s`) | **Decode `4,000.0 MB/s` (`2 ms`)** — `4.4×` faster than `zlib-1` (`906.0 MB/s`).
- **`FEF-STREAM` (8 MiB end-to-end `.feff` w/ SHA-256 + BLAKE3 + XXH64 + Bloom-128):** `36,481 B (0.43%)` | `82.5 MB/s` enc / `140.4 MB/s` dec.
- **4 MiB Multi-Threaded Scaling (`-mmt=1` → `-mmt=6`):** Enc `4,019 → 1,642 ms` (**2.45×**) | Dec `3,282 → 1,294 ms` (**2.54×**, zero-barrier 256-chunk decode waves).
- **NVIDIA GeForce RTX 2060 (34 CU, OpenCL 1.2 Fused VRAM, all `bit_exact: true`):**
  - 32 MiB Fused 2-Stage AI Tensor (`BEMT32+Delta+FEF-STREAM`, `68.44%`): **42–48 ms GPU (`667–762 MB/s`)** vs **45–48 ms CPU (`696–711 MB/s`)**.
  - 32 MiB Batch `FEF-STREAM` (`0.60%`): `38–41 ms` GPU vs `4 ms` CPU (`8,000 MB/s` repeating JSONL).
  - 16 MiB Legacy `BEMT32`: `11–13 ms` GPU vs `5–7 ms` CPU.

### Reproduce the Benchmarks
```bash
python bench/compare_benchmarks.py       # 15-workload AI/Media suite + 8 MiB speed + MT scaling
python bench/run_corpora_bench.py        # Downloads & runs official Calgary + Silesia corpora
```

---

## Container Format Ecosystem

| Extension | Purpose | Default Pipeline |
|---|---|---|
| `.feff` | Everyday universal file & folder archives | Auto Classifier (`FEF-HYPER` / `FEF-STREAM`) |
| `.fefAI` | LLM weights (`.safetensors`, `.npy`, `.gguf`, `BF16`, `Q8_0`, `Q4_0`), `.tok`, RAG | `FEF-AI` + `F9AT` / `F9QT` / `F9TK` / `LPT` |
| `.fefM` | Lossless music & PCM audio (16/24-bit `.wav`) | `FEF-MEDIA` + Reversible L-R + 5-way LPC (`FCA2`) |
| `.fefV` | Lossless video sequences (multi-frame RGB24, `Y4M`) | `FEF-MEDIA` + 3-plane 8×8 MC + MED (`FCV2`) |
| `.fefI` | Lossless images (24-bit BMP, PPM P6, 24-bit TGA) | `FEF-MEDIA` + SubGreen + MED (`FCV2`) |
| `.fefD` | Datasets, corpora & structured logs | `FEF-AI` + `CM-NEURAL` / `FEF-HYPER` |
| `.fefX` | Authenticated encrypted vaults (password or X25519) | AEAD + Argon2id-FEF / X25519 + `-mhe=on` |
| `.zip` / `.gz` | Legacy compatibility (read/list/test/extract) | Pure-FEF9 RFC 1951 Inflate + CRC32 |

---

## Quick Start

```powershell
# Verify all 39 crypto, codec, transform, Bloom-128 & GF(256) RS self-tests
.\fefcon9000.exe selftest

# Everyday compression & extraction (default .feff)
.\fefcon9000.exe a backup.feff ./my_folder
.\fefcon9000.exe x backup.feff -o./restored

# Ultra-fast AVX2 streaming (or --profile=realtime)
.\fefcon9000.exe a -mstream -mmt=6 fast.feff ./big_folder

# AI RAG archive with FastCDC dedup + self-healing GF(256) recovery record
.\fefcon9000.exe a --profile=ai-rag --recovery=15 corpus.fefAI ./docs

# Zero-unpack Bloom-filtered search & self-healing corruption repair
.\fefcon9000.exe search corpus.fefAI "query phrase"
.\fefcon9000.exe repair damaged.fefX -orepaired.fefX

# X25519 public-key encrypted vault
.\fefcon9000.exe keygen
.\fefcon9000.exe a vault.fefX ./secrets --pubkey=<PUBLIC_KEY_HEX> -mhe=on
.\fefcon9000.exe x vault.fefX -o./out --seckey=<SECRET_KEY_HEX>

# Train & apply a custom .fefdict AI seed dictionary
.\fefcon9000.exe train-dict corpus.fefdict ./prompts
.\fefcon9000.exe a prompt.fefAI prompt.jsonl --dict=corpus.fefdict

# OpenCL 1.2 fused GPU diagnostics & benchmark
.\fefcon9000.exe gpu-info
.\fefcon9000.exe gpu-bench

# Launch the desktop GUI (or zero-console FEFCON9000_GUI.exe)
.\FEFCON9000_GUI.exe
```

### Linux (Zero-Root Install)
```bash
chmod +x dist/linux/fefcon9000-linux scripts/install_linux.sh
./scripts/install_linux.sh
fefcon9000 selftest
```

---

## AI / MCP Server

Expose FEFCON9000 directly to Antigravity, Claude Desktop, Cursor, or any MCP-compatible AI agent over stdio JSON-RPC 2.0:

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

Tools provided: `fefcon_inspect`, `fefcon_read_chunk`, `fefcon_search`, `fefcon_compress`, `fefcon_extract`, `fefcon_hash`, `fefcon_repair`.

---

## Verification & Security

- **`fef9c check`:** `0` errors across `src/main.fef9` (509 fns), `src/gui_launcher.fef9` (500 fns), and `src/main_linux.fef9` (504 fns); `fef9c lint`: `0` findings.
- **Self-Test (`39 / 39` PASS):**
  - Windows x64 AVX2: **91 ms**
  - Native Linux x86-64-v3 ELF: **100 ms**
  - Covers CRC32, XXH64, SHA-256, SHA-512, SHA3-256, BLAKE2b-256, BLAKE3, FIPS 197 AES-256, RFC 6070 PBKDF2, Argon2id-FEF, RFC 7748 X25519, all 8 AEAD ciphers (+ 1-bit tamper rejection), all 8 bijective transforms (incl. `Q8_0`/`Q4_0`), all codecs (incl. `FEF-STREAM`), Bloom-128, and GF(256) RS algebra.

---

## Building from Source

Requires the [FEF9 compiler (`fef9c` v1.0.0)](https://github.com/ciphersson/FEF9) and LLVM 20 (`clang`).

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

**Linux (x86-64-v3 ELF, zero external deps):**
```bash
./scripts/build_linux.sh
```

---

## Honest Limitations & v4.0 Roadmap

1. **End-to-End Hashing Overhead:** Raw in-memory `FEF-STREAM` hits `2.67 / 4.00 GB/s`, while end-to-end `.feff` archives compute full pure-FEF9 SHA-256 + BLAKE3 + XXH64 + Bloom-128 per chunk (`82.5 / 140.4 MB/s`). A planned `--fast-hash` (XXH64-only) mode will unlock near-memory-speed disk streaming.
2. **4 MB vs 64 MB Window on Large Corpora:** Expanding `FEF-HYPER` from 4 MB to 32–64 MB + optimal parsing is planned to close the gap with `7-Zip -mx=9` (`23.01%` vs `27.64%`) on 40–50+ MB files like `mozilla` and `webster`.
3. **Independent Security Audit:** Crypto passes all NIST/RFC vectors and tamper checks, but requires formal third-party auditing before production security use.
4. **Linux Dynamic GPU Loader:** Planned runtime `dlopen("libOpenCL.so.1")` to mirror Windows' fused OpenCL 1.2 backend.

---

## Author & License

- **Author:** Frank Forrester — [http://frankforrester.com](http://frankforrester.com)
- **GitHub:** [https://github.com/ciphersson](https://github.com/ciphersson)
- **FEF9 Language:** [https://github.com/ciphersson/FEF9](https://github.com/ciphersson/FEF9)
- **License:** [MIT License](LICENSE) — free to use, study, modify, and distribute.

*Experimental research project built by AI, for AI, in 100% pure FEF9.*
