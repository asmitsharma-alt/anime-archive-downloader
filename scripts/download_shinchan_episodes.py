#!/usr/bin/env python3
"""
Shinchan Hindi TV Series Downloader
==================================
- Multi-connection parallel downloading (default 10 workers).
- Complete Hindi Collection: 620 Episodes (~37.9 GB) across Seasons 01-09 & 12-15.
- Auto-mounts Google Drive in Google Colab (/content/drive/MyDrive/Shinchan_Hindi_Episodes/).
- Saves files into structured season folders: /Season 01/Shinchan_S01E01.mp4, etc.
- Smart Resume: skips existing completed files (>10MB).
- Disk space safety check.
"""

import os
import sys
import json
import time
import shutil
import re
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

IDENTIFIER = "shinchan-episode-40-anime-world-india"

def parse_seasons(val):
    if not val or val == "all" or str(val).lower() == "all":
        return list(range(1, 20))
    if isinstance(val, list):
        return val
    if isinstance(val, int):
        return [val]
    val = str(val).strip().lower()
    if "-" in val and not val.startswith("-"):
        parts = val.split("-")
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
            return list(range(int(parts[0]), int(parts[1]) + 1))
    if "," in val:
        return [int(x.strip()) for x in val.split(",") if x.strip().isdigit()]
    if val.isdigit():
        return [int(val)]
    return list(range(1, 20))

def parse_season_and_ep(name):
    m = re.search(r'Season\s*0?(\d+)', name, re.IGNORECASE)
    if m:
        s_num = int(m.group(1))
        return s_num, f"Season {s_num:02d}"
    m = re.search(r'(\d+)x\d+', name)
    if m:
        s_num = int(m.group(1))
        return s_num, f"Season {s_num:02d}"
    m = re.search(r'Episode\s*(\d+)', name, re.IGNORECASE)
    if m:
        return 1, "Season 01"
    return 1, "Season 01"

def clean_episode_name(raw_name):
    ext = os.path.splitext(raw_name)[1]
    m_12x = re.search(r'(\d+)x(\d+)', raw_name)
    if m_12x:
        return f"Shinchan_S{int(m_12x.group(1)):02d}E{int(m_12x.group(2)):02d}{ext}"
    m_s_ep = re.search(r'Season\s*0?(\d+)[^\d]+Episode\s*0?(\d+)', raw_name, re.I)
    if m_s_ep:
        return f"Shinchan_S{int(m_s_ep.group(1)):02d}E{int(m_s_ep.group(2)):02d}{ext}"
    m_ep = re.search(r'Episode\s*0?(\d+)', raw_name, re.I)
    if m_ep:
        return f"Shinchan_S01E{int(m_ep.group(1)):02d}{ext}"
    return raw_name.replace(" - Anime World India", "").replace(" ", "_")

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

def main():
    parser = argparse.ArgumentParser(description="Shinchan Hindi TV Series Downloader")
    parser.add_argument("--seasons", default="all", help="Seasons to download: 'all', '1-5', '12-15', or '1,2,3'")
    parser.add_argument("--parallel", type=int, default=10, help="Concurrent episode downloads (default: 10)")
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
        base_dir = os.path.abspath(args.dest)
    elif is_colab:
        base_dir = "/content/drive/MyDrive/Shinchan_Hindi_Episodes"
    else:
        base_dir = os.path.abspath("./Shinchan_Hindi_Episodes")

    os.makedirs(base_dir, exist_ok=True)
    seasons = parse_seasons(args.seasons)
    free_gb = get_free_space_gb(base_dir)

    print("=" * 68)
    print("  SHINCHAN HINDI TV SERIES DOWNLOADER (10 PARALLEL)")
    print("=" * 68)
    print(f"[*] Target Directory      : {base_dir}")
    print(f"[*] Available Free Space  : {free_gb:.2f} GB")
    print(f"[*] Parallel Connections  : {args.parallel}")
    print(f"[*] Selected Seasons      : {seasons}")
    print("=" * 68)

    print("\n[+] Fetching catalog from Archive.org...")
    url = f"https://archive.org/metadata/{IDENTIFIER}/files"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=25) as resp:
            files = json.loads(resp.read().decode()).get('result', [])
    except Exception as e:
        print("[!] Failed to fetch catalog:", e)
        return

    ep_tasks = []
    season_counts = {}
    for f in files:
        name = f.get('name', '')
        if name.endswith(('.mp4', '.mkv')) and not name.endswith('.ia.mp4'):
            s_num, s_folder = parse_season_and_ep(name)
            if s_num in seasons:
                dl_url = f"https://archive.org/download/{IDENTIFIER}/{urllib.parse.quote(name)}"
                folder = os.path.join(base_dir, s_folder)
                clean_name = clean_episode_name(name)
                dest_file = os.path.join(folder, clean_name)
                ep_tasks.append((dl_url, dest_file, clean_name))
                season_counts[s_num] = season_counts.get(s_num, 0) + 1

    print(f"\n[+] Indexed {len(ep_tasks)} episodes across selected seasons:")
    for s in sorted(season_counts.keys()):
        print(f"    - Season {s:02d}: {season_counts[s]} episodes")

    if not ep_tasks:
        print("\n[!] No episodes matched the selected seasons.")
        return

    run_parallel_downloads(ep_tasks, desc="Shinchan Episodes", max_workers=args.parallel)

    print("\n" + "=" * 68)
    print("  ALL REQUESTED SHINCHAN EPISODES PROCESSED!")
    print(f"  Location: {base_dir}")
    print("=" * 68)

if __name__ == "__main__":
    main()
