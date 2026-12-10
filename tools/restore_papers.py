"""Restore the exact Round 1 PDF collection from the versioned arXiv catalog."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import tempfile
import time
import urllib.request


ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def restore(row, check_only):
    target = ROOT / "papers" / row["folder"] / "paper.pdf"
    if target.is_file():
        if digest(target) != row["sha256"]:
            raise ValueError(f"Checksum mismatch for existing file {target}")
        return
    if check_only:
        raise FileNotFoundError(target)

    request = urllib.request.Request(row["pdf_url"], headers={"User-Agent": "RSI-ASI-Library/1.0"})
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as handle:
        tmp = Path(handle.name)
    try:
        with urllib.request.urlopen(request, timeout=60) as response, tmp.open("wb") as output:
            while chunk := response.read(1024 * 1024):
                output.write(chunk)
        if digest(tmp) != row["sha256"]:
            raise ValueError(f"Downloaded bytes differ from catalog for {row['arxiv_version']}")
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)
    time.sleep(3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify every local PDF offline")
    args = parser.parse_args()
    with (ROOT / "sources" / "catalog.tsv").open() as catalog:
        rows = list(csv.DictReader(catalog, delimiter="\t"))
    for row in rows:
        restore(row, args.check)
    print(f"Verified {len(rows)} local PDFs.")


if __name__ == "__main__":
    main()
