#!/usr/bin/env python3
"""
Generate Individual Google Drive Links for all 620 Shinchan Episodes
=====================================================================
- Scans /content/drive/MyDrive/Shinchan_Hindi_Episodes/
- Extracts Google Drive File ID for every individual episode using FUSE xattr.
- Generates 3 formatted link files:
  1. Shinchan_Google_Drive_Links.md  (Clickable Markdown Links & Tables)
  2. Shinchan_Google_Drive_Links.txt (Plain text list for easy copy-pasting)
  3. Shinchan_Google_Drive_Links.json (Structured JSON with IDs, direct download & view URLs)
- Saves output directly to Google Drive.
"""

import os
import sys
import json
import subprocess
import shutil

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

BASE_DIR = "/content/drive/MyDrive/Shinchan_Hindi_Episodes"
if not os.path.exists(BASE_DIR):
    BASE_DIR = os.path.abspath("./Shinchan_Hindi_Episodes")

print("=" * 72)
print("  SHINCHAN GOOGLE DRIVE INDIVIDUAL LINKS GENERATOR")
print("=" * 72)
print(f"[*] Target Directory: {BASE_DIR}")

if not os.path.exists(BASE_DIR):
    print(f"[!] Error: {BASE_DIR} not found. Please mount Google Drive.")
    sys.exit(1)

# Ensure xattr utility is installed if on Linux
if os.name != "nt" and not shutil.which("xattr"):
    print("[*] Installing xattr utility...")
    try:
        subprocess.run(["apt-get", "update", "-qq"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["apt-get", "install", "-y", "-qq", "xattr"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        pass

def get_file_id(file_path):
    for _ in range(3):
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

        time.sleep(1)

    return None

if hasattr(os, "sync"):
    try:
        os.sync()
    except Exception:
        pass

seasons = sorted([d for d in os.listdir(BASE_DIR) if os.path.isdir(os.path.join(BASE_DIR, d)) and d.startswith("Season")])
if not seasons:
    seasons = ["."]

total_episodes = 0
links_data = []

print("\n[*] Scanning episodes and extracting Google Drive File IDs...")

md_lines = [
    "# 🎬 Shinchan Hindi All Episodes - Google Drive Links",
    "",
    "> Complete collection of Shinchan Hindi Dubbed Episodes stored in Google Drive.",
    "",
    "---",
    ""
]

txt_lines = [
    "====================================================================",
    "  SHINCHAN HINDI ALL EPISODES - GOOGLE DRIVE DIRECT LINKS",
    "====================================================================",
    ""
]

for season in seasons:
    s_path = os.path.join(BASE_DIR, season) if season != "." else BASE_DIR
    s_title = season if season != "." else "Episodes"
    
    files = sorted([f for f in os.listdir(s_path) if f.endswith(('.mp4', '.mkv')) and not f.endswith('.part')])
    if not files:
        continue
    
    print(f"[+] Processing {s_title} ({len(files)} episodes)...")
    md_lines.append(f"## {s_title} ({len(files)} Episodes)\n")
    md_lines.append("| Episode | File Name | Size (MB) | Google Drive Link | Direct Download |")
    md_lines.append("| :--- | :--- | :--- | :--- | :--- |")
    
    txt_lines.append(f"\n--- {s_title} ({len(files)} Episodes) ---")
    
    for f in files:
        f_path = os.path.join(s_path, f)
        sz_mb = round(os.path.getsize(f_path) / (1024 * 1024), 1)
        file_id = get_file_id(f_path)
        
        if file_id:
            view_url = f"https://drive.google.com/file/d/{file_id}/view?usp=sharing"
            dl_url = f"https://drive.google.com/uc?id={file_id}&export=download"
        else:
            view_url = "ID Unavailable (Run in Colab)"
            dl_url = "ID Unavailable"

        total_episodes += 1
        item = {
            "season": s_title,
            "filename": f,
            "size_mb": sz_mb,
            "file_id": file_id or "",
            "view_url": view_url,
            "download_url": dl_url
        }
        links_data.append(item)
        
        # Markdown row
        ep_label = f.replace(".mp4", "").replace(".mkv", "")
        if file_id:
            md_lines.append(f"| **{ep_label}** | `{f}` | {sz_mb} MB | [Open in Drive]({view_url}) | [Direct Download]({dl_url}) |")
            txt_lines.append(f"{f:<35} | {sz_mb:>5} MB | {view_url}")
        else:
            md_lines.append(f"| **{ep_label}** | `{f}` | {sz_mb} MB | Local File | - |")
            txt_lines.append(f"{f:<35} | {sz_mb:>5} MB | Local Path: {f_path}")
            
    md_lines.append("\n---\n")

# Save outputs to Google Drive
md_file = os.path.join(BASE_DIR, "Shinchan_Google_Drive_Links.md")
txt_file = os.path.join(BASE_DIR, "Shinchan_Google_Drive_Links.txt")
json_file = os.path.join(BASE_DIR, "Shinchan_Google_Drive_Links.json")

with open(md_file, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines))

with open(txt_file, "w", encoding="utf-8") as f:
    f.write("\n".join(txt_lines))

with open(json_file, "w", encoding="utf-8") as f:
    json.dump(links_data, f, indent=2)

print("\n" + "=" * 72)
print("  SUCCESSFULLY GENERATED ALL GOOGLE DRIVE LINKS!")
print("=" * 72)
print(f"[*] Total Episodes Processed : {total_episodes}")
print(f"[✓] Markdown Table File      : {md_file}")
print(f"[✓] Plain Text Link List     : {txt_file}")
print(f"[✓] Structured JSON File     : {json_file}")
print("=" * 72)

# Print sample
print("\n[Preview Sample of Generated Links]:")
for item in links_data[:5]:
    print(f"  • {item['filename']} -> {item['view_url']}")

print("\n[*] All files have been saved directly inside your Google Drive folder:")
print(f"    {BASE_DIR}/")
