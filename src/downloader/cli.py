"""
Command-line interface for Knight Lab Downloader.

Provides commands to download FASTQ files and metadata from ENA/SRA databases.
"""
from pathlib import Path
import click

from .planner import plan_downloads
from .downloader import execute_downloads
from .metadata import download_metadata
from .qiita_metadata import download_qiita_metadata


@click.group()
def main() -> None:
    """
    Knight Lab Downloader - Download FASTQ files and metadata from ENA/SRA.
    
    Examples:
        knight-downloader download-study PRJNA1073967 --jobs 4
        knight-downloader download-metadata PRJNA1073967
        knight-downloader download-qiita-metadata PRJNA1073967 --out my_study.json
    """
    pass


@main.command("download-qiita-metadata")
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
def download_qiita_metadata_command(
    study_accession: str,
    output_file: Path,
    fields: str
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
        knight-downloader download-qiita-metadata PRJNA1073967 --out my_study.json
        
        # Download to specific directory with custom filename
        knight-downloader download-qiita-metadata PRJNA1073967 --out metadata/study_PRJNA1073967.json
        
        # Download specific fields only
        knight-downloader download-qiita-metadata PRJNA1073967 --out my_study.json \\
            --fields "run_accession,sample_accession,fastq_ftp,read_count"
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


@main.command("download-metadata")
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
    help="Comma-separated list of fields to include (default: comprehensive set)"
)
def download_metadata_command(
    study_accession: str,
    out_dir: Path,
    format: str,
    fields: str
) -> None:
    """
    Download metadata for a given study accession from ENA.
    
    STUDY_ACCESSION can be an ENA/SRA study ID like:
      - PRJNA1073967 (SRA format)
      - ERP021896 (ENA format)
    
    The metadata includes sample information, sequencing details, and file locations.
    
    Examples:
    
        # Download metadata as TSV (default)
        knight-downloader download-metadata PRJNA1073967
        
        # Download as JSON
        knight-downloader download-metadata PRJNA1073967 --format json
        
        # Download as CSV
        knight-downloader download-metadata PRJNA1073967 --format csv
        
        # Custom output directory
        knight-downloader download-metadata PRJNA1073967 --out metadata/
        
        # Download specific fields only
        knight-downloader download-metadata PRJNA1073967 \\
            --fields "run_accession,sample_accession,fastq_ftp"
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
        click.echo("Fields: Comprehensive default set")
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


@main.command("download-study")
@click.argument("study_accession", type=str)
@click.option(
    "--out",
    "out_dir",
    type=click.Path(path_type=Path),
    default=Path("data"),
    show_default=True,
    help="Output directory for downloaded files"
)
@click.option(
    "--jobs",
    type=int,
    default=4,
    show_default=True,
    help="Number of parallel download jobs (1 = sequential)"
)
@click.option(
    "--method",
    type=click.Choice(["auto", "aspera", "ftp"], case_sensitive=False),
    default="auto",
    show_default=True,
    help="Download method (auto = prefer Aspera if available)"
)
@click.option(
    "--retry",
    type=int,
    default=5,
    show_default=True,
    help="Maximum retry attempts per file"
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Print planned downloads without executing them"
)
@click.option(
    "--limit",
    type=int,
    default=None,
    help="Limit number of files to download (useful for testing)"
)
def download_study(
    study_accession: str,
    out_dir: Path,
    jobs: int,
    method: str,
    retry: int,
    dry_run: bool,
    limit: int
) -> None:
    """
    Download all FASTQ files for a given study accession from ENA.
    
    STUDY_ACCESSION can be an ENA/SRA study ID like:
      - PRJNA1073967 (SRA format)
      - ERP021896 (ENA format)
    
    Examples:
    
        # Download with 4 parallel jobs using auto-detected method
        knight-downloader download-study PRJNA1073967
        
        # Download only first 10 files (for testing)
        knight-downloader download-study PRJNA1073967 --limit 10
        
        # Force FTP download with 8 parallel jobs
        knight-downloader download-study ERP021896 --method ftp --jobs 8
        
        # Preview what would be downloaded
        knight-downloader download-study PRJNA1073967 --dry-run
    """
    # Validate inputs
    if jobs < 1:
        raise click.BadParameter("jobs must be at least 1")
    
    if retry < 1:
        raise click.BadParameter("retry must be at least 1")
    
    if limit is not None and limit < 1:
        raise click.BadParameter("limit must be at least 1")
    
    # Determine download method
    if method == "auto":
        # Auto mode: try Aspera, fall back to FTP if not available
        use_aspera = True  # planner will handle fallback
        method_display = "auto (prefer Aspera)"
    elif method == "aspera":
        use_aspera = True
        method_display = "Aspera"
    else:  # method == "ftp"
        use_aspera = False
        method_display = "FTP"
    
    # Display configuration
    click.echo(f"Study:  {study_accession}")
    click.echo(f"Output: {out_dir / study_accession}")
    click.echo(f"Jobs:   {jobs}")
    click.echo(f"Method: {method_display}")
    click.echo(f"Retry:  {retry}")
    if limit:
        click.echo(f"Limit:  {limit} files")
    
    # Plan downloads
    try:
        tasks = plan_downloads(study_accession, out_dir, use_aspera=use_aspera)
    except Exception as e:
        click.echo(f"\n✗ Error planning downloads: {e}", err=True)
        raise click.Abort()
    
    if not tasks:
        click.echo("\n⚠ No files found for this study.", err=True)
        return
    
    # Apply limit if specified
    if limit and len(tasks) > limit:
        click.echo(f"\nFound {len(tasks)} files, limiting to first {limit}")
        tasks = tasks[:limit]
    
    click.echo(f"\nPlanned tasks: {len(tasks)}")
    
    # Dry run mode: just show what would be downloaded
    if dry_run:
        click.echo("\n" + "="*60)
        click.echo("DRY RUN - Files that would be downloaded:")
        click.echo("="*60 + "\n")
        
        for i, task in enumerate(tasks, start=1):
            click.echo(f"{i}. {task.output_path.name}")
            click.echo(f"   Read:   {task.read}")
            click.echo(f"   Run:    {task.run_accession}")
            click.echo(f"   Sample: {task.sample_accession}")
            click.echo(f"   URL:    {task.url}")
            click.echo()
        
        click.echo("="*60)
        click.echo("Dry-run complete: no downloads executed.")
        click.echo("="*60)
        return
    
    # Execute downloads
    execute_downloads(tasks, jobs, retry)


if __name__ == "__main__":
    main()