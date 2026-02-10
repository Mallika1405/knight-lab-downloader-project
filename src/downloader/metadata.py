"""
Metadata download functionality for ENA studies.

This module handles downloading and saving study metadata from the ENA API
in various formats (TSV, JSON, CSV). By default, retrieves ALL available fields from ENA.
"""
import json
import urllib.request
import urllib.parse
import urllib.error
from pathlib import Path
from typing import Optional, List, Dict, Any
import click


def download_metadata(
    study_accession: str,
    out_dir: Path,
    format: str = "tsv",
    fields: Optional[List[str]] = None
) -> Path:
    """
    Download metadata for a study from ENA.
    
    Args:
        study_accession: ENA/SRA study ID (e.g., 'ERP021896', 'PRJNA1073967')
        out_dir: Directory where metadata file should be saved
        format: Output format ('tsv', 'json', or 'csv')
        fields: List of metadata fields to include (None = ALL available fields from ENA)
    
    Returns:
        Path to the saved metadata file
        
    Raises:
        ValueError: If study accession is invalid or no data found
        RuntimeError: If API request fails
        
    Example:
        >>> # Get ALL metadata fields
        >>> metadata_file = download_metadata("PRJNA1073967", Path("data"))
        >>> 
        >>> # Get specific fields only
        >>> metadata_file = download_metadata("PRJNA1073967", Path("data"), 
        ...                                    fields=["run_accession", "sample_accession"])
    """
    # Validate input
    if not study_accession or not study_accession.strip():
        raise ValueError("Study accession cannot be empty")
    
    study_accession = study_accession.strip()
    
    # Create output directory if it doesn't exist
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # ENA Portal API endpoint
    base_url = "https://www.ebi.ac.uk/ena/portal/api/filereport"
    
    # Always fetch as TSV to get ALL fields (ENA's JSON format is incomplete)
    api_format = "tsv"
    file_ext = format
    
    # Build query parameters
    # IMPORTANT: If fields is None, we omit the fields parameter entirely
    # This tells ENA to return ALL available fields
    params = {
        "accession": study_accession,
        "result": "read_run",
        "format": api_format,
        "limit": 0,  # No limit
    }
    
    # Only add fields parameter if user specified custom fields
    if fields is not None:
        params["fields"] = ",".join(fields)
    
    url = f"{base_url}?{urllib.parse.urlencode(params)}"
    
    # Fetch data from ENA API
    click.echo(f"Fetching metadata for study: {study_accession}")
    if fields is None:
        click.echo("Getting ALL available metadata fields from ENA...")
    else:
        click.echo(f"Getting {len(fields)} custom fields...")
    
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
    
    # Prepare output file path
    output_file = out_dir / f"{study_accession}_metadata.{file_ext}"
    
    # Save metadata in requested format
    if format == "json":
        # Convert TSV to JSON with all fields
        records = []
        for row in data_rows:
            values = row.split('\t')
            record = {}
            for i, field_name in enumerate(header):
                # Handle cases where row has fewer values than headers
                value = values[i] if i < len(values) else ""
                record[field_name] = value
            records.append(record)
        
        with open(output_file, 'w') as f:
            json.dump(records, f, indent=2)
        
        record_count = len(records)
        field_count = len(header)
        
    elif format == "csv":
        # Convert TSV to CSV
        csv_lines = [line.replace('\t', ',') for line in lines]
        csv_data = '\n'.join(csv_lines)
        
        with open(output_file, 'w') as f:
            f.write(csv_data)
        
        record_count = len(data_rows)
        field_count = len(header)
        
    else:  # format == "tsv"
        # Save as-is
        with open(output_file, 'w') as f:
            f.write(raw_data)
        
        record_count = len(data_rows)
        field_count = len(header)
    
    # Display summary
    click.echo(f"✓ Metadata saved: {output_file}")
    click.echo(f"  Records: {record_count}")
    click.echo(f"  Fields:  {field_count}")
    click.echo(f"  Format:  {format.upper()}")
    
    return output_file


@click.command("download-metadata")
@click.argument("study_accession", type=str)
@click.option(
    "--out",
    "out_dir",
    type=click.Path(path_type=Path),
    default=Path("data"),
    show_default=True,
    help="Output directory for metadata file"
)
@click.option(
    "--format",
    type=click.Choice(["tsv", "json", "csv"], case_sensitive=False),
    default="tsv",
    show_default=True,
    help="Output format for metadata"
)
@click.option(
    "--fields",
    type=str,
    default=None,
    help="Comma-separated list of specific fields (default: ALL available fields)"
)
def download_metadata_cli(
    study_accession: str,
    out_dir: Path,
    format: str,
    fields: Optional[str]
) -> None:
    """
    Download metadata for a given study accession from ENA.
    
    By default, downloads ALL available metadata fields from ENA.
    Use --fields to get specific fields only.
    
    STUDY_ACCESSION can be an ENA/SRA study ID like:
      - PRJNA1073967 (SRA format)
      - ERP021896 (ENA format)
    
    Examples:
    
        # Download ALL metadata fields (default)
        python3 -m downloader.metadata PRJNA1073967
        
        # Download as JSON
        python3 -m downloader.metadata PRJNA1073967 --format json
        
        # Download specific fields only
        python3 -m downloader.metadata PRJNA1073967 \\
            --fields "run_accession,sample_accession,fastq_ftp,read_count"
        
        # Custom output directory
        python3 -m downloader.metadata PRJNA1073967 --out metadata/
    """
    # Parse fields if provided
    field_list = None
    if fields:
        field_list = [f.strip() for f in fields.split(",") if f.strip()]
    
    # Display configuration
    click.echo("="*60)
    click.echo("ENA Metadata Download")
    click.echo("="*60)
    click.echo(f"Study:  {study_accession}")
    click.echo(f"Output: {out_dir}")
    click.echo(f"Format: {format.upper()}")
    if field_list:
        click.echo(f"Fields: {len(field_list)} custom fields")
    else:
        click.echo("Fields: ALL available fields from ENA")
    click.echo("="*60)
    click.echo()
    
    # Download metadata
    try:
        output_file = download_metadata(
            study_accession,
            out_dir,
            format=format,
            fields=field_list
        )
        
        click.echo()
        click.echo("="*60)
        click.echo("✓ Download complete!")
        click.echo(f"Metadata file: {output_file}")
        click.echo("="*60)
        
    except Exception as e:
        click.echo(f"\n✗ Error: {e}", err=True)
        raise click.Abort()


if __name__ == "__main__":
    download_metadata_cli()