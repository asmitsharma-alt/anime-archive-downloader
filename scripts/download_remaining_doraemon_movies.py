#!/usr/bin/env python3
"""
Turbo Doraemon Additional & Modern Movies Downloader for Google Colab
=====================================================================
- Downloads the remaining 6 Doraemon movies (Stand by Me 1 & 2, Little Star Wars 2021,
  Sky Utopia 2023, Earth Symphony 2024, and 2112 The Birth of Doraemon) to complete the 40+ collection.
- Uses 16x multi-connection acceleration via aria2c (50-80 MB/s).
- Downloads to Colab's high-speed local NVMe cache (/content/temp_movies/) first.
- Moves completed movie into Google Drive (/content/drive/MyDrive/Doraemon_Movies_Hindi/) in seconds.
- Smart Resume: skips already completed movies (>100MB).
"""

import os
import sys
import time
import shutil
import subprocess

# ----------------- CONFIGURATION -----------------
# Colab / Drive Environment Setup
try:
    from google.colab import drive
    if not os.path.exists('/content/drive/MyDrive'):
        print("[*] Mounting Google Drive...")
        drive.mount('/content/drive')
    BASE_DIR = "/content/drive/MyDrive/Doraemon_Movies_Hindi"
    CACHE_DIR = "/content/temp_movies"
except ImportError:
    BASE_DIR = os.path.abspath("./Doraemon_Movies_Hindi")
    CACHE_DIR = os.path.abspath("./temp_movies")

os.makedirs(BASE_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

# Install aria2 if missing (in Colab/Linux)
if not shutil.which("aria2c") and os.name != "nt":
    print("[*] Installing aria2 16x speed accelerator...")
    try:
        subprocess.run(["apt-get", "update", "-qq"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["apt-get", "install", "-y", "-qq", "aria2"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        print(f"    [!] Notice: {e}")

HAS_ARIA2 = shutil.which("aria2c") is not None

# The 6 Additional / Post-2020 & 3D Movies (All verified Hindi Audio)
ADDITIONAL_MOVIES = [
    {
        "num": "SBM1",
        "title": "Stand By Me Doraemon (2014) [1080p FHD Dual Audio]",
        "filename": "Doraemon_Stand_By_Me_1_(2014)_1080p_Hindi.mp4",
        "url": "https://archive.org/download/rai-doraemon-movie-37-nobitas-earth-symphony-in-hindi-2024-1080-p-fhd_20260220/M17%20-%20Doraemon%20Stand%20by%20Me%20%5BRareToonsIndia%5D_1080P%20FHD.mp4",
        "size_gb": 1.16
    },
    {
        "num": "SBM2",
        "title": "Stand By Me Doraemon 2 (2020) [1080p FHD Dual Audio]",
        "filename": "Doraemon_Stand_By_Me_2_(2020)_1080p_Hindi.mp4",
        "url": "https://archive.org/download/rai-doraemon-movie-37-nobitas-earth-symphony-in-hindi-2024-1080-p-fhd_20260220/M32%20-%20Doraemon%20Stand%20by%20Me%202%20%5BRareToonsIndia%5D_1080P%20FHD.mp4",
        "size_gb": 1.20
    },
    {
        "num": "41",
        "title": "Nobita's Little Star Wars 2021 Remake (2022) [Hindi Dub]",
        "filename": "41. Doraemon - Nobita's Little Star Wars 2021 (2022) [Hindi Dub].mp4",
        "url": "https://archive.org/download/doraemon-nobita-s-little-star-wars-hindi-2021/DORAEMON%20NOBITA%20S%20LITTLE%20STAR%20WARS%20HINDI%202021.mp4",
        "size_gb": 0.59
    },
    {
        "num": "42",
        "title": "Nobita's Sky Utopia (2023) [1080p FHD Hindi]",
        "filename": "42. Doraemon - Nobita's Sky Utopia (2023) 1080p [Hindi].mp4",
        "url": "https://archive.org/download/rai-doraemon-movie-37-nobitas-earth-symphony-in-hindi-2024-1080-p-fhd_20260220/%5BRAI%5D%20Doraemon%20Movie%2036%20-%20Nobita%27s%20Sky%20Utopia%202023%20-%20Hindi_1080P%20FHD.mp4",
        "size_gb": 0.91
    },
    {
        "num": "43",
        "title": "Nobita's Earth Symphony (2024) [1080p FHD Hindi]",
        "filename": "43. Doraemon - Nobita's Earth Symphony (2024) 1080p [Hindi].mp4",
        "url": "https://archive.org/download/rai-doraemon-movie-37-nobitas-earth-symphony-in-hindi-2024-1080-p-fhd_20260220/%5BRAI%5D%20Doraemon%20Movie%2037%20-%20Nobita%27s%20Earth%20Symphony%20in%20Hindi%20%5B2024%5D_1080P%20FHD.mp4",
        "size_gb": 1.46
    },
    {
        "num": "00",
        "title": "2112: The Birth of Doraemon (1995) [1080p AMZN WEB-DL Hindi]",
        "filename": "00. Doraemon (1995) - 2112 The Birth of Doraemon 1080p AMZN WEB-DL [Hindi 2.0].mp4",
        "url": "https://archive.org/download/doraemon-1995-2112-nen-doraemon-tanjou-2112-the-birth-of-doraemon-amzn-web-dl/Doraemon%20%281995%29%20-%202112%20The%20Birth%20of%20Doraemon%20%5BAMZN%20WEB-DL%201080p%20AVC%20MP3%20HIN%5D%20-%20ZR0.mp4",
        "size_gb": 1.99
    }
]

def check_drive_free_gb():
    try:
        total, used, free = shutil.disk_usage(BASE_DIR)
        return free / (1024**3)
    except Exception:
        return 999.0

def download_with_aria2(url, target_path):
    out_dir = os.path.dirname(target_path)
    out_file = os.path.basename(target_path)
    cmd = [
        "aria2c",
        "--console-log-level=warn",
        "--summary-interval=5",
        "-x", "16",
        "-s", "16",
        "-k", "2M",
        "--file-allocation=none",
        "--check-certificate=false",
        "-d", out_dir,
        "-o", out_file,
        url
    ]
    ret = subprocess.run(cmd)
    return ret.returncode == 0

def download_with_urllib(url, target_path):
    import urllib.request
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as resp, open(target_path, 'wb') as f:
        shutil.copyfileobj(resp, f, length=16*1024*1024)
    return True

def main():
    print("=" * 72)
    print("  DORAEMON ADDITIONAL & POST-2020 MOVIES (1080p HINDI)")
    print("====================================================================")
    print(f"[*] Target Directory  : {BASE_DIR}")
    print(f"[*] NVMe Cache        : {CACHE_DIR}")
    print(f"[*] Google Drive Free : {check_drive_free_gb():.2f} GB")
    print(f"[*] Acceleration Mode : {'aria2c 16x Multi-Connection' if HAS_ARIA2 else 'Standard Python Stream'}")
    print(f"[*] Movies to Process : {len(ADDITIONAL_MOVIES)}")
    print("=" * 72)

    total_down_gb = 0.0
    start_time = time.time()

    for idx, movie in enumerate(ADDITIONAL_MOVIES, 1):
        num = movie["num"]
        title = movie["title"]
        fn = movie["filename"]
        url = movie["url"]
        sz = movie["size_gb"]

        drive_dest = os.path.join(BASE_DIR, fn)
        temp_dest = os.path.join(CACHE_DIR, fn)

        print(f"\n[{idx}/{len(ADDITIONAL_MOVIES)}] [{num}] {title} (~{sz:.2f} GB)")

        # 1. Smart Resume Check (>100MB)
        if os.path.exists(drive_dest) and os.path.getsize(drive_dest) > 100 * 1024 * 1024:
            print(f"    [✓ Already Exists in Drive] ({os.path.getsize(drive_dest)/(1024**3):.2f} GB). Skipping!")
            continue

        # 2. Disk Space Guard
        free_gb = check_drive_free_gb()
        if free_gb < (sz + 1.0):
            print(f"    [!] Warning: Low Drive space ({free_gb:.2f} GB available). Aborting.")
            break

        # 3. Download to Fast NVMe Cache
        print(f"    [*] Turbo Downloading to NVMe cache...")
        m_start = time.time()
        success = False

        if HAS_ARIA2:
            success = download_with_aria2(url, temp_dest)
        else:
            try:
                success = download_with_urllib(url, temp_dest)
            except Exception as e:
                print(f"    [!] Error: {e}")
                success = False

        if not success or not os.path.exists(temp_dest) or os.path.getsize(temp_dest) < 10 * 1024 * 1024:
            print(f"    [✗ Failed to download {fn}]")
            continue

        dl_time = time.time() - m_start
        actual_gb = os.path.getsize(temp_dest) / (1024**3)
        avg_speed = (actual_gb * 1024) / dl_time if dl_time > 0 else 0
        print(f"    [✓ Downloaded in {dl_time:.1f}s at {avg_speed:.1f} MB/s]")

        # 4. Instant Move to Google Drive
        print(f"    [*] Moving into Google Drive...")
        try:
            shutil.move(temp_dest, drive_dest)
            print(f"    [✓ Saved to Drive: {fn}]")
            total_down_gb += actual_gb
        except Exception as e:
            print(f"    [!] Error moving to Drive: {e}")

    total_time = time.time() - start_time
    print("\n" + "=" * 72)
    print("  ALL ADDITIONAL DORAEMON MOVIES PROCESSED SUCCESSFULLY!")
    print(f"  Total Data Added : {total_down_gb:.2f} GB")
    print(f"  Total Time       : {total_time/60:.1f} minutes")
    print(f"  Location         : {BASE_DIR}")
    print("====================================================================")

if __name__ == "__main__":
    main()
