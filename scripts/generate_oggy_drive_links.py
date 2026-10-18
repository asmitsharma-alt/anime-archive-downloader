#!/usr/bin/env python3
"""
Generate Individual Google Drive Links for Oggy and the Cockroaches (Videos Only)
=================================================================================
- Scans /content/drive/MyDrive/oggy_archive/ (auto-detects Oggy_Archive or similar).
- Strictly includes ONLY video files (.mp4, .mkv, .avi, .mov, .wmv, .m4v).
- Automatically ignores all non-video files (.txt, .md, .json, .jpg, .zip, .part).
- Traverses both root folder and all season subdirectories recursively.
- Extracts Google Drive File ID for each individual video using FUSE xattr.
- Generates 3 link files inside the folder:
  1. Oggy_Google_Drive_Links.md  (Clickable Markdown table with titles & sizes)
  2. Oggy_Google_Drive_Links.txt (Clean plain text list of video links)
  3. Oggy_Google_Drive_Links.json (Structured JSON data)
"""

import os
import sys
import json
import subprocess
import shutil
import time
import re

# 1. Mount Google Drive if in Colab
try:
    from google.colab import drive
    if not os.path.exists('/content/drive/MyDrive'):
        print("[*] Mounting Google Drive...")
        drive.mount('/content/drive')
    
    candidates = [
        "/content/drive/MyDrive/oggy_archive",
        "/content/drive/MyDrive/Oggy_Archive",
        "/content/drive/MyDrive/Oggy_Hindi_Archive",
        "/content/drive/MyDrive/Oggy_and_the_Cockroaches_Hindi",
        "/content/drive/MyDrive/Oggy"
    ]
    BASE_DIR = None
    for c in candidates:
        if os.path.exists(c):
            BASE_DIR = c
            break
    if not BASE_DIR:
        BASE_DIR = candidates[0]
except ImportError:
    candidates = [
        os.path.abspath("./oggy_archive"),
        os.path.abspath("./Oggy_Archive"),
        os.path.abspath("./Oggy_Hindi_Archive")
    ]
    BASE_DIR = None
    for c in candidates:
        if os.path.exists(c):
            BASE_DIR = c
            break
    if not BASE_DIR:
        BASE_DIR = candidates[0]

if not os.path.exists(BASE_DIR):
    os.makedirs(BASE_DIR, exist_ok=True)

print("=" * 72)
print("  OGGY & THE COCKROACHES ARCHIVE - GOOGLE DRIVE VIDEO LINKS GENERATOR")
print("=" * 72)
print(f"[*] Target Directory: {BASE_DIR}")

# 2. Install xattr utility on Linux if missing
if os.name != "nt" and not shutil.which("xattr"):
    print("[*] Installing xattr utility...")
    try:
        subprocess.run(["apt-get", "update", "-qq"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["apt-get", "install", "-y", "-qq", "xattr"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

def get_file_id(file_path):
    for _ in range(3):
        # 1. Native os.getxattr (fastest)
        try:
            if hasattr(os, "getxattr"):
                val = os.getxattr(file_path, "user.drive.id")
                if val:
                    decoded = val.decode("utf-8").strip()
                    if decoded and len(decoded) > 10:
                        return decoded
        except Exception:
            pass

        # 2. xattr CLI tool
        try:
            res = subprocess.getoutput(f"xattr -p 'user.drive.id' \"{file_path}\" 2>/dev/null").strip()
            if res and not "No such" in res and not "error" in res.lower() and len(res) > 10:
                return res
        except Exception:
            pass

        # 3. getfattr CLI tool
        try:
            res = subprocess.getoutput(f"getfattr -n user.drive.id --only-values \"{file_path}\" 2>/dev/null").strip()
            if res and len(res) > 10:
                return res
        except Exception:
            pass

        time.sleep(1.5)

    return None

def natural_sort_key(s):
    return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]

# Flush filesystem buffers
if hasattr(os, "sync"):
    try:
        os.sync()
    except Exception:
        pass

# 3. Strictly scan for VIDEO files only
VIDEO_EXTENSIONS = ('.mp4', '.mkv', '.avi', '.mov', '.wmv', '.m4v')
video_files = []

for root, _, files in os.walk(BASE_DIR):
    for f in files:
        if f.lower().endswith(VIDEO_EXTENSIONS) and not f.endswith('.part') and not f.endswith('.aria2'):
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, BASE_DIR)
            video_files.append((rel_path, full_path))

video_files.sort(key=lambda x: natural_sort_key(x[0]))

print(f"\n[*] Filtered for Videos Only: Found {len(video_files)} video files.")
if not video_files:
    print(f"[!] No video files found in {BASE_DIR}. Please verify files are present.")
    sys.exit(0)

print("[*] Extracting Google Drive File IDs for all Oggy videos...")

md_lines = [
    "# 🎬 Oggy & The Cockroaches - Google Drive Video Links",
    "",
    "> Complete collection of Oggy & The Cockroaches episodes & movies stored in Google Drive (Videos Only).",
    "",
    "---",
    "",
    "| # | Video Title / File | Size | Google Drive View | Direct Download |",
    "| :--- | :--- | :--- | :--- | :--- |"
]

txt_lines = [
    "====================================================================",
    "  OGGY & THE COCKROACHES - GOOGLE DRIVE DIRECT VIDEO LINKS",
    "====================================================================",
    ""
]

links_data = []
total_bytes = 0

for idx, (rel_name, full_path) in enumerate(video_files, 1):
    sz_bytes = os.path.getsize(full_path)
    total_bytes += sz_bytes
    sz_mb = sz_bytes / (1024**2)
    sz_str = f"{sz_mb/1024:.2f} GB" if sz_mb >= 1024 else f"{sz_mb:.1f} MB"

    file_id = get_file_id(full_path)
    clean_title = os.path.splitext(os.path.basename(rel_name))[0].replace("_", " ")

    if file_id:
        view_url = f"https://drive.google.com/file/d/{file_id}/view?usp=sharing"
        dl_url = f"https://drive.google.com/uc?id={file_id}&export=download"
    else:
        view_url = "ID Unavailable (Drive syncing)"
        dl_url = "Unavailable"

    item = {
        "index": idx,
        "title": clean_title,
        "relative_path": rel_name,
        "filename": os.path.basename(rel_name),
        "size": sz_str,
        "size_bytes": sz_bytes,
        "file_id": file_id or "",
        "view_url": view_url,
        "download_url": dl_url
    }
    links_data.append(item)

    if file_id:
        md_lines.append(f"| {idx} | **{clean_title}**<br>`{rel_name}` | {sz_str} | [Open in Drive]({view_url}) | [Direct Download]({dl_url}) |")
        txt_lines.append(f"{idx:03d}. {clean_title:<50} | {sz_str:>8} | {view_url}")
    else:
        md_lines.append(f"| {idx} | **{clean_title}**<br>`{rel_name}` | {sz_str} | Local File | - |")
        txt_lines.append(f"{idx:03d}. {clean_title:<50} | {sz_str:>8} | Local File (Syncing)")

total_gb = round(total_bytes / (1024**3), 2)
md_lines.append("\n---\n")
md_lines.append(f"**Total Videos:** {len(video_files)} | **Total Size:** {total_gb} GB\n")

# Save files directly into the oggy folder
md_file = os.path.join(BASE_DIR, "Oggy_Google_Drive_Links.md")
txt_file = os.path.join(BASE_DIR, "Oggy_Google_Drive_Links.txt")
json_file = os.path.join(BASE_DIR, "Oggy_Google_Drive_Links.json")

with open(md_file, "w", encoding="utf-8") as out_f:
    out_f.write("\n".join(md_lines))

with open(txt_file, "w", encoding="utf-8") as out_f:
    out_f.write("\n".join(txt_lines))

with open(json_file, "w", encoding="utf-8") as out_f:
    json.dump(links_data, out_f, indent=2)

print("\n" + "=" * 72)
print("  SUCCESSFULLY GENERATED OGGY GOOGLE DRIVE VIDEO LINKS!")
print("=" * 72)
print(f"[*] Total Videos Processed   : {len(video_files)} ({total_gb} GB)")
print(f"[✓] Markdown Table File      : {md_file}")
print(f"[✓] Plain Text Link List     : {txt_file}")
print(f"[✓] Structured JSON File     : {json_file}")
print("=" * 72)

if links_data:
    print("\n[Preview Sample of Generated Links]:")
    for item in links_data[:5]:
        print(f"  • {item['filename']} ({item['size']}) -> {item['view_url']}")

print(f"\n[*] All files have been saved inside: {BASE_DIR}/")
