#!/usr/bin/env python3
"""
Generate Individual Google Drive Links for Doraemon 1080p Movies (34 Films)
============================================================================
- Scans /content/drive/MyDrive/Doraemon_Movies_Hindi/
- Extracts Google Drive File ID for every individual 1080p movie using FUSE xattr.
- Generates 3 formatted link files:
  1. Doraemon_Movies_Google_Drive_Links.md  (Clickable Markdown Table with titles & GB sizes)
  2. Doraemon_Movies_Google_Drive_Links.txt (Plain text list for quick copy-pasting)
  3. Doraemon_Movies_Google_Drive_Links.json (Structured JSON with IDs, direct download & view URLs)
- Saves output directly to Google Drive.
"""

import os
import sys
import json
import subprocess
import shutil
import re

# Check if running in Colab
is_colab = False
try:
    from google.colab import drive
    is_colab = True
    if not os.path.exists('/content/drive/MyDrive'):
        print("[*] Mounting Google Drive...")
        drive.mount('/content/drive')
except ImportError:
    pass

BASE_DIR = "/content/drive/MyDrive/Doraemon_Movies_Hindi"
if not os.path.exists(BASE_DIR):
    BASE_DIR = os.path.abspath("./Doraemon_Movies_Hindi")

print("=" * 72)
print("  DORAEMON 1080p THEATRICAL MOVIES GOOGLE DRIVE LINKS GENERATOR")
print("=" * 72)
print(f"[*] Target Directory: {BASE_DIR}")

if not os.path.exists(BASE_DIR):
    print(f"[!] Error: {BASE_DIR} not found. Please verify Google Drive is mounted.")
    sys.exit(1)

# Ensure xattr utility is installed if on Linux
if os.name != "nt" and not shutil.which("xattr"):
    print("[*] Installing xattr utility...")
    try:
        subprocess.run(["apt-get", "update", "-qq"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["apt-get", "install", "-y", "-qq", "xattr"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

def get_file_id(file_path):
    # 1. Native os.getxattr (fastest, stdlib)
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

    return None

def movie_sort_key(name):
    m = re.search(r'Movie_?(\d+)', name, re.I)
    if m:
        return int(m.group(1))
    m2 = re.search(r'^\d+', name)
    if m2:
        return int(m2.group(0))
    return 999

files = sorted([f for f in os.listdir(BASE_DIR) if f.endswith(('.mp4', '.mkv')) and not f.endswith('.part')], key=movie_sort_key)

print(f"\n[*] Found {len(files)} movie files. Extracting Google Drive File IDs...")

md_lines = [
    "# 🎬 Doraemon Hindi Theatrical Movies (1080p Full HD) - Google Drive Links",
    "",
    "> Complete collection of Doraemon 1080p Theatrical Movies in official Hindi dub.",
    "",
    "---",
    "",
    "| # | Movie Title / File Name | Size (GB) | Google Drive View | Direct Download |",
    "| :--- | :--- | :--- | :--- | :--- |"
]

txt_lines = [
    "====================================================================",
    "  DORAEMON 1080p MOVIES - GOOGLE DRIVE DIRECT LINKS",
    "====================================================================",
    ""
]

links_data = []
total_bytes = 0

for idx, f in enumerate(files, 1):
    f_path = os.path.join(BASE_DIR, f)
    sz_bytes = os.path.getsize(f_path)
    total_bytes += sz_bytes
    sz_gb = round(sz_bytes / (1024**3), 2)
    file_id = get_file_id(f_path)

    clean_title = f.replace(".mp4", "").replace(".mkv", "").replace("Doraemon_Movie_", "Movie ").replace("_", " ")

    if file_id:
        view_url = f"https://drive.google.com/file/d/{file_id}/view?usp=sharing"
        dl_url = f"https://drive.google.com/uc?id={file_id}&export=download"
    else:
        view_url = "ID Unavailable (Run in Colab)"
        dl_url = "ID Unavailable"

    item = {
        "index": idx,
        "title": clean_title,
        "filename": f,
        "size_gb": sz_gb,
        "file_id": file_id or "",
        "view_url": view_url,
        "download_url": dl_url
    }
    links_data.append(item)

    if file_id:
        md_lines.append(f"| {idx} | **{clean_title}**<br>`{f}` | {sz_gb} GB | [Open in Drive]({view_url}) | [Direct Download]({dl_url}) |")
        txt_lines.append(f"{idx:02d}. {clean_title:<45} | {sz_gb:>5} GB | {view_url}")
    else:
        md_lines.append(f"| {idx} | **{clean_title}**<br>`{f}` | {sz_gb} GB | Local File | - |")
        txt_lines.append(f"{idx:02d}. {clean_title:<45} | {sz_gb:>5} GB | Local Path: {f_path}")

md_lines.append("\n---\n")
total_gb = round(total_bytes / (1024**3), 2)
md_lines.append(f"**Total Movies:** {len(files)} | **Total Size:** {total_gb} GB\n")

# Save files to Google Drive folder
md_file = os.path.join(BASE_DIR, "Doraemon_Movies_Google_Drive_Links.md")
txt_file = os.path.join(BASE_DIR, "Doraemon_Movies_Google_Drive_Links.txt")
json_file = os.path.join(BASE_DIR, "Doraemon_Movies_Google_Drive_Links.json")

with open(md_file, "w", encoding="utf-8") as out_f:
    out_f.write("\n".join(md_lines))

with open(txt_file, "w", encoding="utf-8") as out_f:
    out_f.write("\n".join(txt_lines))

with open(json_file, "w", encoding="utf-8") as out_f:
    json.dump(links_data, out_f, indent=2)

print("\n" + "=" * 72)
print("  SUCCESSFULLY GENERATED ALL DORAEMON MOVIES GOOGLE DRIVE LINKS!")
print("=" * 72)
print(f"[*] Total Movies Processed   : {len(files)} ({total_gb} GB)")
print(f"[✓] Markdown Table File      : {md_file}")
print(f"[✓] Plain Text Link List     : {txt_file}")
print(f"[✓] Structured JSON File     : {json_file}")
print("=" * 72)

# Print preview
print("\n[Preview Sample of Generated Links]:")
for item in links_data[:5]:
    print(f"  • {item['filename']} ({item['size_gb']} GB) -> {item['view_url']}")

print("\n[*] All files have been saved directly inside your Google Drive folder:")
print(f"    {BASE_DIR}/")
