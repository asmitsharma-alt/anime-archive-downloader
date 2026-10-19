---
name: anime-archive-downloader
description: >-
  High-speed streaming, scraping, and downloading of anime series (Doraemon TV Seasons 01-22,
  Shinchan Seasons 01-19, Pokemon Seasons 01-27) and theatrical films (34 Doraemon 1080p Movies)
  in Hindi dub. Generates ready-to-run 1-line Google Colab commands, manages 16x multi-connection
  aria2c turbo downloads, unpacks season archive packs, and bypasses HubCloud/Codedew/PixelDrain links.
---

# Anime Archive Downloader

A specialized skill for downloading complete anime collections (episodes and theatrical films) in official Hindi dubs. Operates either directly inside Google Colab (streaming directly to Google Drive at cloud speeds) or on local environments.

---

## Overview

This skill encapsulates the automated downloading, bypass scrapers, and turbo acceleration pipelines for:
1. **Doraemon TV Series**: Complete collection across all 22 seasons (>1,200 individual episodes in Hindi).
2. **Doraemon Theatrical Movies**: 34 remastered movies in 1080p Full HD Amazon WEB-DL with official Hindi 2.0 audio.
3. **Shinchan TV Series**: Seasons 01 to 19 (>800 episodes in official Hindi dub).
4. **Pokemon TV Series**: Seasons 01 through 27 in Hindi.
5. **Link Resolution & Bypass**: Unlocks direct streams from HubCloud, Codedew, GamerXyt, PixelDrain, and Internet Archive.
6. **16x Turbo Acceleration**: Uses multi-chunk `aria2c` segmented streaming to boost throttled single-connection speeds (5 MB/s) to **50–80 MB/s**.

---

## Quick Start: Google Colab 1-Line Commands

To download without consuming local bandwidth or hard drive space, run these commands in a [Google Colab](https://colab.research.google.com/) notebook cell. They automatically mount Google Drive and save directly to your account.

### 1. Doraemon Hindi TV Series (All 22 Seasons - 10 Parallel Connections)
```python
!curl -sL https://paste.rs/LTAu5 | python3
```
*To download a specific season range (e.g., Seasons 1 to 5):*
```python
!curl -sL https://paste.rs/LTAu5 > run.py && python3 run.py 1-5
```

### 2. Doraemon Theatrical Movies (34 Movies in 1080p - 16x Turbo Speed)
```python
!curl -sL https://paste.rs/eIYfO | python3
```
*To download specific movies (e.g., Movie 1, 4, 6, 10 or 1-10):*
```python
!curl -sL https://paste.rs/eIYfO > run_movies.py && python3 run_movies.py 1,4,6,10
```

### 2b. Doraemon Remaining & Modern Movies (Stand by Me 1 & 2, Sky Utopia, Earth Symphony, Little Star Wars 2021)
```python
!curl -sL https://paste.rs/zXyCJ | python3
```

### 2c. Generate Individual Google Drive Links for Doraemon Movies
```python
!curl -sL https://paste.rs/b3I6G | python3
```

### 3. Shinchan Hindi TV Series (Seasons 01 to 15 / 620 Episodes)
```python
!curl -sL https://paste.rs/jpnIU | python3
```
*To download a specific season range (e.g., Seasons 1 to 5, or Seasons 12 to 15):*
```python
!curl -sL https://paste.rs/jpnIU > run_shinchan.py && python3 run_shinchan.py 1-5
```

### 3b. Generate Individual Google Drive Links for Shinchan Episodes
```python
!curl -sL https://paste.rs/bPkDz | python3
```

### 3c. Shinchan Theatrical Movies & Specials (15 Movies & Specials in Hindi - 16x Turbo Speed)
```python
!curl -sL https://paste.rs/pvG7D | python3
```
*To download specific movies (e.g., Movie 4, 8, 13, 29, 31, 33):*
```python
!curl -sL https://paste.rs/pvG7D > run_shinchan_movies.py && python3 run_shinchan_movies.py 4,8,13,29,31,33
```

### 3d. Generate Individual Google Drive Links for Shinchan Movies
```python
!curl -sL https://paste.rs/b9xFD | python3
```

### 4. Pokemon Hindi Series (Seasons 01 to 27)
```python
!curl -sL https://paste.rs/KTCuL | python3
```

### 4b. Generate Individual Google Drive Links for Pokemon (Videos Only)
```python
!curl -sL https://paste.rs/yR7wK | python3
```

### 5. Generate Individual Google Drive Links for Chhota Bheem Archive
```python
!curl -sL https://paste.rs/VKehi | python3
```

### 6. Generate Individual Google Drive Links for Oggy & The Cockroaches (Videos Only)
```python
!curl -sL https://paste.rs/UHhOQ | python3
```

---

## Utility Scripts

The skill includes standalone CLI scripts located in `scripts/`:

### 1. `scripts/download_doraemon_episodes.py`
Downloads TV episodes with 10 parallel workers, skips existing files, and extracts zip packs into loose episodes.
```bash
# Download all 22 seasons
python scripts/download_doraemon_episodes.py --seasons all --parallel 10

# Download specific seasons to custom directory
python scripts/download_doraemon_episodes.py --seasons 1-5 --dest "D:/Anime/Doraemon"
```

### 2. `scripts/download_doraemon_movies.py`
Leverages `aria2c` 16-connection chunking to download 1080p theatrical films at 50–80 MB/s.
```bash
# Download all 34 Hindi 1080p movies
python scripts/download_doraemon_movies.py --movies all --connections 16

# Download specific movie numbers
python scripts/download_doraemon_movies.py --movies 1,4,6,10
```

### 3. `scripts/download_shinchan_episodes.py`
Downloads 620 Shinchan episodes with 10 parallel connections into categorized season folders.
```bash
# Download all available Shinchan seasons
python scripts/download_shinchan_episodes.py --seasons all --parallel 10

# Download specific seasons
python scripts/download_shinchan_episodes.py --seasons 1-5 --dest "D:/Anime/Shinchan"
```

### 4. `scripts/download_pokemon_seasons.py`
Batch downloads Pokemon season packages with resume support.
```bash
# Download all 27 Pokemon seasons
python scripts/download_pokemon_seasons.py --seasons all --parallel 3
```

### 5. `scripts/resolve_anime_links.py`
Resolves and bypasses intermediate ad walls (Codedew, HubCloud, GamerXyt).
```bash
python scripts/resolve_anime_links.py --url "https://codedew.com/zipper/?url=..." --output resolved.json
```

---

## Architecture & Workflows

### Google Drive FUSE Safety Pattern
Direct multi-threaded writing into `/content/drive/` causes FUSE locks and deadlocks. All scripts implement an NVMe caching pattern:
1. Stream into local Colab NVMe cache (`/content/temp_*`).
2. Verify file completion and size.
3. Move atomically to `/content/drive/MyDrive/...` via `shutil.move()`.

### Pack Unpacking & Storage Deduplication
For seasons provided as archived zip packs (e.g., Seasons 15–21), the worker unzips loose video files directly into designated season directories and immediately deletes the `.zip` archive, ensuring zero duplicate storage consumption on Google Drive.

### Multi-Stream Speed Boost (Archive.org)
Internet Archive caps single-thread connections at ~5 MB/s. Because Archive.org supports `HTTP 206 Partial Content`, `aria2c -x 16 -s 16 -k 1M` splits the transfer across 16 concurrent HTTP streams, reaching 50–80 MB/s.

---

## Reference Files

- [Manifests](file:///C:/Users/admin/.agents/skills/anime-archive-downloader/references/manifests.json): Complete JSON catalog of all 34 movies, season packs, and Season 22 direct links.
- [Colab Commands](file:///C:/Users/admin/.agents/skills/anime-archive-downloader/references/colab_commands.md): Cheat sheet of 1-line commands and parameters.
- [Bypass Guide](file:///C:/Users/admin/.agents/skills/anime-archive-downloader/references/bypass_guide.md): Technical breakdown of link bypasses and headers.

---

## Common Mistakes & Troubleshooting

1. **PixelDrain 404 / Token Expiration**:
   - *Problem*: PixelDrain links for older uploads can occasionally expire.
   - *Fix*: Use `scripts/resolve_anime_links.py` or check `references/manifests.json` for Cloudflare R2 / Google UserContent fallbacks.
2. **Colab Drive Space Full**:
   - *Problem*: Google Drive free quota drops below 10 GB.
   - *Fix*: The scripts check free space before downloading. Use `--seasons` or `--movies` to download in smaller batches.
3. **`aria2c` Missing on Windows**:
   - *Problem*: `aria2c` is not installed on Windows local terminal.
   - *Fix*: The movie script automatically falls back to native Python chunked streaming if `aria2c` is not present in PATH.
