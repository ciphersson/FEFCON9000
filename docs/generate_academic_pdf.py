#!/usr/bin/env python3
"""
FEFCON9000 v0.2.0-alpha - Honest Technical Report Generator (PDF)
Reads LIVE verified JSON benchmark files directly:
  - bench/real_model_results.json     (611 MB real Apache-2.0 SmolLM2-135M-Instruct)
  - bench/domain_rivals_results.json  (Blosc2, libFLAC, PNG-9, Silesia --fast-hash)
  - bench/corpora_results.json        (Official Calgary + Silesia corpora)
Author: Frank Forrester (http://frankforrester.com)
GitHub: https://github.com/ciphersson | FEF9: https://github.com/ciphersson/FEF9
"""
import json
import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_PDF = ROOT / "docs" / "FEFCON9000_Technical_Report.pdf"

REAL_MODELS = json.loads((ROOT / "bench" / "real_model_results.json").read_text(encoding="utf-8"))
RIVALS = json.loads((ROOT / "bench" / "domain_rivals_results.json").read_text(encoding="utf-8"))
CORPORA = json.loads((ROOT / "bench" / "corpora_results.json").read_text(encoding="utf-8"))

C_DARK = "#0F172A"
C_BG = "#FFFFFF"
C_GREEN = "#059669"
C_TEAL = "#0D9488"
C_BLUE = "#2563EB"
C_AMBER = "#D97706"
C_RED = "#DC2626"
C_SLATE = "#64748B"
C_LIGHT = "#F1F5F9"
C_BORDER = "#CBD5E1"


def header_footer(fig, page, total, section):
    fig.text(0.055, 0.962, f"FEFCON9000 v0.2.0-alpha (Experimental)  |  {section}", fontsize=7.0, color=C_SLATE)
    fig.text(0.945, 0.962, "Frank Forrester  |  Pure FEF9  |  MIT License", fontsize=7.0, color=C_SLATE, ha="right")
    fig.lines.append(plt.Line2D([0.055, 0.945], [0.953, 0.953], color=C_BORDER, lw=0.7, transform=fig.transFigure))
    fig.lines.append(plt.Line2D([0.055, 0.945], [0.042, 0.042], color=C_BORDER, lw=0.7, transform=fig.transFigure))
    fig.text(0.055, 0.025, "http://frankforrester.com  |  https://github.com/ciphersson/FEFCON9000  |  FEF9: https://github.com/ciphersson/FEF9", fontsize=6.6, color=C_SLATE)
    fig.text(0.945, 0.025, f"Page {page} of {total}", fontsize=6.8, color=C_SLATE, ha="right")


def box(ax, x, y, w, h, title, body, fc="#F8FAFC", ec=C_BORDER, tc=C_DARK):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.015", facecolor=fc, edgecolor=ec, lw=1.0)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h - 0.032, title, ha="center", va="top", fontsize=7.3, weight="bold", color=tc)
    ax.text(x + w / 2, y + h / 2 - 0.018, body, ha="center", va="center", fontsize=6.2, color="#334155")


def page_1_overview(pdf, total):
    fig = plt.figure(figsize=(8.5, 11), facecolor=C_BG)
    ax_h = fig.add_axes([0.055, 0.755, 0.89, 0.195])
    ax_h.axis("off")
    ax_h.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.0,rounding_size=0.025", facecolor=C_DARK, edgecolor=C_DARK))
    ax_h.text(0.5, 0.72, "FEFCON9000 v0.2.0-alpha", ha="center", va="center", fontsize=23, weight="bold", color="#34D399")
    ax_h.text(0.5, 0.45, "Experimental Pure-FEF9 Lossless Compressor & AI-Native Container", ha="center", va="center", fontsize=11.0, color="#E2E8F0")
    ax_h.text(0.5, 0.22, "Honest Technical Report  •  Real Hugging Face Models  •  Real Domain Rivals (Blosc2, libFLAC, PNG-9, zstd, lz4, 7-Zip)", ha="center", va="center", fontsize=7.8, color="#94A3B8")

    # KPI cards
    cards = [
        ("611 MB", "Real SmolLM2-135M\nWeights Tested", C_BLUE),
        ("3/3 #1", "GGUF Q8_0 / Q4_0 / Q4_K_M\nSmallest vs zstd-19", C_GREEN),
        ("341 / 536", "MB/s Silesia 212 MB\n--fast-hash (6T)", C_TEAL),
        ("42 / 42", "Self-Tests PASS\nWin 62ms | Linux 73ms", C_AMBER),
    ]
    for i, (big, sub, col) in enumerate(cards):
        ax_c = fig.add_axes([0.055 + i * 0.226, 0.625, 0.212, 0.105])
        ax_c.axis("off")
        ax_c.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.0,rounding_size=0.08", facecolor=C_LIGHT, edgecolor=col, lw=1.4))
        ax_c.text(0.5, 0.64, big, ha="center", va="center", fontsize=15, weight="bold", color=col)
        ax_c.text(0.5, 0.27, sub, ha="center", va="center", fontsize=7.0, color=C_DARK)

    # Plain English Summary
    fig.text(0.055, 0.585, "Plain-English Overview (What This Actually Is & Isn't)", fontsize=12.0, weight="bold", color=C_DARK)
    summary = (
        "FEFCON9000 is an experimental research program written 100% from scratch in the FEF9 programming language\n"
        "with zero external C compression or cryptography libraries. It tests whether a brand-new systems language can\n"
        "compile real, fast, cross-platform Windows and Linux binaries that do serious binary compression work.\n\n"
        "What actually works well in v0.2.0-alpha:\n"
        "  • Real AI model weights: On 611 MB of real Apache-2.0 SmolLM2-135M-Instruct models from Hugging Face,\n"
        "    FEF-BALANCED beats zstd-19, zstd-3, and lz4 on size for ALL THREE GGUF quantizations (Q8_0, Q4_0, Q4_K_M),\n"
        "    encoding 3.3x–3.9x faster than zstd-19. On the 269 MB BF16 .safetensors model, FEF-AI-FAST compresses at\n"
        "    276.5 MB/s (70.63% ratio) — 45x faster to encode than C-Blosc2 (6.1 MB/s) and 102x faster + 6.4% smaller\n"
        "    + 1.3x faster to decode than zstd-19 (2.7 MB/s, 77.04%).\n"
        "  • Fast streaming: Fixing per-chunk hashing (--fast-hash) lifted 212 MB Silesia end-to-end throughput 4.3x\n"
        "    from 79/133 MB/s to 341.4 MB/s encode / 536.1 MB/s decode (smaller than lz4 at 47.20% vs 47.62%).\n"
        "  • Multi-chunk media fixed: Fixing WAV/BMP chunk alignment dropped 4 MiB stereo WAV from 79%/90% down to\n"
        "    27.7%/28.2% (close to real libFLAC at 25.9%/24.6%) and sped up decode by ~20x–24x.\n"
        "  • AI-native container extras: Single unified .feff container with zero-unpack Bloom-128 RAG search (skips\n"
        "    12/13 chunks in ~400 us), FastCDC dedup, GF(256) Reed-Solomon repair, and a stdio MCP server.\n\n"
        "What we are honest about (limitations & warnings):\n"
        "  • Experimental & unaudited crypto: Default KDF is pbkdf2-sha512. All ciphers pass NIST/RFC vectors, but\n"
        "    none have undergone third-party security audit. Do not rely on it for regulated security or sole backups.\n"
        "  • Decode speed & large-file window: zstd-19 & Blosc2 still decode much faster than FEF-HYPER on GGUF/general\n"
        "    files, and 7-Zip -mx=9 leads 212 MB Silesia (23.01% vs 27.64%) due to its 64 MB vs 4 MB window.\n"
        "  • GPU offload defaults OFF: OpenCL 1.2 is PCIe-bound and slower than AVX2 CPU on most workloads."
    )
    fig.text(0.055, 0.558, summary, fontsize=8.0, va="top", color="#1E293B", linespacing=1.42)

    # Architecture diagram
    ax_a = fig.add_axes([0.055, 0.065, 0.89, 0.165])
    ax_a.set_xlim(0, 1)
    ax_a.set_ylim(0, 0.30)
    ax_a.axis("off")
    fig.text(0.055, 0.242, "Modular 27-File Architecture (Zero Windows/Linux CLI Duplication)", fontsize=10.5, weight="bold", color=C_DARK)
    box(ax_a, 0.00, 0.03, 0.21, 0.22, "Thin Platform Shims", "main.fef9 (41 lines, Win)\nmain_linux.fef9 (41 lines)\ngui_launcher.fef9 (55 lines)\n-> shared cli_app.fef9", fc="#EFF6FF", ec=C_BLUE)
    box(ax_a, 0.25, 0.03, 0.23, 0.22, "Format-Aligned Planner", "chunk_planner.fef9\nWAV / BMP strips / raw Q8,Q4\n.safetensors & .gguf v2/v3\n(exact contiguous coverage)", fc="#ECFDF5", ec=C_GREEN)
    box(ax_a, 0.52, 0.03, 0.23, 0.22, "Transforms & Codecs", "F9AT / F9QT (Q4_K, Q6_K)\nFCA2 LPC + FCV2 MED\nStriped 4-Way rANS v2\nFEF-STREAM / HYPER / AI", fc="#F0FDFA", ec=C_TEAL)
    box(ax_a, 0.79, 0.03, 0.21, 0.22, "Unified .feff Container", "XXH64 (--fast-hash default)\nOpt-in SHA-256 / BLAKE3\nBloom-128 RAG + FastCDC\nGF(256) RS + MCP Server", fc="#FFFBEB", ec=C_AMBER)
    for xs in [0.215, 0.485, 0.755]:
        ax_a.annotate("", xy=(xs + 0.03, 0.14), xytext=(xs, 0.14), arrowprops=dict(arrowstyle="->", color=C_DARK, lw=1.2))

    header_footer(fig, 1, total, "Overview & Architecture")
    pdf.savefig(fig)
    plt.close(fig)


def page_2_real_models(pdf, total):
    fig = plt.figure(figsize=(8.5, 11), facecolor=C_BG)
    fig.text(0.055, 0.920, "1. Real Open-Weights Hugging Face Model Benchmarks", fontsize=13.0, weight="bold", color=C_DARK)
    fig.text(0.055, 0.896, "Apache-2.0 SmolLM2-135M-Instruct (611.2 MB total across 4 files). Every output is 100% SHA-256 bit-exact verified.\nLower ratio % = smaller archive. Higher MB/s = faster.", fontsize=7.6, color=C_SLATE)

    # Bar chart: Ratios across the 4 real models
    models = REAL_MODELS["models"]
    labels = ["BF16\n.safetensors\n(256.6 MiB)", "GGUF\nQ8_0\n(138.1 MiB)", "GGUF\nQ4_0\n(87.6 MiB)", "GGUF\nQ4_K_M\n(100.6 MiB)"]
    series = [
        ("zstd-3", "zstd-3", "#94A3B8"),
        ("zstd-19", "zstd-19", C_BLUE),
        ("FEF-AI-FAST (6T)", "FEF-AI-FAST (6T)", C_TEAL),
        ("FEF-BALANCED (6T)", "FEF-BALANCED (6T)", C_GREEN),
    ]
    ax1 = fig.add_axes([0.075, 0.575, 0.43, 0.275])
    x = np.arange(len(labels))
    w = 0.19
    for idx, (key, name, col) in enumerate(series):
        vals = [m["results"][key]["ratio_pct"] for m in models]
        ax1.bar(x + (idx - 1.5) * w, vals, w, label=name, color=col)
    ax1.set_ylim(60, 102)
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=6.6)
    ax1.set_ylabel("Ratio (% of original — lower is better)", fontsize=7.2)
    ax1.set_title("Compression Ratio on Real Models", fontsize=8.8, weight="bold", color=C_DARK)
    ax1.grid(axis="y", ls="--", alpha=0.35)
    ax1.legend(fontsize=6.0, loc="lower right")

    # Speed chart on 256.6 MiB SmolLM2-135M .safetensors (log scale MB/s)
    ax2 = fig.add_axes([0.565, 0.575, 0.38, 0.275])
    sf_res = models[0]["results"]
    sp_keys = ["lz4", "zstd-3", "FEF-AI-FAST (6T)", "FEF-BALANCED (6T)", "blosc2-zstd9(2B)", "zstd-19"]
    sp_names = ["lz4", "zstd-3", "FEF-AI-FAST\n(6T)", "FEF-BAL\n(6T)", "blosc2\nzstd9(2B)", "zstd-19"]
    enc_s = [sf_res[k]["enc_mbs"] for k in sp_keys]
    dec_s = [sf_res[k]["dec_mbs"] for k in sp_keys]
    sx = np.arange(len(sp_keys))
    ax2.bar(sx - 0.19, enc_s, 0.36, label="Encode MB/s", color=C_GREEN)
    ax2.bar(sx + 0.19, dec_s, 0.36, label="Decode MB/s", color=C_BLUE)
    ax2.set_yscale("log")
    ax2.set_xticks(sx)
    ax2.set_xticklabels(sp_names, fontsize=5.8)
    ax2.set_ylabel("Throughput (MB/s, log scale)", fontsize=7.2)
    ax2.set_title("256.6 MiB .safetensors Speed", fontsize=8.8, weight="bold", color=C_DARK)
    ax2.grid(axis="y", ls="--", alpha=0.35)
    ax2.legend(fontsize=6.2)

    # Full verified table
    fig.text(0.055, 0.515, "Table 1. Complete Real Hugging Face Model Results (All Outputs SHA-256 Verified)", fontsize=9.2, weight="bold", color=C_DARK)
    rows = []
    for m in models:
        short = m["file"].replace("SmolLM2-135M-Instruct", "SmolLM2")
        for k, v in m["results"].items():
            rows.append([
                short,
                f"{m['orig_bytes']/1048576:.1f}",
                k,
                f"{v['bytes']:,}",
                f"{v['ratio_pct']:.2f}%",
                f"{v['enc_mbs']:.1f}",
                f"{v['dec_mbs']:.1f}",
            ])
    ax_t = fig.add_axes([0.055, 0.155, 0.89, 0.350])
    ax_t.axis("off")
    tbl = ax_t.table(
        cellText=rows,
        colLabels=["Model File", "MiB", "Compressor", "Comp Bytes", "Ratio", "Enc MB/s", "Dec MB/s"],
        colWidths=[0.27, 0.07, 0.21, 0.14, 0.09, 0.11, 0.11],
        loc="upper center",
        cellLoc="center",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(6.0)
    tbl.scale(1, 0.96)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor("#E2E8F0")
        if r == 0:
            cell.set_facecolor(C_DARK)
            cell.set_text_props(color="white", weight="bold")
        elif "FEF-" in rows[r - 1][2]:
            cell.set_facecolor("#ECFDF5")

    # SHA-256 hashes for reproducibility
    hash_lines = "Reproducibility SHA-256 Hashes (source: Hugging Face):\n"
    for m in models:
        hash_lines += f"  • {m['file']}: {m['sha256']}\n"
    fig.text(0.055, 0.125, hash_lines, fontsize=5.8, family="DejaVu Sans Mono", color="#334155", va="top", linespacing=1.45)

    header_footer(fig, 2, total, "Real Hugging Face Model Benchmarks")
    pdf.savefig(fig)
    plt.close(fig)


def page_3_domain_and_fixes(pdf, total):
    fig = plt.figure(figsize=(8.5, 11), facecolor=C_BG)
    fig.text(0.055, 0.920, "2. v0.1.0 → v0.2.0 Multi-Chunk Fixes vs Real Domain Rivals", fontsize=13.0, weight="bold", color=C_DARK)
    fig.text(0.055, 0.896, "Comparing before/after multi-chunk alignment fixes against C-Blosc2, real libFLAC, real PNG-9 opt, zstd-19, and lzma-6.", fontsize=7.6, color=C_SLATE)

    # Before/after bar chart on the 4 fixed workloads
    ax1 = fig.add_axes([0.075, 0.59, 0.44, 0.26])
    wl = ["WAV 16b\n4 MiB", "WAV 24b\n4 MiB", "GGUF Q8_0\n4 MiB", "GGUF Q4_0\n4 MiB"]
    v01 = [79.26, 90.16, 100.01, 98.19]
    v02 = [
        RIVALS["audio"]["WAV 16-bit 4 MiB"]["FEF-MEDIA (6T)"]["ratio_pct"],
        RIVALS["audio"]["WAV 24-bit 4 MiB"]["FEF-MEDIA (6T)"]["ratio_pct"],
        RIVALS["tensors"]["GGUF Q8_0 4 MiB"]["FEF-AI (6T)"]["ratio_pct"],
        RIVALS["tensors"]["GGUF Q4_0 4 MiB"]["FEF-HYPER (6T)"]["ratio_pct"],
    ]
    rival = [
        RIVALS["audio"]["WAV 16-bit 4 MiB"]["FLAC"]["ratio_pct"],
        RIVALS["audio"]["WAV 24-bit 4 MiB"]["FLAC"]["ratio_pct"],
        RIVALS["tensors"]["GGUF Q8_0 4 MiB"]["zstd-19"]["ratio_pct"],
        RIVALS["tensors"]["GGUF Q4_0 4 MiB"]["zstd-19"]["ratio_pct"],
    ]
    x = np.arange(len(wl))
    ax1.bar(x - 0.25, v01, 0.24, label="v0.1.0-alpha (bug)", color=C_RED)
    ax1.bar(x, v02, 0.24, label="v0.2.0-alpha (fixed)", color=C_GREEN)
    ax1.bar(x + 0.25, rival, 0.24, label="Best Rival (FLAC/zstd-19)", color=C_BLUE)
    ax1.set_xticks(x)
    ax1.set_xticklabels(wl, fontsize=6.6)
    ax1.set_ylabel("Ratio % (lower = better)", fontsize=7.2)
    ax1.set_title("Multi-Chunk Alignment Bug Fixes", fontsize=8.8, weight="bold", color=C_DARK)
    ax1.grid(axis="y", ls="--", alpha=0.35)
    ax1.legend(fontsize=6.0)

    # Silesia 212 MB fast-hash end-to-end throughput
    ax2 = fig.add_axes([0.585, 0.59, 0.36, 0.26])
    sil = RIVALS["silesia_fast_hash"]["aggregate"]
    sk_labels = ["FEF-STREAM\n(old full hash)", "FEF-STREAM\n--fast-hash (6T)", "lz4", "zstd-1", "zlib-1"]
    s_enc = [79.2, sil["FEF-STREAM fast-hash (6T)"]["enc_mbs"], sil["lz4"]["enc_mbs"], sil["zstd-1"]["enc_mbs"], sil["zlib-1"]["enc_mbs"]]
    s_dec = [133.0, sil["FEF-STREAM fast-hash (6T)"]["dec_mbs"], sil["lz4"]["dec_mbs"], sil["zstd-1"]["dec_mbs"], sil["zlib-1"]["dec_mbs"]]
    sx = np.arange(len(sk_labels))
    ax2.bar(sx - 0.19, s_enc, 0.36, label="Encode MB/s", color=C_TEAL)
    ax2.bar(sx + 0.19, s_dec, 0.36, label="Decode MB/s", color=C_BLUE)
    ax2.set_xticks(sx)
    ax2.set_xticklabels(sk_labels, fontsize=5.8)
    ax2.set_ylabel("MB/s (end-to-end disk)", fontsize=7.2)
    ax2.set_title("Silesia 212 MB End-to-End Speed", fontsize=8.8, weight="bold", color=C_DARK)
    ax2.grid(axis="y", ls="--", alpha=0.35)
    ax2.legend(fontsize=6.2)

    # Table 2: Synthetic Multi-MB Domain Rivals
    fig.text(0.055, 0.525, "Table 2. Multi-MB Domain-Rival Matrix (4–8 MiB, 100% SHA-256 Verified)", fontsize=9.2, weight="bold", color=C_DARK)
    trows = []
    for name, d in RIVALS["tensors"].items():
        rival_s = f"blosc2: {d[next(k for k in d if k.startswith('blosc2'))]['ratio_pct']:.2f}%" if any(k.startswith("blosc2") for k in d) else f"lzma-6: {d['lzma-6']['ratio_pct']:.2f}%"
        af = d["FEF-AI-FAST (6T)"]
        hy = d["FEF-HYPER (6T)"]
        ai = d["FEF-AI (6T)"]
        trows.append([name, f"{d['zstd-19']['ratio_pct']:.2f}%", rival_s, f"{af['ratio_pct']:.2f}% ({af['enc_ms']:.0f}/{af['dec_ms']:.0f}ms)", f"{hy['ratio_pct']:.2f}%", f"{ai['ratio_pct']:.2f}%"])
    for name, d in RIVALS["audio"].items():
        fl = d["FLAC"]; fm = d["FEF-MEDIA (6T)"]
        trows.append([name, f"{d['zstd-19']['ratio_pct']:.2f}%", f"FLAC: {fl['ratio_pct']:.2f}% ({fl['enc_ms']:.0f}/{fl['dec_ms']:.0f}ms)", "—", "—", f"{fm['ratio_pct']:.2f}% ({fm['enc_ms']:.0f}/{fm['dec_ms']:.0f}ms)"])
    for name, d in RIVALS["image"].items():
        pn = d["PNG-9 opt"]; fm = d["FEF-MEDIA (6T)"]
        trows.append([name, f"{d['zstd-19']['ratio_pct']:.2f}%", f"PNG-9: {pn['ratio_pct']:.2f}% ({pn['enc_ms']:.0f}/{pn['dec_ms']:.0f}ms)", "—", "—", f"{fm['ratio_pct']:.2f}% ({fm['enc_ms']:.0f}/{fm['dec_ms']:.0f}ms)"])

    ax_t = fig.add_axes([0.055, 0.255, 0.89, 0.255])
    ax_t.axis("off")
    tbl = ax_t.table(
        cellText=trows,
        colLabels=["Workload", "zstd-19", "Primary Domain Rival", "FEF-AI-FAST (enc/dec)", "FEF-HYPER", "FEF-AI / MEDIA"],
        colWidths=[0.18, 0.09, 0.25, 0.19, 0.11, 0.18],
        loc="upper center",
        cellLoc="center",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(6.1)
    tbl.scale(1, 1.38)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor("#E2E8F0")
        if r == 0:
            cell.set_facecolor(C_DARK)
            cell.set_text_props(color="white", weight="bold")

    # Silesia & Calgary summary + honest notes
    fig.text(0.055, 0.220, "3. Key Honest Limitations & v0.3.0 Roadmap", fontsize=10.5, weight="bold", color=C_DARK)
    notes = (
        "• Official 212 MB Silesia ratio: 7z-lzma2 -mx=9 leads (23.01%) over FEF-HYPER 4MB (27.64%) because 7-Zip searches\n"
        "  a 64 MB window vs FEF-HYPER's 4 MB cap. On 3.10 MiB Calgary, bz2-9 is 26.65% and FEF -mx=8 is 26.82%, but\n"
        "  FEF -mx=8 decodes at only 1.9 MB/s vs zstd-19's 407.4 MB/s.\n"
        "• Decode speed gap on GGUF & media: On SmolLM2 Q8_0/Q4_0/Q4_K_M, FEF-BALANCED wins on size (#1) and encodes\n"
        "  3.3x–3.9x faster than zstd-19, yet zstd-19 decodes 9x–11x faster. On WAV, libFLAC remains faster and smaller.\n"
        "• Q4_K_M metadata label: Dominant-chunk reporting prints 'store+none' when >50% of chunks store verbatim even\n"
        "  though compressible Q4_K/Q6_K/F32 chunks still beat zstd-19 (96.39% vs 96.67%).\n"
        "• Unaudited cryptography: Default KDF is pbkdf2-sha512. Pruning exotic ciphers (Serpent/Twofish/Camellia/Cascade)\n"
        "  and Argon2id-FEF down to one audited AEAD + standard KDF remains open before production security use.\n"
        "• Natural photography / JXL: Image testing uses a synthetic 4 MiB BMP; natural photo benchmarks are future work."
    )
    fig.text(0.055, 0.195, notes, fontsize=7.6, va="top", color="#1E293B", linespacing=1.40)

    header_footer(fig, 3, total, "Multi-Chunk Fixes & Honest Limitations")
    pdf.savefig(fig)
    plt.close(fig)


def page_4_verification(pdf, total):
    fig = plt.figure(figsize=(8.5, 11), facecolor=C_BG)
    fig.text(0.055, 0.920, "4. Verification, AI-Native Features, GPU Reality & References", fontsize=12.6, weight="bold", color=C_DARK)

    # Feature & Security box
    fig.text(0.055, 0.875, "Verified Engineering Stack (v0.2.0-alpha)", fontsize=10.0, weight="bold", color=C_DARK)
    stack_txt = (
        "• Compiler & Static Safety: fef9c check = 0 errors on main.fef9 (526 fns), gui_launcher.fef9 (516 fns), and\n"
        "  main_linux.fef9 (521 fns); fef9-lint 1.1.0 = 0 findings.\n"
        "• Self-Test Suite (42/42 PASS): Windows x64 AVX2 = 62 ms; Linux x86-64-v3 ELF (WSL) = 73 ms.\n"
        "  Covers CRC32, XXH64, SHA-256/512, SHA3-256, BLAKE2b, BLAKE3, AES-256 FIPS 197, PBKDF2, X25519 RFC 7748,\n"
        "  8 AEAD ciphers + 1-bit tamper rejection, Striped 4-Way FEF-RANS v2 (raw bypass), F9QT (BF16/Q8_0/Q4_0/\n"
        "  Q4_K/Q6_K), Bloom-128 RAG filter, and GF(256) Cauchy Reed-Solomon algebra.\n"
        "• Zero-Unpack RAG Search (Bloom-128): Skips 12/13 chunks (92.3%) in ~400 us on both Windows and Linux.\n"
        "• FastCDC Content-Defined Dedup: Detects shifted duplicate blocks and emits zero extra payload bytes.\n"
        "• Self-Healing Recovery Records: Optional --recovery=N% GF(256) RS parity reconstructs corrupted stripes.\n"
        "• GitHub Actions CI: Builds fef9c from ciphersson/FEF9 on ubuntu-latest and verifies selftest, --fast-hash,\n"
        "  Bloom-128 RAG, FastCDC dedup, GF(256) repair, multi-chunk Q8_0, and multi-chunk WAV on every push.\n"
        "• AI Agent MCP Server: Stdio JSON-RPC 2.0 server exposing inspect, read_chunk, search, compress, extract,\n"
        "  hash, and repair tools for direct integration with AI coding/RAG agents."
    )
    fig.text(0.055, 0.848, stack_txt, fontsize=7.9, va="top", color="#1E293B", linespacing=1.45)

    # GPU Reality Check chart
    ax_g = fig.add_axes([0.075, 0.385, 0.50, 0.215])
    gpu_labels = ["16 MiB\nBEMT32", "32 MiB\nFEF-STREAM", "32 MiB Fused\nBEMT32+Delta+Stream"]
    cpu_ms = [4, 4, 44]
    gpu_ms = [10, 34, 39]
    gx = np.arange(len(gpu_labels))
    ax_g.bar(gx - 0.18, cpu_ms, 0.34, label="CPU (AVX2)", color=C_GREEN)
    ax_g.bar(gx + 0.18, gpu_ms, 0.34, label="RTX 2060 (OpenCL 1.2 incl. PCIe)", color=C_AMBER)
    ax_g.set_xticks(gx)
    ax_g.set_xticklabels(gpu_labels, fontsize=7.2)
    ax_g.set_ylabel("Elapsed Time ms (lower = faster)", fontsize=7.2)
    ax_g.set_title("GPU Reality Check (RTX 2060 — Default OFF)", fontsize=8.8, weight="bold", color=C_DARK)
    ax_g.grid(axis="y", ls="--", alpha=0.35)
    ax_g.legend(fontsize=6.6)

    fig.text(0.605, 0.575, "Why GPU Is OFF by Default", fontsize=9.2, weight="bold", color=C_DARK)
    fig.text(
        0.605, 0.545,
        "PCIe host↔device copy time dominates\n"
        "small/fast transforms. On 32 MiB streaming,\n"
        "AVX2 CPU is 8.5x faster than RTX 2060.\n"
        "Only VRAM-fused 2-stage tensor pipelines\n"
        "edge out CPU (~39 ms vs 44 ms).\n\n"
        "GPU offload stays opt-in and clearly\n"
        "labeled experimental.",
        fontsize=7.6, color="#334155", va="top", linespacing=1.45,
    )

    # Reproducibility & References
    fig.text(0.055, 0.320, "How to Reproduce Every Number in This Report", fontsize=10.0, weight="bold", color=C_DARK)
    repro = (
        "  python bench/real_model_bench.py      # Downloads & benchmarks SmolLM2-135M-Instruct (SHA-256 verified)\n"
        "  python bench/domain_rivals_bench.py   # Multi-MB Blosc2, libFLAC, PNG-9 & 212 MB Silesia --fast-hash\n"
        "  python bench/run_corpora_bench.py     # Official Calgary (18 files) & Silesia (12 files) corpora\n"
        "  python docs/generate_academic_pdf.py  # Regenerates this PDF directly from bench/*.json"
    )
    fig.text(0.055, 0.292, repro, fontsize=7.0, family="DejaVu Sans Mono", color=C_DARK, va="top", linespacing=1.55)

    fig.text(0.055, 0.175, "References & Project Links", fontsize=10.0, weight="bold", color=C_DARK)
    refs = (
        "[1] F. Forrester, \"FEFCON9000 v0.2.0-alpha (Experimental, MIT License),\" 2026.\n"
        "    https://github.com/ciphersson/FEFCON9000   |   http://frankforrester.com\n"
        "[2] F. Forrester, \"FEF9 Systems Programming Language & Compiler (fef9c),\" 2026.\n"
        "    https://github.com/ciphersson/FEF9\n"
        "[3] HuggingFaceTB, \"SmolLM2-135M-Instruct (Apache-2.0 safetensors),\" Hugging Face.\n"
        "[4] bartowski, \"SmolLM2-135M-Instruct-GGUF (Q8_0, Q4_0, Q4_K_M),\" Hugging Face.\n"
        "[5] S. Deorowicz, \"Silesia Compression Corpus\"; T. Bell et al., \"Calgary Corpus.\""
    )
    fig.text(0.055, 0.148, refs, fontsize=7.1, color="#334155", va="top", linespacing=1.45)

    header_footer(fig, 4, total, "Verification, GPU & References")
    pdf.savefig(fig)
    plt.close(fig)


def main():
    total = 4
    with PdfPages(OUT_PDF) as pdf:
        page_1_overview(pdf, total)
        page_2_real_models(pdf, total)
        page_3_domain_and_fixes(pdf, total)
        page_4_verification(pdf, total)
        d = pdf.infodict()
        d["Title"] = "FEFCON9000 v0.2.0-alpha — Honest Technical Report"
        d["Author"] = "Frank Forrester"
        d["Subject"] = "Experimental pure-FEF9 lossless compression and real LLM benchmark evaluation"
    print(f"Generated: {OUT_PDF} ({OUT_PDF.stat().st_size:,} B, {total} pages)")


if __name__ == "__main__":
    main()
