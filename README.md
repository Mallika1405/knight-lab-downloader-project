# Knight Lab Downloader

A robust Python tool for downloading FASTQ files from ENA/SRA databases with support for parallel downloads and both Aspera and FTP protocols.

## Features

- 🚀 **Fast downloads** with Aspera (2-5x faster than FTP)
- 🔄 **Automatic retry** with exponential backoff
- ⚡ **Parallel downloads** using joblib
- 🛡️ **Robust error handling** with informative messages
- 📊 **Progress tracking** with detailed output
- 🔍 **Dry-run mode** to preview downloads
- 🎯 **Smart protocol detection** (auto-select Aspera or FTP)

## Quick Start

```bash
# Install dependencies
pip3 install click joblib

# Download a study (from project root directory)
python3 -m downloader.cli download-study PRJNA1073967

# Preview what will be downloaded
python3 -m downloader.cli download-study PRJNA1073967 --dry-run

# Download with 8 parallel jobs
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8
```

## Installation

### 1. Install Python Dependencies

```bash
pip3 install click joblib
```

### 2. Install Aspera (Optional but Recommended)

Aspera is 2-5x faster than FTP but requires separate installation.

**macOS:**
```bash
brew install --cask ibm-aspera-connect
```

**Linux:**
Download from [IBM Aspera Connect](https://www.ibm.com/aspera/connect/)

**Verify Aspera installation:**
```bash
cd src/downloader
python3 diagnose_aspera.py
```

## Usage

### Basic Command

Run from the project root directory:

```bash
python3 -m downloader.cli download-study <STUDY_ACCESSION> [OPTIONS]
```

### Common Options

| Option | Default | Description |
|--------|---------|-------------|
| `--out DIR` | `./data` | Output directory |
| `--jobs N` | `4` | Number of parallel downloads |
| `--method {auto,aspera,ftp}` | `auto` | Download method (auto = prefer Aspera) |
| `--retry N` | `5` | Max retry attempts per file |
| `--limit N` | `None` | Limit number of files to download |
| `--dry-run` | `False` | Preview without downloading |

### Examples

#### 1. Basic Download
```bash
python3 -m downloader.cli download-study PRJNA1073967
```
- Downloads to `./data/PRJNA1073967/`
- Uses 4 parallel jobs
- Auto mode prefers Aspera if available, falls back to FTP

#### 2. Custom Output Directory
```bash
python3 -m downloader.cli download-study PRJNA1073967 --out /data/sequencing
```

#### 3. Maximum Speed (8 Parallel Jobs)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8
```
Best for fast internet and SSD storage. Uses Aspera if available.

#### 4. Most Reliable (FTP + More Retries)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --method ftp --retry 10
```
Best for unstable connections.

#### 5. Debug Mode (Sequential Downloads)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --jobs 1
```
Downloads one file at a time for easier debugging.

#### 6. Preview Before Downloading
```bash
python3 -m downloader.cli download-study PRJNA1073967 --dry-run
```
Shows what files will be downloaded without actually downloading them.

#### 7. Test Download (Limit to First 10 Files)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --limit 10
```
Useful for testing before downloading a large study.

## File Naming

Downloaded files are named as:
```
SAMPLE_ACCESSION.RUN_ACCESSION.R{1,2}.fastq.gz
```

Example:
```
SAMN39876543.SRR12345678.R1.fastq.gz
SAMN39876543.SRR12345678.R2.fastq.gz
```

## Supported Study Accession Formats

- **SRA:** PRJNA*, PRJEB*, SRP*
- **ENA:** ERP*, PRJEB*

Examples:
- `PRJNA1073967` (SRA BioProject)
- `ERP021896` (ENA Project)
- `SRP123456` (SRA Study)

## Performance Guide

### Recommended Settings

| Scenario | Command |
|----------|---------|
| Fast internet + SSD | `--jobs 8` |
| Fast internet + HDD | `--jobs 4` |
| Slow internet | `--jobs 2 --retry 10` |
| Debugging | `--jobs 1 --method ftp` |

### Speed Comparison

For a typical 100 GB study:

| Method | Jobs | Time (approx) |
|--------|------|---------------|
| Aspera | 8 | ~45 min |
| Aspera | 4 | ~1 hr |
| FTP | 8 | ~2 hr |
| FTP | 4 | ~3 hr |

*Actual times depend on internet speed and server load*

## Troubleshooting

### Problem: "ascp not found"

**Solution:**
```bash
# macOS
brew install --cask ibm-aspera-connect

# Linux - download from https://www.ibm.com/aspera/connect/

# Verify installation
cd src/downloader
python3 diagnose_aspera.py
```

### Problem: "No module named 'downloader'"

**Solution:**
```bash
# Make sure you're in the project root directory
cd /path/to/knight-lab-downloader-project

# Then run the command
python3 -m downloader.cli download-study PRJNA1073967
```

### Problem: "joblib not installed"

**Solution:**
```bash
pip3 install joblib
```

Alternatively, run with `--jobs 1` (sequential mode doesn't require joblib).

### Problem: Downloads failing

**Solutions:**
1. Try FTP instead: `--method ftp`
2. Reduce parallel jobs: `--jobs 2`
3. Increase retries: `--retry 10`
4. Run diagnostic: `cd src/downloader && python3 diagnose_aspera.py`

### Problem: "Study not found"

**Solutions:**
1. Verify accession at [ENA Browser](https://www.ebi.ac.uk/ena/browser/)
2. Check for typos in the accession
3. Try alternative accession format (e.g., PRJNA* vs ERP*)

### Problem: Slow downloads

**Solutions:**
1. Use Aspera: `--method aspera`
2. Increase parallel jobs: `--jobs 8`
3. Check internet connection
4. Try different time of day (server load varies)

## Advanced Usage

### Resume Failed Downloads

Just run the same command again. Existing files are automatically skipped:

```bash
# Original download interrupted
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8

# Resume by running the same command
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8
```

### Download Multiple Studies

```bash
#!/bin/bash
for study in PRJNA1073967 PRJNA783280 ERP021896; do
  echo "Downloading $study..."
  python3 -m downloader.cli download-study $study --jobs 4
done
```

### Save Download Logs

```bash
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8 \
  2>&1 | tee download_$(date +%Y%m%d_%H%M%S).log
```

### Use as Python Module

```python
from downloader.planner import plan_downloads
from downloader.downloader import execute_downloads
from pathlib import Path

# Plan downloads
tasks = plan_downloads("PRJNA1073967", Path("data"), use_aspera=True)
print(f"Found {len(tasks)} files to download")

# Execute downloads
execute_downloads(tasks, jobs=4, max_retries=5)
```

## Project Structure

```
knight-lab-downloader-project/
├── src/
│   └── downloader/
│       ├── __init__.py
│       ├── cli.py              # Command-line interface
│       ├── planner.py          # Download planning (ENA API)
│       ├── downloader.py       # Download execution
│       └── diagnose_aspera.py  # Aspera diagnostic tool
├── data/                       # Default output directory (created automatically)
│   └── PRJNA1073967/          # Study-specific subdirectory
│       ├── SAMPLE1.RUN1.R1.fastq.gz
│       └── SAMPLE1.RUN1.R2.fastq.gz
├── tests/
│   └── test_cli.py
└── README.md
```

## Output Format

### During Download
```
============================================================
Starting downloads: 24 files with 4 parallel job(s)
Method: Aspera
============================================================

↓ Downloading (Aspera): SAMN123.SRR456.R1.fastq.gz (attempt 1/5)
✓ Success: SAMN123.SRR456.R1.fastq.gz
↓ Downloading (Aspera): SAMN123.SRR456.R2.fastq.gz (attempt 1/5)
✓ Success: SAMN123.SRR456.R2.fastq.gz
...

============================================================
Download Summary:
  ✓ Success: 24/24
============================================================
```

### Dry Run Output
```
============================================================
DRY RUN - Files that would be downloaded:
============================================================

1. SAMN123.SRR456.R1.fastq.gz
   Read:   R1
   Run:    SRR456
   Sample: SAMN123
   URL:    era-fasp@fasp.sra.ebi.ac.uk:/vol1/fastq/...

2. SAMN123.SRR456.R2.fastq.gz
   Read:   R2
   Run:    SRR456
   Sample: SAMN123
   URL:    era-fasp@fasp.sra.ebi.ac.uk:/vol1/fastq/...

============================================================
Dry-run complete: no downloads executed.
============================================================
```

## Diagnostic Tool

Check your Aspera configuration:

```bash
cd src/downloader
python3 diagnose_aspera.py
```

Output includes:
- ascp binary location and version
- SSH key locations and permissions
- Directory structure
- Suggested test commands

## Complete Test Workflow

```bash
# 1. Check dependencies
python3 -c "import click; import joblib; print('✓ Dependencies OK')"

# 2. Check Aspera installation
cd src/downloader
python3 diagnose_aspera.py
cd ../..

# 3. Preview downloads
python3 -m downloader.cli download-study PRJNA783280 --dry-run

# 4. Test with sequential download (easier debugging)
python3 -m downloader.cli download-study PRJNA783280 --jobs 1

# 5. Full download with parallel jobs
python3 -m downloader.cli download-study PRJNA783280 --jobs 4

# 6. Verify downloads
ls -lh data/PRJNA783280/
```

## FAQ

**Q: Do I need to install anything besides Python dependencies?**  
A: No, but Aspera (optional) makes downloads 2-5x faster.

**Q: Can I download just a few files to test?**  
A: Yes! Use `--limit 10` to download only the first 10 files.

**Q: How do I run the commands?**  
A: From the project root directory, use: `python3 -m downloader.cli download-study <STUDY>`

**Q: How many parallel jobs should I use?**  
A: Start with 4. Increase to 8 if you have fast internet and SSD. Use 1 for debugging.

**Q: Can I interrupt and resume downloads?**  
A: Yes! Just run the same command again. Completed files are automatically skipped.

**Q: Where are files saved?**  
A: By default: `./data/STUDY_ACCESSION/`. Change with `--out DIR`.

**Q: What if a download fails?**  
A: It automatically retries (default: 5 times) with exponential backoff.

**Q: What if I don't have Aspera?**  
A: Use `--method ftp`. It works fine, just slower than Aspera.

**Q: How do I know if Aspera is installed correctly?**  
A: Run: `cd src/downloader && python3 diagnose_aspera.py`

## Common Command Quick Reference

```bash
# Basic download (auto mode prefers Aspera if available)
python3 -m downloader.cli download-study PRJNA1073967

# Preview
python3 -m downloader.cli download-study PRJNA1073967 --dry-run

# Test with first 10 files only
python3 -m downloader.cli download-study PRJNA1073967 --limit 10

# Max speed (8 jobs with auto method)
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8

# Most reliable (use FTP instead of Aspera)
python3 -m downloader.cli download-study PRJNA1073967 --method ftp --retry 10

# Debug mode
python3 -m downloader.cli download-study PRJNA1073967 --jobs 1

# Custom output
python3 -m downloader.cli download-study PRJNA1073967 --out /data/myproject

# Help
python3 -m downloader.cli --help
python3 -m downloader.cli download-study --help
```

## Monitoring Downloads

```bash
# Count files downloaded so far
ls -1 data/PRJNA1073967/*.fastq.gz | wc -l

# Check total size
du -sh data/PRJNA1073967/

# Watch progress (updates every 2 seconds)
watch -n 2 'ls -lh data/PRJNA1073967/ | tail -n 10'
```

## Related Resources

- [ENA Browser](https://www.ebi.ac.uk/ena/browser/) - Search for study accessions
- [SRA Run Selector](https://www.ncbi.nlm.nih.gov/Traces/study/) - NCBI's SRA interface
- [IBM Aspera Connect](https://www.ibm.com/aspera/connect/) - Download Aspera
- [ENA API Documentation](https://www.ebi.ac.uk/ena/portal/api/) - API details

## License

MIT License - see LICENSE file for details.

## Credits

Developed by Knight Lab for efficient FASTQ file downloads from ENA/SRA.# Knight Lab Downloader

A robust Python tool for downloading FASTQ files from ENA/SRA databases with support for parallel downloads and both Aspera and FTP protocols.

## Features

- 🚀 **Fast downloads** with Aspera (2-5x faster than FTP)
- 🔄 **Automatic retry** with exponential backoff
- ⚡ **Parallel downloads** using joblib
- 🛡️ **Robust error handling** with informative messages
- 📊 **Progress tracking** with detailed output
- 🔍 **Dry-run mode** to preview downloads
- 🎯 **Smart protocol detection** (auto-select Aspera or FTP)

## Quick Start

```bash
# Install dependencies
pip3 install click joblib

# Download a study (from project root directory)
python3 -m downloader.cli download-study PRJNA1073967

# Preview what will be downloaded
python3 -m downloader.cli download-study PRJNA1073967 --dry-run

# Download with 8 parallel jobs
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8
```

## Installation

### 1. Install Python Dependencies

```bash
pip3 install click joblib
```

### 2. Install Aspera (Optional but Recommended)

Aspera is 2-5x faster than FTP but requires separate installation.

**macOS:**
```bash
brew install --cask ibm-aspera-connect
```

**Linux:**
Download from [IBM Aspera Connect](https://www.ibm.com/aspera/connect/)

**Verify Aspera installation:**
```bash
cd src/downloader
python3 diagnose_aspera.py
```

## Usage

### Basic Command

Run from the project root directory:

```bash
python3 -m downloader.cli download-study <STUDY_ACCESSION> [OPTIONS]
```

### Common Options

| Option | Default | Description |
|--------|---------|-------------|
| `--out DIR` | `./data` | Output directory |
| `--jobs N` | `4` | Number of parallel downloads |
| `--method {auto,aspera,ftp}` | `auto` | Download method (auto = prefer Aspera) |
| `--retry N` | `5` | Max retry attempts per file |
| `--limit N` | `None` | Limit number of files to download |
| `--dry-run` | `False` | Preview without downloading |

### Examples

#### 1. Basic Download
```bash
python3 -m downloader.cli download-study PRJNA1073967
```
- Downloads to `./data/PRJNA1073967/`
- Uses 4 parallel jobs
- Auto mode prefers Aspera if available, falls back to FTP

#### 2. Custom Output Directory
```bash
python3 -m downloader.cli download-study PRJNA1073967 --out /data/sequencing
```

#### 3. Maximum Speed (8 Parallel Jobs)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8
```
Best for fast internet and SSD storage. Uses Aspera if available.

#### 4. Most Reliable (FTP + More Retries)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --method ftp --retry 10
```
Best for unstable connections.

#### 5. Debug Mode (Sequential Downloads)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --jobs 1
```
Downloads one file at a time for easier debugging.

#### 6. Preview Before Downloading
```bash
python3 -m downloader.cli download-study PRJNA1073967 --dry-run
```
Shows what files will be downloaded without actually downloading them.

#### 7. Test Download (Limit to First 10 Files)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --limit 10
```
Useful for testing before downloading a large study.

## File Naming

Downloaded files are named as:
```
SAMPLE_ACCESSION.RUN_ACCESSION.R{1,2}.fastq.gz
```

Example:
```
SAMN39876543.SRR12345678.R1.fastq.gz
SAMN39876543.SRR12345678.R2.fastq.gz
```

## Supported Study Accession Formats

- **SRA:** PRJNA*, PRJEB*, SRP*
- **ENA:** ERP*, PRJEB*

Examples:
- `PRJNA1073967` (SRA BioProject)
- `ERP021896` (ENA Project)
- `SRP123456` (SRA Study)

## Performance Guide

### Recommended Settings

| Scenario | Command |
|----------|---------|
| Fast internet + SSD | `--jobs 8` |
| Fast internet + HDD | `--jobs 4` |
| Slow internet | `--jobs 2 --retry 10` |
| Debugging | `--jobs 1 --method ftp` |

### Speed Comparison

For a typical 100 GB study:

| Method | Jobs | Time (approx) |
|--------|------|---------------|
| Aspera | 8 | ~45 min |
| Aspera | 4 | ~1 hr |
| FTP | 8 | ~2 hr |
| FTP | 4 | ~3 hr |

*Actual times depend on internet speed and server load*

## Troubleshooting

### Problem: "ascp not found"

**Solution:**
```bash
# macOS
brew install --cask ibm-aspera-connect

# Linux - download from https://www.ibm.com/aspera/connect/

# Verify installation
cd src/downloader
python3 diagnose_aspera.py
```

### Problem: "No module named 'downloader'"

**Solution:**
```bash
# Make sure you're in the project root directory
cd /path/to/knight-lab-downloader-project

# Then run the command
python3 -m downloader.cli download-study PRJNA1073967
```

### Problem: "joblib not installed"

**Solution:**
```bash
pip3 install joblib
```

Alternatively, run with `--jobs 1` (sequential mode doesn't require joblib).

### Problem: Downloads failing

**Solutions:**
1. Try FTP instead: `--method ftp`
2. Reduce parallel jobs: `--jobs 2`
3. Increase retries: `--retry 10`
4. Run diagnostic: `cd src/downloader && python3 diagnose_aspera.py`

### Problem: "Study not found"

**Solutions:**
1. Verify accession at [ENA Browser](https://www.ebi.ac.uk/ena/browser/)
2. Check for typos in the accession
3. Try alternative accession format (e.g., PRJNA* vs ERP*)

### Problem: Slow downloads

**Solutions:**
1. Use Aspera: `--method aspera`
2. Increase parallel jobs: `--jobs 8`
3. Check internet connection
4. Try different time of day (server load varies)

## Advanced Usage

### Resume Failed Downloads

Just run the same command again. Existing files are automatically skipped:

```bash
# Original download interrupted
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8

# Resume by running the same command
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8
```

### Download Multiple Studies

```bash
#!/bin/bash
for study in PRJNA1073967 PRJNA783280 ERP021896; do
  echo "Downloading $study..."
  python3 -m downloader.cli download-study $study --jobs 4
done
```

### Save Download Logs

```bash
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8 \
  2>&1 | tee download_$(date +%Y%m%d_%H%M%S).log
```

### Use as Python Module

```python
from downloader.planner import plan_downloads
from downloader.downloader import execute_downloads
from pathlib import Path

# Plan downloads
tasks = plan_downloads("PRJNA1073967", Path("data"), use_aspera=True)
print(f"Found {len(tasks)} files to download")

# Execute downloads
execute_downloads(tasks, jobs=4, max_retries=5)
```

## Project Structure

```
knight-lab-downloader-project/
├── src/
│   └── downloader/
│       ├── __init__.py
│       ├── cli.py              # Command-line interface
│       ├── planner.py          # Download planning (ENA API)
│       ├── downloader.py       # Download execution
│       └── diagnose_aspera.py  # Aspera diagnostic tool
├── data/                       # Default output directory (created automatically)
│   └── PRJNA1073967/          # Study-specific subdirectory
│       ├── SAMPLE1.RUN1.R1.fastq.gz
│       └── SAMPLE1.RUN1.R2.fastq.gz
├── tests/
│   └── test_cli.py
└── README.md
```

## Output Format

### During Download
```
============================================================
Starting downloads: 24 files with 4 parallel job(s)
Method: Aspera
============================================================

↓ Downloading (Aspera): SAMN123.SRR456.R1.fastq.gz (attempt 1/5)
✓ Success: SAMN123.SRR456.R1.fastq.gz
↓ Downloading (Aspera): SAMN123.SRR456.R2.fastq.gz (attempt 1/5)
✓ Success: SAMN123.SRR456.R2.fastq.gz
...

============================================================
Download Summary:
  ✓ Success: 24/24
============================================================
```

### Dry Run Output
```
============================================================
DRY RUN - Files that would be downloaded:
============================================================

1. SAMN123.SRR456.R1.fastq.gz
   Read:   R1
   Run:    SRR456
   Sample: SAMN123
   URL:    era-fasp@fasp.sra.ebi.ac.uk:/vol1/fastq/...

2. SAMN123.SRR456.R2.fastq.gz
   Read:   R2
   Run:    SRR456
   Sample: SAMN123
   URL:    era-fasp@fasp.sra.ebi.ac.uk:/vol1/fastq/...

============================================================
Dry-run complete: no downloads executed.
============================================================
```

## Diagnostic Tool

Check your Aspera configuration:

```bash
cd src/downloader
python3 diagnose_aspera.py
```

Output includes:
- ascp binary location and version
- SSH key locations and permissions
- Directory structure
- Suggested test commands

## Complete Test Workflow

```bash
# 1. Check dependencies
python3 -c "import click; import joblib; print('✓ Dependencies OK')"

# 2. Check Aspera installation
cd src/downloader
python3 diagnose_aspera.py
cd ../..

# 3. Preview downloads
python3 -m downloader.cli download-study PRJNA783280 --dry-run

# 4. Test with sequential download (easier debugging)
python3 -m downloader.cli download-study PRJNA783280 --jobs 1

# 5. Full download with parallel jobs
python3 -m downloader.cli download-study PRJNA783280 --jobs 4

# 6. Verify downloads
ls -lh data/PRJNA783280/
```

## FAQ

**Q: Do I need to install anything besides Python dependencies?**  
A: No, but Aspera (optional) makes downloads 2-5x faster.

**Q: Can I download just a few files to test?**  
A: Yes! Use `--limit 10` to download only the first 10 files.

**Q: How do I run the commands?**  
A: From the project root directory, use: `python3 -m downloader.cli download-study <STUDY>`

**Q: How many parallel jobs should I use?**  
A: Start with 4. Increase to 8 if you have fast internet and SSD. Use 1 for debugging.

**Q: Can I interrupt and resume downloads?**  
A: Yes! Just run the same command again. Completed files are automatically skipped.

**Q: Where are files saved?**  
A: By default: `./data/STUDY_ACCESSION/`. Change with `--out DIR`.

**Q: What if a download fails?**  
A: It automatically retries (default: 5 times) with exponential backoff.

**Q: What if I don't have Aspera?**  
A: Use `--method ftp`. It works fine, just slower than Aspera.

**Q: How do I know if Aspera is installed correctly?**  
A: Run: `cd src/downloader && python3 diagnose_aspera.py`

## Common Command Quick Reference

```bash
# Basic download (auto mode prefers Aspera if available)
python3 -m downloader.cli download-study PRJNA1073967

# Preview
python3 -m downloader.cli download-study PRJNA1073967 --dry-run

# Test with first 10 files only
python3 -m downloader.cli download-study PRJNA1073967 --limit 10

# Max speed (8 jobs with auto method)
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8

# Most reliable (use FTP instead of Aspera)
python3 -m downloader.cli download-study PRJNA1073967 --method ftp --retry 10

# Debug mode
python3 -m downloader.cli download-study PRJNA1073967 --jobs 1

# Custom output
python3 -m downloader.cli download-study PRJNA1073967 --out /data/myproject

# Help
python3 -m downloader.cli --help
python3 -m downloader.cli download-study --help
```

## Monitoring Downloads

```bash
# Count files downloaded so far
ls -1 data/PRJNA1073967/*.fastq.gz | wc -l

# Check total size
du -sh data/PRJNA1073967/

# Watch progress (updates every 2 seconds)
watch -n 2 'ls -lh data/PRJNA1073967/ | tail -n 10'
```

## Related Resources

- [ENA Browser](https://www.ebi.ac.uk/ena/browser/) - Search for study accessions
- [SRA Run Selector](https://www.ncbi.nlm.nih.gov/Traces/study/) - NCBI's SRA interface
- [IBM Aspera Connect](https://www.ibm.com/aspera/connect/) - Download Aspera
- [ENA API Documentation](https://www.ebi.ac.uk/ena/portal/api/) - API details

## License

MIT License - see LICENSE file for details.

## Credits

Developed by Knight Lab for efficient FASTQ file downloads from ENA/SRA.# Knight Lab Downloader

A robust Python tool for downloading FASTQ files from ENA/SRA databases with support for parallel downloads and both Aspera and FTP protocols.

## Features

- 🚀 **Fast downloads** with Aspera (2-5x faster than FTP)
- 🔄 **Automatic retry** with exponential backoff
- ⚡ **Parallel downloads** using joblib
- 🛡️ **Robust error handling** with informative messages
- 📊 **Progress tracking** with detailed output
- 🔍 **Dry-run mode** to preview downloads
- 🎯 **Smart protocol detection** (auto-select Aspera or FTP)

## Quick Start

```bash
# Install dependencies
pip3 install click joblib

# Download a study (from project root directory)
python3 -m downloader.cli download-study PRJNA1073967

# Preview what will be downloaded
python3 -m downloader.cli download-study PRJNA1073967 --dry-run

# Download with 8 parallel jobs
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8
```

## Installation

### 1. Install Python Dependencies

```bash
pip3 install click joblib
```

### 2. Install Aspera (Optional but Recommended)

Aspera is 2-5x faster than FTP but requires separate installation.

**macOS:**
```bash
brew install --cask ibm-aspera-connect
```

**Linux:**
Download from [IBM Aspera Connect](https://www.ibm.com/aspera/connect/)

**Verify Aspera installation:**
```bash
cd src/downloader
python3 diagnose_aspera.py
```

## Usage

### Basic Command

Run from the project root directory:

```bash
python3 -m downloader.cli download-study <STUDY_ACCESSION> [OPTIONS]
```

### Common Options

| Option | Default | Description |
|--------|---------|-------------|
| `--out DIR` | `./data` | Output directory |
| `--jobs N` | `4` | Number of parallel downloads |
| `--method {auto,aspera,ftp}` | `auto` | Download method (auto = prefer Aspera) |
| `--retry N` | `5` | Max retry attempts per file |
| `--limit N` | `None` | Limit number of files to download |
| `--dry-run` | `False` | Preview without downloading |

### Examples

#### 1. Basic Download
```bash
python3 -m downloader.cli download-study PRJNA1073967
```
- Downloads to `./data/PRJNA1073967/`
- Uses 4 parallel jobs
- Auto mode prefers Aspera if available, falls back to FTP

#### 2. Custom Output Directory
```bash
python3 -m downloader.cli download-study PRJNA1073967 --out /data/sequencing
```

#### 3. Maximum Speed (8 Parallel Jobs)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8
```
Best for fast internet and SSD storage. Uses Aspera if available.

#### 4. Most Reliable (FTP + More Retries)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --method ftp --retry 10
```
Best for unstable connections.

#### 5. Debug Mode (Sequential Downloads)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --jobs 1
```
Downloads one file at a time for easier debugging.

#### 6. Preview Before Downloading
```bash
python3 -m downloader.cli download-study PRJNA1073967 --dry-run
```
Shows what files will be downloaded without actually downloading them.

#### 7. Test Download (Limit to First 10 Files)
```bash
python3 -m downloader.cli download-study PRJNA1073967 --limit 10
```
Useful for testing before downloading a large study.

## File Naming

Downloaded files are named as:
```
SAMPLE_ACCESSION.RUN_ACCESSION.R{1,2}.fastq.gz
```

Example:
```
SAMN39876543.SRR12345678.R1.fastq.gz
SAMN39876543.SRR12345678.R2.fastq.gz
```

## Supported Study Accession Formats

- **SRA:** PRJNA*, PRJEB*, SRP*
- **ENA:** ERP*, PRJEB*

Examples:
- `PRJNA1073967` (SRA BioProject)
- `ERP021896` (ENA Project)
- `SRP123456` (SRA Study)

## Performance Guide

### Recommended Settings

| Scenario | Command |
|----------|---------|
| Fast internet + SSD | `--jobs 8` |
| Fast internet + HDD | `--jobs 4` |
| Slow internet | `--jobs 2 --retry 10` |
| Debugging | `--jobs 1 --method ftp` |

### Speed Comparison

For a typical 100 GB study:

| Method | Jobs | Time (approx) |
|--------|------|---------------|
| Aspera | 8 | ~45 min |
| Aspera | 4 | ~1 hr |
| FTP | 8 | ~2 hr |
| FTP | 4 | ~3 hr |

*Actual times depend on internet speed and server load*

## Troubleshooting

### Problem: "ascp not found"

**Solution:**
```bash
# macOS
brew install --cask ibm-aspera-connect

# Linux - download from https://www.ibm.com/aspera/connect/

# Verify installation
cd src/downloader
python3 diagnose_aspera.py
```

### Problem: "No module named 'downloader'"

**Solution:**
```bash
# Make sure you're in the project root directory
cd /path/to/knight-lab-downloader-project

# Then run the command
python3 -m downloader.cli download-study PRJNA1073967
```

### Problem: "joblib not installed"

**Solution:**
```bash
pip3 install joblib
```

Alternatively, run with `--jobs 1` (sequential mode doesn't require joblib).

### Problem: Downloads failing

**Solutions:**
1. Try FTP instead: `--method ftp`
2. Reduce parallel jobs: `--jobs 2`
3. Increase retries: `--retry 10`
4. Run diagnostic: `cd src/downloader && python3 diagnose_aspera.py`

### Problem: "Study not found"

**Solutions:**
1. Verify accession at [ENA Browser](https://www.ebi.ac.uk/ena/browser/)
2. Check for typos in the accession
3. Try alternative accession format (e.g., PRJNA* vs ERP*)

### Problem: Slow downloads

**Solutions:**
1. Use Aspera: `--method aspera`
2. Increase parallel jobs: `--jobs 8`
3. Check internet connection
4. Try different time of day (server load varies)

## Advanced Usage

### Resume Failed Downloads

Just run the same command again. Existing files are automatically skipped:

```bash
# Original download interrupted
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8

# Resume by running the same command
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8
```

### Download Multiple Studies

```bash
#!/bin/bash
for study in PRJNA1073967 PRJNA783280 ERP021896; do
  echo "Downloading $study..."
  python3 -m downloader.cli download-study $study --jobs 4
done
```

### Save Download Logs

```bash
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8 \
  2>&1 | tee download_$(date +%Y%m%d_%H%M%S).log
```

### Use as Python Module

```python
from downloader.planner import plan_downloads
from downloader.downloader import execute_downloads
from pathlib import Path

# Plan downloads
tasks = plan_downloads("PRJNA1073967", Path("data"), use_aspera=True)
print(f"Found {len(tasks)} files to download")

# Execute downloads
execute_downloads(tasks, jobs=4, max_retries=5)
```

## Project Structure

```
knight-lab-downloader-project/
├── src/
│   └── downloader/
│       ├── __init__.py
│       ├── cli.py              # Command-line interface
│       ├── planner.py          # Download planning (ENA API)
│       ├── downloader.py       # Download execution
│       └── diagnose_aspera.py  # Aspera diagnostic tool
├── data/                       # Default output directory (created automatically)
│   └── PRJNA1073967/          # Study-specific subdirectory
│       ├── SAMPLE1.RUN1.R1.fastq.gz
│       └── SAMPLE1.RUN1.R2.fastq.gz
├── tests/
│   └── test_cli.py
└── README.md
```

## Output Format

### During Download
```
============================================================
Starting downloads: 24 files with 4 parallel job(s)
Method: Aspera
============================================================

↓ Downloading (Aspera): SAMN123.SRR456.R1.fastq.gz (attempt 1/5)
✓ Success: SAMN123.SRR456.R1.fastq.gz
↓ Downloading (Aspera): SAMN123.SRR456.R2.fastq.gz (attempt 1/5)
✓ Success: SAMN123.SRR456.R2.fastq.gz
...

============================================================
Download Summary:
  ✓ Success: 24/24
============================================================
```

### Dry Run Output
```
============================================================
DRY RUN - Files that would be downloaded:
============================================================

1. SAMN123.SRR456.R1.fastq.gz
   Read:   R1
   Run:    SRR456
   Sample: SAMN123
   URL:    era-fasp@fasp.sra.ebi.ac.uk:/vol1/fastq/...

2. SAMN123.SRR456.R2.fastq.gz
   Read:   R2
   Run:    SRR456
   Sample: SAMN123
   URL:    era-fasp@fasp.sra.ebi.ac.uk:/vol1/fastq/...

============================================================
Dry-run complete: no downloads executed.
============================================================
```

## Diagnostic Tool

Check your Aspera configuration:

```bash
cd src/downloader
python3 diagnose_aspera.py
```

Output includes:
- ascp binary location and version
- SSH key locations and permissions
- Directory structure
- Suggested test commands

## Complete Test Workflow

```bash
# 1. Check dependencies
python3 -c "import click; import joblib; print('✓ Dependencies OK')"

# 2. Check Aspera installation
cd src/downloader
python3 diagnose_aspera.py
cd ../..

# 3. Preview downloads
python3 -m downloader.cli download-study PRJNA783280 --dry-run

# 4. Test with sequential download (easier debugging)
python3 -m downloader.cli download-study PRJNA783280 --jobs 1

# 5. Full download with parallel jobs
python3 -m downloader.cli download-study PRJNA783280 --jobs 4

# 6. Verify downloads
ls -lh data/PRJNA783280/
```

## FAQ

**Q: Do I need to install anything besides Python dependencies?**  
A: No, but Aspera (optional) makes downloads 2-5x faster.

**Q: Can I download just a few files to test?**  
A: Yes! Use `--limit 10` to download only the first 10 files.

**Q: How do I run the commands?**  
A: From the project root directory, use: `python3 -m downloader.cli download-study <STUDY>`

**Q: How many parallel jobs should I use?**  
A: Start with 4. Increase to 8 if you have fast internet and SSD. Use 1 for debugging.

**Q: Can I interrupt and resume downloads?**  
A: Yes! Just run the same command again. Completed files are automatically skipped.

**Q: Where are files saved?**  
A: By default: `./data/STUDY_ACCESSION/`. Change with `--out DIR`.

**Q: What if a download fails?**  
A: It automatically retries (default: 5 times) with exponential backoff.

**Q: What if I don't have Aspera?**  
A: Use `--method ftp`. It works fine, just slower than Aspera.

**Q: How do I know if Aspera is installed correctly?**  
A: Run: `cd src/downloader && python3 diagnose_aspera.py`

## Common Command Quick Reference

```bash
# Basic download (auto mode prefers Aspera if available)
python3 -m downloader.cli download-study PRJNA1073967

# Preview
python3 -m downloader.cli download-study PRJNA1073967 --dry-run

# Test with first 10 files only
python3 -m downloader.cli download-study PRJNA1073967 --limit 10

# Max speed (8 jobs with auto method)
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8

# Most reliable (use FTP instead of Aspera)
python3 -m downloader.cli download-study PRJNA1073967 --method ftp --retry 10

# Debug mode
python3 -m downloader.cli download-study PRJNA1073967 --jobs 1

# Custom output
python3 -m downloader.cli download-study PRJNA1073967 --out /data/myproject

# Help
python3 -m downloader.cli --help
python3 -m downloader.cli download-study --help
```

## Monitoring Downloads

```bash
# Count files downloaded so far
ls -1 data/PRJNA1073967/*.fastq.gz | wc -l

# Check total size
du -sh data/PRJNA1073967/

# Watch progress (updates every 2 seconds)
watch -n 2 'ls -lh data/PRJNA1073967/ | tail -n 10'
```

## Related Resources

- [ENA Browser](https://www.ebi.ac.uk/ena/browser/) - Search for study accessions
- [SRA Run Selector](https://www.ncbi.nlm.nih.gov/Traces/study/) - NCBI's SRA interface
- [IBM Aspera Connect](https://www.ibm.com/aspera/connect/) - Download Aspera
- [ENA API Documentation](https://www.ebi.ac.uk/ena/portal/api/) - API details

## License

MIT License - see LICENSE file for details.

## Credits

Developed by Knight Lab for efficient FASTQ file downloads from ENA/SRA.