"""
Download planning for ENA FASTQ files.

This module queries the ENA API to build a list of download tasks
for all FASTQ files associated with a study accession.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import List
import urllib.request
import urllib.parse
import urllib.error
import json


@dataclass(frozen=True)
class DownloadTask:
    """
    Represents a single file download task.
    
    Attributes:
        study: Study accession (e.g., PRJNA1073967)
        sample_accession: Sample ID (e.g., SAMN39876543)
        run_accession: Run ID (e.g., SRR12345678)
        read: Read number (R1, R2, etc.)
        output_path: Local path where file should be saved
        url: Full download URL (FTP or Aspera)
    """
    study: str
    sample_accession: str
    run_accession: str
    read: str
    output_path: Path
    url: str


def plan_downloads(
    study_accession: str,
    out_dir: Path,
    use_aspera: bool = False
) -> List[DownloadTask]:
    """
    Query ENA API to get all FASTQ download URLs for a study.
    
    Args:
        study_accession: ENA/SRA study ID (e.g., 'ERP021896', 'PRJNA1073967')
        out_dir: Base output directory (files saved to out_dir/study_accession/)
        use_aspera: If True, use Aspera URLs; otherwise use FTP URLs
    
    Returns:
        List of DownloadTask objects ready for downloading
        
    Raises:
        ValueError: If study accession is invalid or no data found
        RuntimeError: If API request fails
        
    Example:
        >>> tasks = plan_downloads("PRJNA1073967", Path("data"))
        >>> print(f"Found {len(tasks)} files to download")
    """
    # Validate input
    if not study_accession or not study_accession.strip():
        raise ValueError("Study accession cannot be empty")
    
    study_accession = study_accession.strip()
    
    # ENA Portal API endpoint
    base_url = "https://www.ebi.ac.uk/ena/portal/api/filereport"
    
    # Fields we need from the API
    fields = [
        "run_accession",
        "sample_accession",
        "fastq_ftp",
        "fastq_aspera",
    ]
    
    # Build query parameters
    params = {
        "accession": study_accession,
        "result": "read_run",
        "fields": ",".join(fields),
        "format": "json",
        "limit": 0,  # No limit
    }
    
    url = f"{base_url}?{urllib.parse.urlencode(params)}"
    
    # Fetch data from ENA API
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = json.loads(response.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise ValueError(
                f"Study '{study_accession}' not found in ENA. "
                "Check the accession and try again."
            )
        else:
            raise RuntimeError(f"ENA API HTTP error {e.code}: {e.reason}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Failed to connect to ENA API: {e.reason}")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Invalid JSON response from ENA API: {e}")
    except Exception as e:
        raise RuntimeError(f"Unexpected error fetching data from ENA: {e}")
    
    # Validate response
    if not data:
        raise ValueError(
            f"No FASTQ files found for study '{study_accession}'. "
            "This study may not have sequencing data."
        )
    
    # Build download tasks
    tasks: List[DownloadTask] = []
    out_study_dir = out_dir / study_accession
    
    for entry in data:
        run_acc = entry.get("run_accession")
        sample_acc = entry.get("sample_accession")
        
        # Skip entries without required fields
        if not run_acc or not sample_acc:
            continue
        
        # Get URLs based on selected method
        if use_aspera:
            urls_raw = entry.get("fastq_aspera", "")
        else:
            urls_raw = entry.get("fastq_ftp", "")
        
        # Skip if no URLs available
        if not urls_raw:
            continue
        
        # URLs are semicolon-separated (e.g., "path/R1.fastq.gz;path/R2.fastq.gz")
        urls = [u.strip() for u in urls_raw.split(";") if u.strip()]
        
        for i, url in enumerate(urls, start=1):
            # Determine read number (R1, R2, etc.)
            read = f"R{i}"
            
            # Normalize URL format
            if use_aspera:
                # Aspera URLs should have the era-fasp@ prefix
                if not url.startswith(("era-fasp@", "fasp://")):
                    url = f"era-fasp@{url}"
            else:
                # FTP URLs should have the ftp:// prefix
                if not url.startswith("ftp://"):
                    url = f"ftp://{url}"
            
            # Build output filename: SAMPLE.RUN.R1.fastq.gz
            filename = f"{sample_acc}.{run_acc}.{read}.fastq.gz"
            output_path = out_study_dir / filename
            
            # Create download task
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
    
    # Final validation
    if not tasks:
        raise ValueError(
            f"No downloadable FASTQ files found for study '{study_accession}'. "
            f"The API returned {len(data)} runs, but none had valid download URLs."
        )
    
    return tasks