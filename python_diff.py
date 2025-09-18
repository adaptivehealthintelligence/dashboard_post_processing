import sys
import subprocess
import importlib
import pandas as pd
import hashlib
import os
from pathlib import Path
from datetime import datetime, timedelta

# ==== CONFIG ====
# Root base path (folders under this path are dated as YYYY-MM-DD)
base_path = Path(r"C:\Shared\qlik\extraction_scripts\LHI_data_extraction\data\output")

chunksize = 100000  # adjust for large tables

# Hardcoded parameters
today_shift = (
    0  # shift "today" by N days (0 = real today, -1 = yesterday, +2 = 2 days ahead)
)
prev_offset_days = 14  # number of days earlier to use as "previous"
# =================


def install_and_import(package):
    """Install package if not already installed"""
    try:
        importlib.import_module(package)
    except ImportError:
        print(f"Installing missing package: {package}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
    finally:
        globals()[package] = importlib.import_module(package)


# Ensure pandas is available
install_and_import("pandas")


def file_to_hash_df(filepath, chunksize=100000):
    """Read a CSV in chunks and add row_hash column for each row."""
    hashes = []
    reader = pd.read_csv(filepath, chunksize=chunksize)
    for chunk in reader:
        row_hashes = (
            chunk.astype(str)
            .agg("|".join, axis=1)
            .apply(lambda x: hashlib.sha256(x.encode()).hexdigest())
        )
        chunk = chunk.copy()
        chunk["row_hash"] = row_hashes
        hashes.append(chunk)
    return pd.concat(hashes, ignore_index=True)


def main():
    # Apply hardcoded shift to today
    today = datetime.today() + timedelta(days=today_shift)

    # Determine folders
    curr_folder = base_path / today.strftime("%Y-%m-%d")
    prev_folder = base_path / (today - timedelta(days=prev_offset_days)).strftime(
        "%Y-%m-%d"
    )
    output_folder = base_path / "Metadata" / today.strftime("%Y-%m-%d")
    output_folder.mkdir(parents=True, exist_ok=True)

    print(f"Current folder:  {curr_folder}")
    print(f"Previous folder: {prev_folder}")
    print(f"Output folder:   {output_folder}")

    if not curr_folder.exists():
        raise ValueError(f"❌ Current folder not found: {curr_folder}")
    if not prev_folder.exists():
        print(
            f"Previous folder not found: {prev_folder} (will output current files as-is)"
        )
        prev_files = {}
    else:
        prev_files = {f.stem[:6]: f for f in prev_folder.glob("*.csv")}

    # Process every CSV in current folder
    for curr_file in curr_folder.glob("*.csv"):
        prefix = curr_file.stem[:6]
        prev_file = prev_files.get(prefix, None)

        if prev_file:
            print(f"Comparing prefix {prefix}:")
            print(f"  Previous: {prev_file}")
            print(f"  Current : {curr_file}")

            df_prev = file_to_hash_df(prev_file, chunksize=chunksize)
            df_curr = file_to_hash_df(curr_file, chunksize=chunksize)

            prev_hashes = set(df_prev["row_hash"])
            changed_or_new = df_curr[~df_curr["row_hash"].isin(prev_hashes)].drop(
                columns=["row_hash"]
            )
        else:
            print(
                f"No previous file found for {curr_file.name}. Exporting current file as-is."
            )
            df_curr = file_to_hash_df(curr_file, chunksize=chunksize)
            changed_or_new = df_curr.drop(columns=["row_hash"])

        output_file = output_folder / f"diff_{curr_file.stem}.csv"
        changed_or_new.to_csv(output_file, index=False)

        print(f"Diff file saved: {output_file}")


if __name__ == "__main__":
    main()
