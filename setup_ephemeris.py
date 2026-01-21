"""
Setup script to download required ephemeris data for testing.
"""

import os
import sys
from urllib.request import urlretrieve
from pathlib import Path


def download_de421_bsp():
    """Download de421.bsp ephemeris file to assets folder."""
    assets_dir = Path(__file__).parent.parent / "assets"
    assets_dir.mkdir(exist_ok=True)

    bsp_file = assets_dir / "de421.bsp"
    # Use de421 from NAIF website
    url = "https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de421.bsp"

    if bsp_file.exists():
        print(
            f"✓ {bsp_file} already exists (approx {bsp_file.stat().st_size / (1024 * 1024):.1f} MB)"
        )
        return True

    print(f"Downloading de421.bsp from JPL...")
    print(f"Target: {bsp_file}")
    print(f"Source: {url}")
    print("This is a large file (~330 MB), please be patient...")

    try:
        # Download with progress indicator
        def report_progress(block_num, block_size, total_size):
            downloaded = block_num * block_size
            percent = min(downloaded / total_size * 100, 100) if total_size > 0 else 0
            mb_downloaded = downloaded / (1024 * 1024)
            mb_total = total_size / (1024 * 1024)
            sys.stdout.write(
                f"\rProgress: {percent:.1f}% ({mb_downloaded:.1f} / {mb_total:.1f} MB)"
            )
            sys.stdout.flush()

        urlretrieve(url, bsp_file, reporthook=report_progress)
        print()  # New line after progress

        file_size = bsp_file.stat().st_size / (1024 * 1024)
        print(f"✓ Downloaded: {bsp_file} ({file_size:.1f} MB)")
        return True

    except Exception as e:
        print(f"\n✗ Download failed: {e}")
        print("\nAlternative: Download de440.bsp (newer, ~114 MB):")
        print(
            "  https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440.bsp"
        )
        print(f"  And save to: {bsp_file}")
        print(
            "Note: You can use any JPL ephemeris file - just update the filename in tests"
        )
        return False


if __name__ == "__main__":
    success = download_de421_bsp()
    sys.exit(0 if success else 1)
