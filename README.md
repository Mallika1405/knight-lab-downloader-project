# knight-lab-downloader-project

# Knight Lab Downloader

Command-line tool to download FASTQ files from ENA/SRA by study accession code.

## What This Does

Takes a study accession (like `ERP021896`) → downloads all FASTQ files for that study in parallel → saves them with standardized names.

**Input:** Study accession code  
**Output:** All FASTQ files downloaded to `data/{study_id}/`  
**File naming:** `{sample}.{run}.{read}.fastq.gz`

---

## Installation

### 1. Clone the repository
```bash
git clone https://github.com/YOUR-USERNAME/knight-lab-downloader.git
cd knight-lab-downloader
```

### 2. Install the package
```bash
pip install -e .
```

### 3. Install dependencies
```bash
pip install click joblib pytest ruff
```

### 4. Verify installation
```bash
downloader --help
```

You should see the help menu.

---

## Running the Downloader

### Basic Command
```bash
downloader download-study ERP021896
```

This downloads all FASTQ files for study `ERP021896` to `data/ERP021896/`

### Preview First (Recommended)
```bash
downloader download-study ERP021896 --dry-run
```

Shows what would be downloaded without actually downloading anything.

### Common Options

**Custom output directory:**
```bash
downloader download-study ERP021896 --out /path/to/output
```

**More parallel downloads (faster):**
```bash
downloader download-study ERP021896 --jobs 8
```

**Fewer parallel downloads (more reliable):**
```bash
downloader download-study ERP021896 --jobs 1
```

**More retries (for flaky connections):**
```bash
downloader download-study ERP021896 --retry 10
```

**Combine options:**
```bash
downloader download-study ERP021896 --out ~/data --jobs 4 --retry 10
```

---

## What You'll See

### During dry-run:
```
Study: ERP021896
Out:   data/ERP021896
Jobs:  4 | Method: auto | Retry: 5
Planned tasks: 4

- R1  SAMEA103890734.ERR1868746.R1.fastq.gz
  run=ERR1868746 sample=SAMEA103890734
  url=ftp://ftp.sra.ebi.ac.uk/vol1/fastq/ERR186/006/ERR1868746/ERR1868746_1.fastq.gz

Dry-run: no downloads executed.
```

### During actual download:
```
↓ Downloading: SAMEA103890734.ERR1868746.R1.fastq.gz (attempt 1/5)
✓ Success: SAMEA103890734.ERR1868746.R1.fastq.gz
↓ Downloading: SAMEA103890734.ERR1868746.R2.fastq.gz (attempt 1/5)
...

============================================================
Download Summary:
  ✓ Success: 4/4
============================================================
```

---

## Where Files Are Downloaded

By default: `data/{STUDY_ID}/`

Example:
```
data/
└── ERP021896/
    ├── SAMEA103890734.ERR1868746.R1.fastq.gz
    ├── SAMEA103890734.ERR1868746.R2.fastq.gz
    └── ...
```

---

## Troubleshooting

### Connection errors / "Connection reset by peer"
```bash
# Try with fewer parallel jobs and more retries
downloader download-study ERP021896 --jobs 1 --retry 10
```

### Check if it's downloading
Open another terminal:
```bash
# Watch files appear
ls -lh data/ERP021896/

# Watch in real-time
watch -n 2 'ls -lh data/ERP021896/'
```

### Check disk space
```bash
df -h .
```

FASTQ files are huge - studies can be 10-100GB+

---

## How the Code Works

### File Structure
```
src/downloader/
├── cli.py          # Command-line interface (Click)
├── planner.py      # Queries ENA API, builds download tasks
└── downloader.py   # Executes downloads in parallel
```

### What Happens When You Run a Command

1. **cli.py** parses your command and options
2. **planner.py** queries ENA API:
   - Sends request to `https://www.ebi.ac.uk/ena/portal/api/filereport`
   - Gets list of all samples and runs for the study
   - Extracts FTP download URLs
   - Creates `DownloadTask` objects
3. **downloader.py** executes downloads:
   - Uses `joblib` to run multiple downloads in parallel
   - Each file downloads with retry logic
   - Skips files that already exist
   - Saves to `{out_dir}/{study}/{sample}.{run}.{read}.fastq.gz`

### Key Components

**DownloadTask** (dataclass in planner.py)
- Stores: study ID, sample accession, run accession, read number, output path, URL
- One task = one file to download

**plan_downloads()** (planner.py)
- Queries ENA API
- Returns list of DownloadTask objects

**execute_downloads()** (downloader.py)
- Takes list of DownloadTask objects
- Downloads them in parallel using joblib
- Handles retries and failures

---

## Development

### Run Tests
```bash
pytest
```

### Lint Code
```bash
ruff check .
```

### CI/CD
GitHub Actions runs tests and linting automatically on push.

---

## All Command Options
```bash
downloader download-study STUDY_ID [OPTIONS]

Options:
  --out PATH          Output directory (default: data/)
  --jobs INT          Parallel downloads (default: 4)
  --retry INT         Max retries per file (default: 5)
  --method CHOICE     ftp|aspera|auto (default: auto)
  --dry-run           Show plan without downloading
```

---


