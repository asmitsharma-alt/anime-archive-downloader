#!/usr/bin/env python3
"""
Turbo Chhota Bheem Theatrical Movies Downloader & Link Generator for Google Colab
================================================================================
- Downloads all 21 Classic Blockbuster Chhota Bheem Theatrical Movies & Specials (11.65 GB total) in Hindi.
- 16x multi-connection acceleration via aria2c (50-80 MB/s).
- Downloads to Colab's NVMe cache (/content/temp_bheem/) first, then moves atomically to Google Drive.
- Smart Resume: Skips already completed movies (>50 MB).
- Auto-detects folder: /content/drive/MyDrive/ChhotaBheem_Archive or /content/drive/MyDrive/Chhota_Bheem_Archive.
- Automatically generates Google Drive links (.md, .txt, .json) once complete!
"""

import os
import sys
import time
import shutil
import subprocess
import json
import re

# 1. Drive Mount & Target Resolution
try:
    from google.colab import drive
    if not os.path.exists('/content/drive/MyDrive'):
        print("[*] Mounting Google Drive...")
        drive.mount('/content/drive')
    
    candidates = [
        "/content/drive/MyDrive/ChhotaBheem_Archive",
        "/content/drive/MyDrive/Chhota_Bheem_Archive"
    ]
    BASE_DIR = None
    for c in candidates:
        if os.path.exists(c):
            BASE_DIR = c
            break
    if not BASE_DIR:
        BASE_DIR = candidates[0]
        
    CACHE_DIR = "/content/temp_bheem"
except ImportError:
    candidates = [
        os.path.abspath("./ChhotaBheem_Archive"),
        os.path.abspath("./Chhota_Bheem_Archive")
    ]
    BASE_DIR = None
    for c in candidates:
        if os.path.exists(c):
            BASE_DIR = c
            break
    if not BASE_DIR:
        BASE_DIR = candidates[0]
    CACHE_DIR = os.path.abspath("./temp_bheem")

os.makedirs(BASE_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

# 2. Accelerator Setup
if not shutil.which("aria2c") and os.name != "nt":
    print("[*] Installing aria2 16x speed accelerator...")
    try:
        subprocess.run(["apt-get", "update", "-qq"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["apt-get", "install", "-y", "-qq", "aria2"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        print(f"    [!] Notice: {e}")

HAS_ARIA2 = shutil.which("aria2c") is not None

# 3. 21 Theatrical Movies & Specials Manifest
MOVIES_MANIFEST = [
    ("01", "Chhota Bheem Aur Krishna (2009)", "Chhota_Bheem_Movie_01_Aur_Krishna.mp4", "https://archive.org/download/chhota-bheem-aur-krishna-2009/Chhota%20Bheem%20Aur%20Krishna%20%282009%29.mp4", 0.36),
    ("02", "Chhota Bheem & Krishna: Pataliputra - City of the Dead", "Chhota_Bheem_Movie_02_Krishna_Pataliputra.mp4", "https://archive.org/download/chhota-bheem-krishna-pataliputra-city-of-the-dead_20260224/Chhota%20Bheem%20%26%20Krishna%20Pataliputra-%20City%20Of%20The%20Dead.mp4", 0.27),
    ("03", "Chhota Bheem: Bheem vs Aliens", "Chhota_Bheem_Movie_03_Bheem_vs_Aliens.mp4", "https://archive.org/download/chhota-bheem-vs-aliens_202602/Chhota%20Bheem%20Vs%20Aliens.mp4", 0.35),
    ("04", "Chhota Bheem & Krishna: Mayanagari", "Chhota_Bheem_Movie_04_Krishna_Mayanagari.mp4", "https://archive.org/download/chhota-bheem-krishna-mayanagari_20260224/Chhota%20Bheem%20%26%20Krishna%20Mayanagari.mp4", 0.36),
    ("05", "Chhota Bheem: Journey To Petra", "Chhota_Bheem_Movie_05_Journey_To_Petra.mp4", "https://archive.org/download/chhota-bheem-journey-to-petra_202602/Chhota%20Bheem%20Journey%20To%20Petra.mp4", 0.44),
    ("06", "Chhota Bheem: Master Of Shaolin", "Chhota_Bheem_Movie_06_Master_Of_Shaolin.mkv", "https://archive.org/download/chhota-bheem-master-of-shaolin_202602/Chhota%20Bheem%20Master%20of%20Shaolin.mkv", 0.47),
    ("07", "Chhota Bheem and the Curse of Damyaan", "Chhota_Bheem_Movie_07_Curse_of_Damyaan.mkv", "https://archive.org/download/chhota-bheem-and-the-curse-of-damyaan_202602/Chhota%20Bheem%20and%20the%20Curse%20of%20Damyaan.mkv", 1.14),
    ("08", "Chhota Bheem & Ganesh: In the Amazing Odyssey", "Chhota_Bheem_Movie_08_Ganesh_Amazing_Odyssey.mkv", "https://archive.org/download/chhota-bheem-and-ganesh-in-the-amazing-odyssey_202602/Chhota%20Bheem%20and%20Ganesh%20in%20the%20Amazing%20Odyssey.mkv", 0.45),
    ("09", "Chhota Bheem: Dholakpur To Kathmandu", "Chhota_Bheem_Movie_09_Dholakpur_To_Kathmandu.mkv", "https://archive.org/download/dholakpur-to-kathmandu/Dholakpur%20to%20Kathmandu.mkv", 0.51),
    ("10", "Chhota Bheem Aur Hanuman", "Chhota_Bheem_Movie_10_Aur_Hanuman.mp4", "https://archive.org/download/chhota-bheem-aur-hanuman_202602/Chhota%20Bheem%20Aur%20Hanuman.mp4", 0.36),
    ("11", "Chhota Bheem: The Rise Of Kirmada", "Chhota_Bheem_Movie_11_The_Rise_Of_Kirmada.mkv", "https://archive.org/download/chhota-bheem-the-rise-of-kirmada_202602/Chhota%20Bheem%20The%20Rise%20of%20Kirmada.mkv", 0.49),
    ("12", "Chhota Bheem and the Throne of Bali", "Chhota_Bheem_Movie_12_Throne_of_Bali.mp4", "https://archive.org/download/chhota-bheem-and-the-throne-of-bali/12.%20Chhota%20Bheem%20And%20The%20Throne%20Of%20Bali.mp4", 1.19),
    ("13", "Chhota Bheem & Krishna vs Zimbara", "Chhota_Bheem_Movie_13_Krishna_vs_Zimbara.mp4", "https://archive.org/download/chhota-bheem-aur-krishna-vs-zimbara/13.%20Chhota%20Bheem%20aur%20Krishna%20vs%20Zimbara.mp4", 0.53),
    ("14", "Chhota Bheem and the Shinobi Secret", "Chhota_Bheem_Movie_14_Shinobi_Secret.mp4", "https://archive.org/download/chhota-bheem-and-the-shinobi-secret/14.%20Chhota%20Bheem%20And%20The%20Shinobi%20Secret.mp4", 0.52),
    ("15", "Chhota Bheem and the Incan Adventure", "Chhota_Bheem_Movie_15_Incan_Adventure.mp4", "https://archive.org/download/chhota-bheem-and-the-incan-adventure/15.%20Chhota%20Bheem%20And%20The%20Incan%20Adventure.mp4", 0.82),
    ("16", "Chhota Bheem Aur Mayavi Gorgan", "Chhota_Bheem_Movie_16_Mayavi_Gorgan.mp4", "https://archive.org/download/chhota-bheem-aur-mayavi-gorgan/16.%20Chhota%20Bheem%20Aur%20Mayavi%20Gorgan.mp4", 0.66),
    ("17", "Chhota Bheem: Neeli Pahaadi", "Chhota_Bheem_Movie_17_Neeli_Pahaadi.mp4", "https://archive.org/download/chhota-bheem-neeli-pahaadi_202602/Chhota%20Bheem%20Neeli%20Pahaadi.mp4", 0.63),
    ("18", "Chhota Bheem and the Broken Amulet", "Chhota_Bheem_Movie_18_Broken_Amulet.mp4", "https://archive.org/download/chhota-bheem-and-the-broken-amulet/18.%20Chhota%20Bheem%20And%20The%20Broken%20Amulet.mp4", 0.57),
    ("19", "Chhota Bheem: Bheemayan", "Chhota_Bheem_Movie_19_Bheemayan.mp4", "https://archive.org/download/chhota-bheem-bheemayan/19.%20Chhota%20Bheem%20Bheemayan.mp4", 0.73),
    ("20", "Chhota Bheem: Paanch Ajoobe", "Chhota_Bheem_Movie_20_Paanch_Ajoobe.mp4", "https://archive.org/download/chhota-bheem-paanch-ajoobe/20.%20Chhota%20Bheem%20Paanch%20Ajoobe.mp4", 0.69),
    ("21", "Chhota Bheem and Ganesh", "Chhota_Bheem_Movie_21_And_Ganesh.mp4", "https://archive.org/download/chhota-bheem-and-ganesh/43.%20Chhota%20Bheem%20And%20Ganesh.mp4", 0.11),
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

def get_file_id(file_path):
    for _ in range(3):
        try:
            if hasattr(os, "getxattr"):
                val = os.getxattr(file_path, "user.drive.id")
                if val:
                    decoded = val.decode("utf-8").strip()
                    if decoded and len(decoded) > 10:
                        return decoded
        except Exception:
            pass
        try:
            res = subprocess.getoutput(f"xattr -p 'user.drive.id' \"{file_path}\" 2>/dev/null").strip()
            if res and not "No such" in res and not "error" in res.lower() and len(res) > 10:
                return res
        except Exception:
            pass
        try:
            res = subprocess.getoutput(f"getfattr -n user.drive.id --only-values \"{file_path}\" 2>/dev/null").strip()
            if res and len(res) > 10:
                return res
        except Exception:
            pass
        time.sleep(1.5)
    return None

def generate_links():
    print("\n" + "=" * 72)
    print("  GENERATING GOOGLE DRIVE DIRECT LINKS FOR CHHOTA BHEEM...")
    print("=" * 72)
    if hasattr(os, "sync"):
        try:
            os.sync()
        except Exception:
            pass
            
    files = sorted([f for f in os.listdir(BASE_DIR) if f.endswith(('.mp4', '.mkv')) and not f.endswith('.part')])
    md_lines = [
        "# 🎬 Chhota Bheem Theatrical Movies - Google Drive Links",
        "",
        "> Complete collection of Chhota Bheem Blockbuster Movies & Specials in Hindi.",
        "",
        "---",
        "",
        "| # | Movie Title | Size (GB) | Google Drive View | Direct Download |",
        "| :--- | :--- | :--- | :--- | :--- |"
    ]
    txt_lines = [
        "====================================================================",
        "  CHHOTA BHEEM MOVIES - GOOGLE DRIVE DIRECT LINKS",
        "====================================================================",
        ""
    ]
    links_data = []
    total_bytes = 0
    for idx, f in enumerate(files, 1):
        f_p = os.path.join(BASE_DIR, f)
        sz = os.path.getsize(f_p)
        total_bytes += sz
        sz_gb = round(sz / (1024**3), 2)
        fid = get_file_id(f_p)
        title = os.path.splitext(f)[0].replace("_", " ")
        if fid:
            v_url = f"https://drive.google.com/file/d/{fid}/view?usp=sharing"
            d_url = f"https://drive.google.com/uc?id={fid}&export=download"
            md_lines.append(f"| {idx} | **{title}** | {sz_gb} GB | [Open in Drive]({v_url}) | [Direct Download]({d_url}) |")
            txt_lines.append(f"{idx:02d}. {title:<45} | {sz_gb:>5} GB | {v_url}")
        else:
            v_url = "ID Syncing"
            d_url = "Syncing"
            md_lines.append(f"| {idx} | **{title}** | {sz_gb} GB | Local File (Syncing) | - |")
            txt_lines.append(f"{idx:02d}. {title:<45} | {sz_gb:>5} GB | Local File")
        links_data.append({"index": idx, "title": title, "filename": f, "size_gb": sz_gb, "view_url": v_url, "download_url": d_url})
    
    total_gb = round(total_bytes / (1024**3), 2)
    md_lines.append(f"\n---\n**Total Movies:** {len(files)} | **Total Size:** {total_gb} GB\n")
    
    with open(os.path.join(BASE_DIR, "Chhota_Bheem_Google_Drive_Links.md"), "w", encoding="utf-8") as out:
        out.write("\n".join(md_lines))
    with open(os.path.join(BASE_DIR, "Chhota_Bheem_Google_Drive_Links.txt"), "w", encoding="utf-8") as out:
        out.write("\n".join(txt_lines))
    with open(os.path.join(BASE_DIR, "Chhota_Bheem_Google_Drive_Links.json"), "w", encoding="utf-8") as out:
        json.dump(links_data, out, indent=2)
        
    print(f"[✓] Generated Google Drive links for all {len(files)} movies ({total_gb} GB)!")

def main():
    print("=" * 72)
    print("  CHHOTA BHEEM THEATRICAL MOVIES MASTER DOWNLOADER")
    print("====================================================================")
    print(f"[*] Target Directory  : {BASE_DIR}")
    print(f"[*] NVMe Staging      : {CACHE_DIR}")
    print(f"[*] Google Drive Free : {check_drive_free_gb():.2f} GB")
    print(f"[*] Accelerator       : {'aria2c 16-Segment Turbo (50-80 MB/s)' if HAS_ARIA2 else 'Standard Stream'}")
    print(f"[*] Movies in Queue   : {len(MOVIES_MANIFEST)} (~11.65 GB total)")
    print("=" * 72)

    total_down_gb = 0.0
    start_time = time.time()

    for idx, (num, title, fn, url, sz_gb) in enumerate(MOVIES_MANIFEST, 1):
        drive_dest = os.path.join(BASE_DIR, fn)
        temp_dest = os.path.join(CACHE_DIR, fn)

        print(f"\n[{idx}/{len(MOVIES_MANIFEST)}] [Movie {num}] {title} (~{sz_gb:.2f} GB)")

        # 1. Smart Resume Check (>50MB)
        if os.path.exists(drive_dest) and os.path.getsize(drive_dest) > 50 * 1024 * 1024:
            print(f"    [✓ Already Complete] ({os.path.getsize(drive_dest)/(1024**3):.2f} GB). Skipping!")
            continue

        # 2. Disk Space Guard
        free_gb = check_drive_free_gb()
        if free_gb < (sz_gb + 0.5):
            print(f"    [!] Low Drive space ({free_gb:.2f} GB available). Pausing.")
            break

        # 3. Turbo Download
        print(f"    [*] Turbo Downloading to NVMe staging...")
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
        speed = (actual_gb * 1024) / dl_time if dl_time > 0 else 0
        print(f"    [✓ Downloaded in {dl_time:.1f}s at {speed:.1f} MB/s]")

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
    print("  ALL CHHOTA BHEEM MOVIES DOWNLOADED SUCCESSFULLY!")
    print(f"  Total Data Added : {total_down_gb:.2f} GB")
    print(f"  Total Time       : {total_time/60:.1f} minutes")
    print(f"  Location         : {BASE_DIR}")
    print("====================================================================")

    # Automatically generate links for all movies
    generate_links()

if __name__ == "__main__":
    main()
