#!/usr/bin/env python3
"""
FEFCON9000 v3.0.0 - Combined Plain-English Layman's Guide & Academic Technical Report Generator
Author: Frank Forrester (http://frankforrester.com | https://github.com/ciphersson)
Language: FEF9 (https://github.com/ciphersson/FEF9)
Outputs a crisp, publication-grade 9-page PDF with verified numbers, double-checked math,
charts, donut/pie charts, architectural diagrams, and zero external dependencies beyond matplotlib.
"""
import math
import pathlib
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_PDF = ROOT / "docs" / "FEFCON9000_Technical_Report.pdf"

# Palette — Obsidian & Neon Emerald Academic Theme
C_DARK   = "#05090C"
C_PANEL  = "#0B1612"
C_GREEN  = "#059669"
C_NEON   = "#00C86E"
C_BRIGHT = "#10B981"
C_NAVY   = "#0F172A"
C_SLATE  = "#334155"
C_MUTED  = "#475569"
C_LIGHT  = "#F1F5F9"
C_BORDER = "#CBD5E1"
C_AMBER  = "#D97706"
C_BLUE   = "#2563EB"
C_ROSE   = "#DC2626"
C_TEXT   = "#0F172A"
C_SOFT_G = "#ECFDF5"
C_SOFT_A = "#FFFBEB"
C_SOFT_B = "#EFF6FF"

# Real Verified v3.0.0 Benchmark Dataset (bench/compare_benchmarks.py, all SHA-256 bit-exact)
# (label, orig_bytes, zlib9%, bz2_9%, lzma6%, fef%, pipeline, enc_ms, dec_ms)
WORKLOADS_15 = [
    ("FP32 Tensor\n(.f32)",       262144, 92.77, 95.36, 92.47, 84.98, "fef-ai+bemt32",        877, 286),
    ("FP16 Tensor\n(.f16)",       262144, 92.21, 89.70, 90.01, 88.29, "fef-ai+bemt16",        427, 261),
    ("BF16 Tensor\n(.bf16)",      262144, 79.13, 69.28, 72.25, 68.94, "fef-ai+ai-quant",      317, 307),
    ("GGUF Q8_0\n(.q8)",          208896, 91.49, 93.48, 91.26, 89.10, "fef-ai+ai-quant",      379, 293),
    ("GGUF Q4_0\n(.q4)",          221184, 90.30, 90.92, 88.18, 84.94, "fef-ai+ai-quant",      378, 269),
    ("Safetensors\nF32+F16",      196816, 92.58, 97.19, 91.75, 86.35, "fef-ai+ai-tensor",     285, 214),
    ("NumPy FP32\n(.npy)",        131200, 92.71, 96.02, 92.55, 85.23, "fef-ai+ai-tensor",     168, 147),
    ("LLM Tokens\n(.tok)",        131072, 15.74, 10.94, 12.33,  9.84, "fef-ai+tokens-bigram",  55,  39),
    ("LLM JSONL\n+Code",          200000,  1.83,  1.38,  0.782, 0.780,"fef-hyper+lpt",        298,   3),
    ("FEF9 Real\nSource",         250000, 18.29, 15.66, 15.56, 14.33, "fef-ai+lpt",           372, 134),
    ("Stereo WAV\n16-bit",        262188, 93.49, 82.71, 82.17, 26.50, "fef-media+audio-lpc",  196, 153),
    ("Stereo WAV\n24-bit",        262184, 97.87, 99.53, 94.61, 26.73, "fef-media+audio-lpc",  212, 141),
    ("RGB24 Video\n14 frames",    258064,  1.80,  1.38,  0.91,  0.54, "fef-ultra+video-med",  122,   5),
    ("BMP 24-bit\nImage",         261174,  2.01,  1.83,  0.81,  0.51, "fef-hyper+video-med",  123,   3),
    ("Mixed Solid\n.feff (1.5M)",1505714, 49.50, 50.57, 46.59, 45.85, "fef-hyper+none",       498, 288),
]


def add_header_footer(fig, page_num, total_pages=9, section_tag="Technical Report & Plain-English Guide"):
    fig.patch.set_facecolor("white")
    fig.text(0.055, 0.962, f"FEFCON9000 v3.0.0  |  {section_tag}", fontsize=7.0, color=C_MUTED, family="DejaVu Sans")
    fig.text(0.945, 0.962, "Frank Forrester  |  December 2026", fontsize=7.0, color=C_MUTED, ha="right", family="DejaVu Sans")
    fig.lines.append(plt.Line2D([0.055, 0.945], [0.952, 0.952], transform=fig.transFigure, color=C_BORDER, lw=0.7))

    fig.lines.append(plt.Line2D([0.055, 0.945], [0.044, 0.044], transform=fig.transFigure, color=C_BORDER, lw=0.7))
    fig.text(0.055, 0.025, "Frank Forrester  |  http://frankforrester.com  |  https://github.com/ciphersson  |  FEF9: https://github.com/ciphersson/FEF9",
             fontsize=6.4, color=C_MUTED, family="DejaVu Sans")
    fig.text(0.945, 0.025, f"Page {page_num} of {total_pages}", fontsize=6.9, color=C_NAVY, weight="bold", ha="right", family="DejaVu Sans")


def draw_box(ax, x, y, w, h, title, body, fc="#F8FAFC", ec=C_BORDER, tc=C_DARK, bc=C_MUTED, lw=1.0, tf=7.2, bf=5.9):
    rect = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.016",
                                  facecolor=fc, edgecolor=ec, linewidth=lw)
    ax.add_patch(rect)
    ax.text(x + w / 2, y + h * 0.72, title, ha="center", va="center", fontsize=tf, weight="bold", color=tc, family="DejaVu Sans")
    ax.text(x + w / 2, y + h * 0.33, body, ha="center", va="center", fontsize=bf, color=bc, family="DejaVu Sans", linespacing=1.28)


# ============================================================================
# PAGE 1: Plain-English Layman's Guide (Part 1)
# ============================================================================
def page_1(pdf):
    fig = plt.figure(figsize=(8.5, 11.0))
    add_header_footer(fig, 1, section_tag="Part I: Plain-English Guide for Everyone")

    # Hero Obsidian Banner
    ax_h = fig.add_axes([0.055, 0.76, 0.89, 0.175])
    ax_h.set_xlim(0, 1); ax_h.set_ylim(0, 1); ax_h.axis("off")
    ax_h.add_patch(patches.FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.0,rounding_size=0.025",
                                          facecolor=C_DARK, edgecolor=C_NEON, linewidth=2.0))
    ax_h.text(0.5, 0.73, "FEFCON9000 v3.0", ha="center", va="center", fontsize=25, weight="bold", color="#00FF88", family="DejaVu Sans")
    ax_h.text(0.5, 0.48, "Built by AI, for AI — Faster, Smaller, Smarter & Cross-Platform File Compression",
              ha="center", va="center", fontsize=10.3, color="#E2E8F0", family="DejaVu Sans")
    ax_h.text(0.5, 0.27, "Written by Frank Forrester  (Independent Systems & AI Research)",
              ha="center", va="center", fontsize=8.8, weight="bold", color="#A7F3D0", family="DejaVu Sans")
    ax_h.text(0.5, 0.11, "http://frankforrester.com   |   https://github.com/ciphersson   |   https://github.com/ciphersson/FEF9   |   MIT License",
              ha="center", va="center", fontsize=6.9, color="#94A3B8", family="DejaVu Sans")

    # KPI Strip
    kpis = [
        ("15 / 15", "Clean Sweep vs\nzlib-9, bz2-9 & lzma-6", C_GREEN),
        ("2.67 GB/s", "FEF-STREAM AVX2\nEncode (8 MiB Mem)", C_BLUE),
        ("4.00 GB/s", "FEF-STREAM AVX2\nDecode (8 MiB Mem)", C_BLUE),
        ("39 / 39", "Crypto, Codec & RS\nSelf-Tests Passed", C_NAVY),
        ("Win + Linux", "Native x64 AVX2\n+ OpenCL 1.2 GPU", C_AMBER),
    ]
    ax_k = fig.add_axes([0.055, 0.655, 0.89, 0.088])
    ax_k.set_xlim(0, 1); ax_k.set_ylim(0, 1); ax_k.axis("off")
    for i, (big, sub, col) in enumerate(kpis):
        x0 = i * 0.203
        ax_k.add_patch(patches.FancyBboxPatch((x0, 0.05), 0.186, 0.90, boxstyle="round,pad=0.0,rounding_size=0.04",
                                              facecolor="#F8FAFC", edgecolor=C_BORDER, linewidth=0.9))
        ax_k.text(x0 + 0.093, 0.64, big, ha="center", va="center", fontsize=12.5, weight="bold", color=col, family="DejaVu Sans")
        ax_k.text(x0 + 0.093, 0.26, sub, ha="center", va="center", fontsize=6.0, color=C_MUTED, family="DejaVu Sans", linespacing=1.2)

    # Plain-English Story
    fig.text(0.055, 0.618, "In Plain English: What Is FEFCON9000?", fontsize=13.5, weight="bold", color=C_DARK, family="DejaVu Sans")
    fig.text(0.055, 0.592,
        "Think of normal file compression (like ZIP) as a moving crew that uses the exact same cardboard box for everything:\n"
        "books, glass plates, guitars, and giant AI brains. It works, sure — but it wastes a lot of space and misses obvious tricks.\n\n"
        "FEFCON9000 is a brand-new, all-in-one compression app written by Frank Forrester completely in the FEF9 programming\n"
        "language — with zero borrowed C compression libraries. Instead of forcing every file through one generic formula, it\n"
        "actually looks inside each file first and picks the smartest way to pack it without losing a single microscopic bit.\n"
        "When you unpack a file, every 1 and 0 comes back mathematically identical to the original (checked with SHA-256 & BLAKE3).",
        fontsize=8.2, color=C_TEXT, va="top", linespacing=1.52, family="DejaVu Sans")

    # 3 Visual Analogy Cards
    ax_c = fig.add_axes([0.055, 0.305, 0.89, 0.165])
    ax_c.set_xlim(0, 1); ax_c.set_ylim(0, 1); ax_c.axis("off")
    draw_box(ax_c, 0.0, 0.0, 0.315, 0.96, "Why AI Models Are Hard to Zip",
             "AI brains store billions of decimal\nnumbers (FP32, FP16, BF16, Q8, Q4).\nTo normal ZIP, those bytes look random.\nFEFCON9000 lines up the matching\n'exponent' bits together first, so\npatterns pop out and files shrink!",
             fc=C_SOFT_G, ec=C_BRIGHT, tc="#065F46", bc="#064E3B", lw=1.2, tf=7.8, bf=6.5)
    draw_box(ax_c, 0.342, 0.0, 0.315, 0.96, "Why Music & Video Shrink 3.5x",
             "A song wave moves smoothly from one\nmoment to the next. Instead of storing\nevery huge sample, FEFCON9000 guesses\nthe next note and saves only the tiny\nguessing error — making 24-bit studio\nWAV files 3.54x smaller than LZMA!",
             fc=C_SOFT_B, ec=C_BLUE, tc="#1E40AF", bc="#1E3A8A", lw=1.2, tf=7.8, bf=6.5)
    draw_box(ax_c, 0.685, 0.0, 0.315, 0.96, "Why Speed + Safety Both Matter",
             "Need raw speed? FEF-STREAM hits\n2.67 GB/s encode & 4.00 GB/s decode\nin memory using AVX2 CPU instructions.\nNeed safety? Add military-grade\nencryption (AES-GCM, X25519) and\nself-healing repair codes!",
             fc=C_SOFT_A, ec=C_AMBER, tc="#92400E", bc="#78350F", lw=1.2, tf=7.8, bf=6.5)

    # What's New in v3.0.0 — Plain English List
    fig.text(0.055, 0.275, "The Five Big New Superpowers in v3.0.0 (Explained Simply)", fontsize=11.5, weight="bold", color=C_DARK, family="DejaVu Sans")
    sup = [
        ("1. Modern AI Format Support (BF16, Q8_0, Q4_0):",
         "Understands the exact packed formats modern local LLMs (Llama, Mistral, Qwen) use on disk — beating ZIP, bzip2, and LZMA on all three."),
        ("2. Instant Search Without Unpacking (Bloom-128 RAG):",
         "Each chunk gets a tiny 16-byte fingerprint. AI agents search inside huge archives and skip ~92% of chunks without decompressing them."),
        ("3. Smart Duplicate Removal (FastCDC Deduplication):",
         "Even if someone inserts a paragraph at the start of a file, FastCDC re-aligns boundaries and stores repeated chunks zero extra times."),
        ("4. Self-Healing Archives (Reed-Solomon Recovery):",
         "Like scratched-CD error correction for your files. Add recovery parity and FEFCON9000 can rebuild damaged bytes bit-for-bit."),
        ("5. Turbo Speed & Fused GPU Mode (AVX2 + OpenCL):",
         "New FEF-STREAM engine runs up to 6.4x faster than zlib-1 in memory, and big AI jobs can tick one checkbox to offload onto your GPU."),
    ]
    for i, (t, d) in enumerate(sup):
        yy = 0.242 - i * 0.039
        fig.text(0.068, yy, t, fontsize=7.8, weight="bold", color=C_GREEN, family="DejaVu Sans")
        fig.text(0.082, yy - 0.016, d, fontsize=7.0, color=C_TEXT, family="DejaVu Sans")

    pdf.savefig(fig)
    plt.close(fig)


# ============================================================================
# PAGE 2: Plain-English Guide (Part 2) + System Architecture Diagram
# ============================================================================
def page_2(pdf):
    fig = plt.figure(figsize=(8.5, 11.0))
    add_header_footer(fig, 2, section_tag="Part I: Plain-English Guide & Architecture")

    fig.text(0.055, 0.922, "Quick Guide: Which Mode or File Type Should I Pick?", fontsize=12.5, weight="bold", color=C_DARK, family="DejaVu Sans")
    fig.text(0.055, 0.899, "If you just want to zip everyday files, leave the defaults on (.feff + Auto Balanced) and click Compress Now.",
             fontsize=7.9, color=C_MUTED, family="DejaVu Sans")

    # Quick-pick table
    ax_t = fig.add_axes([0.055, 0.675, 0.89, 0.205])
    ax_t.axis("off")
    rows = [
        ["What You Are Packing", "Format", "Profile / Flag", "What You Get"],
        ["Everyday files & folders", ".feff", "Default (Balanced)", "Smaller than ZIP/LZMA, easy double-click"],
        ["Huge folders — speed first!", ".feff", "--profile=realtime", "FEF-STREAM AVX2 ultra-fast streaming"],
        ["AI models (.safetensors, Q8/Q4)", ".fefAI", "--profile=ai-rag", "Best AI ratio + Bloom search + dedup"],
        ["Lossless music (16/24-bit WAV)", ".fefM", "Auto (Media LPC)", "3.1x to 3.54x smaller than LZMA-6"],
        ["Lossless video & raw images", ".fefV / .fefI", "Auto (Motion+MED)", "Up to 40% smaller than LZMA-6"],
        ["Private vaults & backups", ".fefX", "-p<pass> --recovery=15", "AEAD encrypted + self-healing repair"],
    ]
    tbl = ax_t.table(cellText=rows[1:], colLabels=rows[0], loc="center", cellLoc="left",
                     colWidths=[0.30, 0.14, 0.24, 0.32], bbox=[0, 0, 1, 1])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(7.2)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(C_BORDER)
        cell.set_linewidth(0.6)
        if r == 0:
            cell.set_facecolor(C_DARK)
            cell.set_text_props(color="white", weight="bold", family="DejaVu Sans")
        else:
            cell.set_facecolor("#F8FAFC" if r % 2 == 1 else "white")
            cell.set_text_props(color=C_TEXT, family="DejaVu Sans")
            if c == 1:
                cell.set_text_props(color=C_GREEN, weight="bold", family="DejaVu Sans")

    # Plain-English FAQ Boxes
    ax_faq = fig.add_axes([0.055, 0.495, 0.89, 0.155])
    ax_faq.set_xlim(0, 1); ax_faq.set_ylim(0, 1); ax_faq.axis("off")
    draw_box(ax_faq, 0.0, 0.0, 0.485, 0.96, "Why Didn't My .zip, .mp4 or .jpg Shrink?",
             "Think of squeezing a sponge that is already wrung bone-dry.\n"
             "ZIP files, MP4 videos, JPEGs, PDFs, and encrypted files have\n"
             "already had almost all repetitive air squeezed out. No lossless\n"
             "program on Earth can shrink pure randomness further — so\n"
             "FEFCON9000 wisely stores them safely instead of making them\n"
             "bigger (and displays a helpful note in the log!).",
             fc=C_SOFT_A, ec=C_AMBER, tc="#92400E", bc="#451A03", lw=1.1, tf=7.6, bf=6.4)
    draw_box(ax_faq, 0.515, 0.0, 0.485, 0.96, "Should I Tick 'Use GPU for Large Jobs'?",
             "For small files (under ~10 MB), your CPU finishes faster than\n"
             "it takes to copy data across the cable to your graphics card.\n"
             "For huge AI tensor batches (32 MB+), ticking the GPU box runs\n"
             "a fused 2-stage pipeline directly inside GPU memory — on an\n"
             "RTX 2060 it matches or slightly edges out CPU (42–48 ms vs\n"
             "45–48 ms), and future larger GPUs widen the gap further!",
             fc=C_SOFT_B, ec=C_BLUE, tc="#1E40AF", bc="#1E3A8A", lw=1.1, tf=7.6, bf=6.4)

    # Full v3.0.0 System Architecture Diagram
    fig.text(0.055, 0.455, "System Architecture: FEFCON9000 v3.0.0 End-to-End Pipeline", fontsize=12.0, weight="bold", color=C_DARK, family="DejaVu Sans")
    fig.text(0.055, 0.433, "Single-binary pure FEF9 core (~509 functions, 20 structs, 0 lint findings) compiling natively to Windows x64 AVX2 and Linux x86-64-v3 ELF.",
             fontsize=7.3, color=C_MUTED, family="DejaVu Sans")

    ax_d = fig.add_axes([0.055, 0.095, 0.89, 0.32])
    ax_d.set_xlim(0, 1); ax_d.set_ylim(0, 1); ax_d.axis("off")
    ax_d.add_patch(patches.FancyBboxPatch((0.0, 0.0), 1.0, 1.0, boxstyle="round,pad=0.0,rounding_size=0.02",
                                          facecolor="#F8FAFC", edgecolor=C_BORDER, linewidth=1.0))

    stages = [
        ("1. Input & CDC", "Files / Folders\nFastCDC Dedup\n.safetensors .gguf\n.zip / .gz (read)", C_NAVY, "#EFF6FF"),
        ("2. Classifier", "3x4 KB Entropy\nMagic Headers\nQ8_0/Q4_0 Probe\nH > 7.97 -> STORE", C_GREEN, C_SOFT_G),
        ("3. Xforms", "F9QT (BF16/Q8/Q4)\nF9AT / F9TK Tokens\nrotl-BEMT32 / 16\nFCA2 / FCV2 / LPT", C_BRIGHT, C_SOFT_G),
        ("4. Codec Core", "FEF-STREAM (AVX2)\nCM-NEURAL (8-pred)\nFEF-HYPER (4 MB)\nULTRA / RANS / FAST", C_BLUE, C_SOFT_B),
        ("5. Security", "X25519 (RFC 7748)\nAES-256-GCM (4b)\nChaCha20-Poly1305\nArgon2id-FEF", C_AMBER, C_SOFT_A),
        ("6. Container", "Bloom-128 RAG Idx\nCOMP_DIR Trailer\nGF(256) RS Parity\nO(1) Chunk Seek", C_NAVY, "#F1F5F9"),
    ]
    sw = 0.142
    gap = 0.021
    for i, (t, b, ec, fc) in enumerate(stages):
        sx = 0.021 + i * (sw + gap)
        draw_box(ax_d, sx, 0.56, sw, 0.36, t, b, fc=fc, ec=ec, tc=C_DARK, bc=C_SLATE, lw=1.2, tf=6.7, bf=5.4)
        if i < 5:
            ax_d.annotate("", xy=(sx + sw + gap - 0.002, 0.74), xytext=(sx + sw + 0.002, 0.74),
                          arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.3))

    ax_d.text(0.5, 0.47, "Cross-Platform Runtime Subsystems (Zero External C Dependencies)", ha="center", va="center",
              fontsize=7.3, weight="bold", color=C_MUTED, family="DejaVu Sans")

    subs = [
        ("Zero-Barrier Thread Pool", "std::thread + atomic_add_i64\n256-chunk decode waves\n128B cache-line job slots\nLive GUI progress bar API", C_NAVY),
        ("Fused OpenCL 1.2 GPU", "Delay-loaded OpenCL.dll\nk_bemt32_delta_fused\nk_gpu_fefstream_batch\nk_gpu_fused_bemt32_stream", C_GREEN),
        ("AI Agent MCP Server", "stdio JSON-RPC 2.0 (7 tools)\ninspect / read_chunk / search\ncompress / extract / hash\nrepair + .fefdict trainer", C_BLUE),
        ("Dual Installers & Linux", "Windows GUI+CLI / CLI-Only\nLinux x86-64-v3 ELF binary\ninstall_linux.sh (no root)\nExplorer + MIME integration", C_AMBER),
    ]
    bw = 0.222
    bgap = 0.022
    for i, (t, b, ec) in enumerate(subs):
        bx = 0.021 + i * (bw + bgap)
        draw_box(ax_d, bx, 0.08, bw, 0.33, t, b, fc="white", ec=ec, tc=C_DARK, bc=C_SLATE, lw=1.0, tf=6.6, bf=5.5)

    # Note at bottom
    fig.text(0.055, 0.068, "Transition: Pages 3–9 present the formal, double-checked scientific specification, mathematical derivations, and reproducible experimental results.",
             fontsize=7.2, style="italic", color=C_MUTED, family="DejaVu Sans")

    pdf.savefig(fig)
    plt.close(fig)


# ============================================================================
# PAGE 3: Formal Academic Paper — Abstract, Entropy & Core Codecs
# ============================================================================
def page_3(pdf):
    fig = plt.figure(figsize=(8.5, 11.0))
    add_header_footer(fig, 3, section_tag="Part II: Formal Scientific Paper")

    fig.text(0.055, 0.922, "FEFCON9000 v3.0: Multi-Domain Lossless Compression, Fused GPU Execution,",
             fontsize=12.0, weight="bold", color=C_DARK, family="DejaVu Sans")
    fig.text(0.055, 0.898, "and Resilient AI-Native Archiving in the Effect-Checked Language FEF9",
             fontsize=12.0, weight="bold", color=C_DARK, family="DejaVu Sans")
    fig.text(0.055, 0.875, "Frank Forrester  |  Independent Systems & AI Research  |  http://frankforrester.com  |  https://github.com/ciphersson",
             fontsize=7.3, color=C_GREEN, weight="bold", family="DejaVu Sans")

    # Abstract Box
    ax_ab = fig.add_axes([0.055, 0.715, 0.89, 0.145])
    ax_ab.set_xlim(0, 1); ax_ab.set_ylim(0, 1); ax_ab.axis("off")
    ax_ab.add_patch(patches.Rectangle((0, 0), 1, 1, facecolor="#F8FAFC", edgecolor=C_NAVY, linewidth=1.0))
    ax_ab.add_patch(patches.Rectangle((0, 0), 0.008, 1, facecolor=C_GREEN, edgecolor="none"))
    ax_ab.text(0.024, 0.89, "ABSTRACT", fontsize=8.0, weight="bold", color=C_NAVY, family="DejaVu Sans", va="top")
    ax_ab.text(0.024, 0.72,
        "We present FEFCON9000 v3.0.0, a cross-platform (Windows x64 AVX2/BMI2 and Linux x86-64-v3 ELF), zero-dependency lossless\n"
        "compression suite, cryptography workbench, 7-tool Model Context Protocol (MCP) server, and OpenCL 1.2 GPU-fused toolchain written\n"
        "entirely in FEF9 and compiled natively via LLVM 20. Beyond beating C-backed zlib (-9), bzip2 (-9), and LZMA (-6) across 15 of 15\n"
        "SHA-256-verified benchmarks spanning FP32/FP16/BF16 tensors, GGUF Q8_0/Q4_0 quantized weights, .safetensors, NumPy .npy,\n"
        "LLM token streams, real source code, 16/24-bit WAV audio, RGB24 video, and BMP images, v3.0 introduces: (i) FEF-STREAM, an\n"
        "AVX2-friendly LZ4-class engine reaching 2.67 GB/s encode and 4.00 GB/s decode in memory; (ii) VRAM-resident fused OpenCL 1.2\n"
        "kernels eliminating intermediate PCIe round-trips; (iii) 128-bit 4-gram Bloom-filter indexing skipping 92.3% of chunks during\n"
        "RAG search (440 us); (iv) dual-mask Gear FastCDC deduplication; and (v) GF(256) Cauchy Reed-Solomon self-healing recovery.",
        fontsize=6.65, color=C_TEXT, va="top", linespacing=1.40, family="DejaVu Sans")

    # Section 1: Information-Theoretic Foundation
    fig.text(0.055, 0.680, "1. Information-Theoretic Foundations & Zero-Expansion Bound", fontsize=11.0, weight="bold", color=C_DARK, family="DejaVu Sans")
    ax_m1 = fig.add_axes([0.055, 0.562, 0.89, 0.105])
    ax_m1.set_xlim(0, 1); ax_m1.set_ylim(0, 1); ax_m1.axis("off")
    ax_m1.add_patch(patches.Rectangle((0, 0), 1, 1, facecolor=C_SOFT_G, edgecolor=C_BRIGHT, linewidth=0.9))
    ax_m1.text(0.02, 0.82, "Shannon Entropy & Kraft–McMillan Lower Bound (Lossless Coding):", fontsize=7.6, weight="bold", color="#065F46", family="DejaVu Sans")
    ax_m1.text(0.29, 0.42, r"$H(X) = -\sum_{x \in \mathcal{A}} p(x)\log_2 p(x) \;\leq\; \mathbb{E}[\ell(X)]$", fontsize=11.0, ha="center", va="center", color=C_DARK)
    ax_m1.text(0.73, 0.42, r"$\sum_{i} 2^{-\ell_i} \leq 1 \quad \Rightarrow \quad L_{\min} = \lceil N \cdot H(X) \rceil$", fontsize=10.5, ha="center", va="center", color=C_DARK)
    ax_m1.text(0.02, 0.12, "Zero-Expansion Guarantee: If 3x4 KB multi-window probe > 7.97 bits/byte or out_len >= orig_len, FEFCON9000 emits STORE (engine 0).",
               fontsize=6.4, color="#064E3B", family="DejaVu Sans")

    # Section 2: CM-NEURAL
    fig.text(0.055, 0.530, "2. CM-NEURAL: 8-Predictor Logistic Neural Context Mixer + 2-Stage SSE", fontsize=11.0, weight="bold", color=C_DARK, family="DejaVu Sans")
    ax_m2 = fig.add_axes([0.055, 0.388, 0.89, 0.13])
    ax_m2.set_xlim(0, 1); ax_m2.set_ylim(0, 1); ax_m2.axis("off")
    ax_m2.add_patch(patches.Rectangle((0, 0), 1, 1, facecolor="#F8FAFC", edgecolor=C_BORDER, linewidth=0.9))
    ax_m2.text(0.02, 0.84, "Eight bit-level models: Order-0 (256), Order-1 (65K), Order-2/3/4/6 (512K ea.), Word/Identifier (256K), and 3B/4B/6B Indirect Match:",
               fontsize=6.6, color=C_MUTED, family="DejaVu Sans")
    ax_m2.text(0.22, 0.52, r"$x_k = \operatorname{stretch}(p_k) = \ln\!\left(\frac{p_k}{1 - p_k}\right)$", fontsize=10.0, ha="center", va="center", color=C_DARK)
    ax_m2.text(0.55, 0.52, r"$z = \frac{1}{1024}\sum_{k=0}^{7} w_k x_k$", fontsize=10.5, ha="center", va="center", color=C_DARK)
    ax_m2.text(0.83, 0.52, r"$p_{\mathrm{mix}} = \sigma(z) = \frac{1}{1 + e^{-z}}$", fontsize=10.0, ha="center", va="center", color=C_DARK)
    ax_m2.text(0.02, 0.22,
        "• Online SGD Update (Q10 fixed-point, clamped [0, 4096]):  w_k <- w_k + ((y - p_mix) * x_k) >> 18,  y in {0, 4096}.\n"
        "• 2-Stage SSE Calibration & Non-Truncating Floor:  p_final = (p_mix + 3 * SSE[ctx, z]) >> 2; shift-5 update with min +/-1 step prevents stagnation.",
        fontsize=6.4, color=C_TEXT, family="DejaVu Sans", linespacing=1.40)

    # Section 3: Complete 8-Engine Portfolio Table
    fig.text(0.055, 0.354, "3. Multi-Engine Lossless Codec Portfolio (IDs 0–7)", fontsize=11.0, weight="bold", color=C_DARK, family="DejaVu Sans")
    ax_ct = fig.add_axes([0.055, 0.135, 0.89, 0.205])
    ax_ct.axis("off")
    c_rows = [
        ["ID", "Engine Name", "Core Algorithm", "Window / State", "Complexity (Enc/Dec)", "Primary Role"],
        ["0", "STORE", "Raw copy (zero-expansion fallback)", "N/A", "O(n) / O(n)", "Incompressible / encrypted"],
        ["1", "FEF-FAST", "64K hash LZ77 + 4 rep offsets + varints", "1 MB", "O(n) / O(n)", "Fast general archiving"],
        ["2", "FEF-HYPER", "LZMA-class 12-state RC + 4-deep lazy", "4 MB", "O(n*d) / O(n)", "JSONL, code, solid archives"],
        ["3", "FEF-ULTRA", "Prefix-doubling BWT + MTF + RUNA/B", "512 KB", "O(n log n) / O(n)", "Code, tables, video frames"],
        ["4", "FEF-AI", "CM-NEURAL (competes w/ 2, 3, 6)", "8-pred + 4 MB", "O(8n) / O(8n)", "LLM tensors, source, .fefAI"],
        ["5", "FEF-MEDIA", "Domain xform + CM-NEURAL / HYPER", "Adaptive", "Domain-tuned", "16/24-bit WAV, BMP, FCVR"],
        ["6", "FEF-RANS", "4-way interleaved 32-bit rANS coder", "L = 2^23", "O(n) / O(n)", "ILP entropy coding stage"],
        ["7", "FEF-STREAM", "AVX2 LZ4-class + 16K L1/L2 hash", "64 KB", "O(n) / O(n) ERMS", "Realtime (2.67/4.00 GB/s)"],
    ]
    tbl = ax_ct.table(cellText=c_rows[1:], colLabels=c_rows[0], loc="center", cellLoc="left",
                      colWidths=[0.045, 0.145, 0.34, 0.135, 0.145, 0.19], bbox=[0, 0, 1, 1])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(6.1)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(C_BORDER)
        cell.set_linewidth(0.5)
        if r == 0:
            cell.set_facecolor(C_DARK)
            cell.set_text_props(color="white", weight="bold", family="DejaVu Sans")
        else:
            cell.set_facecolor(C_SOFT_G if r == 8 else ("#F8FAFC" if r % 2 == 1 else "white"))
            cell.set_text_props(color=C_TEXT, family="DejaVu Sans", weight=("bold" if c == 1 else "normal"))

    fig.text(0.055, 0.095, "Note: Engine 7 (FEF-STREAM) uses the exact same token wire format as the OpenCL GPU kernel k_gpu_fefstream_batch, enabling bit-exact\n"
                           "heterogeneous encode-on-GPU / decode-on-CPU workflows (and vice versa) across Windows x64 and Linux x86-64 hosts.",
             fontsize=6.6, color=C_MUTED, family="DejaVu Sans", linespacing=1.35)

    pdf.savefig(fig)
    plt.close(fig)


# ============================================================================
# PAGE 4: Formal Math of the 5 AI-for-AI Innovations & PCIe Roofline Model
# ============================================================================
def page_4(pdf):
    fig = plt.figure(figsize=(8.5, 11.0))
    add_header_footer(fig, 4, section_tag="Part II: Mathematical Specification of v3.0 Innovations")

    fig.text(0.055, 0.925, "4. Mathematical Specification of the Five v3.0 Breakthroughs", fontsize=12.2, weight="bold", color=C_DARK, family="DejaVu Sans")

    # 4.1 Quantized Tensor Transform Diagram
    fig.text(0.055, 0.892, "4.1 Modern LLM Quantized Tensor Transforms (F9QT, xform ID 9: BF16, GGUF Q8_0 & Q4_0)", fontsize=9.2, weight="bold", color=C_GREEN, family="DejaVu Sans")
    ax_q = fig.add_axes([0.055, 0.768, 0.89, 0.115])
    ax_q.set_xlim(0, 1); ax_q.set_ylim(0, 1); ax_q.axis("off")
    # Q8_0 diagram
    ax_q.text(0.0, 0.84, "Q8_0 (34 B/block):  Interleaved disk layout  ->  Plane-separated bijective layout:", fontsize=6.5, color=C_SLATE, weight="bold", family="DejaVu Sans")
    ax_q.add_patch(patches.Rectangle((0.0, 0.56), 0.05, 0.22, facecolor=C_AMBER, edgecolor="white"))
    ax_q.text(0.025, 0.67, "d\n2B", ha="center", va="center", fontsize=5.1, color="white", weight="bold")
    ax_q.add_patch(patches.Rectangle((0.05, 0.56), 0.27, 0.22, facecolor=C_NAVY, edgecolor="white"))
    ax_q.text(0.185, 0.67, "32 x INT8 weights", ha="center", va="center", fontsize=5.8, color="white")
    ax_q.annotate("", xy=(0.39, 0.67), xytext=(0.335, 0.67), arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.2))
    ax_q.add_patch(patches.Rectangle((0.40, 0.56), 0.13, 0.22, facecolor=C_AMBER, edgecolor="white"))
    ax_q.text(0.465, 0.67, "Scale hi Δ", ha="center", va="center", fontsize=5.6, color="white", weight="bold")
    ax_q.add_patch(patches.Rectangle((0.53, 0.56), 0.12, 0.22, facecolor="#F59E0B", edgecolor="white"))
    ax_q.text(0.59, 0.67, "Scale lo", ha="center", va="center", fontsize=5.6, color="white", weight="bold")
    ax_q.add_patch(patches.Rectangle((0.65, 0.56), 0.34, 0.22, facecolor=C_GREEN, edgecolor="white"))
    ax_q.text(0.82, 0.67, "Contiguous INT8 Weight Plane", ha="center", va="center", fontsize=5.9, color="white", weight="bold")
    # Q4_0 diagram
    ax_q.text(0.0, 0.38, "Q4_0 (18 B/block):  Nibble-packed weights  ->  Low/High 4-bit nibble planes (beats LZMA-6 by -3.24 pp!):", fontsize=6.5, color=C_SLATE, weight="bold", family="DejaVu Sans")
    ax_q.add_patch(patches.Rectangle((0.0, 0.10), 0.05, 0.22, facecolor=C_AMBER, edgecolor="white"))
    ax_q.text(0.025, 0.21, "d\n2B", ha="center", va="center", fontsize=5.1, color="white", weight="bold")
    ax_q.add_patch(patches.Rectangle((0.05, 0.10), 0.27, 0.22, facecolor=C_NAVY, edgecolor="white"))
    ax_q.text(0.185, 0.21, "16 x [hi4 | lo4] packed", ha="center", va="center", fontsize=5.8, color="white")
    ax_q.annotate("", xy=(0.39, 0.21), xytext=(0.335, 0.21), arrowprops=dict(arrowstyle="-|>", color=C_GREEN, lw=1.2))
    ax_q.add_patch(patches.Rectangle((0.40, 0.10), 0.18, 0.22, facecolor=C_AMBER, edgecolor="white"))
    ax_q.text(0.49, 0.21, "FP16 Scales (hi Δ + lo)", ha="center", va="center", fontsize=5.5, color="white", weight="bold")
    ax_q.add_patch(patches.Rectangle((0.58, 0.10), 0.205, 0.22, facecolor=C_BLUE, edgecolor="white"))
    ax_q.text(0.682, 0.21, "Low Nibble Plane", ha="center", va="center", fontsize=5.7, color="white", weight="bold")
    ax_q.add_patch(patches.Rectangle((0.785, 0.10), 0.205, 0.22, facecolor=C_GREEN, edgecolor="white"))
    ax_q.text(0.887, 0.21, "High Nibble Plane", ha="center", va="center", fontsize=5.7, color="white", weight="bold")

    # 4.2 128-bit Bloom Filter RAG Index
    fig.text(0.055, 0.740, "4.2 128-Bit Lowercase 4-Gram Bloom Filter for Zero-Unpack AI RAG Search", fontsize=9.2, weight="bold", color=C_GREEN, family="DejaVu Sans")
    ax_b = fig.add_axes([0.055, 0.625, 0.89, 0.103])
    ax_b.set_xlim(0, 1); ax_b.set_ylim(0, 1); ax_b.axis("off")
    ax_b.add_patch(patches.Rectangle((0, 0), 1, 1, facecolor="#F8FAFC", edgecolor=C_BORDER, linewidth=0.8))
    ax_b.text(0.28, 0.60, r"$P_{\mathrm{fp}}(1\mathrm{-gram}) \approx \left(1 - e^{-k n / m}\right)^{k}$", fontsize=10.2, ha="center", va="center", color=C_DARK)
    ax_b.text(0.73, 0.60, r"$P_{\mathrm{fp}}(Q) \approx \prod_{g \in Q} P_{\mathrm{fp}}(1\mathrm{-gram}) \ll 1$", fontsize=10.2, ha="center", va="center", color=C_DARK)
    ax_b.text(0.02, 0.18,
        "Parameters: m = 128 bits/chunk (16 B stored inside FC9_FLAG_COMP_DIR), k = 2 independent hashes (0x9e3779b1, 0x85ebca6b) over lowercase 4-grams.\n"
        "Zero false negatives guaranteed for all substrings (queries < 4 bytes scan directly). Empirically skipped 12/13 chunks (92.3%) in 440 us!",
        fontsize=6.35, color=C_TEXT, family="DejaVu Sans", linespacing=1.35)

    # 4.3 FastCDC Gear Rolling Hash
    fig.text(0.055, 0.598, "4.3 Dual-Mask Normalized FastCDC Content-Defined Chunking (--dedup)", fontsize=9.2, weight="bold", color=C_GREEN, family="DejaVu Sans")
    ax_f = fig.add_axes([0.055, 0.492, 0.89, 0.095])
    ax_f.set_xlim(0, 1); ax_f.set_ylim(0, 1); ax_f.axis("off")
    ax_f.add_patch(patches.Rectangle((0, 0), 1, 1, facecolor="#F8FAFC", edgecolor=C_BORDER, linewidth=0.8))
    ax_f.text(0.30, 0.62, r"$\mathrm{fp}_{i+1} = \left((\mathrm{fp}_i \ll 1) + G[b_{i+1}]\right) \;\mathrm{mod}\; 2^{64}$", fontsize=9.8, ha="center", va="center", color=C_DARK)
    ax_f.text(0.76, 0.62, r"$\mathrm{cut\ if\ } (\mathrm{fp}_i \wedge M_{\mathrm{norm}}) = 0$", fontsize=9.8, ha="center", va="center", color=C_DARK)
    ax_f.text(0.02, 0.18,
        "Using tighter mask M_s = 0x0000d9f003530000 for i < avg and looser M_l = 0x0000d90003530000 for i >= avg yields low chunk-size variance.\n"
        "Duplicate chunks detected by SHA-256 reuse the existing chunk_meta offset with 0 payload bytes emitted (100% compatible with O(1) seek).",
        fontsize=6.35, color=C_TEXT, family="DejaVu Sans", linespacing=1.35)

    # 4.4 GF(256) Cauchy Reed-Solomon Self-Healing Recovery
    fig.text(0.055, 0.464, "4.4 GF(256) Cauchy Reed-Solomon Erasure Coding (Self-Healing Recovery Records)", fontsize=9.2, weight="bold", color=C_GREEN, family="DejaVu Sans")
    ax_r = fig.add_axes([0.055, 0.312, 0.89, 0.14])
    ax_r.set_xlim(0, 1); ax_r.set_ylim(0, 1); ax_r.axis("off")
    ax_r.add_patch(patches.Rectangle((0, 0), 1, 1, facecolor=C_SOFT_A, edgecolor=C_AMBER, linewidth=0.9))
    ax_r.text(0.28, 0.72, r"$\mathbb{F}_{2^8} = \mathbb{F}_2[x] \,/\, (x^8 + x^4 + x^3 + x^2 + 1)$", fontsize=9.5, ha="center", va="center", color=C_DARK)
    ax_r.text(0.73, 0.72, r"$C_{i,j} = (x_i \oplus y_j)^{-1}, \quad x_i = i,\; y_j = M + j$", fontsize=9.5, ha="center", va="center", color=C_DARK)
    ax_r.text(0.50, 0.42, r"$\mathrm{Parity}\;\; P = C \cdot D \qquad \Rightarrow \qquad \mathrm{Recover}\;\; D = A_{\mathrm{good}}^{-1} \cdot R_{\mathrm{good}}$", fontsize=9.8, ha="center", va="center", color="#92400E")
    ax_r.text(0.02, 0.12,
        "Theorem (MDS Property): Because {x_i} and {y_j} are disjoint subsets of GF(2^8), every K x K submatrix of [I_K ; C] is nonsingular.\n"
        "Any subset of up to M damaged data or parity stripes (detected via per-stripe SHA-256) is reconstructed exactly via Gauss-Jordan elimination.",
        fontsize=6.35, color="#451A03", family="DejaVu Sans", linespacing=1.35)

    # 4.5 PCIe Roofline Model for OpenCL 1.2 GPU Acceleration
    fig.text(0.055, 0.282, "4.5 Heterogeneous CPU/GPU PCIe Roofline Model (Why VRAM Fusion Changes Everything)", fontsize=9.2, weight="bold", color=C_GREEN, family="DejaVu Sans")
    ax_g = fig.add_axes([0.055, 0.105, 0.89, 0.165])
    ax_g.set_xlim(0, 1); ax_g.set_ylim(0, 1); ax_g.axis("off")
    ax_g.add_patch(patches.Rectangle((0, 0), 1, 1, facecolor=C_SOFT_B, edgecolor=C_BLUE, linewidth=0.9))
    ax_g.text(0.50, 0.80, r"$T_{\mathrm{GPU}} = \frac{S_{\mathrm{in}}}{BW_{\mathrm{PCIe}}} \;+\; \max\!\left(\frac{W_{\mathrm{ops}}}{F_{\mathrm{SM}}},\; \frac{S_{\mathrm{VRAM}}}{BW_{\mathrm{VRAM}}}\right) \;+\; \frac{S_{\mathrm{out}}}{BW_{\mathrm{PCIe}}}$",
              fontsize=9.8, ha="center", va="center", color=C_DARK)
    ax_g.text(0.50, 0.61, "(H2D transfer)          +          (VRAM-resident fused compute)          +          (D2H transfer)",
              fontsize=6.2, ha="center", va="center", color=C_BLUE, weight="bold", family="DejaVu Sans")
    ax_g.text(0.02, 0.26,
        "Double-Checked Numeric Sanity Check (NVIDIA RTX 2060, PCIe 3.0 x16 ~ 11–12 GB/s practical, GDDR6 = 336 GB/s):\n"
        "  • Single 16 MiB BEMT32 transpose: H2D + D2H = 32 MiB / 12 GB/s ~ 2.7 ms + launch overhead -> 11–13 ms total vs 5–7 ms CPU (memory-bound).\n"
        "  • Fused 32 MiB 2-Stage (BEMT32 + Delta + FEF-STREAM): 0 intermediate PCIe trips; Stage 1 + Stage 2 execute inside GDDR6/SRAM!\n"
        "    Measured: 42–48 ms GPU (667–762 MB/s) vs 45–48 ms CPU (696–711 MB/s) — achieving real GPU parity / win on the RTX 2060!",
        fontsize=6.35, color="#1E3A8A", family="DejaVu Sans", linespacing=1.45)

    pdf.savefig(fig)
    plt.close(fig)


# ============================================================================
# PAGE 5: 15 / 15 Head-to-Head Compression Benchmark (Bar Chart + Table)
# ============================================================================
def page_5(pdf):
    fig = plt.figure(figsize=(8.5, 11.0))
    add_header_footer(fig, 5, section_tag="Part II: 15 / 15 Compression Benchmarks")

    fig.text(0.055, 0.925, "5. Head-to-Head Compression Evaluation (15 / 15 Clean Sweep)", fontsize=12.4, weight="bold", color=C_DARK, family="DejaVu Sans")
    fig.text(0.055, 0.899, "Native LLVM-O3 AVX2 FEFCON9000 v3.0 vs Python C-backed zlib (-9), bzip2 (-9), and LZMA (-6). Lower (%) = smaller archive.\nEvery extracted output across all 4 engines passed bit-exact SHA-256 round-trip verification.",
             fontsize=7.3, color=C_MUTED, linespacing=1.35)

    ax = fig.add_axes([0.075, 0.505, 0.87, 0.335])
    n = len(WORKLOADS_15)
    x = np.arange(n)
    w = 0.20
    z_v = [r[2] for r in WORKLOADS_15]
    b_v = [r[3] for r in WORKLOADS_15]
    l_v = [r[4] for r in WORKLOADS_15]
    f_v = [r[5] for r in WORKLOADS_15]

    ax.bar(x - 1.5 * w, z_v, w, label="zlib (-9)", color="#94A3B8")
    ax.bar(x - 0.5 * w, b_v, w, label="bzip2 (-9)", color=C_AMBER)
    ax.bar(x + 0.5 * w, l_v, w, label="LZMA (-6)", color=C_NAVY)
    bars_f = ax.bar(x + 1.5 * w, f_v, w, label="FEFCON9000 v3.0 (Pure FEF9)", color=C_GREEN)

    for bar, val in zip(bars_f, f_v):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 1.2, f"{val:.1f}" if val >= 1 else f"{val:.2f}",
                ha="center", va="bottom", fontsize=4.6, weight="bold", color=C_DARK, rotation=90, family="DejaVu Sans")

    ax.set_ylabel("Compressed Size (% of Original, Lower is Better)", fontsize=7.6, color=C_TEXT, family="DejaVu Sans")
    ax.set_xticks(x)
    ax.set_xticklabels([r[0] for r in WORKLOADS_15], fontsize=4.75, family="DejaVu Sans")
    ax.set_ylim(0, 114)
    ax.grid(axis="y", linestyle="--", alpha=0.35, color=C_BORDER)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=4, frameon=False, fontsize=7.0)

    # Complete Table
    fig.text(0.055, 0.440, "Table 1. Complete Verified v3.0.0 Compression Ratios, Pipelines & Timings (All 15 SHA-256 Verified)",
             fontsize=8.3, weight="bold", color=C_DARK, family="DejaVu Sans")
    ax_t = fig.add_axes([0.055, 0.095, 0.89, 0.335])
    ax_t.axis("off")

    headers = ["#", "Workload", "Orig (B)", "zlib-9", "bz2-9", "lzma-6", "FEFCON v3.0", "Margin vs Best", "Pipeline", "Enc/Dec"]
    trows = []
    for idx, (lbl, orig, z, b, l, f, pipe, em, dm) in enumerate(WORKLOADS_15, 1):
        best_other = min(z, b, l)
        best_name = "zlib" if best_other == z else ("bz2" if best_other == b else "lzma")
        if orig == 200000:
            margin = "−4 B (1560 vs 1564)"
        elif best_other > 2 * f and f > 15:
            margin = f"{best_other / f:.2f}x smaller"
        else:
            margin = f"−{best_other - f:.2f} pp ({best_name})"
        trows.append([
            str(idx), lbl.replace("\n", " "), f"{orig:,}",
            f"{z:.2f}%", f"{b:.2f}%", f"{l:.3f}%" if orig == 200000 else f"{l:.2f}%",
            f"{f:.3f}%" if orig == 200000 else f"{f:.2f}%", margin, pipe, f"{em}/{dm}ms"
        ])

    tbl = ax_t.table(cellText=trows, colLabels=headers, loc="center", cellLoc="center",
                     colWidths=[0.03, 0.165, 0.085, 0.068, 0.068, 0.072, 0.092, 0.145, 0.185, 0.09],
                     bbox=[0, 0, 1, 1])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(5.7)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(C_BORDER)
        cell.set_linewidth(0.45)
        if r == 0:
            cell.set_facecolor(C_DARK)
            cell.set_text_props(color="white", weight="bold", family="DejaVu Sans")
        else:
            cell.set_facecolor("#F8FAFC" if r % 2 == 1 else "white")
            if c in (6, 7):
                cell.set_text_props(color=C_GREEN, weight="bold", family="DejaVu Sans")
            elif c == 1:
                cell.set_text_props(color=C_TEXT, ha="left", family="DejaVu Sans")
            else:
                cell.set_text_props(color=C_TEXT, family="DejaVu Sans")

    fig.text(0.055, 0.066,
             "Notes: New v3.0 workloads #3 (BF16), #4 (GGUF Q8_0), and #5 (GGUF Q4_0) all win cleanly via the F9QT quantized plane-split transform.\n"
             "LLM JSONL+Code (#9): 1,560 B vs 1,564 B LZMA-6 (incl. 136 B header + FC9_FLAG_COMP_DIR + 128-bit Bloom index). LLM Fast (-mfast): 2.18% (41/3 ms).",
             fontsize=6.2, color=C_MUTED, family="DejaVu Sans", linespacing=1.35)

    pdf.savefig(fig)
    plt.close(fig)


# ============================================================================
# PAGE 6: Donut / Pie Charts & Relative Savings Over LZMA-6
# ============================================================================
def page_6(pdf):
    fig = plt.figure(figsize=(8.5, 11.0))
    add_header_footer(fig, 6, section_tag="Part II: Portfolio Share & Byte Anatomy")

    fig.text(0.055, 0.925, "6. Portfolio Composition & Byte-Level Breakdown (Pie / Donut Analysis)", fontsize=12.4, weight="bold", color=C_DARK, family="DejaVu Sans")
    fig.text(0.055, 0.899, "Distribution of 15/15 benchmark victories across data domains, auto-selected engines, container anatomy, and relative LZMA-6 savings.",
             fontsize=7.3, color=C_MUTED, family="DejaVu Sans")

    # (a) Domain wins donut
    ax1 = fig.add_axes([0.055, 0.505, 0.42, 0.34])
    dom_labels = ["AI / LLM & Quant\n(8 wins)", "Lossless Audio\n(2 wins)", "Image & Video\n(2 wins)", "Text & Code\n(2 wins)", "Mixed Solid\n(1 win)"]
    dom_vals = [8, 2, 2, 2, 1]
    dom_cols = [C_GREEN, C_NAVY, C_BRIGHT, C_AMBER, "#64748B"]
    w1, _, at1 = ax1.pie(dom_vals, labels=dom_labels, colors=dom_cols, autopct="%1.0f%%", startangle=140,
                         pctdistance=0.74, labeldistance=1.14,
                         wedgeprops=dict(width=0.45, edgecolor="white", linewidth=1.5),
                         textprops=dict(fontsize=6.2, color=C_TEXT, family="DejaVu Sans"))
    for t in at1: t.set_color("white"); t.set_weight("bold"); t.set_fontsize(6.1)
    ax1.text(0, 0, "15 / 15\nWINS\n(100%)", ha="center", va="center", fontsize=9.2, weight="bold", color=C_DARK, family="DejaVu Sans")
    ax1.set_title("(a) Benchmark Wins by Data Domain", fontsize=9.0, weight="bold", color=C_DARK, pad=12, family="DejaVu Sans")

    # (b) Winning engine share
    ax2 = fig.add_axes([0.505, 0.505, 0.39, 0.34])
    eng_labels = ["FEF-AI /\nCM-NEURAL\n(9 workloads)", "FEF-HYPER\n4MB (3)", "FEF-MEDIA\nLPC (2)", "FEF-ULTRA\nBWT (1)"]
    eng_vals = [9, 3, 2, 1]
    eng_cols = [C_GREEN, C_NAVY, C_BRIGHT, C_AMBER]
    w2, _, at2 = ax2.pie(eng_vals, labels=eng_labels, colors=eng_cols, autopct="%1.0f%%", startangle=100,
                         pctdistance=0.74, labeldistance=1.12,
                         wedgeprops=dict(width=0.45, edgecolor="white", linewidth=1.5),
                         textprops=dict(fontsize=6.2, color=C_TEXT, family="DejaVu Sans"))
    for t in at2: t.set_color("white"); t.set_weight("bold"); t.set_fontsize(6.1)
    ax2.text(0, 0, "4 Ratio\nEngines\n+ STREAM", ha="center", va="center", fontsize=8.0, weight="bold", color=C_DARK, family="DejaVu Sans")
    ax2.set_title("(b) Winning Engine Selection Share", fontsize=9.0, weight="bold", color=C_DARK, pad=12, family="DejaVu Sans")

    # (c) Archive anatomy donut
    ax3 = fig.add_axes([0.055, 0.135, 0.40, 0.30])
    ana_labels = ["Payload\n(1,328 B)", "Header\n(136 B)", "Comp Dir +\nBloom (96 B)"]
    ana_vals = [1328, 136, 96]
    ana_cols = [C_GREEN, C_NAVY, C_AMBER]
    _, _, at3 = ax3.pie(ana_vals, labels=ana_labels, colors=ana_cols, autopct="%1.1f%%", startangle=60,
                        pctdistance=0.74, labeldistance=1.16,
                        wedgeprops=dict(width=0.44, edgecolor="white", linewidth=1.5),
                        textprops=dict(fontsize=6.3, color=C_TEXT, family="DejaVu Sans"))
    for t in at3: t.set_color("white"); t.set_weight("bold"); t.set_fontsize(5.9)
    ax3.text(0, 0, "1,560 B\nTotal", ha="center", va="center", fontsize=9.0, weight="bold", color=C_DARK, family="DejaVu Sans")
    ax3.set_title("(c) .fefAI Archive Anatomy (JSONL+Code)", fontsize=8.8, weight="bold", color=C_DARK, pad=10, family="DejaVu Sans")

    # (d) Relative Archive Savings Over LZMA-6 (exact computed from WORKLOADS_15)
    ax4 = fig.add_axes([0.56, 0.14, 0.38, 0.29])
    rel_items = [
        ("GGUF Q8_0",   91.26, 89.10),
        ("GGUF Q4_0",   88.18, 84.94),
        ("BF16 Tensor", 72.25, 68.94),
        ("Safetensors", 91.75, 86.35),
        ("FEF9 Source", 15.56, 14.33),
        ("NumPy .npy",  92.55, 85.23),
        ("FP32 Tensor", 92.47, 84.98),
        ("WAV 16-bit",  82.17, 26.50),
        ("WAV 24-bit",  94.61, 26.73),
    ]
    r_labels = [x[0] for x in rel_items]
    r_pcts = [((x[1] - x[2]) / x[1]) * 100.0 for x in rel_items]
    yy = np.arange(len(r_labels))
    bars = ax4.barh(yy, r_pcts, height=0.64, color=C_GREEN)
    for bar, v in zip(bars, r_pcts):
        ax4.text(v + 1.2, bar.get_y() + bar.get_height() / 2, f"−{v:.1f}%", va="center", fontsize=6.1, weight="bold", color=C_DARK, family="DejaVu Sans")
    ax4.set_yticks(yy); ax4.set_yticklabels(r_labels, fontsize=6.5, family="DejaVu Sans")
    ax4.set_xlim(0, 88)
    ax4.set_xlabel("Relative Size Reduction vs LZMA-6 (%)", fontsize=6.9, color=C_TEXT, family="DejaVu Sans")
    ax4.set_title("(d) Relative Archive Savings Over LZMA-6", fontsize=8.8, weight="bold", color=C_DARK, pad=10, family="DejaVu Sans")
    ax4.grid(axis="x", linestyle="--", alpha=0.35, color=C_BORDER)
    ax4.set_axisbelow(True)
    ax4.spines["top"].set_visible(False)
    ax4.spines["right"].set_visible(False)

    fig.text(0.055, 0.068,
             "Key Insight: Even on tiny 1.56 KB archives where fixed header + compressed directory + Bloom signature occupy 14.9% of bytes (panel c),\n"
             "FEFCON9000 v3.0 still undercuts LZMA-6 (1,560 B vs 1,564 B). On modern quantized LLM tensors, F9QT unlocks 2.4%–8.1% savings over LZMA-6.",
             fontsize=6.5, color=C_MUTED, family="DejaVu Sans", linespacing=1.35)

    pdf.savefig(fig)
    plt.close(fig)


# ============================================================================
# PAGE 7: FEF-STREAM Speed Suite, Parallel Scaling & Fused RTX 2060 GPU
# ============================================================================
def page_7(pdf):
    fig = plt.figure(figsize=(8.5, 11.0))
    add_header_footer(fig, 7, section_tag="Part II: Throughput, Parallelism & GPU Results")

    fig.text(0.055, 0.925, "7. Raw Speed (FEF-STREAM AVX2), Multi-Threading & Fused GPU Analysis", fontsize=12.0, weight="bold", color=C_DARK, family="DejaVu Sans")
    fig.text(0.055, 0.899, "Real measured 8 MiB throughput (log scale), 4 MiB parallel encode+decode scaling, and NVIDIA GeForce RTX 2060 OpenCL 1.2 fused VRAM runs.",
             fontsize=7.2, color=C_MUTED, family="DejaVu Sans")

    # (a) 8 MiB Speed Suite (log scale horizontal grouped bar)
    ax1 = fig.add_axes([0.19, 0.565, 0.75, 0.30])
    engs = ["bz2-9", "lzma-6", "FEF-STREAM\n(.feff E2E 6T)", "zlib-9", "zlib-1", "FEF-FAST\n(8M Mem)", "FEF-STREAM\n(8M Mem AVX2)"]
    enc_s = [3.4, 12.0, 82.5, 143.8, 413.8, 1333.3, 2666.7]
    dec_s = [60.7, 613.8, 140.4, 929.0, 906.0, 1600.0, 4000.0]
    yy = np.arange(len(engs))
    ax1.barh(yy + 0.19, enc_s, 0.36, label="Encode MB/s", color=C_GREEN)
    ax1.barh(yy - 0.19, dec_s, 0.36, label="Decode MB/s", color=C_NAVY)
    ax1.set_xscale("log")
    ax1.set_xlim(1, 16000)
    for y_i, (ev, dv) in enumerate(zip(enc_s, dec_s)):
        ax1.text(ev * 1.15, y_i + 0.19, f"{ev:,.1f}", va="center", fontsize=5.6, weight="bold", color=C_GREEN, family="DejaVu Sans")
        ax1.text(dv * 1.15, y_i - 0.19, f"{dv:,.1f}", va="center", fontsize=5.6, color=C_NAVY, family="DejaVu Sans")
    ax1.set_yticks(yy); ax1.set_yticklabels(engs, fontsize=6.6, family="DejaVu Sans")
    ax1.set_xlabel("Throughput (MB/s, Log Scale — Higher is Better)", fontsize=7.0, color=C_TEXT, family="DejaVu Sans")
    ax1.set_title("(a) 8 MiB Speed Suite: Pure Memory Engines vs End-to-End Archive (Log Scale)", fontsize=8.8, weight="bold", color=C_DARK, pad=10, family="DejaVu Sans")
    ax1.grid(axis="x", which="both", linestyle="--", alpha=0.3, color=C_BORDER)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower right", frameon=True, facecolor="white", edgecolor=C_BORDER, fontsize=6.8)

    fig.text(0.055, 0.493,
             "Honest Apples-to-Apples Note: In-memory FEF-STREAM (AVX2/ERMS) hits 2,667 MB/s enc (6.4x zlib-1) and 4,000 MB/s dec (4.4x zlib-1)\n"
             "at 0.40% ratio on 8 MiB JSONL+Code (vs 1.76% zlib-1). End-to-end .feff writes (82.5/140.4 MB/s) spend ~90 ms computing pure-FEF9\n"
             "SHA-256 + BLAKE3 + XXH64 + Bloom-128 indexing across the full file — cryptographic & RAG integrity not performed by zlib/lzma.",
             fontsize=6.3, color=C_MUTED, family="DejaVu Sans", linespacing=1.36)

    # (b) 4 MiB Multi-Threaded Scaling (BOTH enc & dec!)
    ax2 = fig.add_axes([0.075, 0.145, 0.37, 0.285])
    modes = ["-mmt=1\n(1 Thread)", "-mmt=6\n(6 Threads)"]
    xx = np.arange(2)
    em = [4019.4, 1641.8]
    dm = [3282.2, 1293.5]
    ax2.bar(xx - 0.17, em, 0.32, label="Encode Wall (ms)", color=C_GREEN)
    ax2.bar(xx + 0.17, dm, 0.32, label="Decode Wall (ms)", color=C_NAVY)
    ax2.text(-0.17, 4019 + 80, "4,019 ms\n(1.00 MB/s)", ha="center", va="bottom", fontsize=5.8, weight="bold", color=C_GREEN)
    ax2.text(0.83,  1642 + 80, "1,642 ms\n(2.44 MB/s)", ha="center", va="bottom", fontsize=5.8, weight="bold", color=C_GREEN)
    ax2.text(0.17,  3282 + 80, "3,282 ms\n(1.22 MB/s)", ha="center", va="bottom", fontsize=5.8, color=C_NAVY)
    ax2.text(1.17,  1294 + 80, "1,294 ms\n(3.09 MB/s)", ha="center", va="bottom", fontsize=5.8, color=C_NAVY)
    ax2.set_xticks(xx); ax2.set_xticklabels(modes, fontsize=7.0, family="DejaVu Sans")
    ax2.set_ylim(0, 4850)
    ax2.set_ylabel("Wall-Clock Time (ms, Lower = Faster)", fontsize=6.9, color=C_TEXT, family="DejaVu Sans")
    ax2.set_title("(b) 4 MiB MT Scaling (Zero-Barrier Wave)\n2.45x Enc  |  2.54x Dec Speedup", fontsize=8.4, weight="bold", color=C_DARK, pad=8, family="DejaVu Sans")
    ax2.grid(axis="y", linestyle="--", alpha=0.35, color=C_BORDER)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper right", frameon=False, fontsize=6.2)

    # (c) Real RTX 2060 OpenCL 1.2 Fused vs CPU (3 Workloads!)
    ax3 = fig.add_axes([0.555, 0.145, 0.39, 0.285])
    g_labels = ["16M BEMT32\n(Legacy)", "32M STREAM\n(JSONL, 0.6%)", "32M FUSED AI\n(BEMT+Δ+STR)"]
    xg = np.arange(3)
    # Using exact measured run from final binary verification (gpu-bench)
    cpu_ms = [7, 4, 45]
    gpu_ms = [11, 38, 42]
    ax3.bar(xg - 0.18, cpu_ms, 0.34, label="CPU (LLVM -O3 AVX2)", color=C_NAVY)
    ax3.bar(xg + 0.18, gpu_ms, 0.34, label="RTX 2060 (OpenCL Fused)", color=C_GREEN)
    for i, (cv, gv) in enumerate(zip(cpu_ms, gpu_ms)):
        ax3.text(i - 0.18, cv + 1.0, f"{cv}ms", ha="center", va="bottom", fontsize=5.8, color=C_NAVY, weight="bold")
        ax3.text(i + 0.18, gv + 1.0, f"{gv}ms", ha="center", va="bottom", fontsize=5.8, color=C_GREEN, weight="bold")
    ax3.set_xticks(xg); ax3.set_xticklabels(g_labels, fontsize=6.2, family="DejaVu Sans")
    ax3.set_ylim(0, 56)
    ax3.set_ylabel("Wall Time (ms, Lower = Faster)", fontsize=6.9, color=C_TEXT, family="DejaVu Sans")
    ax3.set_title("(c) RTX 2060 (34 CU) Fused VRAM vs CPU\n(All 3 Verified Bit-Exact!)", fontsize=8.4, weight="bold", color=C_DARK, pad=8, family="DejaVu Sans")
    ax3.grid(axis="y", linestyle="--", alpha=0.35, color=C_BORDER)
    ax3.set_axisbelow(True)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    ax3.legend(loc="upper left", frameon=False, fontsize=6.2)

    fig.text(0.055, 0.068,
             "Fused GPU Verdict: On the 32 MiB 2-stage AI tensor pipeline (k_gpu_fused_bemt32_stream, 68.44% ratio), keeping Stage 1 & Stage 2 VRAM-resident\n"
             "cut PCIe overhead enough for RTX 2060 to match/beat single-thread CPU (42–48 ms GPU vs 45–48 ms CPU across repeat runs, 100% bit-exact).",
             fontsize=6.3, color=C_MUTED, family="DejaVu Sans", linespacing=1.35)

    pdf.savefig(fig)
    plt.close(fig)


# ============================================================================
# PAGE 8: v3.0 Innovation Benchmarks & Cross-Platform Linux Parity
# ============================================================================
def page_8(pdf):
    fig = plt.figure(figsize=(8.5, 11.0))
    add_header_footer(fig, 8, section_tag="Part II: AI-for-AI Innovations & Linux Parity")

    fig.text(0.055, 0.925, "8. Verification of AI-for-AI Innovations & Cross-Platform Linux Parity", fontsize=12.0, weight="bold", color=C_DARK, family="DejaVu Sans")
    fig.text(0.055, 0.899, "Measured effectiveness of FastCDC deduplication, 128-bit Bloom RAG search, GF(256) RS self-healing recovery, and native Linux ELF execution.",
             fontsize=7.2, color=C_MUTED, family="DejaVu Sans")

    # (a) FastCDC dedup savings
    ax1 = fig.add_axes([0.075, 0.565, 0.38, 0.27])
    d_lbl = ["Shifted Input\n(No Dedup)", "FastCDC\n(--dedup)"]
    d_sz = [360.14, 204.99]
    bd = ax1.bar([0, 1], d_sz, 0.50, color=["#94A3B8", C_GREEN])
    ax1.text(0, 360.14 + 8, "360.1 KB\n(100%)", ha="center", va="bottom", fontsize=6.6, weight="bold", color=C_SLATE)
    ax1.text(1, 204.99 + 8, "205.0 KB\n(56.92%)", ha="center", va="bottom", fontsize=6.6, weight="bold", color=C_GREEN)
    ax1.annotate("5 shifted dup chunks\n155.5 KB saved!", xy=(1.0, 260), xytext=(0.68, 355),
                 arrowprops=dict(arrowstyle="-|>", color=C_AMBER, lw=1.1),
                 fontsize=6.0, weight="bold", color="#92400E", ha="center", family="DejaVu Sans")
    ax1.set_xticks([0, 1]); ax1.set_xticklabels(d_lbl, fontsize=7.0, family="DejaVu Sans")
    ax1.set_ylim(0, 440)
    ax1.set_ylabel("Archive Size (KB, Lower = Better)", fontsize=6.8, color=C_TEXT, family="DejaVu Sans")
    ax1.set_title("(a) FastCDC Shifted-Duplicate Dedup\n(137 B Prefix Shift, Random Binary)", fontsize=8.4, weight="bold", color=C_DARK, pad=8, family="DejaVu Sans")
    ax1.grid(axis="y", linestyle="--", alpha=0.35, color=C_BORDER)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # (b) Bloom-128 RAG Search Skip Donut
    ax2 = fig.add_axes([0.535, 0.555, 0.40, 0.29])
    _, _, at_b = ax2.pie([12, 1], labels=["Skipped via\nBloom-128 (12)", "Decompressed\n(1 chunk)"],
                         colors=[C_GREEN, C_AMBER], autopct="%1.1f%%", startangle=90,
                         pctdistance=0.72, labeldistance=1.15,
                         wedgeprops=dict(width=0.45, edgecolor="white", linewidth=1.6),
                         textprops=dict(fontsize=6.4, color=C_TEXT, family="DejaVu Sans"))
    for t in at_b: t.set_color("white"); t.set_weight("bold"); t.set_fontsize(6.1)
    ax2.text(0, 0, "440 us\nTotal\nSearch", ha="center", va="center", fontsize=8.8, weight="bold", color=C_DARK, family="DejaVu Sans")
    ax2.set_title("(b) Zero-Unpack RAG Search (13 Chunks)\n92.3% Chunks Skipped Without Decode", fontsize=8.4, weight="bold", color=C_DARK, pad=8, family="DejaVu Sans")

    # (c) GF(256) RS Self-Healing Recovery
    ax3 = fig.add_axes([0.075, 0.165, 0.38, 0.27])
    r_lbl = ["Original\nPayload", "Compressed\nArchive", "With 20%\nRS Parity"]
    r_sz = [238.0, 52.23, 63.22]
    ax3.bar([0, 1, 2], r_sz, 0.54, color=["#94A3B8", C_NAVY, C_AMBER])
    ax3.text(0, 238.0 + 6, "238.0 KB", ha="center", va="bottom", fontsize=6.4, weight="bold", color=C_SLATE)
    ax3.text(1, 52.23 + 6, "52.2 KB\n(21.9%)", ha="center", va="bottom", fontsize=6.0, weight="bold", color=C_NAVY)
    ax3.text(2, 63.22 + 6, "63.2 KB\n(+11.0 KB RS)", ha="center", va="bottom", fontsize=6.0, weight="bold", color="#92400E")
    ax3.text(1.5, 165, "64-byte corruption injected!\nCauchy RS repaired 1/1 stripe\n(max 4 stripes recoverable)\nSHA-256 extract: PASS",
             ha="center", va="center", fontsize=5.9, color="#78350F",
             bbox=dict(boxstyle="round,pad=0.35", facecolor=C_SOFT_A, edgecolor=C_AMBER, lw=0.9))
    ax3.set_xticks([0, 1, 2]); ax3.set_xticklabels(r_lbl, fontsize=6.8, family="DejaVu Sans")
    ax3.set_ylim(0, 285)
    ax3.set_ylabel("Size (KB)", fontsize=6.8, color=C_TEXT, family="DejaVu Sans")
    ax3.set_title("(c) GF(256) Self-Healing Recovery\n(16 Data + 4 Cauchy Parity Stripes)", fontsize=8.4, weight="bold", color=C_DARK, pad=8, family="DejaVu Sans")
    ax3.grid(axis="y", linestyle="--", alpha=0.35, color=C_BORDER)
    ax3.set_axisbelow(True)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)

    # (d) Cross-Platform Parity Table
    fig.text(0.545, 0.425, "(d) Windows x64 vs Native Linux ELF Parity", fontsize=8.4, weight="bold", color=C_DARK, family="DejaVu Sans")
    ax4 = fig.add_axes([0.535, 0.165, 0.41, 0.245])
    ax4.axis("off")
    p_rows = [
        ["Metric / Feature", "Windows x64", "Linux x86-64-v3"],
        ["Binary Format", "PE32+ (.exe)", "ELF64 PIE"],
        ["Binary Size", "847,872 B", "648,888 B"],
        ["ISA Tuning", "AVX2 + BMI2", "x86-64-v3 AVX2"],
        ["Selftest Suite", "39/39 (91 ms)", "39/39 (100 ms)"],
        ["Bloom RAG Skip", "12 / 13 chunks", "12 / 13 chunks"],
        ["Round-Trip SHA-256", "100% Exact", "100% Exact"],
        ["GPU Backend", "OpenCL 1.2 Fused", "CPU AVX2 (no dep)"],
        ["Installer", "GUI+CLI & CLI-Only", "install_linux.sh"],
    ]
    tbl = ax4.table(cellText=p_rows[1:], colLabels=p_rows[0], loc="center", cellLoc="center",
                    colWidths=[0.38, 0.31, 0.31], bbox=[0, 0, 1, 1])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(5.9)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(C_BORDER)
        cell.set_linewidth(0.45)
        if r == 0:
            cell.set_facecolor(C_DARK)
            cell.set_text_props(color="white", weight="bold", family="DejaVu Sans")
        else:
            cell.set_facecolor(C_SOFT_G if r in (4, 5, 6) else ("#F8FAFC" if r % 2 == 1 else "white"))
            cell.set_text_props(color=C_GREEN if (r in (4, 5, 6) and c > 0) else C_TEXT,
                                weight=("bold" if c == 0 or r in (4, 6) else "normal"),
                                ha=("left" if c == 0 else "center"), family="DejaVu Sans")

    fig.text(0.055, 0.088,
             "Cross-Platform Interoperability: Archives created on Windows (.feff, .fefAI, .fefX, etc.) extract identically on Ubuntu Linux and vice versa\n"
             "with zero third-party runtime packages. Linux binaries link solely against standard glibc (-lpthread -lm -ldl).",
             fontsize=6.5, color=C_MUTED, family="DejaVu Sans", linespacing=1.35)

    pdf.savefig(fig)
    plt.close(fig)


# ============================================================================
# PAGE 9: Security Verification (39/39), Honest Limitations & References
# ============================================================================
def page_9(pdf):
    fig = plt.figure(figsize=(8.5, 11.0))
    add_header_footer(fig, 9, section_tag="Part II: Security Verification & References")

    fig.text(0.055, 0.925, "9. Security Verification, Honest Limitations & Conclusions", fontsize=12.4, weight="bold", color=C_DARK, family="DejaVu Sans")
    fig.text(0.055, 0.896, "Table 2. Pure-FEF9 Self-Test Audit (fefcon9000 selftest: 39 / 39 Passed — Windows 91 ms, Linux 100 ms)",
             fontsize=8.2, weight="bold", color=C_DARK, family="DejaVu Sans")

    ax_t = fig.add_axes([0.055, 0.595, 0.89, 0.285])
    ax_t.axis("off")
    s_rows = [
        ["Category", "Implemented Algorithms (100% Pure FEF9, Zero External C)", "Verification Vector / Property", "Status"],
        ["Hashes (8)", "CRC32 IEEE, XXH64, SHA-256, SHA-512,\nSHA3-256, BLAKE2b-256, BLAKE3", "NIST / RFC known-answer vectors", "PASS (8/8)"],
        ["Public-Key (1)", "X25519 Curve25519 Montgomery Ladder (5x51-bit limbs + u128)", "RFC 7748 s6.1 (8520f0098930a754)", "PASS (1/1)"],
        ["KDFs (2)", "Argon2id-FEF (64 KB sponge), PBKDF2-SHA512, PBKDF2-SHA256", "RFC 6070 c=1 + salt sensitivity", "PASS (2/2)"],
        ["AEAD (9)", "AES-256-GCM (4b Shoup GHASH), CTR-HMAC, ChaCha20, XChaCha20,\nSerpent-256, Twofish-256, Camellia-256, Triple-Cascade", "FIPS 197 C.3 + AEAD round-trip\n+ 1-bit tamper rejection on all 8", "PASS (9/9)"],
        ["Transforms (8)", "LPT, rotl-BEMT32/16, Audio FCA2, Video FCV2, BCJ, Q8_0, Q4_0", "Bijective forward/inverse exact", "PASS (8/8)"],
        ["Codecs (9)", "store, fast, hyper, ultra, ai (CM), media-WAV/Vid/FP32, FEF-STREAM", "Lossless round-trip verification", "PASS (9/9)"],
        ["RAG & FEC (2)", "128-bit 4-gram Bloom Filter + GF(256) Cauchy RS Algebra", "0 false neg + a*inv(a)=1 mod 0x11D", "PASS (2/2)"],
    ]
    tbl = ax_t.table(cellText=s_rows[1:], colLabels=s_rows[0], loc="center", cellLoc="left",
                     colWidths=[0.13, 0.45, 0.29, 0.13], bbox=[0, 0, 1, 1])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(6.1)
    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(C_BORDER)
        cell.set_linewidth(0.5)
        if r == 0:
            cell.set_facecolor(C_DARK)
            cell.set_text_props(color="white", weight="bold", family="DejaVu Sans")
        else:
            cell.set_facecolor("#F8FAFC" if r % 2 == 1 else "white")
            cell.set_text_props(color=C_GREEN if c == 3 else C_TEXT, weight=("bold" if c in (0, 3) else "normal"),
                                ha=("center" if c == 3 else "left"), family="DejaVu Sans")

    # Section 10: Honest Limitations & Future Work
    fig.text(0.055, 0.556, "10. Honest Engineering Limitations & Future Roadmap (v4.0)", fontsize=10.8, weight="bold", color=C_DARK, family="DejaVu Sans")
    lim_txt = (
        "1. End-to-End Hashing Overhead: While pure in-memory FEF-STREAM achieves 2.67 / 4.00 GB/s, full .feff archive creation computes\n"
        "   pure-FEF9 SHA-256 + BLAKE3 + XXH64 + Bloom-128 across every chunk (~82.5 / 140.4 MB/s end-to-end). A future --fast-hash flag\n"
        "   using XXH64-only for ephemeral scratch archives will unlock >1 GB/s disk-to-disk streaming.\n"
        "2. PCIe 3.0 GPU Bandwidth Ceiling: On highly compressible text (0.6% ratio), CPU AVX2 finishes 32 MiB in 4 ms before PCIe H2D completes.\n"
        "   GPU acceleration delivers clear value on compute-heavy, VRAM-resident multi-stage tensor pipelines (42 ms GPU vs 45 ms CPU on RTX 2060).\n"
        "3. Linux GPU Dynamic Loader: The Linux ELF binary runs cleanly with zero dependencies on any distro via AVX2 CPU mode; runtime dlopen()\n"
        "   binding to libOpenCL.so.1 will mirror Windows' fused GPU path in a future release.\n"
        "4. Corpus Scale: Current head-to-head benchmarks cover 15 diverse workloads up to 32 MiB; multi-GB Llama-3 / Mistral checkpoints and the\n"
        "   complete Silesia/Calgary corpora are planned for independent third-party evaluation."
    )
    fig.text(0.055, 0.532, lim_txt, fontsize=6.85, color=C_TEXT, va="top", linespacing=1.45, family="DejaVu Sans")

    # Conclusion Box
    ax_c = fig.add_axes([0.055, 0.258, 0.89, 0.112])
    ax_c.set_xlim(0, 1); ax_c.set_ylim(0, 1); ax_c.axis("off")
    ax_c.add_patch(patches.Rectangle((0, 0), 1, 1, facecolor=C_SOFT_G, edgecolor=C_GREEN, linewidth=1.2))
    ax_c.text(0.02, 0.84, "11. Conclusion", fontsize=9.8, weight="bold", color="#065F46", family="DejaVu Sans", va="top")
    ax_c.text(0.02, 0.60,
        "FEFCON9000 v3.0.0 demonstrates that an AI-designed, human-directed compression suite written entirely in FEF9 can achieve a 15/15\n"
        "ratio sweep against C-backed zlib-9, bz2-9, and LZMA-6, hit 2.67/4.00 GB/s in-memory AVX2 streaming, fuse multi-stage OpenCL 1.2 GPU\n"
        "kernels into VRAM, self-heal damaged payloads via GF(256) Cauchy Reed-Solomon parity, accelerate AI RAG retrieval by skipping 92.3% of\n"
        "chunks in 440 us, and ship native Windows (GUI+CLI & CLI-only installers) and Linux x86-64-v3 ELF binaries — all with zero external C deps.",
        fontsize=6.85, color="#064E3B", va="top", linespacing=1.42, family="DejaVu Sans")

    # References
    fig.text(0.055, 0.228, "References", fontsize=9.8, weight="bold", color=C_DARK, family="DejaVu Sans")
    refs = (
        "[1] F. Forrester, \"FEF9 Programming Language (v1.0.0),\" GitHub, 2026. https://github.com/ciphersson/FEF9\n"
        "[2] F. Forrester, \"FEFCON9000 v3.0.0 Source & Binaries,\" 2026. http://frankforrester.com  |  https://github.com/ciphersson\n"
        "[3] C. E. Shannon, \"A Mathematical Theory of Communication,\" Bell Syst. Tech. J., vol. 27, pp. 379–423, 1948.\n"
        "[4] M. Mahoney, \"Adaptive Weighing of Context Models for Lossless Data Compression (PAQ),\" Florida Tech, 2005.\n"
        "[5] I. Pavlov, \"LZMA SDK Specification,\" 7-Zip. https://github.com/ip7z/7zip\n"
        "[6] Y. Collet, \"Zstandard Compression and the 'application/zstd' Media Type,\" IETF RFC 8878, 2021.\n"
        "[7] W. Xia et al., \"FastCDC: A Fast and Efficient Content-Defined Chunking Approach for Data Deduplication,\" USENIX ATC, 2016.\n"
        "[8] B. H. Bloom, \"Space/Time Trade-offs in Hash Coding with Allowable Errors,\" Commun. ACM, vol. 13, no. 7, pp. 422–426, 1970.\n"
        "[9] I. S. Reed & G. Solomon, \"Polynomial Codes over Certain Finite Fields,\" J. SIAM, vol. 8, no. 2, pp. 300–304, 1960.\n"
        "[10] A. Langley, M. Hamburg, S. Turner, \"Elliptic Curves for Security (X25519),\" IETF RFC 7748, 2016.\n"
        "[11] Khronos Group, \"The OpenCL Specification v1.2,\" 2011.  |  IETF RFC 1951 (DEFLATE) & RFC 1952 (Gzip), 1996."
    )
    fig.text(0.055, 0.208, refs, fontsize=6.15, color=C_MUTED, va="top", linespacing=1.42, family="DejaVu Sans")

    pdf.savefig(fig)
    plt.close(fig)


def main():
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    with warnings.catch_warnings(record=True) as w_list:
        warnings.simplefilter("always")
        with PdfPages(str(OUT_PDF)) as pdf:
            page_1(pdf)
            page_2(pdf)
            page_3(pdf)
            page_4(pdf)
            page_5(pdf)
            page_6(pdf)
            page_7(pdf)
            page_8(pdf)
            page_9(pdf)
            d = pdf.infodict()
            d["Title"] = "FEFCON9000 v3.0.0 — Plain-English Guide & Academic Technical Report"
            d["Author"] = "Frank Forrester (http://frankforrester.com)"
            d["Subject"] = "Universal, Media & AI/LLM Compression in Pure FEF9"
            d["Keywords"] = "FEFCON9000, FEF9, Compression, AI, LLM, AVX2, OpenCL, Reed-Solomon, Bloom Filter, FastCDC"
        for w in w_list:
            print("WARNING:", w.message)
    print(f"Generated {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes, 9 pages, {len(w_list)} warnings)")


if __name__ == "__main__":
    main()
