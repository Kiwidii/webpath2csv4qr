import csv
import os
from urllib.parse import urljoin
from pathlib import Path

def generate_qr_csv(local_dir, domain, output_file="qr_codes.csv"):
    """
    Generates a CSV file mapping files in a local directory to QR code-friendly links.
    Args:
        domain (str): The base domain (e.g., "https://example.com").
        path (str): A single path (e.g., "/photos/2025/vacation").
        output_file (str): The name of the output CSV file. Defaults to "qr_codes.csv".
    """
    # --- Validate inputs ---
    if not isinstance(local_dir, str):
        raise ValueError("local_dir must be a string.")
    if not domain:
        raise ValueError("Domain cannot be empty.")

    # --- Normalize local_dir ---
    local_dir = os.path.expanduser(local_dir)  # Expand "~" to home directory
    local_dir = str(Path(local_dir).resolve())  # Convert to absolute path
    local_dir = local_dir.rstrip("/") + "/"  # Ensure trailing "/"

    # --- Validate local_dir ---
    if not os.path.exists(local_dir):
        raise FileNotFoundError(f"Local directory does not exist: {local_dir}")
    if not os.path.isdir(local_dir):
        raise NotADirectoryError(f"Path is not a directory: {local_dir}")

    # # --- List files in local_dir ---
    # try:
    #     files = [f for f in os.listdir(local_dir) if os.path.isfile(os.path.join(local_dir, f))]
    # except PermissionError:
    #     raise PermissionError(f"No permission to read directory: {local_dir}")

    # if not files:
    #     raise FileNotFoundError(f"No files found in directory: {local_dir}")
    
    # --- Collect all files (including subdirectories) ---
    file_paths = []
    for root, _, files in os.walk(local_dir):
        for file_name in files:
            full_path = os.path.join(root, file_name)
            file_paths.append(full_path)

    if not file_paths:
        raise FileNotFoundError(f"No files found in directory: {local_dir}")

    # --- Generate CSV ---
    csv_path = os.path.join(local_dir, output_file)
    with open(csv_path, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(["Physical Label", "File Name", "QR Code Link"])
        """ for file_name in files:
            # Combine domain and file name (ignore local_dir in the URL)
            full_url = urljoin(domain + "/", file_name)  # Force trailing "/" in domain
            label = file_name.replace("/", "_")  # Sanitize label
            writer.writerow([label, file_name, full_url]) """
        for full_path in file_paths:
            # Get relative path (e.g., "subdir/file.jpg")
            relative_path = os.path.relpath(full_path, local_dir)
            # Combine domain and relative path for the URL
            full_url = urljoin(domain + "/", relative_path.replace("\\", "/"))  # Ensure forward slashes
            # Create a label (e.g., "subdir_file_jpg")
            label = relative_path.replace("/", "_").replace("\\", "_")
            writer.writerow([label, relative_path, full_url])
    print(f"CSV file saved to: {csv_path}")

# Example usage
if __name__ == "__main__":
    # paths = "/photos/2025/vacation"
    # local_dir = "https://example.com"
    local_dir = "~/Dokumente/Temp/QR-Codes/24K"  # Local directory (must exist)
    domain = "ff.elektronis.ch/24K"  # Base domain (no trailing "/" needed)
    generate_qr_csv(domain, local_dir)

import sys

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python generate_qr_csv.py <domain> <local_dir> [output_file]")
        sys.exit(1)

    local_dir = sys.argv[1]
    domain = sys.argv[2]
    output_file = sys.argv[3] if len(sys.argv) > 3 else "qr_codes.csv"
    generate_qr_csv(domain, local_dir, output_file)