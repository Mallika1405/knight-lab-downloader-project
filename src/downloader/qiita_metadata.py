"""
Qiita-specific metadata download functionality for ENA studies.

This module downloads metadata from ENA and formats it specifically for Qiita uploads.
It retrieves ALL available fields and allows custom output file paths.
"""
import json
import urllib.request
import urllib.parse
import urllib.error
from pathlib import Path
from typing import Optional, List
import click


def download_qiita_metadata(
    study_accession: str,
    output_file: Path,
    fields: Optional[List[str]] = None
) -> Path:
    """
    Download Qiita-formatted metadata for a study from ENA.
    
    Args:
        study_accession: ENA/SRA study ID (e.g., 'ERP021896', 'PRJNA1073967')
        output_file: Full path where the metadata file should be saved
        fields: List of metadata fields to include (None = use Qiita default fields)
    
    Returns:
        Path to the saved metadata file
        
    Raises:
        ValueError: If study accession is invalid or no data found
        RuntimeError: If API request fails
        
    Example:
        >>> # Get default Qiita metadata fields
        >>> metadata_file = download_qiita_metadata(
        ...     "PRJNA1073967", 
        ...     Path("my_study_metadata.json")
        ... )
        >>> 
        >>> # Get specific fields only
        >>> metadata_file = download_qiita_metadata(
        ...     "PRJNA1073967",
        ...     Path("my_study_metadata.json"),
        ...     fields=["run_accession", "sample_accession"]
        ... )
    """
    # Default Qiita-relevant fields if none specified
    if fields is None:
        fields = [
            # Core accessions
            "study_accession",
            "secondary_study_accession",
            "sample_accession",
            "secondary_sample_accession",
            "experiment_accession",
            "run_accession",
            
            # Sample metadata
            "sample_title",
            "sample_alias",
            "sample_description",
            "tax_id",
            "scientific_name",
            
            # Experiment metadata
            "experiment_title",
            "experiment_alias",
            "library_name",
            "library_layout",
            "library_strategy",
            "library_source",
            "library_selection",
            "instrument_platform",
            "instrument_model",
            
            # Run metadata
            "run_alias",
            "read_count",
            "base_count",
            
            # File information (FASTQ)
            "fastq_ftp",
            "fastq_md5",
            "fastq_bytes",
            "fastq_aspera",
            
            # File information (submitted)
            "submitted_ftp",
            "submitted_md5",
            "submitted_bytes",
            "submitted_aspera",
            "submitted_format",
            
            # Additional useful fields
            "center_name",
            "first_public",
            "last_updated",
            "collection_date",
            "country",
            "host",
            "isolation_source",
            "lat",
            "lon",
            "altitude",
            "depth",
            "elevation",
        ]
    # Validate input
    if not study_accession or not study_accession.strip():
        raise ValueError("Study accession cannot be empty")
    
    study_accession = study_accession.strip()
    
    # Create output directory if it doesn't exist
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    # ENA Portal API endpoint
    base_url = "https://www.ebi.ac.uk/ena/portal/api/filereport"
    
    # Always fetch as TSV to get ALL fields (ENA's JSON format is incomplete)
    api_format = "tsv"
    
    # Build query parameters
    # Use specified fields (either defaults or user-provided)
    params = {
        "accession": study_accession,
        "result": "read_run",
        "format": api_format,
        "fields": ",".join(fields),
        "limit": 0,  # No limit
    }
    
    url = f"{base_url}?{urllib.parse.urlencode(params)}"
    
    # Fetch data from ENA API
    click.echo(f"Fetching Qiita metadata for study: {study_accession}")
    click.echo(f"Getting {len(fields)} Qiita-specific fields from ENA...")
    
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            raw_data = response.read().decode()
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
    except Exception as e:
        raise RuntimeError(f"Unexpected error fetching metadata from ENA: {e}")
    
    # Validate response
    if not raw_data or raw_data.strip() == "":
        raise ValueError(
            f"No metadata found for study '{study_accession}'. "
            "This study may not have sequencing data."
        )
    
    # Parse TSV data
    lines = raw_data.strip().split('\n')
    if len(lines) < 2:
        raise ValueError(f"No data rows found for study '{study_accession}'")
    
    header = lines[0].split('\t')
    data_rows = lines[1:]
    
    # Convert TSV to JSON with all fields for Qiita
    records = []
    for row in data_rows:
        values = row.split('\t')
        record = {}
        for i, field_name in enumerate(header):
            # Handle cases where row has fewer values than headers
            value = values[i] if i < len(values) else ""
            record[field_name] = value
        records.append(record)
    
    # Save as JSON (Qiita-friendly format)
    with open(output_file, 'w') as f:
        json.dump(records, f, indent=2)
    
    record_count = len(records)
    field_count = len(header)
    
    # Display summary
    click.echo(f"✓ Qiita metadata saved: {output_file}")
    click.echo(f"  Records: {record_count}")
    click.echo(f"  Fields:  {field_count}")
    click.echo(f"  Format:  JSON (Qiita-ready)")
    
    return output_file


@click.command("download-qiita-metadata")
@click.argument("study_accession", type=str)
@click.option(
    "--out",
    "output_file",
    type=click.Path(path_type=Path),
    required=True,
    help="Output file path (e.g., my_study_metadata.json)"
)
@click.option(
    "--fields",
    type=str,
    default=None,
    help="Comma-separated list of specific fields (default: Qiita-specific field set)"
)
def download_qiita_metadata_cli(
    study_accession: str,
    output_file: Path,
    fields: Optional[str]
) -> None:
    """
    Download Qiita-formatted metadata for a given study accession from ENA.
    
    By default, downloads a comprehensive set of Qiita-relevant metadata fields
    including accessions, sample info, experiment details, and file locations.
    
    Default fields include:
      - Accessions: study, sample, experiment, run
      - Sample metadata: title, description, taxonomy
      - Experiment: library layout, strategy, platform, model
      - Files: FASTQ FTP links, MD5s, file sizes, Aspera links
      - Additional: dates, location, host info
    
    STUDY_ACCESSION can be an ENA/SRA study ID like:
      - PRJNA1073967 (SRA format)
      - ERP021896 (ENA format)
    
    Examples:
    
        # Download default Qiita metadata fields
        python3 -m downloader.qiita_metadata PRJNA1073967 --out my_study.json
        
        # Download to specific directory with custom filename
        python3 -m downloader.qiita_metadata PRJNA1073967 --out metadata/study_PRJNA1073967.json
        
        # Download specific fields only
        python3 -m downloader.qiita_metadata PRJNA1073967 --out my_study.json \\
            --fields "run_accession,sample_accession,fastq_ftp,read_count"
        
        # Download to current directory
        python3 -m downloader.qiita_metadata PRJNA1073967 --out PRJNA1073967_qiita.json
    """
    # Parse fields if provided
    field_list = None
    if fields:
        field_list = [f.strip() for f in fields.split(",") if f.strip()]
    
    # Display configuration
    click.echo("="*60)
    click.echo("Qiita Metadata Download")
    click.echo("="*60)
    click.echo(f"Study:  {study_accession}")
    click.echo(f"Output: {output_file}")
    if field_list:
        click.echo(f"Fields: {len(field_list)} custom fields")
    else:
        click.echo("Fields: Default Qiita-specific field set")
    click.echo("="*60)
    click.echo()
    
    # Download metadata
    try:
        output_path = download_qiita_metadata(
            study_accession,
            output_file,
            fields=field_list
        )
        
        click.echo()
        click.echo("="*60)
        click.echo("✓ Download complete!")
        click.echo(f"Qiita metadata file: {output_path}")
        click.echo("="*60)
        
    except Exception as e:
        click.echo(f"\n✗ Error: {e}", err=True)
        raise click.Abort()


if __name__ == "__main__":
    download_qiita_metadata_cli()