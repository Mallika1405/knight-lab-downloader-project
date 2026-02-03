#!/usr/bin/env python3
"""
Diagnostic script for Aspera configuration issues
"""
import subprocess
from pathlib import Path
import shutil

def find_ascp():
    """Find ascp binary"""
    ascp = shutil.which("ascp")
    if ascp:
        return Path(ascp)
    
    possible_paths = [
        Path("/Applications/IBM Aspera Connect.app/Contents/Resources/ascp"),
        Path.home() / ".aspera" / "connect" / "bin" / "ascp",
        Path("/usr/local/bin/ascp"),
        Path("/opt/aspera/bin/ascp"),
    ]
    
    for path in possible_paths:
        if path.exists():
            return path
    return None

def find_all_keys(ascp_path):
    """Find all possible SSH keys"""
    search_paths = [
        ascp_path.parent / "asperaweb_id_dsa.openssh",
        ascp_path.parent.parent / "etc" / "asperaweb_id_dsa.openssh",
        Path.home() / ".aspera" / "connect" / "etc" / "asperaweb_id_dsa.openssh",
        Path.home() / ".ssh" / "id_rsa",
        Path.home() / ".ssh" / "id_dsa",
    ]
    
    found_keys = []
    for key_path in search_paths:
        if key_path.exists():
            found_keys.append(key_path)
    
    return found_keys

def main():
    print("=" * 70)
    print("ASPERA DIAGNOSTIC TOOL")
    print("=" * 70)
    
    # Find ascp
    ascp_path = find_ascp()
    if not ascp_path:
        print("\n❌ ascp binary NOT FOUND")
        return
    
    print(f"\n✓ ascp found at: {ascp_path}")
    
    # Check ascp version
    try:
        result = subprocess.run([str(ascp_path), "--version"], 
                              capture_output=True, text=True, timeout=5)
        print(f"  Version: {result.stdout.strip()}")
    except:
        print("  Could not get version")
    
    # Find all keys
    print("\n" + "=" * 70)
    print("SSH KEY SEARCH")
    print("=" * 70)
    
    keys = find_all_keys(ascp_path)
    if keys:
        print(f"\n✓ Found {len(keys)} SSH key(s):")
        for key in keys:
            print(f"  - {key}")
            # Check permissions
            try:
                stat = key.stat()
                print(f"    Permissions: {oct(stat.st_mode)[-3:]}")
            except:
                pass
    else:
        print("\n❌ No SSH keys found!")
    
    # Check directory structure
    print("\n" + "=" * 70)
    print("DIRECTORY STRUCTURE")
    print("=" * 70)
    
    base_dir = ascp_path.parent.parent
    print(f"\nBase directory: {base_dir}")
    
    important_dirs = [
        base_dir / "etc",
        base_dir / "bin",
        Path.home() / ".aspera" / "connect",
    ]
    
    for dir_path in important_dirs:
        if dir_path.exists():
            print(f"\n✓ {dir_path}")
            try:
                contents = list(dir_path.iterdir())[:10]  # First 10 items
                for item in contents:
                    print(f"  - {item.name}")
            except:
                print("  (could not list contents)")
        else:
            print(f"\n❌ {dir_path} (does not exist)")
    
    # Test command suggestion
    print("\n" + "=" * 70)
    print("SUGGESTED TEST COMMAND")
    print("=" * 70)
    
    if keys:
        test_url = "era-fasp@fasp.sra.ebi.ac.uk:/vol1/fastq/ERR000/ERR000001/ERR000001.fastq.gz"
        print(f"\nTry running this command manually:")
        print(f"\n{ascp_path} \\")
        print(f"  -T \\")
        print(f"  -k 1 \\")
        print(f"  -Q \\")
        print(f"  -l 300m \\")
        print(f"  -P 33001 \\")
        print(f"  -i {keys[0]} \\")
        print(f"  {test_url} \\")
        print(f"  /tmp/test_download.fastq.gz")
        
        print("\n\nAlternatively, try WITHOUT the -i flag (anonymous access):")
        print(f"\n{ascp_path} \\")
        print(f"  -T \\")
        print(f"  -k 1 \\")
        print(f"  -l 300m \\")
        print(f"  -P 33001 \\")
        print(f"  {test_url} \\")
        print(f"  /tmp/test_download.fastq.gz")
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    main()