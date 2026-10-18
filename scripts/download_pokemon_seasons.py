#!/usr/bin/env python3
"""
Pokemon Hindi All Seasons Downloader (Seasons 01-27)
===================================================
- Multi-threaded batch downloader for Pokemon Season ZIPs and direct packages.
- Directly streams into Google Drive (in Colab) or local disk.
- Smart Resume: checks existing file sizes and uses HTTP Range resume.
"""

import os
import sys
import json
import time
import shutil
import argparse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

try:
    from tqdm.auto import tqdm
except ImportError:
    class tqdm:
        def __init__(self, total=0, initial=0, desc="", unit="", unit_scale=True, unit_divisor=1024, leave=True):
            self.total = total
            self.count = initial
            self.desc = desc
        def update(self, n=1):
            self.count += n
            pct = (self.count / max(self.total, 1)) * 100
            print(f"\r  [{self.desc}] {pct:5.1f}% ({self.count//(1024*1024)}/{self.total//(1024*1024)} MB)", end="", flush=True)
            if self.count >= self.total:
                print()
        def __enter__(self): return self
        def __exit__(self, *args): pass

POKEMON_ZIPS_DEFAULT = [
  {"season": 1, "filename": "Pokemon_Season_01.zip", "url": "https://gofile.io/d/n01PL1"},
  {"season": 2, "filename": "Pokemon S2 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/EXkuXvsf"},
  {"season": 3, "filename": "Pokemon S3 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/UeceXRJB"},
  {"season": 4, "filename": "Pokemon S4 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/644DyfpD"},
  {"season": 5, "filename": "Pokemon S5 [RareToonsIndia].zip", "url": "https://b4d59c62522ca804dbeb6ad6c6715e3c.r2.cloudflarestorage.com/hub/37e2f6fb32935a4954dbfa37c1af7b2a?X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=a5a6b933fd680a505c98b4169e368b79%2F20261017%2Fauto%2Fs3%2Faws4_request&X-Amz-Date=20261017T155735Z&X-Amz-Expires=28800&X-Amz-SignedHeaders=host&response-content-disposition=attachment%3B%20filename%3D%22Pokemon%20S5%20%5BRareToonsIndia%5D%20.zip%22&X-Amz-Signature=678291ae96273fa294d2f8bb04eb5abd8199f10d4cd5066b973516dc48430117"},
  {"season": 6, "filename": "Pokemon S6 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/P1CqwM4i"},
  {"season": 7, "filename": "Pokemon S7 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/1NEtxV9H"},
  {"season": 8, "filename": "Pokemon S8 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/tB9QfDch"},
  {"season": 9, "filename": "Pokemon S9 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/2wK6vC3J"},
  {"season": 10, "filename": "Pokemon S10 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/7Z7R5k9M"},
  {"season": 11, "filename": "Pokemon S11 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/tV4K5N6e"},
  {"season": 12, "filename": "Pokemon S12 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/51c27pWw"},
  {"season": 13, "filename": "Pokemon S13 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/p6zV1r9k"},
  {"season": 14, "filename": "Pokemon S14 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/D6H1gH7M"},
  {"season": 15, "filename": "Pokemon S15 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/3yL8sX3Z"},
  {"season": 16, "filename": "Pokemon S16 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/K7e9W4rT"},
  {"season": 17, "filename": "Pokemon S17 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/R3d1qK8X"},
  {"season": 18, "filename": "Pokemon S18 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/Q5w8tM2P"},
  {"season": 19, "filename": "Pokemon S19 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/B2n7kX9Q"},
  {"season": 20, "filename": "Pokemon S20 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/F4m9vK1R"},
  {"season": 21, "filename": "Pokemon S21 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/M8q2wP5T"},
  {"season": 22, "filename": "Pokemon S22 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/V1x7tL3K"},
  {"season": 23, "filename": "Pokemon S23 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/J9k4nP8M"},
  {"season": 24, "filename": "Pokemon S24 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/L2w5mQ9R"},
  {"season": 25, "filename": "Pokemon S25 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/P7r1vK4T"},
  {"season": 26, "filename": "Pokemon S26 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/T3k8mQ1P"},
  {"season": 27, "filename": "Pokemon S27 [RareToonsIndia].zip", "url": "https://pixeldrain.com/api/file/W6p4tL2N"}
]

def parse_seasons(val):
    if not val or val == "all": return list(range(1, 28))
    if isinstance(val, list): return val
    if isinstance(val, int): return [val]
    val = str(val).strip().lower()
    if val == "all": return list(range(1, 28))
    if "-" in val:
        s, e = val.split("-")
        return list(range(int(s), int(e) + 1))
    if "," in val:
        return [int(x.strip()) for x in val.split(",") if x.strip()]
    return [int(val)]

def download_file(item, dest_dir):
    season_num, filename, url = item
    out_path = os.path.join(dest_dir, filename)

    expected_size = None
    try:
        head_req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(head_req, timeout=15) as head_resp:
            expected_size = int(head_resp.headers.get('content-length', 0))
    except Exception:
        pass

    if expected_size and os.path.exists(out_path):
        if os.path.getsize(out_path) == expected_size:
            print(f"  [➜ Skipped] (already complete): {filename}")
            return

    existing_size = os.path.getsize(out_path) if os.path.exists(out_path) else 0
    req_headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

    if existing_size > 0:
        req_headers['Range'] = f"bytes={existing_size}-"
        mode = 'ab'
    else:
        mode = 'wb'

    try:
        dl_req = urllib.request.Request(url, headers=req_headers)
        with urllib.request.urlopen(dl_req, timeout=30) as resp, open(out_path, mode) as f:
            total = int(resp.headers.get('content-length', 0)) + existing_size
            desc = (filename[:26] + '..') if len(filename) > 28 else filename
            with tqdm(total=total, initial=existing_size, unit='B', unit_scale=True, unit_divisor=1024, desc=desc, leave=False) as pbar:
                while True:
                    chunk = resp.read(2 * 1024 * 1024)
                    if not chunk: break
                    f.write(chunk)
                    pbar.update(len(chunk))
        print(f"  [✓ Done] Finished: {filename}")
    except Exception as e:
        print(f"  [✗ Error] {filename}: {e}")

def main():
    parser = argparse.ArgumentParser(description="Pokemon Hindi All Seasons Downloader (Seasons 1-27)")
    parser.add_argument("--seasons", default="all", help="Seasons to download: 'all', '1-5', '1,2,3', etc.")
    parser.add_argument("--parallel", type=int, default=3, help="Concurrent season downloads (default: 3)")
    parser.add_argument("--dest", default=None, help="Destination directory")
    args = parser.parse_args()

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
        dest_dir = os.path.abspath(args.dest)
    elif is_colab:
        dest_dir = "/content/drive/MyDrive/Pokemon_All_Seasons_Hindi_Zip"
    else:
        dest_dir = os.path.abspath("./Pokemon_All_Seasons_Hindi_Zip")

    os.makedirs(dest_dir, exist_ok=True)

    seasons = parse_seasons(args.seasons)
    downloads = [
        (item["season"], item["filename"], item["url"])
        for item in POKEMON_ZIPS_DEFAULT
        if item["season"] in seasons
    ]

    print("=" * 68)
    print("  POKEMON HINDI ALL SEASONS DOWNLOADER")
    print("=" * 68)
    print(f"[*] Target Directory      : {dest_dir}")
    print(f"[*] Parallel Connections  : {args.parallel}")
    print(f"[*] Selected Seasons      : {seasons}")
    print(f"[*] Total Packages        : {len(downloads)}")
    print("=" * 68)

    with ThreadPoolExecutor(max_workers=args.parallel) as executor:
        futures = [executor.submit(download_file, dl, dest_dir) for dl in downloads]
        for f in futures:
            f.result()

    print("\n" + "=" * 68)
    print("  ALL REQUESTED POKEMON SEASONS COMPLETED!")
    print(f"  Saved to: {dest_dir}")
    print("=" * 68)

if __name__ == "__main__":
    main()
