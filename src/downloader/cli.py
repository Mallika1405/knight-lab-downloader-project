from pathlib import Path
import click

from .planner import plan_downloads
from .downloader import execute_downloads


@click.group()
def main() -> None:
    """Knight Lab Downloader CLI."""
    pass


@main.command("download-study")
@click.argument("study_accession", type=str)
@click.option("--out", "out_dir", type=click.Path(path_type=Path), default=Path("data"))
@click.option("--jobs", type=int, default=4, show_default=True)
@click.option(
    "--method",
    type=click.Choice(["auto", "aspera", "ftp"], case_sensitive=False),
    default="auto",
    show_default=True,
)
@click.option("--retry", type=int, default=5, show_default=True)
@click.option("--dry-run", is_flag=True, help="Print planned downloads without downloading.")
def download_study(
    study_accession: str, 
    out_dir: Path, 
    jobs: int, 
    method: str, 
    retry: int, 
    dry_run: bool
) -> None:
    """Download all FASTQ files for a given study accession from ENA."""
    
    # Determine if we should use Aspera
    use_aspera = (method == "aspera")
    
    click.echo(f"Study: {study_accession}")
    click.echo(f"Out:   {out_dir / study_accession}")
    click.echo(f"Jobs:  {jobs} | Method: {method} | Retry: {retry}")
    
    # Plan downloads
    try:
        tasks = plan_downloads(study_accession, out_dir, use_aspera=use_aspera)
    except Exception as e:
        click.echo(f"Error planning downloads: {e}", err=True)
        raise click.Abort()
    
    click.echo(f"Planned tasks: {len(tasks)}\n")
    
    if dry_run:
        # Show what would be downloaded
        for t in tasks:
            click.echo(f"- {t.read}  {t.output_path.name}")
            click.echo(f"  run={t.run_accession} sample={t.sample_accession}")
            click.echo(f"  url={t.url}\n")
        
        click.echo("Dry-run: no downloads executed.")
        return
    
    # Execute downloads
    execute_downloads(tasks, jobs, retry)