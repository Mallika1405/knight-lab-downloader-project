"""
Download functionality for ENA FASTQ files using Aspera or FTP.

This module handles file downloads with retry logic, parallel execution support,
and automatic protocol detection.
"""
import os
import time
import shutil
import subprocess
import urllib.request
import urllib.error
from pathlib import Path
from typing import List, Optional
import click

from .planner import DownloadTask


def find_ascp() -> Path:
    """
    Find the ascp binary in common installation locations.
    
    Returns:
        Path to ascp binary
        
    Raises:
        RuntimeError: If ascp is not found
    """
    # Check if ascp is in PATH first (most reliable)
    ascp_in_path = shutil.which("ascp")
    if ascp_in_path:
        return Path(ascp_in_path)
    
    # Try common installation locations
    possible_paths = [
        Path("/Applications/IBM Aspera Connect.app/Contents/Resources/ascp"),  # macOS
        Path.home() / ".aspera" / "connect" / "bin" / "ascp",  # Linux/Manual install
        Path("/usr/local/bin/ascp"),  # System-wide install
        Path("/opt/aspera/bin/ascp"),  # Alternative Linux location
    ]
    
    for path in possible_paths:
        if path.exists():
            return path
    
    raise RuntimeError(
        "ascp (Aspera CLI) not found. Install it with:\n"
        "  macOS: brew install --cask ibm-aspera-connect\n"
        "  Linux: Download from https://www.ibm.com/aspera/connect/"
    )


def find_ascp_key(ascp_path: Path) -> Optional[Path]:
    """
    Find the OpenSSH key bundled with Aspera Connect.
    
    Args:
        ascp_path: Path to the ascp binary
        
    Returns:
        Path to the key file, or None if not found
        
    Note:
        Some Aspera configurations allow anonymous access without a key.
        The caller should handle the case where this returns None.
    """
    key_name = "asperaweb_id_dsa.openssh"
    
    possible_key_locations = [
        ascp_path.parent / key_name,
        ascp_path.parent.parent / "etc" / key_name,
        Path.home() / ".aspera" / "connect" / "etc" / key_name,
        Path("/Applications/IBM Aspera Connect.app/Contents/Resources") / key_name,
    ]
    
    for path in possible_key_locations:
        if path.exists():
            return path
    
    return None


def download_file_aspera(task: DownloadTask, max_retries: int = 5) -> bool:
    """
    Download a single file using Aspera with retry logic.
    
    Args:
        task: DownloadTask containing URL and output path
        max_retries: Maximum number of retry attempts (default: 5)
    
    Returns:
        True if download succeeded, False otherwise
    """
    # Ensure output directory exists
    task.output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Skip if file already exists
    if task.output_path.exists():
        click.echo(f"✓ Skip (exists): {task.output_path.name}")
        return True
    
    # Find ascp binary
    try:
        ascp_path = find_ascp()
    except RuntimeError as e:
        click.echo(f"✗ Error: {e}", err=True)
        return False
    
    # Try to find SSH key (optional for ENA)
    key_path = find_ascp_key(ascp_path)
    
    # Retry loop with exponential backoff
    for attempt in range(1, max_retries + 1):
        try:
            click.echo(
                f"↓ Downloading (Aspera): {task.output_path.name} "
                f"(attempt {attempt}/{max_retries})"
            )
            
            # Build ascp command
            # -T: Disable encryption (faster, ENA doesn't require it)
            # -Q: Enable fair transfer policy (adaptive rate)
            # -k 1: Enable resume on error
            # -l 300m: Target rate 300 Mbps
            # -P 33001: Use Aspera UDP port
            cmd = [
                str(ascp_path),
                "-T",              # Disable encryption
                "-Q",              # Adaptive rate
                "-k", "1",         # Resume on error
                "-l", "300m",      # Target rate
                "-P", "33001",     # Aspera port
            ]
            
            # Add SSH key if found (not always required for ENA)
            if key_path:
                cmd.extend(["-i", str(key_path)])
            
            # Add source and destination
            cmd.extend([task.url, str(task.output_path)])
            
            # Set up environment (suppress password prompt)
            env = os.environ.copy()
            if "ASPERA_SCP_PASS" not in env:
                env["ASPERA_SCP_PASS"] = ""
            
            # Execute ascp
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=900,  # 15 minute timeout
                stdin=subprocess.DEVNULL,  # No interactive input
                env=env
            )
            
            # Check if download succeeded
            if result.returncode == 0 and task.output_path.exists():
                click.echo(f"✓ Success: {task.output_path.name}")
                return True
            else:
                error_msg = result.stderr.strip() or result.stdout.strip()
                raise RuntimeError(f"ascp failed with code {result.returncode}: {error_msg}")
            
        except (subprocess.TimeoutExpired, RuntimeError, OSError) as e:
            click.echo(f"✗ Failed: {task.output_path.name} - {e}", err=True)
            
            # Clean up partial download
            if task.output_path.exists():
                try:
                    task.output_path.unlink()
                except OSError:
                    pass  # Best effort cleanup
            
            # Retry with exponential backoff
            if attempt < max_retries:
                wait_time = min(2 ** attempt, 30)  # Cap at 30 seconds
                click.echo(f"  Retrying in {wait_time}s...", err=True)
                time.sleep(wait_time)
            else:
                click.echo(
                    f"✗ Gave up after {max_retries} attempts: {task.output_path.name}",
                    err=True
                )
                return False
    
    return False


def download_file_ftp(task: DownloadTask, max_retries: int = 5) -> bool:
    """
    Download a single file using FTP with retry logic.
    
    Args:
        task: DownloadTask containing URL and output path
        max_retries: Maximum number of retry attempts (default: 5)
    
    Returns:
        True if download succeeded, False otherwise
    """
    # Ensure output directory exists
    task.output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Skip if file already exists
    if task.output_path.exists():
        click.echo(f"✓ Skip (exists): {task.output_path.name}")
        return True
    
    # Retry loop with exponential backoff
    for attempt in range(1, max_retries + 1):
        temp_path = task.output_path.with_suffix(task.output_path.suffix + ".tmp")
        
        try:
            click.echo(
                f"↓ Downloading (FTP): {task.output_path.name} "
                f"(attempt {attempt}/{max_retries})"
            )
            
            # Download with urllib
            with urllib.request.urlopen(task.url, timeout=300) as response:
                # Write to temporary file first (for atomic rename)
                with open(temp_path, 'wb') as f:
                    # Download in 8KB chunks
                    chunk_size = 8192
                    while True:
                        chunk = response.read(chunk_size)
                        if not chunk:
                            break
                        f.write(chunk)
                
                # Atomically rename temp file to final name
                temp_path.rename(task.output_path)
            
            click.echo(f"✓ Success: {task.output_path.name}")
            return True
            
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            click.echo(f"✗ Failed: {task.output_path.name} - {e}", err=True)
            
            # Clean up partial download
            if temp_path.exists():
                try:
                    temp_path.unlink()
                except OSError:
                    pass  # Best effort cleanup
            
            # Retry with exponential backoff
            if attempt < max_retries:
                wait_time = min(2 ** attempt, 30)  # Cap at 30 seconds
                click.echo(f"  Retrying in {wait_time}s...", err=True)
                time.sleep(wait_time)
            else:
                click.echo(
                    f"✗ Gave up after {max_retries} attempts: {task.output_path.name}",
                    err=True
                )
                return False
    
    return False


def download_file(task: DownloadTask, max_retries: int = 5) -> bool:
    """
    Download a single file (auto-detect method from URL).
    
    Args:
        task: DownloadTask containing URL and output path
        max_retries: Maximum number of retry attempts
    
    Returns:
        True if download succeeded, False otherwise
    """
    # Detect download method from URL protocol
    if task.url.startswith("era-fasp@") or task.url.startswith("fasp://"):
        return download_file_aspera(task, max_retries)
    else:
        return download_file_ftp(task, max_retries)


def execute_downloads(tasks: List[DownloadTask], jobs: int, max_retries: int) -> None:
    """
    Execute all download tasks, optionally in parallel.
    
    Args:
        tasks: List of DownloadTask objects to download
        jobs: Number of parallel jobs (1 = sequential)
        max_retries: Maximum retries per file
    """
    if not tasks:
        click.echo("No tasks to download.")
        return
    
    # Detect download methods used (may be mixed)
    aspera_count = sum(1 for t in tasks if t.url.startswith(("era-fasp@", "fasp://")))
    ftp_count = len(tasks) - aspera_count
    
    if aspera_count > 0 and ftp_count > 0:
        method = f"Mixed (Aspera: {aspera_count}, FTP: {ftp_count})"
    elif aspera_count > 0:
        method = "Aspera"
    else:
        method = "FTP"
    
    # Display header
    click.echo(f"\n{'='*60}")
    click.echo(f"Starting downloads: {len(tasks)} files with {jobs} parallel job(s)")
    click.echo(f"Method: {method}")
    click.echo(f"{'='*60}\n")
    
    # Execute downloads
    if jobs == 1:
        # Sequential downloads (simpler, easier to debug)
        results = [download_file(task, max_retries) for task in tasks]
    else:
        # Parallel downloads with joblib
        try:
            from joblib import Parallel, delayed
            results = Parallel(n_jobs=jobs)(
                delayed(download_file)(task, max_retries) for task in tasks
            )
        except ImportError:
            click.echo(
                "⚠ Warning: joblib not installed, falling back to sequential downloads",
                err=True
            )
            click.echo("  Install with: pip install joblib", err=True)
            results = [download_file(task, max_retries) for task in tasks]
    
    # Display summary
    success_count = sum(results)
    fail_count = len(results) - success_count
    
    click.echo(f"\n{'='*60}")
    click.echo(f"Download Summary:")
    click.echo(f"  ✓ Success: {success_count}/{len(tasks)}")
    if fail_count > 0:
        click.echo(f"  ✗ Failed:  {fail_count}/{len(tasks)}")
    click.echo(f"{'='*60}")