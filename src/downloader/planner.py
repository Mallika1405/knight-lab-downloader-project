from dataclasses import dataclass
from pathlib import Path
from typing import List
import urllib.request
import urllib.parse
import json


@dataclass(frozen=True)
class DownloadTask:
    study: str
    sample_accession: str
    run_accession: str
    read: str
    output_path: Path
    url: str


def plan_downloads(study_accession: str, out_dir: Path, use_aspera: bool = False) -> List[DownloadTask]:
    """
    Query ENA API to get all FASTQ download URLs for a study.
    
    Args:
        study_accession: ENA/SRA study ID (e.g., 'ERP021896', 'PRJNA1073967')
        out_dir: Base output directory
        use_aspera: If True, use Aspera URLs instead of FTP
    
    Returns:
        List of DownloadTask objects ready to download
    """
    
    # ENA Portal API endpoint
    base_url = "https://www.ebi.ac.uk/ena/portal/api/filereport"
    
    # Fields we need from ENA
    fields = [
        "run_accession",
        "sample_accession",
        "fastq_ftp",
        "fastq_aspera",
    ]
    
    # Build the query
    params = {
        "accession": study_accession,
        "result": "read_run",
        "fields": ",".join(fields),
        "format": "json",
        "limit": 0,  # No limit
    }
    
    url = f"{base_url}?{urllib.parse.urlencode(params)}"
    
    # Fetch data from ENA
    try:
        with urllib.request.urlopen(url) as response:
            data = json.loads(response.read().decode())
    except Exception as e:
        raise RuntimeError(f"Failed to fetch data from ENA for {study_accession}: {e}")
    
    if not data:
        raise ValueError(f"No data found for study {study_accession}")
    
    # Build download tasks
    tasks: List[DownloadTask] = []
    out_study_dir = out_dir / study_accession
    
    for entry in data:
        run_acc = entry.get("run_accession")
        sample_acc = entry.get("sample_accession")
        
        if not run_acc or not sample_acc:
            continue
        
        # Get URLs (FTP or Aspera)
        if use_aspera:
            urls_raw = entry.get("fastq_aspera", "")
        else:
            urls_raw = entry.get("fastq_ftp", "")
        
        if not urls_raw:
            continue
        
        # URLs are semicolon-separated (R1;R2 or just R1 for single-end)
        urls = urls_raw.split(";")
        
        for i, url in enumerate(urls, start=1):
            url = url.strip()
            if not url:
                continue
            
            # Determine read number (R1, R2, etc.)
            read = f"R{i}"
            
            # Build output filename: SAMPLE.RUN.R1.fastq.gz
            filename = f"{sample_acc}.{run_acc}.{read}.fastq.gz"
            output_path = out_study_dir / filename
            
            # Prepend protocol if needed
            if use_aspera and not url.startswith("era-fasp@"):
                # Aspera URLs from ENA look like: era-fasp@fasp.sra.ebi.ac.uk:vol1/fastq/...
                # Sometimes they're already prefixed, sometimes not
                if not url.startswith("fasp://") and not url.startswith("era-fasp@"):
                    url = f"era-fasp@{url}"
            else:
                # FTP URLs should have ftp:// prefix
                if not url.startswith("ftp://"):
                    url = f"ftp://{url}"
            
            tasks.append(
                DownloadTask(
                    study=study_accession,
                    sample_accession=sample_acc,
                    run_accession=run_acc,
                    read=read,
                    output_path=output_path,
                    url=url,
                )
            )
    
    return tasks


def plan_downloads_stub(study_accession: str, out_dir: Path) -> List[DownloadTask]:
    """
    Stub planner for testing - now calls the real implementation!
    """
    return plan_downloads(study_accession, out_dir, use_aspera=False)