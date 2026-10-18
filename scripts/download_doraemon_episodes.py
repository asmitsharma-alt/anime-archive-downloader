#!/usr/bin/env python3
"""
Doraemon Hindi TV Series Downloader (All 22 Seasons)
===================================================
- Multi-connection parallel downloading (default 10 workers).
- Supports all 22 seasons (>1,200 episodes in official Hindi dub).
- Auto-mounts Google Drive in Google Colab.
- Auto-unpacks season packs (Seasons 15-21) into individual episode files and deletes zips.
- Supports Season 22 direct Cloudflare R2 / Google streams.
- Smart Resume: skips existing completed files (>10MB).
"""

import os
import sys
import json
import time
import shutil
import zipfile
import argparse
import urllib.request
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from tqdm.auto import tqdm
except ImportError:
    class tqdm:
        def __init__(self, total=0, desc="", unit="", leave=True):
            self.total = total
            self.count = 0
            self.desc = desc
            print(f"[*] {desc} (Total: {total} {unit})")
        def update(self, n=1):
            self.count += n
            pct = (self.count / max(self.total, 1)) * 100
            print(f"\r  [{self.desc}] {self.count}/{self.total} ({pct:.1f}%)", end="", flush=True)
            if self.count >= self.total:
                print()
        def write(self, s):
            print(f"\r{s}")
        def __enter__(self): return self
        def __exit__(self, *args): pass

ARCHIVE_CLASSIC = "doraemon-hindi-dub-s01-s10-complete-collection-og-1979-animation."
ARCHIVE_MODERN = {
    11: ("doraemon-s11-hin", "Season 11"),
    12: ("doraemon-s12-hin", "Season 12"),
    14: ("doraemon-s14-hin", "Season 14"),
}

PIXELDRAIN_PACKS = {
    15: ("https://pixeldrain.com/api/file/dSQHR7Xt", "Season 15"),
    16: ("https://pixeldrain.com/api/file/45BvX7DS", "Season 16"),
    17: ("https://pixeldrain.com/api/file/W5iqTHxy", "Season 17"),
    18: ("https://pixeldrain.com/api/file/yj4Noi5L", "Season 18"),
    19: ("https://pixeldrain.com/api/file/hH9o8Dst", "Season 19"),
    20: ("https://pixeldrain.com/api/file/BRvZr9V4", "Season 20"),
    21: ("https://pixeldrain.com/api/file/dyx5whw4", "Season 21"),
}

S22_EPISODES = [
    ("https://297de52426dc9b4d861466cc51253577.r2.cloudflarestorage.com/hub/e9289001251c429e6d2103866785b387?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=fa801ac783e98664431613d099110c43%2F20261018%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20261018T133116Z&X-Amz-Expires=28800&X-Amz-SignedHeaders=host&response-content-disposition=attachment%3B%20filename%3D%22Doraemon%20S22E01%20%5BRareToonsIndia%5D%20.mkv%22&X-Amz-Signature=39eb0ca8b2cbbff93171def7e31599dc366523338839f605a025e14999545490", "Doraemon_S22E01.mkv"),
    ("https://8330eb239b8516a8e389893f23dcdc32.r2.cloudflarestorage.com/hub/9954b23e61b084fca28e1b8071a3fb7e?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=0d96666b83063f3509c1a15116e8d406%2F20261018%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20261018T133142Z&X-Amz-Expires=28800&X-Amz-SignedHeaders=host&response-content-disposition=attachment%3B%20filename%3D%22Doraemon%20S22E02%20%5BRareToonsIndia%5D%20.mkv%22&X-Amz-Signature=1ca93d97b3fd61c71f7f26c402f8e3f1212d2e7a3d8fd33a5418e490707ceacb", "Doraemon_S22E02.mkv"),
    ("https://8330eb239b8516a8e389893f23dcdc32.r2.cloudflarestorage.com/hub/385979369972120f760bb65f89612b13?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=0d96666b83063f3509c1a15116e8d406%2F20261018%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20261018T133145Z&X-Amz-Expires=28800&X-Amz-SignedHeaders=host&response-content-disposition=attachment%3B%20filename%3D%22Doraemon%20S22E03%20%5BRareToonsIndia%5D.mkv%22&X-Amz-Signature=d156d20decbfc208f4b888fef0c7505620d6507a5c9cde1bb183efb1754a55d0", "Doraemon_S22E03.mkv"),
    ("https://8330eb239b8516a8e389893f23dcdc32.r2.cloudflarestorage.com/hub/f5dd866dfd90dcf8a10dc26ebeca370e?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=0d96666b83063f3509c1a15116e8d406%2F20261018%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20261018T133148Z&X-Amz-Expires=28800&X-Amz-SignedHeaders=host&response-content-disposition=attachment%3B%20filename%3D%22Doraemon%20S22E04%20%5BRareToonsIndia%5D.mkv%22&X-Amz-Signature=47b6822c85b05abaebd476bf862f59bd52f0ebbed3262cb4b6ff82e37bdff5b8", "Doraemon_S22E04.mkv"),
    ("https://8330eb239b8516a8e389893f23dcdc32.r2.cloudflarestorage.com/hub/d2dc6fa6e7490fd01e1919f9652c0ac4?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=0d96666b83063f3509c1a15116e8d406%2F20261018%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20261018T133152Z&X-Amz-Expires=28800&X-Amz-SignedHeaders=host&response-content-disposition=attachment%3B%20filename%3D%22Doraemon%20S22E05%20%5BRareToonsIndia%5D.mkv%22&X-Amz-Signature=bc656a926a121d8b0e6d261f1473812077cd1d10e9065d440f2e9bef7d00b80b", "Doraemon_S22E05.mkv"),
    ("https://8330eb239b8516a8e389893f23dcdc32.r2.cloudflarestorage.com/hub/0305c4ee6071eb25434a8acfb347c476?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=0d96666b83063f3509c1a15116e8d406%2F20261018%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20261018T133155Z&X-Amz-Expires=28800&X-Amz-SignedHeaders=host&response-content-disposition=attachment%3B%20filename%3D%22Doraemon%20S22E06%20%5BRareToonsIndia%5D.mkv%22&X-Amz-Signature=4dd0eeb527322f1b5c35a0f4da231ba6598ca7e285becaaeb76a9a182d6a62bf", "Doraemon_S22E06.mkv"),
    ("https://297de52426dc9b4d861466cc51253577.r2.cloudflarestorage.com/hub/7b1e7b58656ae3e3c004802046382e24?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=fa801ac783e98664431613d099110c43%2F20261018%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20261018T133157Z&X-Amz-Expires=28800&X-Amz-SignedHeaders=host&response-content-disposition=attachment%3B%20filename%3D%22Doraemon%20S22E07%20%5BRareToonsIndia%5D.mkv%22&X-Amz-Signature=b35268583ef67682de9885fc8485366bea64fbb1ce04140875f51f8145493fad", "Doraemon_S22E07.mkv"),
    ("https://video-downloads.googleusercontent.com/ADGPM2kC1ts_HNwBES6ZClTjY8CcECHM5gw_BHXiqhckyPX6kpE4Y_Nbzsz1RyixiaFoeqspcTOwUE0Ne2HaeWE1FcOHRS2S29TXeT9I4fSrULlp-ax0s5oVGe44fyDFBV9cDLWhTr4l0k53Xgg3j3kgmo5emUj1Oy2ZatiK3HquDy0xj1zXqqvAg1nLWiPnG_EzzSfsekiN9yGn4NxSls4prQxCn8CXYs4t1i4s_EsOPe5RlJhiRF4khQPsLY6_IZQPqCgG-jluSzV-gh9Qz6zZHfN71r89sQ", "Doraemon_S22E08.mkv"),
    ("https://video-downloads.googleusercontent.com/ADGPM2nRf7weu7SzNdr5MuLsNMZilKFStSc_Bwp4S3WwBDSdp6Pf-GzLmtN1WLG9IwPVYKzXvj2_z6Oyu8h9nBbwqwGrU4jZB-44oZPZbu2HFYfg2Qz7-RntTwgVZgcLjrrO1QfJiMqPzGJWbep-sxh8r37FQ65UfIpbN1cVzsfO8pF-jAVkqB0wvU_E5sgDtNQ0gpTY3w0UYM2LGDxt19Urmn4i_aJ9dFDoARqpHrtG4T6Ijwmc9_aw4n5a_J9o_EP-3W0_BevkaZWGvd1DmQSFVKRLusesaA", "Doraemon_S22E09.mkv"),
    ("https://video-downloads.googleusercontent.com/ADGPM2nBF00phY8MPBsqV-ZJ_4ere8sS6ngAuw5c6_DkEm6ntEoBjXjO1NjGprPctJFNFggqbLcy5MmJqcPdz-XfMxjCCxAExIQmuU95AcJGcTvQHqxaYuEX2HMYDjw1KdCHEzddD-AL5oZm7_s6NKZORDi-7MDkbfKvKNKyy-Uy_sB2L_SO1BzhiP0g7qmWoMSAS41r0t6-MYjOeHFwfglKQ-n0fxzPlqED1nmU6O6fsCMe59S7G8d56begl2pziuc09e_uFO-tQXqfZ9ywJyvQQpq-8L6qJw", "Doraemon_S22E10.mkv"),
    ("https://video-downloads.googleusercontent.com/ADGPM2n5iiYJqkgMRMnImleGWVuUcZrHG1PjHPbysTyEZEwNIuZ8dBcvVBUr75NokP9PelbxPos8CSHUHYW-e3v1XkLRGZyWYlN6ygRmerM3akkms-ENEOBD5zs2EILxM5SdBL8Y1QjW--BJ2N3B_huYokobIi988JXSwjXv96pulTjH_lXTzqcAqrDIAkMW9X9Me_rFHC5_bT-Nn2HNGwdqgn354BO1E58WdiAI_C64tICe3ixMA_O-m_QM4_eK5gcP44z82ymE2Kx-T9bTpGi5bf8OwylBCA", "Doraemon_S22E11.mkv"),
    ("https://video-downloads.googleusercontent.com/ADGPM2kLVUcE28EIuzvaWK4zZ65I2i3TfpaKNj-TvMRE0Omr4CbavvXXQnn3CBG22Q1ue-A93LAQ8rnhF9Dg_dxnCzCqb7loCW3CIKuawqZWBxpKuoe_jFk84n0yOKraNxjbdRFOJGV2pQ651_BmouAPDwueAJCuivKehR6hC27SBUHx-BSY3Dyw_E61PDj1zgdHlmrIc8ROjRZ2n9WdG2VPuFZ2J5Hu_TC23zFcHa7kOSYK2Txi16vM6d3OiIzF9cT4C2I6iVXwTPg61XUIuIRDRwxOBOfFmA", "Doraemon_S22E12.mkv"),
    ("https://video-downloads.googleusercontent.com/ADGPM2lV-JRwI7MV7EZPdxpxzwx8WyPRfTF7VTYeIyTdrc8ZZvLaMAtA4Tl4PtsbzzuoIUMIwy7QIc3w81z4sTBqtKJ9hx-eFYV9jqsgmPL73WH0FL8t8uebaVH4OdinBuRqEzY4bCqfS4KJ1BYptdBAFJ_q_H_7ee4115dJQK6SIToE-Dvm_pUcVJiS9rDCiTR6Gxvp1y9tChHZcX_eMYDpzqt-QVQLMNZP7xJaVCkUwib-oNkW4YzhjjIn1AhCjd2pXEtktssx5HOB-tZSMbQ8itJHMus39A", "Doraemon_S22E13.mkv"),
    ("https://video-downloads.googleusercontent.com/ADGPM2kP3WgOYjC8Er6htAmPqQVAy1eHa2oE5E7tFj3rbs-UlgUBS-by73UCSLqfrSKjKuTXgF5zYauUIiD8pZS5KVbDnUq1DuYTTXJ4ExFGiOI26biAVIPP2rPwPWvDLh7Lf51vyaVgPio45V7hORMnjwWGzHmQzgvIP_xlH2Gkp5uPvL-kahsxGIhTRy74AbbXLdGCAr5ikmzJsh8RlT1WD5yR6PsBbB_WcBBGpc5x0X7ykT5OoQ9t31FG_AzgGVfoMdafq0luYrmMj-em-kohLLfCtPw5Fg", "Doraemon_S22E14.mkv"),
    ("https://video-downloads.googleusercontent.com/ADGPM2lWM9ryiwQPA6bpavag1fC0ro_2Co_V1DX7fPOmFv5HfZ2mivpwKJ28jC92zrF2EaFa6D94EcZ5p-6ZB6oC_t3qOFIJeW53q5NUtvKZn4F61ArgPUXYb3WDcXWnf8HVf8PQLOgCOoICjUK7d4sRvhFqFHHjIfKbNExAZN2HFSo-iiFvHvfziFcdbkSDcYSrDV3UbKwD8wu5dwG9cicnzYNUgyrV90GbKeRXRL1bNQJ6nzoPSKhHpyrCEuq5jcp-FyDT_d-r4iVSuY3Y7dy9o8oNI7te3riIfVrT7y_3-QOC_rGl6-NSYD7aoFBye4YQTuqU1mW3zKMxbhVP0jdYB3JOt0ynrP5ff9_HTNKkdhzSIhsiWbLXwVDHWpZii9z3ew-sxOsWFF_r7sc5Y48BPQI_RT4qb3HPCw31dHsb0t1rnnWyM-dSQceA2a7Pyt3Y4MRWZQKbpVXtOtSAYLlqPeHiChd7pkVwqmUliZg_sg0aSinLThsRUTIJonX7HWr5ZnV9JT9ojODYUJLi1_L6h1Ram2DtJHYOsmTVorrFjzsl3Xprv-aZBginB0tYrPDpF6yprWFw63AVbsL3BT6F_pDUrUv0rpnA2cKb3IPH45-xlnVuZaer1eVE9A-mdFEwcGqxqDbr_6mb4JCFmuL1oNVKm4ovLOZv5OQ3KmjFMGTCSK3NUsAfuLO50EWB7nLLbLP9lpKHT60NM2wNa-3OvfFTCskhMod76bQRrHO9-Wa4Q18kuWizlvS_cPmyAg3m7Rot3pWpsu2EjoI2d4uv_ft_9dEKEvO3vpM1ocLVuY5d6lYHbuDfCByhqFTRib98c_WzhhD6E12REvYuHIHJtV0MA-gRSXEEcY069S9dUAR0iO8ND9ASuhj1c8M0HXaE8bnfAeLiAOMGFVgP2vqtVIBWkZ11RgkO99ib_6rTUtVomF9ImdGgJ8-Rf89qY28IUrKWd1gYQ44aNHmTFlvqcVeBOaBSxyTXA01P5Tek_zudqaow35a5Xfwt4MNXNPPR9w_mp2m9R0QmhE1FPv9Tz4Q1TzegJGK72v0rvvdxoKRgKmsXNXTqvpOnnHjnHSIEgJwT4ODhiSCkn2QEYi6Aj1yqcstMb4hycdYSHAjFdSlbhFXUhPvDMRF0OkaqyMoWi2PqsEBi6ZdRmrZbX4oWTKmm9Mo9lw", "Doraemon_S22E15.mkv")
]

def parse_seasons(val):
    if not val or val == "all":
        return list(range(1, 23))
    if isinstance(val, list):
        return val
    if isinstance(val, int):
        return [val]
    val = str(val).strip().lower()
    if val == "all":
        return list(range(1, 23))
    if "-" in val:
        s, e = val.split("-")
        return list(range(int(s), int(e) + 1))
    if "," in val:
        return [int(x.strip()) for x in val.split(",") if x.strip()]
    return [int(val)]

def get_free_space_gb(path):
    check = path
    while not os.path.exists(check):
        p = os.path.dirname(check)
        if p == check: break
        check = p
    try:
        return shutil.disk_usage(check).free / (1024**3)
    except:
        return 999.0

def download_single_episode(task):
    url, dest_path, fname = task
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 10 * 1024 * 1024:
        return fname, "skipped", 0

    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    req = urllib.request.Request(url, headers=headers)
    tmp_path = dest_path + ".part"
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)

    try:
        with urllib.request.urlopen(req, timeout=35) as resp, open(tmp_path, 'wb') as out_f:
            shutil.copyfileobj(resp, out_f, length=1024 * 1024)
        file_size_mb = os.path.getsize(tmp_path) // (1024 * 1024)
        os.replace(tmp_path, dest_path)
        return fname, "downloaded", file_size_mb
    except Exception as e:
        if os.path.exists(tmp_path):
            try: os.remove(tmp_path)
            except: pass
        return fname, f"error: {e}", 0

def run_parallel_downloads(tasks, desc="Episodes", max_workers=10):
    if not tasks:
        return
    print(f"\n[*] Starting {len(tasks)} downloads with {max_workers} parallel connections...")
    with tqdm(total=len(tasks), desc=desc, unit="ep") as pbar:
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(download_single_episode, task): task for task in tasks}
            for future in as_completed(futures):
                fname, status, size_mb = future.result()
                if status == "downloaded":
                    pbar.write(f"  [✓ Downloaded] {fname} ({size_mb} MB)")
                elif status == "skipped":
                    pbar.write(f"  [➜ Skipped] {fname} (already complete)")
                else:
                    pbar.write(f"  [✗ Failed] {fname} ({status})")
                pbar.update(1)

def download_single_stream(url, dest_path, desc=""):
    if os.path.exists(dest_path) and os.path.getsize(dest_path) > 10 * 1024 * 1024:
        print(f"  [Skipped] Already exists: {os.path.basename(dest_path)}")
        return True

    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    req = urllib.request.Request(url, headers=headers)
    tmp_path = dest_path + ".part"
    os.makedirs(os.path.dirname(dest_path), exist_ok=True)

    try:
        with urllib.request.urlopen(req, timeout=35) as resp, open(tmp_path, 'wb') as out_f:
            total = int(resp.headers.get('content-length', 0))
            downloaded = 0
            start_time = time.time()
            chunk_size = 1024 * 1024

            while True:
                chunk = resp.read(chunk_size)
                if not chunk: break
                out_f.write(chunk)
                downloaded += len(chunk)
                if total > 0:
                    pct = (downloaded / total) * 100
                    elapsed = max(time.time() - start_time, 0.001)
                    speed_mb = (downloaded / (1024 * 1024)) / elapsed
                    print(f"\r  [{desc[:25]:<25}] {pct:5.1f}% ({downloaded//(1024*1024)}/{total//(1024*1024)} MB) @ {speed_mb:.1f} MB/s", end="", flush=True)
            print()

        os.replace(tmp_path, dest_path)
        return True
    except Exception as e:
        print(f"\n  [Error] Failed {desc}: {e}")
        if os.path.exists(tmp_path):
            try: os.remove(tmp_path)
            except: pass
        return False

def extract_pack_to_episodes(zip_path, target_dir):
    print(f"  [Unpacking] Extracting individual episodes into {os.path.basename(target_dir)}...")
    try:
        with zipfile.ZipFile(zip_path, 'r') as z:
            for member in z.infolist():
                fname = os.path.basename(member.filename)
                if fname.lower().endswith(('.mp4', '.mkv', '.avi')):
                    target_file = os.path.join(target_dir, fname)
                    if not os.path.exists(target_file):
                        with z.open(member) as source, open(target_file, "wb") as target:
                            shutil.copyfileobj(source, target)
        print(f"  [Extracted] Individual episodes ready in {os.path.basename(target_dir)}!")
    except Exception as e:
        print(f"  [Extract Error] {e}")
    finally:
        if os.path.exists(zip_path):
            try: os.remove(zip_path)
            except: pass

def main():
    parser = argparse.ArgumentParser(description="Doraemon Hindi TV Series Downloader (Seasons 1-22)")
    parser.add_argument("--seasons", default="all", help="Seasons to download: 'all', '1-5', '1,2,3', etc.")
    parser.add_argument("--parallel", type=int, default=10, help="Number of concurrent episode downloads (default: 10)")
    parser.add_argument("--dest", default=None, help="Destination directory")
    parser.add_argument("--temp-dir", default=None, help="Temporary cache directory for unpacks")
    args = parser.parse_args()

    # Detect Colab environment
    is_colab = False
    try:
        from google.colab import drive
        is_colab = True
        if not os.path.exists('/content/drive/MyDrive'):
            print("[*] Mounting Google Drive...")
            drive.mount('/content/drive')
    except ImportError:
        pass

    if args.dest:
        base_dir = os.path.abspath(args.dest)
    elif is_colab:
        base_dir = "/content/drive/MyDrive/Doraemon_Hindi_Episodes"
    else:
        base_dir = os.path.abspath("./Doraemon_Hindi_Episodes")

    if args.temp_dir:
        temp_dir = os.path.abspath(args.temp_dir)
    elif is_colab:
        temp_dir = "/content/doraemon_temp"
    else:
        temp_dir = os.path.abspath("./doraemon_temp")

    os.makedirs(base_dir, exist_ok=True)
    os.makedirs(temp_dir, exist_ok=True)

    seasons = parse_seasons(args.seasons)
    free_gb = get_free_space_gb(base_dir)

    print("=" * 68)
    print("  DORAEMON HINDI MASTER DOWNLOADER (10 PARALLEL DOWNLOADS)")
    print("=" * 68)
    print(f"[*] Target Directory      : {base_dir}")
    print(f"[*] Available Free Space  : {free_gb:.2f} GB")
    print(f"[*] Parallel Connections  : {args.parallel}")
    print(f"[*] Selected Seasons      : {seasons}")
    print("=" * 68)

    # 1. Classic Seasons 1-10
    s1_10 = [s for s in seasons if 1 <= s <= 10]
    if s1_10:
        print(f"\n[+] Fetching index for Classic Seasons {s1_10}...")
        url = f"https://archive.org/metadata/{ARCHIVE_CLASSIC}/files"
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=25) as resp:
                files = json.loads(resp.read().decode()).get('result', [])
                ep_tasks = []
                for f in files:
                    name = f.get('name', '')
                    if name.endswith('.mp4') and not name.endswith('.ia.mp4'):
                        s_str = name.split('/')[0] if '/' in name else 'S01'
                        try: s_num = int(s_str.replace('S', ''))
                        except ValueError: s_num = 1
                        if s_num in s1_10:
                            dl_url = f"https://archive.org/download/{ARCHIVE_CLASSIC}/{urllib.parse.quote(name)}"
                            folder = os.path.join(base_dir, f"Season {s_num:02d}")
                            fname = os.path.basename(name)
                            ep_tasks.append((dl_url, os.path.join(folder, fname), fname))

                print(f"    Indexed {len(ep_tasks)} episodes across selected classic seasons.")
                run_parallel_downloads(ep_tasks, desc="Classic Seasons 1-10", max_workers=args.parallel)
        except Exception as e:
            print("    [!] Error indexing classic seasons:", e)

    # 2. Modern Seasons 11, 12, 14
    for s_num in [11, 12, 14]:
        if s_num in seasons:
            ident, s_name = ARCHIVE_MODERN[s_num]
            print(f"\n[+] Fetching index for {s_name}...")
            url = f"https://archive.org/metadata/{ident}/files"
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=25) as resp:
                    files = json.loads(resp.read().decode()).get('result', [])
                    ep_tasks = []
                    for f in files:
                        name = f.get('name', '')
                        if (name.endswith('.mp4') or name.endswith('.mkv')) and not name.endswith('.ia.mp4'):
                            dl_url = f"https://archive.org/download/{ident}/{urllib.parse.quote(name)}"
                            folder = os.path.join(base_dir, f"Season {s_num:02d}")
                            fname = os.path.basename(name)
                            ep_tasks.append((dl_url, os.path.join(folder, fname), fname))

                    print(f"    Indexed {len(ep_tasks)} episodes for {s_name}.")
                    run_parallel_downloads(ep_tasks, desc=s_name, max_workers=args.parallel)
            except Exception as e:
                print(f"    [!] Error indexing {s_name}:", e)

    # 3. Seasons 15 to 21 (Packs auto-extracted)
    for s_num in range(15, 22):
        if s_num in seasons and s_num in PIXELDRAIN_PACKS:
            dl_url, s_name = PIXELDRAIN_PACKS[s_num]
            folder = os.path.join(base_dir, f"Season {s_num:02d}")
            os.makedirs(folder, exist_ok=True)

            existing_eps = [f for f in os.listdir(folder) if f.endswith(('.mp4', '.mkv'))]
            if len(existing_eps) >= 15:
                print(f"\n[+] {s_name}: Already has {len(existing_eps)} episodes extracted. Skipping.")
                continue

            print(f"\n[+] Downloading {s_name} (PixelDrain High-Speed Pack)...")
            temp_zip = os.path.join(temp_dir, f"season_{s_num}.zip")
            success = download_single_stream(dl_url, temp_zip, desc=f"{s_name} Pack")
            if success and os.path.exists(temp_zip):
                extract_pack_to_episodes(temp_zip, folder)

    # 4. Season 22 Direct Episodes
    if 22 in seasons:
        print(f"\n[+] Downloading Season 22 ({len(S22_EPISODES)} Individual Episodes)...")
        folder = os.path.join(base_dir, "Season 22")
        s22_tasks = [(dl_url, os.path.join(folder, fname), fname) for dl_url, fname in S22_EPISODES]
        run_parallel_downloads(s22_tasks, desc="Season 22", max_workers=args.parallel)

    print("\n" + "=" * 68)
    print("  ALL REQUESTED DORAEMON EPISODES PROCESSED!")
    print(f"  Saved to: {base_dir}")
    print("=" * 68)

if __name__ == "__main__":
    main()
