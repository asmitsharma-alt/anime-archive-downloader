# 🎬 Anime Archive Downloader (Agent Skill & Turbo Downloader)

[![Platform](https://img.shields.io/badge/Platform-Google%20Colab%20%7C%20Linux%20%7C%20Windows%20%7C%20macOS-blue)](#)
[![Python](https://img.shields.io/badge/Python-3.8%2B-green)](#)
[![Speed](https://img.shields.io/badge/Speed-16x%20Turbo%20%2850--80%20MB%2Fs%29-orange)](#)
[![License](https://img.shields.io/badge/License-Private-red)](#)

A high-performance **Agent Skill** and standalone CLI toolkit designed for automated, high-speed streaming and downloading of anime series and theatrical films in official **Hindi dub** (Doraemon, Shinchan, Pokemon) directly into **Google Drive** via Google Colab or onto local disk storage.

---

## 🌟 Highlights & Capabilities

- **Doraemon Hindi TV Series (Seasons 01 to 22)**: Complete run of over 1,200 episodes in official Hindi dub with 10-parallel connections, smart resume, and automatic unzipping of season packs into loose episodes.
- **Doraemon Theatrical Movies (34 Films in 1080p)**: Remastered 1080p Amazon WEB-DL with official Hindi 2.0 audio. Powered by 16-connection `aria2c` turbo acceleration (50–80 MB/s).
- **Shinchan Hindi TV Series (Seasons 01 to 19)**: 620+ episodes (~37.9 GB) categorized into individual season folders (`Season 01` to `Season 15` + modern seasons).
- **Pokemon Hindi Series (Seasons 01 to 27)**: Direct high-speed season packs from Cloudflare R2 and PixelDrain.
- **Google Drive FUSE Safety**: Streams to local NVMe SSD first, then atomically moves to Google Drive to prevent file-locking deadlocks.
- **Link Resolver & Scraper**: Bypasses intermediate ads and countdowns on Codedew, GamerXyt, HubCloud, and PixelDrain.

---

## 📦 How to Install This Skill in AI Coding Assistants

## 📦 1-Command Installation (Recommended)

You can install this skill directly into **all supported AI coding assistants** (Antigravity 2.0, Codex, Claude Code, Cursor, Gemini CLI) using the official Agent Skills CLI:

```bash
npx skills add asmitsharma-alt/anime-archive-downloader -g -y
```

### Install to a Specific Agent:
- **For Claude Code**:
  ```bash
  npx skills add asmitsharma-alt/anime-archive-downloader -g -a claude-code
  ```
- **For Codex / Antigravity**:
  ```bash
  npx skills add asmitsharma-alt/anime-archive-downloader -g -a codex
  ```
- **For Cursor**:
  ```bash
  npx skills add asmitsharma-alt/anime-archive-downloader -g -a cursor
  ```

### To Update Installed Skill Anytime:
```bash
npx skills update anime-archive-downloader
```

---

### Alternative: Manual Git Clone Install

If you prefer installing via `git clone`:

#### For Antigravity 2.0 / Codex:
```bash
git clone https://github.com/asmitsharma-alt/anime-archive-downloader.git ~/.agents/skills/anime-archive-downloader
```

#### For Claude Code:
```bash
git clone https://github.com/asmitsharma-alt/anime-archive-downloader.git ~/.claude/skills/anime-archive-downloader
```

#### For Gemini CLI:
```bash
git clone https://github.com/asmitsharma-alt/anime-archive-downloader.git ~/.gemini/skills/anime-archive-downloader
```

#### For OpenCode:
```bash
git clone https://github.com/asmitsharma-alt/anime-archive-downloader.git ~/.config/opencode/skills/anime-archive-downloader
```

#### Project-Specific / Workspace Install:
```bash
mkdir -p .agents/skills
git clone https://github.com/asmitsharma-alt/anime-archive-downloader.git .agents/skills/anime-archive-downloader
```

---

## ⚡ How to Trigger the Skill in Chat

Once installed, simply talk naturally to your AI agent. The skill activates automatically on prompts like:

- *"Download Doraemon Seasons 1 to 5 in Hindi"*
- *"Give me the Colab 1-liner to download all Doraemon 1080p movies"*
- *"Download Shinchan Season 1 to present in Hindi"*
- *"Download Pokemon Season 4 in Hindi"*
- *"Bypass this HubCloud anime link"*

---

## 🚀 Instant Google Colab 1-Line Commands (Zero Local Disk Usage)

Copy and paste these commands directly into any standard [Google Colab](https://colab.research.google.com/) notebook cell. They automatically mount Google Drive and save files directly to your cloud storage.

### 1. Doraemon TV Series (All 22 Seasons - 10 Parallel)
```python
!curl -sL https://paste.rs/LTAu5 | python3
```
*To download a specific season range:*
```python
!curl -sL https://paste.rs/LTAu5 > run_doraemon.py && python3 run_doraemon.py 1-5
```

### 2. Doraemon Theatrical Movies (34 Movies in 1080p - 16x Turbo aria2c)
```python
!curl -sL https://paste.rs/eIYfO | python3
```
*To download specific movies (e.g. 1, 4, 6, 10):*
```python
!curl -sL https://paste.rs/eIYfO > run_movies.py && python3 run_movies.py 1,4,6,10
```

### 2b. Doraemon Remaining & Modern Movies (Stand by Me 1 & 2, Sky Utopia, Earth Symphony, Little Star Wars 2021)
```python
!curl -sL https://paste.rs/zXyCJ | python3
```
*Downloads the 6 additional films that bring the collection to 40+ complete movies.*

### 2c. Generate Individual Google Drive Links for Doraemon Movies
```python
!curl -sL https://paste.rs/b3I6G | python3
```

### 3. Shinchan Hindi TV Series (620 Episodes - 10 Parallel)
```python
!curl -sL https://paste.rs/jpnIU | python3
```
*To download specific seasons (e.g. Seasons 1 to 5, or 12 to 15):*
```python
!curl -sL https://paste.rs/jpnIU > run_shinchan.py && python3 run_shinchan.py 1-5
```

### 3b. Generate Individual Google Drive Links for Shinchan Episodes
```python
!curl -sL https://paste.rs/bPkDz | python3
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

## 💻 Local Command-Line (CLI) Usage

You can also run the scripts locally on Windows, macOS, or Linux.

### Prerequisites
```bash
pip install tqdm
# Optional: Install aria2 for 16x turbo speeds
# Linux: sudo apt-get install aria2
# macOS: brew install aria2
# Windows: winget install aria2.aria2
```

### Run Standalone Scripts

```bash
# Doraemon TV Series
python scripts/download_doraemon_episodes.py --seasons all --parallel 10 --dest "./Doraemon"

# Doraemon 1080p Theatrical Movies
python scripts/download_doraemon_movies.py --movies all --connections 16 --dest "./Movies"

# Shinchan TV Series
python scripts/download_shinchan_episodes.py --seasons all --parallel 10 --dest "./Shinchan"

# Pokemon TV Series
python scripts/download_pokemon_seasons.py --seasons all --parallel 3 --dest "./Pokemon"

# Bypass & Resolve Anime Download Links
python scripts/resolve_anime_links.py --url "https://codedew.com/zipper/?url=..." --output resolved.json
```

---

## 📂 Repository Structure

```
anime-archive-downloader/
├── SKILL.md                             # Agent skill specification & prompt system
├── README.md                            # Complete setup & installation guide
├── .gitignore                           # Git ignore rules
├── scripts/
│   ├── download_doraemon_episodes.py    # 10-parallel TV series downloader (Seasons 1-22)
│   ├── download_doraemon_movies.py      # 16x aria2c turbo movie downloader (34 Movies)
│   ├── download_shinchan_episodes.py    # 10-parallel Shinchan downloader (620 episodes)
│   ├── download_pokemon_seasons.py      # Multi-season Pokemon downloader (Seasons 1-27)
│   └── resolve_anime_links.py           # Link bypasser & scraper (HubCloud/Codedew/PixelDrain)
└── references/
    ├── manifests.json                   # Consolidated database of all episodes & movies
    ├── colab_commands.md                # Cheat sheet of 1-line Colab commands
    └── bypass_guide.md                  # Deep technical documentation of stream protocols
```

---

## 🛡️ License & Disclaimer

This project is intended strictly for personal archival, educational, and interoperability purposes. All media content and trademarks belong to their respective copyright holders (Shin-Ei Animation, TV Asahi, Fujiko Pro, OLM, The Pokémon Company, Disney/Hungama).
