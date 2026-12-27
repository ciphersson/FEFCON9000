#!/usr/bin/env python3
"""
FEFCON9000 v3.0.0 - Official Calgary & Silesia Corpus Benchmark Harness
Downloads (and caches) the official Calgary (~3.14 MB, 18 files) and Silesia (~211.9 MB, 12 files)
corpora into bench/corpora/, benchmarks FEFCON9000 against native 7-Zip (LZMA2), Zstandard
(zstd-1, zstd-3, zstd-19), LZ4, zlib-1, zlib-9, bz2-9, and lzma-6, verifies 100% SHA-256
bit-exact round-trips on EVERY extracted file, and saves results to bench/corpora_results.json.

Usage:
    python bench/run_corpora_bench.py              # runs both Calgary & Silesia
    python bench/run_corpora_bench.py --calgary    # runs Calgary only
    python bench/run_corpora_bench.py --silesia    # runs Silesia only
"""
import argparse
import bz2
import hashlib
import json
import lzma
import pathlib
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import zipfile
import zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXE = ROOT / "fefcon9000.exe"
SEVENZ = pathlib.Path(r"C:\Program Files\7-Zip\7z.exe")
CORPORA_DIR = ROOT / "bench" / "corpora"
OUT_JSON = ROOT / "bench" / "corpora_results.json"

try:
    import zstandard as zstd
    HAS_ZSTD = True
except Exception:
    HAS_ZSTD = False

try:
    import lz4.frame as lz4f
    HAS_LZ4 = True
except Exception:
    HAS_LZ4 = False


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(1048576)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def download_url(url: str, dst: pathlib.Path, timeout: int = 120) -> bool:
    print(f"  Downloading {url} -> {dst.name} ...")
    try:
        # Prefer curl.exe for reliable TLS/redirects/large files on Windows
        p = subprocess.run(
            ["curl.exe", "-fSL", "--retry", "2", "--max-time", str(timeout), "-o", str(dst), url],
            capture_output=True, text=True,
        )
        if p.returncode == 0 and dst.exists() and dst.stat().st_size > 10000:
            print(f"  OK ({dst.stat().st_size:,} bytes)")
            return True
        print(f"  curl failed ({p.returncode}): {p.stderr.strip()[:200]}")
    except Exception as e:
        print(f"  curl error: {e}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "FEFCON9000-Bench/3.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp, open(dst, "wb") as f:
            shutil.copyfileobj(resp, f)
        if dst.exists() and dst.stat().st_size > 10000:
            print(f"  OK via urllib ({dst.stat().st_size:,} bytes)")
            return True
    except Exception as e:
        print(f"  urllib error: {e}")
    return False


def ensure_calgary() -> list[pathlib.Path]:
    cdir = CORPORA_DIR / "calgary"
    cdir.mkdir(parents=True, exist_ok=True)
    existing = sorted([p for p in cdir.iterdir() if p.is_file()])
    if len(existing) == 18:
        return existing

    print("[Setup] Fetching official Calgary Corpus (~3.14 MB, 18 files)...")
    tgz = CORPORA_DIR / "calgary.tar.gz"
    urls = [
        "https://corpus.canterbury.ac.nz/resources/calgary.tar.gz",
        "https://github.com/DataCompression/calgary/archive/refs/heads/master.zip",
    ]
    if not tgz.exists() or tgz.stat().st_size < 100_000:
        ok = download_url(urls[0], tgz, timeout=90)
        if not ok:
            zfb = CORPORA_DIR / "calgary_gh.zip"
            if download_url(urls[1], zfb, timeout=90):
                with zipfile.ZipFile(zfb) as zf:
                    for info in zf.infolist():
                        if info.is_dir():
                            continue
                        name = pathlib.Path(info.filename).name
                        if name.startswith(".") or name.lower() in ("readme", "readme.md", "license"):
                            continue
                        (cdir / name).write_bytes(zf.read(info))
                existing = sorted([p for p in cdir.iterdir() if p.is_file()])
                if len(existing) >= 18:
                    return existing
            raise RuntimeError(f"Failed to download Calgary Corpus from {urls}")

    # Clean old files and unpack tar.gz
    for p in cdir.iterdir():
        if p.is_file():
            p.unlink()
    with tarfile.open(tgz, "r:gz") as tf:
        for m in tf.getmembers():
            if not m.isfile():
                continue
            name = pathlib.Path(m.name).name
            data = tf.extractfile(m).read()
            (cdir / name).write_bytes(data)

    existing = sorted([p for p in cdir.iterdir() if p.is_file()])
    total = sum(p.stat().st_size for p in existing)
    print(f"  Calgary ready: {len(existing)} files, {total:,} bytes")
    if len(existing) < 14:
        raise RuntimeError(f"Unexpected Calgary file count: {len(existing)}")
    return existing


def ensure_silesia() -> list[pathlib.Path]:
    sdir = CORPORA_DIR / "silesia"
    sdir.mkdir(parents=True, exist_ok=True)
    expected_names = {
        "dickens", "mozilla", "mr", "nci", "ooffice", "osdb",
        "reymont", "samba", "sao", "webster", "xml", "x-ray",
    }
    existing = sorted([p for p in sdir.iterdir() if p.is_file() and p.name in expected_names])
    if len(existing) == 12:
        return existing

    print("[Setup] Fetching official Silesia Corpus (~211.9 MB, 12 files)...")
    szip = CORPORA_DIR / "silesia.zip"
    urls = [
        "https://sun.aei.polsl.pl/~sdeor/corpus/silesia.zip",
        "https://github.com/MiloszKrajewski/SilesiaCorpus/archive/refs/heads/master.zip",
    ]
    downloaded_src = None
    if szip.exists() and szip.stat().st_size > 50_000_000:
        downloaded_src = szip
    else:
        for u in urls:
            if download_url(u, szip, timeout=240):
                downloaded_src = szip
                break
    if downloaded_src is None:
        raise RuntimeError(f"Failed to download Silesia Corpus from {urls}")

    # Unpack (supports both flat silesia.zip and GitHub repo with nested *.zip files!)
    with zipfile.ZipFile(downloaded_src) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            bname = pathlib.Path(info.filename).name
            if bname in expected_names:
                (sdir / bname).write_bytes(zf.read(info))
            elif bname.endswith(".zip") and bname[:-4] in expected_names:
                inner_bytes = zf.read(info)
                tmp_in = CORPORA_DIR / ("_tmp_" + bname)
                tmp_in.write_bytes(inner_bytes)
                try:
                    with zipfile.ZipFile(tmp_in) as iz:
                        for iinfo in iz.infolist():
                            if not iinfo.is_dir():
                                (sdir / bname[:-4]).write_bytes(iz.read(iinfo))
                                break
                finally:
                    tmp_in.unlink(missing_ok=True)

    existing = sorted([p for p in sdir.iterdir() if p.is_file() and p.name in expected_names])
    total = sum(p.stat().st_size for p in existing)
    print(f"  Silesia ready: {len(existing)} files, {total:,} bytes")
    if len(existing) != 12:
        raise RuntimeError(f"Expected 12 Silesia files, got {len(existing)}: {[p.name for p in existing]}")
    return existing


def bench_py_codec(name: str, data: bytes):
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
    elif name == "zstd-1":
        cctx = zstd.ZstdCompressor(level=1)
        dctx = zstd.ZstdDecompressor()
        t0 = time.perf_counter()
        c = cctx.compress(data)
        t1 = time.perf_counter()
        d = dctx.decompress(c)
        t2 = time.perf_counter()
    elif name == "zstd-3":
        cctx = zstd.ZstdCompressor(level=3)
        dctx = zstd.ZstdDecompressor()
        t0 = time.perf_counter()
        c = cctx.compress(data)
        t1 = time.perf_counter()
        d = dctx.decompress(c)
        t2 = time.perf_counter()
    elif name == "zstd-19":
        cctx = zstd.ZstdCompressor(level=19)
        dctx = zstd.ZstdDecompressor()
        t0 = time.perf_counter()
        c = cctx.compress(data)
        t1 = time.perf_counter()
        d = dctx.decompress(c)
        t2 = time.perf_counter()
    elif name == "lz4":
        c = lz4f.compress(data, compression_level=0)
        t1 = time.perf_counter()
        d = lz4f.decompress(c)
        t2 = time.perf_counter()
    else:
        raise ValueError(name)
    if sha256_bytes(d) != sha256_bytes(data):
        raise AssertionError(f"SHA-256 mismatch for {name}!")
    return len(c), (t1 - t0) * 1000.0, (t2 - t1) * 1000.0


def bench_7zip(target: pathlib.Path, tmp: pathlib.Path, level: int, orig_bytes: int, expected_map: dict[str, str]):
    arch = tmp / f"sz_{target.name}_mx{level}.7z"
    out_d = tmp / f"sz_out_{target.name}_mx{level}"
    arch.unlink(missing_ok=True)
    if out_d.exists():
        shutil.rmtree(out_d)
    out_d.mkdir(parents=True)

    t0 = time.perf_counter()
    p_e = subprocess.run([str(SEVENZ), "a", "-t7z", f"-mx={level}", "-mmt=on", str(arch), str(target)], capture_output=True, text=True)
    enc_ms = (time.perf_counter() - t0) * 1000.0
    if p_e.returncode != 0:
        raise RuntimeError(f"7z encode failed: {p_e.stderr} {p_e.stdout}")

    t1 = time.perf_counter()
    p_d = subprocess.run([str(SEVENZ), "x", "-y", f"-o{out_d}", str(arch)], capture_output=True, text=True)
    dec_ms = (time.perf_counter() - t1) * 1000.0
    if p_d.returncode != 0:
        raise RuntimeError(f"7z decode failed: {p_d.stderr} {p_d.stdout}")

    for rel, exp_sha in expected_map.items():
        got_p = out_d / rel
        if not got_p.exists() or sha256_file(got_p) != exp_sha:
            raise AssertionError(f"7z SHA-256 mismatch on {rel}!")
    sz = arch.stat().st_size
    arch.unlink(missing_ok=True)
    shutil.rmtree(out_d, ignore_errors=True)
    return sz, enc_ms, dec_ms


def bench_fefcon(target: pathlib.Path, tmp: pathlib.Path, enc_args: list[str], dec_args: list[str], expected_map: dict[str, str], label_key: str):
    arch = tmp / f"fc9_{label_key}_{target.name}.feff"
    out_d = tmp / f"fc9_out_{label_key}_{target.name}"
    arch.unlink(missing_ok=True)
    if out_d.exists():
        shutil.rmtree(out_d)
    out_d.mkdir(parents=True)

    t0 = time.perf_counter()
    p_e = subprocess.run([str(EXE), "a", *enc_args, str(arch), str(target)], capture_output=True, text=True)
    enc_wall = (time.perf_counter() - t0) * 1000.0
    if p_e.returncode != 0:
        raise RuntimeError(f"fefcon9000 encode failed ({label_key}, {target.name}): {p_e.stdout} {p_e.stderr}")
    enc_j = json.loads(p_e.stdout.strip().splitlines()[-1])

    t1 = time.perf_counter()
    p_d = subprocess.run([str(EXE), "x", *dec_args, str(arch), f"-o{out_d}"], capture_output=True, text=True)
    dec_wall = (time.perf_counter() - t1) * 1000.0
    if p_d.returncode != 0:
        raise RuntimeError(f"fefcon9000 decode failed ({label_key}, {target.name}): {p_d.stdout} {p_d.stderr}")
    dec_j = json.loads(p_d.stdout.strip().splitlines()[-1])

    for rel, exp_sha in expected_map.items():
        got_p = out_d / rel
        if not got_p.exists():
            # Flat filename fallback
            got_p = out_d / pathlib.Path(rel).name
        if not got_p.exists() or sha256_file(got_p) != exp_sha:
            raise AssertionError(f"FEFCON9000 SHA-256 mismatch on {rel} ({label_key})!")

    sz = arch.stat().st_size
    enc_ms = float(enc_j.get("elapsed_ms", enc_wall))
    dec_ms = float(dec_j.get("elapsed_ms", dec_wall))
    pipe = f"{enc_j.get('codec')}+{enc_j.get('xform')}"
    arch.unlink(missing_ok=True)
    shutil.rmtree(out_d, ignore_errors=True)
    return sz, enc_ms, dec_ms, enc_wall, dec_wall, pipe


def print_summary(title: str, total_orig: int, agg: dict[str, dict]):
    print("\n" + "=" * 108)
    print(f"  {title}  (Total Uncompressed: {total_orig:,} bytes / {total_orig/1048576:.2f} MiB)")
    print("=" * 108)
    print(f"{'Compressor':<28} | {'Comp Bytes':>12} | {'Ratio':>7} | {'Enc ms':>9} | {'Enc MB/s':>9} | {'Dec ms':>9} | {'Dec MB/s':>9}")
    print("-" * 108)
    for k, v in sorted(agg.items(), key=lambda kv: kv[1]["bytes"]):
        cb = v["bytes"]
        em = v["enc_ms"]
        dm = v["dec_ms"]
        ratio = cb * 100.0 / total_orig
        embs = (total_orig / 1048576.0) / max(em / 1000.0, 0.0005)
        dmbs = (total_orig / 1048576.0) / max(dm / 1000.0, 0.0005)
        print(f"{k:<28} | {cb:>12,} | {ratio:6.2f}% | {em:9.1f} | {embs:9.1f} | {dm:9.1f} | {dmbs:9.1f}")
    print("=" * 108)


def run_calgary(files: list[pathlib.Path], tmp: pathlib.Path) -> dict:
    cdir = files[0].parent
    total_orig = sum(p.stat().st_size for p in files)
    print(f"\n>>> Running FULL CALGARY CORPUS ({len(files)} files, {total_orig:,} bytes)...")

    py_codecs = ["zlib-1", "zlib-9", "bz2-9", "lzma-6"]
    if HAS_ZSTD:
        py_codecs += ["zstd-1", "zstd-3", "zstd-19"]
    if HAS_LZ4:
        py_codecs += ["lz4"]

    fc9_modes = [
        ("FEF-STREAM (6T)",          ["-mstream", "-mmt=6"],             ["-mmt=6"]),
        ("FEF-HYPER 256K (6T)",      ["-mbalanced", "-mx=6", "-mmt=6"],  ["-mmt=6"]),
        ("FEFCON9000 -mx=8 (6T)",    ["-mx=8", "-mmt=6"],                ["-mmt=6"]),
    ]

    agg: dict[str, dict] = {}
    for k in py_codecs:
        agg[k] = {"bytes": 0, "enc_ms": 0.0, "dec_ms": 0.0}
    if SEVENZ.exists():
        agg["7z-lzma2 (-mx=9)"] = {"bytes": 0, "enc_ms": 0.0, "dec_ms": 0.0}
    for lbl, _, _ in fc9_modes:
        agg[lbl] = {"bytes": 0, "enc_ms": 0.0, "dec_ms": 0.0}

    per_file = {}
    for idx, f in enumerate(files, 1):
        data = f.read_bytes()
        h = sha256_bytes(data)
        fmap = {f.name: h}
        row = {"orig_bytes": len(data)}
        for k in py_codecs:
            cb, em, dm = bench_py_codec(k, data)
            agg[k]["bytes"] += cb; agg[k]["enc_ms"] += em; agg[k]["dec_ms"] += dm
            row[k] = {"bytes": cb, "ratio_pct": round(cb * 100.0 / len(data), 2), "enc_ms": round(em, 2), "dec_ms": round(dm, 2)}
        if SEVENZ.exists():
            cb, em, dm = bench_7zip(f, tmp, 9, len(data), fmap)
            agg["7z-lzma2 (-mx=9)"]["bytes"] += cb; agg["7z-lzma2 (-mx=9)"]["enc_ms"] += em; agg["7z-lzma2 (-mx=9)"]["dec_ms"] += dm
            row["7z-lzma2 (-mx=9)"] = {"bytes": cb, "ratio_pct": round(cb * 100.0 / len(data), 2), "enc_ms": round(em, 2), "dec_ms": round(dm, 2)}
        for lbl, ea, da in fc9_modes:
            cb, em, dm, we, wd, pipe = bench_fefcon(f, tmp, ea, da, fmap, lbl.replace(" ", "_").replace("=", ""))
            agg[lbl]["bytes"] += cb; agg[lbl]["enc_ms"] += em; agg[lbl]["dec_ms"] += dm
            row[lbl] = {"bytes": cb, "ratio_pct": round(cb * 100.0 / len(data), 2), "enc_ms": round(em, 2), "dec_ms": round(dm, 2), "pipeline": pipe}
        per_file[f.name] = row
        print(f"  [{idx:>2}/{len(files)}] {f.name:<10} ({len(data):>7,} B) | "
              f"lzma-6={row['lzma-6']['ratio_pct']:5.2f}% | "
              f"FEF-8={row['FEFCON9000 -mx=8 (6T)']['ratio_pct']:5.2f}% ({row['FEFCON9000 -mx=8 (6T)']['pipeline']})")

    # Solid folder test on entire Calgary corpus (3.14 MiB)
    folder_map = {f"{cdir.name}/{p.name}": sha256_file(p) for p in files}
    folder_flat_map = {p.name: sha256_file(p) for p in files}
    solid_res = {}
    if SEVENZ.exists():
        cb, em, dm = bench_7zip(cdir, tmp, 9, total_orig, folder_map)
        solid_res["7z-lzma2 solid (-mx=9)"] = {"bytes": cb, "ratio_pct": round(cb * 100.0 / total_orig, 2), "enc_ms": round(em, 1), "dec_ms": round(dm, 1)}
    cb_s, em_s, dm_s, we_s, wd_s, pipe_s = bench_fefcon(cdir, tmp, ["-ms=on", "-mx=8", "-mmt=6"], ["-mmt=6"], folder_flat_map, "calgary_solid")
    solid_res["FEFCON9000 solid -mx=8 (6T)"] = {"bytes": cb_s, "ratio_pct": round(cb_s * 100.0 / total_orig, 2), "enc_ms": round(we_s, 1), "dec_ms": round(wd_s, 1), "pipeline": pipe_s}

    print_summary("CALGARY CORPUS — Per-File Aggregate (All 18 Files, SHA-256 Verified)", total_orig, agg)
    print("\nSolid Folder Results (Entire Calgary Directory):")
    for k, v in solid_res.items():
        print(f"  {k:<30}: {v['bytes']:>10,} B ({v['ratio_pct']:5.2f}%) | enc={v['enc_ms']:7.1f} ms | dec={v['dec_ms']:6.1f} ms")
    return {"total_bytes": total_orig, "file_count": len(files), "aggregate": agg, "solid": solid_res, "per_file": per_file}


def run_silesia(files: list[pathlib.Path], tmp: pathlib.Path) -> dict:
    total_orig = sum(p.stat().st_size for p in files)
    print(f"\n>>> Running FULL SILESIA CORPUS ({len(files)} files, {total_orig:,} bytes / {total_orig/1048576:.2f} MiB)...")

    py_codecs = ["zlib-1", "zlib-9", "bz2-9", "lzma-6"]
    if HAS_ZSTD:
        py_codecs += ["zstd-1", "zstd-3", "zstd-19"]
    if HAS_LZ4:
        py_codecs += ["lz4"]

    fc9_modes = [
        ("FEF-STREAM (6T)",          ["-mstream", "-mmt=6"],                                  ["-mmt=6"]),
        ("FEF-HYPER 256K (6T)",      ["-mbalanced", "-mx=6", "--block=262144", "-mmt=6"],     ["-mmt=6"]),
        ("FEF-HYPER 4MB (6T)",       ["-mbalanced", "-mx=6", "--block=4194304", "-mmt=6"],    ["-mmt=6"]),
    ]

    agg: dict[str, dict] = {}
    for k in py_codecs:
        agg[k] = {"bytes": 0, "enc_ms": 0.0, "dec_ms": 0.0}
    if SEVENZ.exists():
        agg["7z-lzma2 (-mx=6)"] = {"bytes": 0, "enc_ms": 0.0, "dec_ms": 0.0}
        agg["7z-lzma2 (-mx=9)"] = {"bytes": 0, "enc_ms": 0.0, "dec_ms": 0.0}
    for lbl, _, _ in fc9_modes:
        agg[lbl] = {"bytes": 0, "enc_ms": 0.0, "dec_ms": 0.0}

    per_file = {}
    for idx, f in enumerate(files, 1):
        data = f.read_bytes()
        h = sha256_bytes(data)
        fmap = {f.name: h}
        row = {"orig_bytes": len(data)}
        t_start = time.perf_counter()
        for k in py_codecs:
            cb, em, dm = bench_py_codec(k, data)
            agg[k]["bytes"] += cb; agg[k]["enc_ms"] += em; agg[k]["dec_ms"] += dm
            row[k] = {"bytes": cb, "ratio_pct": round(cb * 100.0 / len(data), 2), "enc_ms": round(em, 1), "dec_ms": round(dm, 1)}
        if SEVENZ.exists():
            for lv in (6, 9):
                key = f"7z-lzma2 (-mx={lv})"
                cb, em, dm = bench_7zip(f, tmp, lv, len(data), fmap)
                agg[key]["bytes"] += cb; agg[key]["enc_ms"] += em; agg[key]["dec_ms"] += dm
                row[key] = {"bytes": cb, "ratio_pct": round(cb * 100.0 / len(data), 2), "enc_ms": round(em, 1), "dec_ms": round(dm, 1)}
        for lbl, ea, da in fc9_modes:
            cb, em, dm, we, wd, pipe = bench_fefcon(f, tmp, ea, da, fmap, lbl.replace(" ", "_").replace("=", ""))
            agg[lbl]["bytes"] += cb; agg[lbl]["enc_ms"] += em; agg[lbl]["dec_ms"] += dm
            row[lbl] = {"bytes": cb, "ratio_pct": round(cb * 100.0 / len(data), 2), "enc_ms": round(em, 1), "dec_ms": round(dm, 1), "pipeline": pipe}
        per_file[f.name] = row
        dt_f = time.perf_counter() - t_start
        print(f"  [{idx:>2}/12] {f.name:<8} ({len(data)/1048576:5.2f} MiB, {dt_f:5.1f}s) | "
              f"zstd-19={row.get('zstd-19', {}).get('ratio_pct', 0):5.2f}% | "
              f"7z-9={row.get('7z-lzma2 (-mx=9)', {}).get('ratio_pct', 0):5.2f}% | "
              f"HYPER4M={row['FEF-HYPER 4MB (6T)']['ratio_pct']:5.2f}% | "
              f"STREAM={row['FEF-STREAM (6T)']['ratio_pct']:5.2f}%", flush=True)

    # Bonus: FEF-AI / CM-NEURAL (-mx=7) on smaller representative Silesia files (xml & ooffice)
    cm_samples = {}
    for sname in ("xml", "ooffice"):
        sf = next((p for p in files if p.name == sname), None)
        if sf is None:
            continue
        h = sha256_file(sf)
        cb, em, dm, we, wd, pipe = bench_fefcon(sf, tmp, ["-mx=7", "--block=262144", "-mmt=6"], ["-mmt=6"], {sf.name: h}, f"cm_{sname}")
        cm_samples[sname] = {
            "orig_bytes": sf.stat().st_size,
            "bytes": cb,
            "ratio_pct": round(cb * 100.0 / sf.stat().st_size, 2),
            "enc_ms": round(we, 1),
            "dec_ms": round(wd, 1),
            "pipeline": pipe,
        }
        print(f"  [CM-NEURAL bonus] {sname}: {cb:,} B ({cm_samples[sname]['ratio_pct']:.2f}%, {pipe}, enc={we:.0f} ms, dec={wd:.0f} ms)", flush=True)

    print_summary("SILESIA CORPUS — Per-File Aggregate (All 12 Files, 211.9 MB, SHA-256 Verified)", total_orig, agg)
    return {"total_bytes": total_orig, "file_count": len(files), "aggregate": agg, "cm_neural_samples": cm_samples, "per_file": per_file}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--calgary", action="store_true")
    ap.add_argument("--silesia", action="store_true")
    args = ap.parse_args()
    do_c = args.calgary or (not args.calgary and not args.silesia)
    do_s = args.silesia or (not args.calgary and not args.silesia)

    if not EXE.exists():
        print(f"ERROR: {EXE} not found!")
        sys.exit(1)

    print(f"FEFCON9000 Corpora Benchmark Harness")
    print(f"  zstandard : {'YES (' + zstd.__version__ + ')' if HAS_ZSTD else 'NO'}")
    print(f"  lz4       : {'YES' if HAS_LZ4 else 'NO'}")
    print(f"  7-Zip     : {'YES' if SEVENZ.exists() else 'NO'}")

    results = {"tools": {"zstd": HAS_ZSTD, "lz4": HAS_LZ4, "sevenzip": SEVENZ.exists()}}
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="fc9_corpora_"))
    try:
        if do_c:
            cfiles = ensure_calgary()
            results["calgary"] = run_calgary(cfiles, tmp)
        if do_s:
            sfiles = ensure_silesia()
            results["silesia"] = run_silesia(sfiles, tmp)
        OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(f"\nSaved full JSON results to: {OUT_JSON}")
        print("ALL SHA-256 BIT-EXACT ROUND-TRIP CHECKS PASSED!")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
