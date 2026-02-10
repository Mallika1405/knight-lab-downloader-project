# Knight Lab Downloader

A robust Python tool for downloading FASTQ files and metadata from ENA/SRA databases with support for parallel downloads and both Aspera and FTP protocols.

## Features

- 🚀 **Fast downloads** with Aspera (2-5x faster than FTP)
- 🔄 **Automatic retry** with exponential backoff
- ⚡ **Parallel downloads** using joblib
- 🛡️ **Robust error handling** with informative messages
- 📊 **Progress tracking** with detailed output
- 🔍 **Dry-run mode** to preview downloads
- 🎯 **Smart protocol detection** (auto-select Aspera or FTP)
- 📋 **Metadata download** with flexible formats (TSV, JSON, CSV)
- 🧬 **Qiita-ready metadata** with comprehensive field sets

## Quick Start

```bash
# Install dependencies
pip install click joblib

# Download FASTQ files (from project root directory)
python3 -m downloader.cli download-study PRJNA1073967

# Download metadata
python3 -m downloader.cli download-metadata PRJNA1073967

# Download Qiita-formatted metadata
python3 -m downloader.qiita_metadata PRJNA1073967 --out my_study.json
```

## Installation

### 1. Install Python Dependencies

```bash
pip install click joblib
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

### Download FASTQ Files

#### Basic Command

Run from the project root directory:

```bash
python3 -m downloader.cli download-study <STUDY_ACCESSION> [OPTIONS]
```

#### Common Options

| Option | Default | Description |
|--------|---------|-------------|
| `--out DIR` | `./data` | Output directory |
| `--jobs N` | `4` | Number of parallel downloads |
| `--method {auto,aspera,ftp}` | `auto` | Download method (auto = prefer Aspera) |
| `--retry N` | `5` | Max retry attempts per file |
| `--limit N` | `None` | Limit number of files to download |
| `--dry-run` | `False` | Preview without downloading |

#### Examples

**1. Basic Download**
```bash
python3 -m downloader.cli download-study PRJNA1073967
```
- Downloads to `./data/PRJNA1073967/`
- Uses 4 parallel jobs
- Auto mode prefers Aspera if available, falls back to FTP

**2. Custom Output Directory**
```bash
python3 -m downloader.cli download-study PRJNA1073967 --out /data/sequencing
```

**3. Maximum Speed (8 Parallel Jobs)**
```bash
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8
```

**4. Preview Before Downloading**
```bash
python3 -m downloader.cli download-study PRJNA1073967 --dry-run
```

**5. Test Download (First 10 Files)**
```bash
python3 -m downloader.cli download-study PRJNA1073967 --limit 10
```

### Download Metadata

The downloader provides two metadata download commands:
1. **`download-metadata`** - General-purpose metadata with flexible formats
2. **`download-qiita-metadata`** - Qiita-specific metadata in JSON format

#### General Metadata Download

Download comprehensive metadata in TSV, JSON, or CSV format.

**Basic Command:**
```bash
python3 -m downloader.cli download-metadata <STUDY_ACCESSION> [OPTIONS]
```

**Options:**

| Option | Default | Description |
|--------|---------|-------------|
| `--out DIR` | `./data` | Output directory |
| `--format {tsv,json,csv}` | `tsv` | Output format |
| `--fields LIST` | All fields | Comma-separated field list |

**Examples:**

```bash
# Download metadata as TSV (default)
python3 -m downloader.cli download-metadata PRJNA1073967

# Download as JSON
python3 -m downloader.cli download-metadata PRJNA1073967 --format json

# Download as CSV
python3 -m downloader.cli download-metadata PRJNA1073967 --format csv

# Custom output directory
python3 -m downloader.cli download-metadata PRJNA1073967 --out metadata/

# Download specific fields only
python3 -m downloader.cli download-metadata PRJNA1073967 \
    --fields "run_accession,sample_accession,fastq_ftp,library_layout"
```

**Output:**
- File saved as: `STUDY_ACCESSION_metadata.{tsv,json,csv}`
- Example: `PRJNA1073967_metadata.tsv`

#### Qiita-Specific Metadata Download

Download metadata optimized for Qiita uploads with a comprehensive default field set.

**Basic Command:**
```bash
python3 -m downloader.qiita_metadata <STUDY_ACCESSION> --out <OUTPUT_FILE> [OPTIONS]
```

**Options:**

| Option | Required | Description |
|--------|----------|-------------|
| `--out FILE` | Yes | Output file path (JSON) |
| `--fields LIST` | No | Comma-separated field list |

**Default Qiita Fields (45 total):**

The default field set includes everything needed for Qiita uploads:

- **Core Accessions:**
  - `study_accession`, `secondary_study_accession`
  - `sample_accession`, `secondary_sample_accession`
  - `experiment_accession`, `run_accession`

- **Sample Metadata:**
  - `sample_title`, `sample_alias`, `sample_description`
  - `tax_id`, `scientific_name`

- **Experiment Metadata:**
  - `experiment_title`, `experiment_alias`
  - `library_name`, `library_layout`, `library_strategy`
  - `library_source`, `library_selection`
  - `instrument_platform`, `instrument_model`

- **Run Metadata:**
  - `run_alias`, `read_count`, `base_count`

- **File Information:**
  - `fastq_ftp`, `fastq_md5`, `fastq_bytes`, `fastq_aspera`
  - `submitted_ftp`, `submitted_md5`, `submitted_bytes`
  - `submitted_aspera`, `submitted_format`

- **Geographic/Temporal:**
  - `collection_date`, `country`, `lat`, `lon`
  - `altitude`, `depth`, `elevation`

- **Additional:**
  - `center_name`, `first_public`, `last_updated`
  - `host`, `isolation_source`

**Examples:**

```bash
# Download with default Qiita fields
python3 -m downloader.qiita_metadata PRJNA1073967 --out my_study.json

# Save to specific directory
python3 -m downloader.qiita_metadata PRJNA1073967 --out metadata/PRJNA1073967_qiita.json

# Download only specific fields
python3 -m downloader.qiita_metadata PRJNA1073967 --out my_study.json \
    --fields "run_accession,sample_accession,fastq_ftp,library_layout,read_count"

# Use as part of workflow
python3 -m downloader.qiita_metadata PRJNA1073967 --out qiita_metadata.json
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8
```

**Output Format:**

The output is a JSON array with one object per run:

```json
[
  {
    "run_accession": "SRR27893690",
    "sample_accession": "SAMN39876543",
    "experiment_accession": "SRX23456789",
    "study_accession": "PRJNA1073967",
    "fastq_ftp": "ftp.sra.ebi.ac.uk/vol1/fastq/SRR278/090/SRR27893690/SRR27893690_1.fastq.gz;ftp.sra.ebi.ac.uk/vol1/fastq/SRR278/090/SRR27893690/SRR27893690_2.fastq.gz",
    "fastq_md5": "fa837cc5e1242a5a5ac39e47f3316806;e32246ca2888a3279366d096d9fc97d5",
    "library_layout": "PAIRED",
    "instrument_platform": "ILLUMINA",
    "instrument_model": "Illumina MiSeq",
    "read_count": "12345",
    ...
  },
  ...
]
```

## File Naming

Downloaded FASTQ files are named as:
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

## Complete Workflow Example

```bash
# 1. Download metadata for the study
python3 -m downloader.qiita_metadata PRJNA1073967 --out PRJNA1073967_metadata.json

# 2. Review metadata to understand the study
cat PRJNA1073967_metadata.json | python3 -m json.tool | less

# 3. Preview what files will be downloaded
python3 -m downloader.cli download-study PRJNA1073967 --dry-run

# 4. Download FASTQ files
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8

# 5. Verify downloads
ls -lh data/PRJNA1073967/
```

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
pip install joblib
```

Alternatively, run with `--jobs 1` (sequential mode doesn't require joblib).

### Problem: Downloads failing

**Solutions:**
1. Try FTP instead: `--method ftp`
2. Reduce parallel jobs: `--jobs 2`
3. Increase retries: `--retry 10`
4. Run diagnostic: `cd src/downloader && python3 diagnose_aspera.py`

### Problem: "Study not found" for metadata

**Solutions:**
1. Verify accession at [ENA Browser](https://www.ebi.ac.uk/ena/browser/)
2. Check for typos in the accession
3. Try alternative accession format (e.g., PRJNA* vs ERP*)
4. Ensure the study has sequencing data (not all studies do)

### Problem: Metadata fields missing or invalid

**Solutions:**
1. Check available fields at [ENA API Documentation](https://www.ebi.ac.uk/ena/portal/api/)
2. Use `--fields` to specify only the fields you need
3. For Qiita metadata, the default fields are validated and should work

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
  echo "Downloading metadata for $study..."
  python3 -m downloader.qiita_metadata $study --out ${study}_metadata.json
  
  echo "Downloading FASTQ files for $study..."
  python3 -m downloader.cli download-study $study --jobs 4
done
```

### Combine Metadata and Downloads

```bash
# Download metadata first to inspect the study
python3 -m downloader.qiita_metadata PRJNA1073967 --out study_info.json

# Count how many runs you'll download
cat study_info.json | python3 -c "import sys, json; print(len(json.load(sys.stdin)))"

# Then download the files
python3 -m downloader.cli download-study PRJNA1073967 --jobs 4
```

### Save Download Logs

```bash
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8 \
  2>&1 | tee download_$(date +%Y%m%d_%H%M%S).log
```

## Project Structure

```
knight-lab-downloader-project/
├── downloader/
│   ├── __init__.py
│   ├── cli.py              # Main command-line interface
│   ├── planner.py          # Download planning (ENA API)
│   ├── downloader.py       # Download execution
│   ├── metadata.py         # General metadata download
│   └── qiita_metadata.py   # Qiita-specific metadata download
├── data/                   # Default output directory (created automatically)
│   ├── PRJNA1073967/      # Study-specific subdirectory
│   │   ├── SAMPLE1.RUN1.R1.fastq.gz
│   │   └── SAMPLE1.RUN1.R2.fastq.gz
│   ├── PRJNA1073967_metadata.json  # Metadata files
│   └── PRJNA1073967_metadata.tsv
└── README.md
```

## Common Command Quick Reference

### FASTQ Downloads
```bash
# Basic download
python3 -m downloader.cli download-study PRJNA1073967

# Preview
python3 -m downloader.cli download-study PRJNA1073967 --dry-run

# Fast (8 parallel jobs)
python3 -m downloader.cli download-study PRJNA1073967 --jobs 8

# Reliable (FTP)
python3 -m downloader.cli download-study PRJNA1073967 --method ftp --retry 10

# Test (first 10 files)
python3 -m downloader.cli download-study PRJNA1073967 --limit 10
```

### Metadata Downloads
```bash
# Qiita metadata (JSON with comprehensive fields)
python3 -m downloader.qiita_metadata PRJNA1073967 --out my_study.json

# General metadata (TSV, all fields)
python3 -m downloader.cli download-metadata PRJNA1073967

# General metadata (JSON)
python3 -m downloader.cli download-metadata PRJNA1073967 --format json

# Specific fields only
python3 -m downloader.cli download-metadata PRJNA1073967 \
    --fields "run_accession,sample_accession,fastq_ftp"
```

### Help
```bash
# Main help
python3 -m downloader.cli --help

# Command-specific help
python3 -m downloader.cli download-study --help
python3 -m downloader.cli download-metadata --help
python3 -m downloader.qiita_metadata --help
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

## FAQ

**Q: Do I need to install anything besides Python dependencies?**  
A: No, but Aspera (optional) makes downloads 2-5x faster.

**Q: What's the difference between download-metadata and download-qiita-metadata?**  
A: `download-metadata` is flexible (TSV/JSON/CSV, custom fields, outputs to directory). `download-qiita-metadata` is specialized for Qiita (JSON only, comprehensive default fields, custom output path).

**Q: Can I use the metadata to see what I'm downloading before I download it?**  
A: Yes! Download metadata first, review it, then use `--dry-run` to preview, and finally download the FASTQ files.

**Q: How do I know which fields are available?**  
A: Check the [ENA API Documentation](https://www.ebi.ac.uk/ena/portal/api/). The Qiita metadata command uses validated fields that always work.

**Q: Can I download just a few files to test?**  
A: Yes! Use `--limit 10` to download only the first 10 files.

**Q: Can I interrupt and resume downloads?**  
A: Yes! Just run the same command again. Completed files are automatically skipped.

**Q: Where are files saved?**  
A: FASTQ files: `./data/STUDY_ACCESSION/`. Metadata: depends on command (see documentation above).

**Q: How many parallel jobs should I use?**  
A: Start with 4. Increase to 8 if you have fast internet and SSD. Use 1 for debugging.

## Related Resources

- [ENA Browser](https://www.ebi.ac.uk/ena/browser/) - Search for study accessions
- [SRA Run Selector](https://www.ncbi.nlm.nih.gov/Traces/study/) - NCBI's SRA interface
- [IBM Aspera Connect](https://www.ibm.com/aspera/connect/) - Download Aspera
- [ENA API Documentation](https://www.ebi.ac.uk/ena/portal/api/) - API details
- [Qiita](https://qiita.ucsd.edu/) - Microbiome analysis platform

## License

MIT License - see LICENSE file for details.

## Credits

Developed by Knight Lab for efficient FASTQ file and metadata downloads from ENA/SRA.