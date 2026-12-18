"""Arrange the public liver Visium files into the layout read by Figure_4.ipynb.

The source record distributes flat, section-prefixed files and a tissue-position
table without a header. This script renames them and adds the header; it changes
no values.

Unzip both archives into one folder first. Use a tool that supports Deflate64
(for example Info-ZIP `unzip`); Python's zipfile module does not.

    unzip Human_h5_files.zip -d liver_download
    unzip Human_Spatial_transcriptomics_data.zip -d liver_download
    python reproducibility/prepare_liver.py liver_download
"""
import argparse
import shutil
from pathlib import Path

HEADER = b"barcode,in_tissue,array_row,array_col,pxl_row_in_fullres,pxl_col_in_fullres\n"
DEFAULT_OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "liver"


def find(folder, filename):
    matches = list(folder.rglob(filename))
    if len(matches) != 1:
        raise FileNotFoundError(f"Expected one {filename} in {folder}, found {len(matches)}")
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("download", type=Path, help="folder holding the unzipped files")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--sections", nargs="+", default=["M5", "M6", "M7"])
    args = parser.parse_args()

    for section in args.sections:
        root = args.out / section
        spatial = root / "spatial"
        spatial.mkdir(parents=True, exist_ok=True)
        matrix = f"{section}_filtered_feature_bc_matrix.h5"
        shutil.copyfile(find(args.download, matrix), root / matrix)
        for name in ["scalefactors_json.json", "tissue_hires_image.png"]:
            shutil.copyfile(find(args.download, f"{section}_{name}"), spatial / name)
        positions = find(args.download, f"{section}_tissue_positions_list.csv").read_bytes()
        if not positions.startswith(b"barcode,"):
            positions = HEADER + positions
        (spatial / "tissue_positions.csv").write_bytes(positions)
        print(f"{section}: {root}")


if __name__ == "__main__":
    main()
