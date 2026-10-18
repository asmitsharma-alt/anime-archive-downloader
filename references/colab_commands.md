# Google Colab 1-Line Execution Commands

Copy and paste these commands directly into any standard Google Colab notebook cell. They automatically mount Google Drive, utilize Google's cloud bandwidth, prevent FUSE drive lockups, and save directly to your Google Drive.

---

## 1. Doraemon Hindi TV Series (All 22 Seasons)

### Download Everything (Seasons 01 to 22 - Over 1,200 Episodes)
```python
!curl -sL https://paste.rs/LTAu5 | python3
```

### Download Specific Seasons (e.g. Seasons 1 to 5, or Season 22)
```python
!curl -sL https://paste.rs/LTAu5 > run_doraemon.py
!python3 run_doraemon.py 1-5
# Or specific seasons:
!python3 run_doraemon.py 15,16,17,22
```

- **Speed / Concurrency**: 10 parallel connections.
- **Save Location**: `/content/drive/MyDrive/Doraemon_Hindi_Episodes/`
- **Features**: Smart resume (skips completed files), auto-unpacks zip archives into loose episodes and cleans up zips.

---

## 2. Doraemon Hindi Theatrical Movies (34 Movies in 1080p Full HD)

### Download All 34 Movies (16x Turbo aria2c Speed - 50 to 80 MB/s)
```python
!curl -sL https://paste.rs/eIYfO | python3
```

### Download Specific Movies (e.g. Movies 1 to 5, or Specific Titles)
```python
!curl -sL https://paste.rs/eIYfO > run_movies.py
!python3 run_movies.py 1-5
# Or specific movie numbers:
!python3 run_movies.py 1,4,6,10,31,40
```

- **Speed / Concurrency**: 16 multi-connection chunking via `aria2c` (overcoming Archive.org's 5 MB/s single-stream cap).
- **Save Location**: `/content/drive/MyDrive/Doraemon_Movies_Hindi/`
- **Drive Protection**: Streams to local NVMe `/content/temp_movies/` first, then atomically moves to Google Drive.

---

## 3. Pokemon Hindi Series (Seasons 01 to 27)

### Download All Pokemon Seasons
```python
!curl -sL https://paste.rs/KTCuL | python3
```

### Download Specific Pokemon Seasons
```python
!curl -sL https://paste.rs/KTCuL > run_pokemon.py
!python3 run_pokemon.py --seasons 1-5
# Or specific seasons:
!python3 run_pokemon.py --seasons 1,2,3
```

- **Speed / Concurrency**: 3 parallel season streams.
- **Save Location**: `/content/drive/MyDrive/Pokemon_All_Seasons_Hindi_Zip/`
- **Features**: Direct Cloudflare R2 and PixelDrain links with resume support.

---

## 4. Shinchan Hindi TV Series (Seasons 01 to 15 / 620 Episodes)

### Download All Available Shinchan Seasons (10 Parallel Connections)
```python
!curl -sL https://paste.rs/jpnIU | python3
```

### Download Specific Seasons (e.g. Seasons 1 to 5, or Seasons 12 to 15)
```python
!curl -sL https://paste.rs/jpnIU > run_shinchan.py
!python3 run_shinchan.py 1-5
# Or specific modern seasons:
!python3 run_shinchan.py 12-15
```

- **Speed / Concurrency**: 10 parallel connections (~50–80 MB/s).
- **Save Location**: `/content/drive/MyDrive/Shinchan_Hindi_Episodes/`
- **Features**: Smart resume (skips completed files), neat season folders (`Season 01` ... `Season 15`).
