import urllib.request
import urllib.error
from pathlib import Path
from typing import List
import time
import click

from .planner import DownloadTask


def download_file(task: DownloadTask, max_retries: int = 5) -> bool:
    """
    Download a single file with retry logic.
    
    Args:
        task: DownloadTask containing URL and output path
        max_retries: Maximum number of retry attempts
    
    Returns:
        True if successful, False otherwise
    """
    # Create output directory if needed
    task.output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Skip if already exists
    if task.output_path.exists():
        click.echo(f"✓ Skip (exists): {task.output_path.name}")
        return True
    
    # Retry loop
    for attempt in range(1, max_retries + 1):
        try:
            click.echo(f"↓ Downloading: {task.output_path.name} (attempt {attempt}/{max_retries})")
            
            # Download with urllib
            with urllib.request.urlopen(task.url, timeout=300) as response:
                # Write to temp file first, then rename (atomic)
                temp_path = task.output_path.with_suffix(task.output_path.suffix + ".tmp")
                
                with open(temp_path, 'wb') as f:
                    # Download in chunks
                    chunk_size = 8192
                    while True:
                        chunk = response.read(chunk_size)
                        if not chunk:
                            break
                        f.write(chunk)
                
                # Rename temp file to final name
                temp_path.rename(task.output_path)
            
            click.echo(f"✓ Success: {task.output_path.name}")
            return True
            
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            click.echo(f"✗ Failed: {task.output_path.name} - {e}", err=True)
            
            # Clean up partial download
            temp_path = task.output_path.with_suffix(task.output_path.suffix + ".tmp")
            if temp_path.exists():
                temp_path.unlink()
            
            if attempt < max_retries:
                wait_time = min(2 ** attempt, 30)  # Exponential backoff, max 30s
                click.echo(f"  Retrying in {wait_time}s...", err=True)
                time.sleep(wait_time)
            else:
                click.echo(f"✗ Gave up after {max_retries} attempts: {task.output_path.name}", err=True)
                return False
    
    return False


def execute_downloads(tasks: List[DownloadTask], jobs: int, max_retries: int) -> None:
    """
    Execute all download tasks, optionally in parallel.
    
    Args:
        tasks: List of DownloadTask objects
        jobs: Number of parallel jobs (1 = sequential)
        max_retries: Max retries per file
    """
    if not tasks:
        click.echo("No tasks to download.")
        return
    
    click.echo(f"\n{'='*60}")
    click.echo(f"Starting downloads: {len(tasks)} files with {jobs} parallel job(s)")
    click.echo(f"{'='*60}\n")
    
    if jobs == 1:
        # Sequential downloads
        results = [download_file(task, max_retries) for task in tasks]
    else:
        # Parallel downloads with joblib
        try:
            from joblib import Parallel, delayed
            results = Parallel(n_jobs=jobs)(
                delayed(download_file)(task, max_retries) for task in tasks
            )
        except ImportError:
            click.echo("Warning: joblib not installed, falling back to sequential downloads", err=True)
            results = [download_file(task, max_retries) for task in tasks]
    
    # Summary
    success_count = sum(results)
    fail_count = len(results) - success_count
    
    click.echo(f"\n{'='*60}")
    click.echo(f"Download Summary:")
    click.echo(f"  ✓ Success: {success_count}/{len(tasks)}")
    if fail_count > 0:
        click.echo(f"  ✗ Failed:  {fail_count}/{len(tasks)}")
    click.echo(f"{'='*60}")