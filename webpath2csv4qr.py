"""Generate a CSV file that maps local files to QR-code-friendly web URLs.

This utility walks a local directory tree, writes each file as a row in a CSV,
and creates a URL for each file based on the supplied domain. It is intended for
creating simple QR-code labels for physical assets or file collections.
"""

import csv
import os
import sys
from urllib.parse import urljoin
from pathlib import Path

DESCRIPTION = (
    "Generate a CSV mapping local files to QR-friendly URLs. "
    "Usage: python webpath2csv4qr.py <domain> [local_dir] [output_file]"
)


def generate_qr_csv(domain, local_dir=None, output_file="qr_codes.csv"):
    """
    Generate a CSV file mapping files in a local directory to QR-friendly links.

    Args:
        domain (str): The base domain (e.g., "ff.elektronis.ch").
        local_dir (str): Local directory path (defaults to current working directory).
        output_file (str): Output CSV filename (default: "qr_codes.csv").
    """
    # Set default local_dir to current working directory
    if local_dir is None:
        local_dir = os.getcwd()

    # --- Validate inputs ---
    if not isinstance(local_dir, str):
        raise ValueError("local_dir must be a string.")
    if not domain:
        raise ValueError("Domain cannot be empty.")

    # --- Normalize local_dir ---
    local_dir = os.path.expanduser(local_dir)
    local_dir = str(Path(local_dir).resolve())
    local_dir = local_dir.rstrip("/") + "/"

    # --- Validate local_dir ---
    if not os.path.exists(local_dir):
        raise FileNotFoundError(f"Local directory does not exist: {local_dir}")
    if not os.path.isdir(local_dir):
        raise NotADirectoryError(f"Path is not a directory: {local_dir}")

    csv_path = Path(os.path.join(local_dir, output_file)).resolve()

    # --- Collect all files (including subdirectories) ---
    file_paths = []
    for root, _, files in os.walk(local_dir):
        for file_name in files:
            full_path = os.path.join(root, file_name)
            if Path(full_path).resolve() != csv_path:
                file_paths.append(full_path)

    if not file_paths:
        raise FileNotFoundError(f"No files found in directory: {local_dir}")
    
    # --- Sort file_paths alphabetically by relative path ---
    file_paths.sort(key=lambda path: os.path.relpath(path, local_dir))

    # --- Generate CSV ---
    folder_name = Path(local_dir).name
    with open(csv_path, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["Physical Label", "Relative Path", "QR Code Link"])
        for full_path in file_paths:
            relative_path = os.path.relpath(full_path, local_dir)
            url_path = (Path(folder_name) / relative_path).as_posix()
            full_url = urljoin(domain + "/", url_path)
            label = relative_path.replace("/", "_").replace("\\", "_")
            writer.writerow([label, relative_path, full_url])
    print(f"CSV file saved to: {csv_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(DESCRIPTION)
        print("Example: python webpath2csv4qr.py ff.elektronis.ch ~/Custom/Path my_qr_codes.csv")
        sys.exit(1)

    domain = sys.argv[1]
    local_dir = sys.argv[2] if len(sys.argv) > 2 else None  # Use current directory if not provided
    output_file = sys.argv[3] if len(sys.argv) > 3 else "qr_codes.csv"

    generate_qr_csv(domain, local_dir, output_file)