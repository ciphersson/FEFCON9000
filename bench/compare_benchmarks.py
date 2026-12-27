#!/usr/bin/env python3
"""
FEFCON9000 v2.0 Head-to-Head Benchmark Suite
Compares native LLVM-O3 FEFCON9000 (100% FEF9) vs zlib (-9), bz2 (-9), and lzma (-6)
across AI/LLM tensors (.f32, .f16, .safetensors, .npy), LLM token IDs (.tok),
LLM JSONL+code, real FEF9 source code, 16-bit & 24-bit WAV audio, RGB24 video,
BMP image, mixed solid archives, and multi-threaded 4 MB throughput (-mmt=1 vs -mmt=6).
Verifies 100% SHA-256 bit-exact round-trip on every single workload.
"""
import bz2
import hashlib
import json
import lzma
import math
import pathlib
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXE = ROOT / "fefcon9000.exe"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make_fp32_tensor(count: int = 65536) -> bytes:
    """Realistic FP32 transformer weight tensor (256 KB, clustered normal-like exponents)."""
    rng = random.Random(42)
    out = bytearray(count * 4)
    for i in range(count):
        struct.pack_into("<f", out, i * 4, rng.gauss(0.0, 0.04))
    return bytes(out)


def make_fp16_tensor(count: int = 131072) -> bytes:
    """Realistic IEEE-754 FP16 transformer weight tensor (256 KB)."""
    rng = random.Random(1337)
    out = bytearray(count * 2)
    for i in range(count):
        struct.pack_into("<e", out, i * 2, rng.gauss(0.0, 0.04))
    return bytes(out)


def make_safetensors_mixed(f32_count: int = 32768, f16_count: int = 32768) -> bytes:
    """Realistic .safetensors file containing both F32 and F16 weight matrices."""
    f32_bytes = make_fp32_tensor(f32_count)
    f16_bytes = make_fp16_tensor(f16_count)
    header = json.dumps({
        "layer0.attn.q_proj.weight": {"dtype": "F32", "shape": [256, f32_count // 256], "data_offsets": [0, len(f32_bytes)]},
        "layer0.attn.k_proj.weight": {"dtype": "F16", "shape": [256, f16_count // 256], "data_offsets": [len(f32_bytes), len(f32_bytes) + len(f16_bytes)]},
    }).encode("utf-8")
    pad = (8 - (len(header) % 8)) % 8
    header += b" " * pad
    return struct.pack("<Q", len(header)) + header + f32_bytes + f16_bytes


def make_npy_fp32(count: int = 32768) -> bytes:
    """Realistic NumPy v1.0 .npy FP32 tensor (128 KB + header)."""
    body = make_fp32_tensor(count)
    descr = f"{{'descr': '<f4', 'fortran_order': False, 'shape': ({count // 128}, 128), }}".encode("ascii")
    total_unpadded = 10 + len(descr) + 1
    pad = (64 - (total_unpadded % 64)) % 64
    hdr = descr + (b" " * pad) + b"\n"
    return b"\x93NUMPY\x01\x00" + struct.pack("<H", len(hdr)) + hdr + body


def make_tok_u32(count: int = 32768) -> bytes:
    """Synthetic LLM u32 token-ID sequence (128 KB, Markov bigram transitions)."""
    rng = random.Random(2026)
    vocab = [100 + i for i in range(64)]
    next_map = {}
    for v in vocab:
        next_map[v] = [rng.choice(vocab) for _ in range(3)]
    out = bytearray(count * 4)
    cur = vocab[0]
    for i in range(count):
        struct.pack_into("<I", out, i * 4, cur)
        if rng.random() < 0.85:
            cur = rng.choice(next_map[cur])
        else:
            cur = rng.choice(vocab)
    return bytes(out)


def make_llm_jsonl_and_code(target_bytes: int = 200_000) -> bytes:
    """Realistic LLM chat/tool-call JSONL + FEF9/Python code corpus."""
    samples = [
        '{"role": "system", "content": "You are an expert systems programming assistant specializing in FEF9, compression algorithms, and cryptographic engineering."}\n',
        '{"role": "user", "content": "Explain how context mixing and bitplane exponent-mantissa transposition improve lossless compression of large language model weights."}\n',
        '{"role": "assistant", "content": "When storing neural network weights in FP32 or FP16, the sign and exponent bytes exhibit strong clustering. Transposing bytes by plane separates low-entropy exponents from high-entropy mantissas so adaptive range coding achieves dramatically smaller archives without losing a single bit.", "tokens": 58, "model": "fef9-eval"}\n',
        '{"tool_calls": [{"function": {"name": "compress_chunk", "arguments": {"type": "object", "properties": {"codec": {"type": "string"}, "level": {"type": "integer"}}, "required": ["codec"]}}}]}\n',
        'pub fn fc9_process_block(data: ptr, len: i64) -> i64 effects [alloc, io] {\n    let mut out = String::from("result")\n    if len <= 0 { return 0 }\n    return len + out.len()\n}\n',
    ]
    buf = bytearray()
    i = 0
    while len(buf) < target_bytes:
        buf.extend(samples[i % len(samples)].encode("utf-8"))
        buf.extend(f"// rec_id={i:05d} entropy_hint=text_llm\n".encode("utf-8"))
        i += 1
    return bytes(buf[:target_bytes])


def make_real_fef9_source(target_bytes: int = 250_000) -> bytes:
    """Concatenated real FEF9 source files from FEFCON9000/src/*.fef9."""
    src_dir = ROOT / "src"
    buf = bytearray()
    for p in sorted(src_dir.glob("*.fef9")):
        if len(buf) >= target_bytes:
            break
        buf.extend(f"// === {p.name} ===\n".encode("utf-8"))
        buf.extend(p.read_bytes())
        buf.extend(b"\n")
    return bytes(buf[:target_bytes])


def make_wav_stereo_16bit(frames: int = 65536) -> bytes:
    """16-bit 44.1 kHz Stereo PCM WAV audio (~256 KB, musical harmonics + gentle room ambiance)."""
    data_bytes = frames * 4
    hdr = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", 36 + data_bytes, b"WAVE", b"fmt ", 16,
        1, 2, 44100, 44100 * 4, 4, 16,
        b"data", data_bytes,
    )
    rng = random.Random(7)
    pcm = bytearray(data_bytes)
    for i in range(frames):
        t = i / 44100.0
        env = 0.55 + 0.45 * math.sin(2.0 * math.pi * 1.5 * t)
        chord = (
            0.40 * math.sin(2.0 * math.pi * 220.0 * t)
            + 0.30 * math.sin(2.0 * math.pi * 277.18 * t)
            + 0.20 * math.sin(2.0 * math.pi * 329.63 * t)
            + 0.10 * math.sin(2.0 * math.pi * 440.0 * t)
        )
        noise = rng.randint(-12, 12)
        left = int(max(-32767, min(32767, chord * env * 22000 + noise)))
        right = int(max(-32767, min(32767, chord * env * 21200 + 800 * math.sin(2.0 * math.pi * 221.0 * t) + noise)))
        struct.pack_into("<hh", pcm, i * 4, left, right)
    return hdr + bytes(pcm)


def make_wav_stereo_24bit(frames: int = 43690) -> bytes:
    """24-bit 48 kHz Stereo PCM WAV audio (~262 KB, studio chord + low noise floor)."""
    data_bytes = frames * 6
    hdr = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", 36 + data_bytes, b"WAVE", b"fmt ", 16,
        1, 2, 48000, 48000 * 6, 6, 24,
        b"data", data_bytes,
    )
    rng = random.Random(19)
    pcm = bytearray(data_bytes)
    for i in range(frames):
        t = i / 48000.0
        env = 0.6 + 0.4 * math.sin(2.0 * math.pi * 1.2 * t)
        chord = (
            0.45 * math.sin(2.0 * math.pi * 196.0 * t)
            + 0.30 * math.sin(2.0 * math.pi * 246.94 * t)
            + 0.25 * math.sin(2.0 * math.pi * 293.66 * t)
        )
        noise = rng.randint(-64, 64)
        left = int(max(-8388607, min(8388607, chord * env * 5200000 + noise)))
        right = int(max(-8388607, min(8388607, chord * env * 5000000 + 180000 * math.sin(2.0 * math.pi * 197.0 * t) + noise)))
        off = i * 6
        pcm[off:off + 3] = (left & 0xFFFFFF).to_bytes(3, "little")
        pcm[off + 3:off + 6] = (right & 0xFFFFFF).to_bytes(3, "little")
    return hdr + bytes(pcm)


def make_rgb24_video(w: int = 96, h: int = 64, frames: int = 14) -> bytes:
    """Multi-frame FCVR raw RGB24 video sequence (~258 KB, smooth background + moving object)."""
    hdr = struct.pack("<4sIII", b"FCVR", w, h, frames)
    buf = bytearray(hdr)
    for f in range(frames):
        cx = 20 + f * 4
        cy = 32
        for y in range(h):
            for x in range(w):
                r = (x * 2 + y * 3) & 255
                g = (x * 2 + y * 3 + 14) & 255
                b = (x * 2 + y * 3 + 28) & 255
                if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= 100:
                    r, g, b = 230, 85, 45
                buf.append(r)
                buf.append(g)
                buf.append(b)
    return bytes(buf)


def make_bmp_image(w: int = 320, h: int = 272) -> bytes:
    """Uncompressed 24-bit BMP image (~261 KB, smooth gradient + geometric shapes)."""
    row_stride = ((w * 3 + 3) // 4) * 4
    px_bytes = row_stride * h
    file_sz = 54 + px_bytes
    hdr = struct.pack(
        "<2sIHHI IIIHHIIIIII",
        b"BM", file_sz, 0, 0, 54,
        40, w, h, 1, 24, 0, px_bytes, 2835, 2835, 0, 0,
    )
    buf = bytearray(hdr)
    pad = bytes(row_stride - w * 3)
    for y in range(h):
        for x in range(w):
            b = (x + y * 2) & 255
            g = (x + y * 2 + 18) & 255
            r = (x + y * 2 + 36) & 255
            if 80 <= x < 240 and 60 <= y < 200:
                r = (r ^ 0x22) & 255
                g = (g + 30) & 255
            buf.append(b)
            buf.append(g)
            buf.append(r)
        if pad:
            buf.extend(pad)
    return bytes(buf)


def make_bf16_tensor(count: int = 131072) -> bytes:
    """Realistic BFloat16 transformer weight tensor (256 KB, upper 16 bits of FP32)."""
    rng = random.Random(2025)
    out = bytearray(count * 2)
    for i in range(count):
        f32 = struct.pack("<f", rng.gauss(0.0, 0.04))
        out[i * 2:i * 2 + 2] = f32[2:4]
    return bytes(out)


def make_q8_0_tensor(blocks: int = 6144) -> bytes:
    """Realistic GGUF Q8_0 quantized tensor (34-byte blocks: 2B FP16 scale + 32B INT8 weights)."""
    rng = random.Random(8080)
    out = bytearray(blocks * 34)
    for b in range(blocks):
        scale = rng.choice([0.004, 0.0045, 0.005, 0.0055, 0.006])
        struct.pack_into("<e", out, b * 34, scale)
        for k in range(32):
            v = int(max(-127, min(127, rng.gauss(0, 38))))
            out[b * 34 + 2 + k] = v & 0xFF
    return bytes(out)


def make_q4_0_tensor(blocks: int = 12288) -> bytes:
    """Realistic GGUF Q4_0 quantized tensor (18-byte blocks: 2B FP16 scale + 16B packed 4-bit weights)."""
    rng = random.Random(4040)
    out = bytearray(blocks * 18)
    for b in range(blocks):
        scale = rng.choice([0.008, 0.009, 0.010, 0.011])
        struct.pack_into("<e", out, b * 18, scale)
        for k in range(16):
            lo = int(max(0, min(15, rng.gauss(8, 3))))
            hi = int(max(0, min(15, rng.gauss(8, 3))))
            out[b * 18 + 2 + k] = lo | (hi << 4)
    return bytes(out)


def run_stdlib_compress(name: str, data: bytes):
    t0 = time.perf_counter()
    if name == "zlib-1":
        c = zlib.compress(data, 1)
        t1 = time.perf_counter()
        d = zlib.decompress(c)
        t2 = time.perf_counter()
    elif name == "zlib-9":
        c = zlib.compress(data, 9)
        t1 = time.perf_counter()
        d = zlib.decompress(c)
        t2 = time.perf_counter()
    elif name == "bz2-9":
        c = bz2.compress(data, 9)
        t1 = time.perf_counter()
        d = bz2.decompress(c)
        t2 = time.perf_counter()
    elif name == "lzma-6":
        c = lzma.compress(data, preset=6)
        t1 = time.perf_counter()
        d = lzma.decompress(c)
        t2 = time.perf_counter()
    else:
        raise ValueError(name)
    assert d == data, f"{name} round-trip mismatch!"
    return len(c), (t1 - t0) * 1000.0, (t2 - t1) * 1000.0


def run_fefcon(in_path: pathlib.Path, arch_path: pathlib.Path, out_dir: pathlib.Path, extra_args: list[str], dec_args: list[str] | None = None):
    if arch_path.exists():
        arch_path.unlink()
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    p_enc = subprocess.run([str(EXE), "a", *extra_args, str(arch_path), str(in_path)], capture_output=True, text=True)
    enc_wall_ms = (time.perf_counter() - t0) * 1000.0
    if p_enc.returncode != 0:
        raise RuntimeError(f"FEFCON9000 encode failed: {p_enc.stdout} {p_enc.stderr}")
    enc_j = json.loads(p_enc.stdout.strip().splitlines()[-1])

    d_args = dec_args if dec_args is not None else []
    t1 = time.perf_counter()
    p_dec = subprocess.run([str(EXE), "x", *d_args, str(arch_path), f"-o{out_dir}"], capture_output=True, text=True)
    dec_wall_ms = (time.perf_counter() - t1) * 1000.0
    if p_dec.returncode != 0:
        raise RuntimeError(f"FEFCON9000 decode failed: {p_dec.stdout} {p_dec.stderr}")
    dec_j = json.loads(p_dec.stdout.strip().splitlines()[-1])

    # SHA-256 bit-exact verification
    if in_path.is_file():
        expected = sha256_bytes(in_path.read_bytes())
        got_file = out_dir / in_path.name
        assert got_file.exists(), f"Missing extracted file: {got_file}"
        got = sha256_bytes(got_file.read_bytes())
        assert got == expected, f"SHA-256 mismatch on {in_path.name}!"
    else:
        for src in sorted(in_path.rglob("*")):
            if src.is_file():
                rel = src.relative_to(in_path)
                dst = out_dir / rel
                assert dst.exists(), f"Missing extracted file: {dst}"
                assert sha256_bytes(dst.read_bytes()) == sha256_bytes(src.read_bytes()), f"SHA-256 mismatch on {rel}!"

    return (
        arch_path.stat().st_size,
        enc_j.get("elapsed_ms", enc_wall_ms),
        dec_j.get("elapsed_ms", dec_wall_ms),
        enc_wall_ms,
        dec_wall_ms,
        f"{enc_j.get('codec')}+{enc_j.get('xform')}",
    )


def main():
    if not EXE.exists():
        print(f"ERROR: {EXE} not found. Build it first.")
        sys.exit(1)

    tmp = pathlib.Path(tempfile.mkdtemp(prefix="fefcon9000_bench_"))
    try:
        mixed_dir = tmp / "mixed_folder"
        mixed_dir.mkdir()

        core_workloads = [
            ("FP32 Tensor (.f32)", "weights.f32", ".fefAI", make_fp32_tensor(), ["-mx=7"], True),
            ("FP16 Tensor (.f16)", "weights.f16", ".fefAI", make_fp16_tensor(), ["-mx=7"], True),
            ("BF16 Tensor (.bf16)", "weights.bf16", ".fefAI", make_bf16_tensor(), ["-mx=7"], False),
            ("GGUF Q8_0 (.q8)", "layer.q8", ".fefAI", make_q8_0_tensor(), ["-mx=7"], False),
            ("GGUF Q4_0 (.q4)", "layer.q4", ".fefAI", make_q4_0_tensor(), ["-mx=7"], False),
            ("Safetensors F32+16", "model.safetensors", ".fefAI", make_safetensors_mixed(), ["-mx=7"], False),
            ("NumPy FP32 (.npy)", "tensor.npy", ".fefAI", make_npy_fp32(), ["-mx=7"], False),
            ("LLM Tokens (.tok)", "tokens.tok", ".fefAI", make_tok_u32(), ["-mx=7"], False),
            ("LLM JSONL+Code", "corpus.jsonl", ".fefAI", make_llm_jsonl_and_code(), ["-mx=8"], True),
            ("FEF9 Real Source", "fefcon_src.fef9", ".feff", make_real_fef9_source(), ["-mx=7"], False),
            ("Stereo WAV 16b", "audio.wav", ".fefM", make_wav_stereo_16bit(), ["-mx=6"], True),
            ("Stereo WAV 24b", "audio24.wav", ".fefM", make_wav_stereo_24bit(), ["-mx=6"], False),
            ("RGB24 Video 14f", "clip.fcvr", ".fefV", make_rgb24_video(), ["-mx=6"], True),
            ("BMP 24b Image", "image.bmp", ".fefI", make_bmp_image(), ["-mx=6"], True),
        ]

        print("=" * 116)
        print("  FEFCON9000 v3.0 (100% FEF9 LLVM-O3 AVX2) vs zlib-9 vs bz2-9 vs lzma-6  (All SHA-256 bit-exact verified)")
        print("=" * 116)
        print(f"{'Workload':<19} | {'Orig B':>8} | {'zlib-9':>8} | {'bz2-9':>8} | {'lzma-6':>8} | {'FEFCON9000':>13} | {'Pipeline':<23} | {'Enc/Dec ms':>10}")
        print("-" * 116)

        mixed_bytes = b""
        for label, fname, ext, data, args, in_mixed in core_workloads:
            fpath = tmp / fname
            fpath.write_bytes(data)
            if in_mixed:
                (mixed_dir / fname).write_bytes(data)
                mixed_bytes += data

            orig = len(data)
            z_sz, _, _ = run_stdlib_compress("zlib-9", data)
            b_sz, _, _ = run_stdlib_compress("bz2-9", data)
            l_sz, _, _ = run_stdlib_compress("lzma-6", data)

            arch = tmp / (fname + ext)
            out_d = tmp / ("out_" + fname)
            f_sz, f_enc, f_dec, _, _, pipe = run_fefcon(fpath, arch, out_d, args)

            print(
                f"{label:<19} | {orig:>8} | {z_sz*100.0/orig:7.2f}% | {b_sz*100.0/orig:7.2f}% | {l_sz*100.0/orig:7.2f}% | {f_sz*100.0/orig:5.2f}% ({f_sz//1024:>3}K) | {pipe:<23} | {f_enc:>4}/{f_dec:<4}"
            )

        # Mixed folder solid archive (.feff)
        z_sz, _, _ = run_stdlib_compress("zlib-9", mixed_bytes)
        b_sz, _, _ = run_stdlib_compress("bz2-9", mixed_bytes)
        l_sz, _, _ = run_stdlib_compress("lzma-6", mixed_bytes)
        arch = tmp / "mixed.feff"
        out_d = tmp / "out_mixed"
        f_sz, f_enc, f_dec, _, _, pipe = run_fefcon(mixed_dir, arch, out_d, ["-ms=on", "-mx=6"])
        orig = len(mixed_bytes)
        print("-" * 116)
        print(
            f"{'Mixed Solid .feff':<19} | {orig:>8} | {z_sz*100.0/orig:7.2f}% | {b_sz*100.0/orig:7.2f}% | {l_sz*100.0/orig:7.2f}% | {f_sz*100.0/orig:5.2f}% ({f_sz//1024:>3}K) | {pipe:<23} | {f_enc:>4}/{f_dec:<4}"
        )

        # FEF-FAST speed mode on LLM JSONL+Code
        corpus_p = tmp / "corpus.jsonl"
        arch_fast = tmp / "corpus_fast.fefAI"
        out_fast = tmp / "out_corpus_fast"
        f_sz, f_enc, f_dec, _, _, pipe = run_fefcon(corpus_p, arch_fast, out_fast, ["-mfast"])
        c_orig = corpus_p.stat().st_size
        print("-" * 116)
        print(
            f"{'LLM Fast (-mfast)':<19} | {c_orig:>8} | {'-':>8} | {'-':>8} | {'-':>8} | {f_sz*100.0/c_orig:5.2f}% ({f_sz//1024:>3}K) | {pipe:<23} | {f_enc:>4}/{f_dec:<4}"
        )

        # Speed Suite: FEF-STREAM (AVX2) vs FEF-FAST vs zlib-1 vs zlib-9 vs bz2-9 vs lzma-6 on 8 MiB corpus
        spd_8mb = tmp / "speed_8mb.jsonl"
        spd_unit = make_llm_jsonl_and_code(200_000)
        spd_data = (spd_unit * ((8 * 1024 * 1024) // len(spd_unit) + 1))[:8 * 1024 * 1024]
        spd_8mb.write_bytes(spd_data)
        print("=" * 116)
        print("  Speed Suite (8 MiB LLM JSONL+Code): FEF-STREAM (AVX2) vs FEF-FAST vs zlib-1 / zlib-9 / bz2-9 / lzma-6")
        print("-" * 116)
        for cname in ["zlib-1", "zlib-9", "bz2-9", "lzma-6"]:
            csz, ems, dms = run_stdlib_compress(cname, spd_data)
            embs = 8.0 / max(ems / 1000.0, 0.0005)
            dmbs = 8.0 / max(dms / 1000.0, 0.0005)
            print(f"  {cname:<18} | {csz:>9} B ({csz*100.0/len(spd_data):5.2f}%) | enc={ems:7.1f} ms ({embs:7.1f} MB/s) | dec={dms:6.1f} ms ({dmbs:7.1f} MB/s)")
        for lbl, args in [("FEF-STREAM (1T)", ["-mstream", "-mmt=1"]), ("FEF-STREAM (6T)", ["-mstream", "-mmt=6"]), ("FEF-FAST (6T)", ["-mfast", "-mmt=6"])]:
            arch_s = tmp / (lbl.replace(" ", "_").replace("(", "").replace(")", "") + ".feff")
            out_s = tmp / ("out_" + lbl.replace(" ", "_").replace("(", "").replace(")", ""))
            mt = "1" if "1T" in lbl else "6"
            csz, ems, dms, w_enc, w_dec, pipe = run_fefcon(spd_8mb, arch_s, out_s, args, [f"-mmt={mt}"])
            embs = 8.0 / max(ems / 1000.0, 0.0005)
            dmbs = 8.0 / max(dms / 1000.0, 0.0005)
            print(f"  {lbl:<18} | {csz:>9} B ({csz*100.0/len(spd_data):5.2f}%) | enc={ems:7.1f} ms ({embs:7.1f} MB/s) | dec={dms:6.1f} ms ({dmbs:7.1f} MB/s)  [wall {w_enc:.0f}/{w_dec:.0f} ms]")

        # Multi-threaded 4 MB mixed workload scaling test (-mmt=1 vs -mmt=6 on BOTH enc & dec!)
        big_4mb = tmp / "mixed_4mb.bin"
        chunk_unit = (make_real_fef9_source(131072) + make_fp32_tensor(32768) + make_llm_jsonl_and_code(131072) + make_wav_stereo_16bit(32768)[:131072])
        # Repeat cleanly to 4,194,304 bytes (4 MiB)
        big_data = (chunk_unit * ((4 * 1024 * 1024) // len(chunk_unit) + 1))[:4 * 1024 * 1024]
        big_4mb.write_bytes(big_data)
        print("=" * 116)
        print("  Multi-Threaded 4 MiB Scaling Test (Mixed Code + FP32 + JSONL + WAV, -mx=6, enc+dec -mmt=N)")
        print("-" * 116)
        for mt in [1, 6]:
            arch_mt = tmp / f"mixed_4mb_t{mt}.feff"
            out_mt = tmp / f"out_4mb_t{mt}"
            f_sz, f_enc, f_dec, wall_enc, wall_dec, pipe = run_fefcon(big_4mb, arch_mt, out_mt, ["-mx=6", f"-mmt={mt}"], [f"-mmt={mt}"])
            enc_mbs = (len(big_data) / (1024 * 1024)) / max(wall_enc / 1000.0, 0.001)
            dec_mbs = (len(big_data) / (1024 * 1024)) / max(wall_dec / 1000.0, 0.001)
            print(
                f"  -mmt={mt} | {len(big_data):>8} -> {f_sz:>8} B ({f_sz*100.0/len(big_data):5.2f}%) | {pipe:<20} | wall enc={wall_enc:6.1f} ms ({enc_mbs:5.2f} MB/s) | wall dec={wall_dec:5.1f} ms ({dec_mbs:5.2f} MB/s)"
            )
        print("=" * 116)
        print("ALL SHA-256 ROUND-TRIP VERIFICATIONS PASSED!")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
