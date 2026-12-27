#!/usr/bin/env python3
"""
FEFCON9000 v0.2.0-alpha - Real Open-Weights Hugging Face Model Benchmark
Downloads (cached in git-ignored bench/corpora/models/) real Apache-2.0
SmolLM2-135M-Instruct weights and benchmarks bit-exact lossless compression
against lz4, zstd-3, zstd-19, and C-Blosc2 (for BF16 safetensors).

Every single extracted/decompressed output is SHA-256 bit-exact verified!
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import tempfile
import time
import urllib.request

import lz4.frame as lz4f
import zstandard as zstd

try:
    import blosc2
    HAS_BLOSC2 = True
except Exception:
    HAS_BLOSC2 = False

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXE = ROOT / "fefcon9000.exe"
MODEL_DIR = ROOT / "bench" / "corpora" / "models"
OUT_JSON = ROOT / "bench" / "real_model_results.json"

MODELS = [
    {
        "label": "SmolLM2-135M-Instruct (BF16 .safetensors)",
        "file": "SmolLM2-135M-Instruct.safetensors",
        "url": "https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct/resolve/main/model.safetensors",
        "blosc_ts": 2,
    },
    {
        "label": "SmolLM2-135M-Instruct (GGUF Q8_0)",
        "file": "SmolLM2-135M-Instruct-Q8_0.gguf",
        "url": "https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF/resolve/main/SmolLM2-135M-Instruct-Q8_0.gguf",
        "blosc_ts": 0,
    },
    {
        "label": "SmolLM2-135M-Instruct (GGUF Q4_0)",
        "file": "SmolLM2-135M-Instruct-Q4_0.gguf",
        "url": "https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF/resolve/main/SmolLM2-135M-Instruct-Q4_0.gguf",
        "blosc_ts": 0,
    },
    {
        "label": "SmolLM2-135M-Instruct (GGUF Q4_K_M)",
        "file": "SmolLM2-135M-Instruct-Q4_K_M.gguf",
        "url": "https://huggingface.co/bartowski/SmolLM2-135M-Instruct-GGUF/resolve/main/SmolLM2-135M-Instruct-Q4_K_M.gguf",
        "blosc_ts": 0,
    },
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def download_model(url: str, dest: pathlib.Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1_000_000:
        print(f"  [cache] {dest.name} ({dest.stat().st_size:,} B)")
        return
    print(f"  [download] {dest.name} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "FEFCON9000-Bench/0.2.0-alpha"})
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=60) as resp, open(tmp, "wb") as f:
        shutil.copyfileobj(resp, f, length=1024 * 1024)
    tmp.replace(dest)
    print(f"  [saved] {dest.name} ({dest.stat().st_size:,} B)")


def run_lz4(data: bytes, orig_sha: str):
    t0 = time.perf_counter()
    c = lz4f.compress(data, 0)
    t1 = time.perf_counter()
    d = lz4f.decompress(c)
    t2 = time.perf_counter()
    assert sha256_bytes(d) == orig_sha, "lz4 SHA-256 mismatch"
    return len(c), (t1 - t0) * 1000.0, (t2 - t1) * 1000.0


def run_zstd(data: bytes, level: int, orig_sha: str):
    cctx = zstd.ZstdCompressor(level=level)
    dctx = zstd.ZstdDecompressor()
    t0 = time.perf_counter()
    c = cctx.compress(data)
    t1 = time.perf_counter()
    d = dctx.decompress(c)
    t2 = time.perf_counter()
    assert sha256_bytes(d) == orig_sha, f"zstd-{level} SHA-256 mismatch"
    return len(c), (t1 - t0) * 1000.0, (t2 - t1) * 1000.0


def run_blosc2(data: bytes, typesize: int, orig_sha: str):
    t0 = time.perf_counter()
    c = blosc2.compress(data, typesize=typesize, clevel=9, filter=blosc2.Filter.SHUFFLE, codec=blosc2.Codec.ZSTD)
    t1 = time.perf_counter()
    d = blosc2.decompress(c)
    t2 = time.perf_counter()
    assert sha256_bytes(d) == orig_sha, "blosc2 SHA-256 mismatch"
    return len(c), (t1 - t0) * 1000.0, (t2 - t1) * 1000.0


def run_fc9(fp: pathlib.Path, tmp: pathlib.Path, orig_sha: str, enc_args: list[str], tag: str):
    arch = tmp / f"{tag}_{fp.name}.feff"
    out_d = tmp / f"out_{tag}_{fp.name}"
    arch.unlink(missing_ok=True)
    if out_d.exists():
        shutil.rmtree(out_d)
    out_d.mkdir(parents=True)
    pe = subprocess.run([str(EXE), "a", *enc_args, str(arch), str(fp)], capture_output=True, text=True)
    if pe.returncode != 0:
        raise RuntimeError(f"fc9 enc fail ({tag}): {pe.stdout} {pe.stderr}")
    ej = json.loads(pe.stdout.strip().splitlines()[-1])
    pd = subprocess.run([str(EXE), "x", "-mmt=6", str(arch), f"-o{out_d}"], capture_output=True, text=True)
    if pd.returncode != 0:
        raise RuntimeError(f"fc9 dec fail ({tag}): {pd.stdout} {pd.stderr}")
    dj = json.loads(pd.stdout.strip().splitlines()[-1])
    got = (out_d / fp.name).read_bytes()
    assert sha256_bytes(got) == orig_sha, f"fc9 SHA-256 mismatch ({tag})"
    sz = arch.stat().st_size
    arch.unlink(missing_ok=True)
    shutil.rmtree(out_d, ignore_errors=True)
    return sz, float(ej["elapsed_ms"]), float(dj["elapsed_ms"]), f"{ej['codec']}+{ej['xform']}"


def fmt_entry(orig: int, cb: int, em: float, dm: float, extra: str = ""):
    mb = orig / 1048576.0
    embs = mb / max(em / 1000.0, 0.001)
    dmbs = mb / max(dm / 1000.0, 0.001)
    d = {
        "bytes": cb,
        "ratio_pct": round(cb * 100.0 / orig, 2),
        "enc_ms": round(em, 1),
        "dec_ms": round(dm, 1),
        "enc_mbs": round(embs, 1),
        "dec_mbs": round(dmbs, 1),
    }
    if extra:
        d["pipeline"] = extra
    return d


def main():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="fc9_models_"))
    results = {"blosc2": HAS_BLOSC2, "models": []}
    try:
        print("=" * 108)
        print("  REAL OPEN-WEIGHTS HUGGING FACE MODEL BENCHMARKS (100% SHA-256 Bit-Exact)")
        print("=" * 108)
        for m in MODELS:
            fp = MODEL_DIR / m["file"]
            download_model(m["url"], fp)
            data = fp.read_bytes()
            orig = len(data)
            sha = sha256_bytes(data)
            mb = orig / 1048576.0
            print(f"\n--- {m['label']} | {orig:,} B ({mb:.2f} MiB) | SHA256: {sha[:16]}... ---")
            entry = {
                "label": m["label"],
                "file": m["file"],
                "url": m["url"],
                "orig_bytes": orig,
                "sha256": sha,
                "results": {},
            }
            for name, fn in [
                ("lz4", lambda: run_lz4(data, sha)),
                ("zstd-3", lambda: run_zstd(data, 3, sha)),
                ("zstd-19", lambda: run_zstd(data, 19, sha)),
            ]:
                cb, em, dm = fn()
                e = fmt_entry(orig, cb, em, dm)
                entry["results"][name] = e
                print(f"  {name:<24}: {cb:>11,} B ({e['ratio_pct']:5.2f}%) | enc={e['enc_ms']:7.1f} ms ({e['enc_mbs']:6.1f} MB/s) | dec={e['dec_ms']:6.1f} ms ({e['dec_mbs']:7.1f} MB/s)")
            if HAS_BLOSC2 and m["blosc_ts"] > 0:
                cb, em, dm = run_blosc2(data, m["blosc_ts"], sha)
                e = fmt_entry(orig, cb, em, dm)
                entry["results"][f"blosc2-zstd9({m['blosc_ts']}B)"] = e
                print(f"  {'blosc2-zstd9('+str(m['blosc_ts'])+'B)':<24}: {cb:>11,} B ({e['ratio_pct']:5.2f}%) | enc={e['enc_ms']:7.1f} ms ({e['enc_mbs']:6.1f} MB/s) | dec={e['dec_ms']:6.1f} ms ({e['dec_mbs']:7.1f} MB/s)")
            for flbl, args, tag in [
                ("FEF-AI-FAST (6T)", ["--profile=ai-fast", "-mmt=6"], "aifast"),
                ("FEF-BALANCED (6T)", ["-mbalanced", "--fast-hash", "--block=1048576", "-mmt=6"], "bal"),
            ]:
                cb, em, dm, pipe = run_fc9(fp, tmp, sha, args, tag)
                e = fmt_entry(orig, cb, em, dm, pipe)
                entry["results"][flbl] = e
                print(f"  {flbl:<24}: {cb:>11,} B ({e['ratio_pct']:5.2f}%) | enc={e['enc_ms']:7.1f} ms ({e['enc_mbs']:6.1f} MB/s) | dec={e['dec_ms']:6.1f} ms ({e['dec_mbs']:7.1f} MB/s) [{pipe}]")
            results["models"].append(entry)
        OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(f"\nSaved: {OUT_JSON}")
        print("ALL REAL MODEL BENCHMARKS PASSED BIT-EXACT!")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
