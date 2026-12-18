# Data used in the HistoMap manuscript

`annotations/` and `classifiers/` are included in this repository. Public datasets must be downloaded into `raw/`; notebooks write their results to `derived/`. Neither of those two folders is tracked by git.

## Included files

| File | Content | Used in |
|---|---|---|
| `annotations/breast_dcis/histology.geojson.gz` | Pathologist annotations exported from QuPath | Figure 2 |
| `annotations/breast_dcis/loupe_manual_labels.csv` | Spot labels assigned manually in Loupe Browser | Figure 2N-O |
| `annotations/breast_dcis/til_wsinfer.geojson.gz` | WSInfer patch classes and probabilities exported from QuPath | Supplementary Figure S1 |
| `annotations/breast_dcis/histology_with_tissue_mask.geojson.gz` | Earlier version of the breast annotations, with a tissue mask | Visium tutorial only |
| `annotations/colon_crc/tissue_mask.geojson.gz` | QuPath tissue detection | Figure 3A-D |
| `annotations/colon_crc/histology.geojson.gz` | Pathologist annotations exported from QuPath | Figure 3E-I |
| `annotations/liver/M{5,6,7}_pigment.geojson.gz` | Pixel classifier output for each section | Figure 4 |
| `annotations/kidney_rcc/b_cell_aggregates.geojson.gz` | B cell aggregates drawn in QuPath | Figure 5 |
| `classifiers/lipofuscin_pigment_pixel_classifier.json` | Trained QuPath pixel classifier | Figure 4 |

Check the files with `cd data && sha256sum -c SHA256SUMS`.

In the breast annotations, the class `artery` corresponds to "Blood vessels" in the manuscript, and `blood` to "Blood effusion".

## Public datasets to download

| Folder | Source |
|---|---|
| `raw/breast_dcis` | [10x Genomics, Visium FFPE human breast cancer (DCIS)](https://www.10xgenomics.com/datasets/human-breast-cancer-ductal-carcinoma-in-situ-invasive-carcinoma-ffpe-1-standard-1-3-0) |
| `raw/colon_crc` | [10x Genomics, Visium HD human colorectal cancer](https://www.10xgenomics.com/datasets/visium-hd-cytassist-gene-expression-libraries-of-human-crc) |
| `raw/liver` | [Zenodo record 17735506](https://zenodo.org/records/17735506) |
| `raw/kidney_rcc` | [10x Genomics, Xenium human renal cell carcinoma](https://www.10xgenomics.com/datasets/xenium-protein-ffpe-human-renal-carcinoma) |

Expected layout:

```
raw/
├── breast_dcis/
│   ├── Visium_FFPE_Human_Breast_Cancer_image.tif
│   └── outs/
│       ├── Visium_FFPE_Human_Breast_Cancer_filtered_feature_bc_matrix.h5
│       └── spatial/
├── colon_crc/
│   ├── Visium_HD_Human_Colon_Cancer_tissue_image.btf
│   ├── Visium_HD_Human_Colon_Cancer_feature_slice.h5
│   ├── binned_outputs/
│   └── spatial/
├── liver/
│   └── M5/, M6/, M7/      (created by the commands below)
└── kidney_rcc/
    └── outs/              (unzipped Xenium output bundle)
```

### Liver sections

From the repository root, unzip the two archives and arrange the files:

```bash
unzip Human_h5_files.zip -d liver_download
unzip Human_Spatial_transcriptomics_data.zip -d liver_download
python reproducibility/prepare_liver.py liver_download
```

The full-resolution H&E images are stitched from the Loupe files (`.cloupe`) of the same sections. For each of M5, M6 and M7:

```bash
python reproducibility/extract_cloupe_image.py M5.cloupe --output extracted/M5
mv extracted/M5/stitched_image_zoom_*.tiff data/raw/liver/M5/full_resolution.tiff
```

## Not included

- **Histological images and expression matrices.** They belong to the public datasets above and are too large for this repository.
- **QuPath project files.** They store absolute image paths and do not open on another computer. The exported annotations and the classifier are provided instead.
- **Processed `.h5ad` files.** The notebooks regenerate them; the colon object alone is about 8 GB.
- **Manual drawing and model inference.** Pathologist annotation, pixel classification and WSInfer inference were run interactively in QuPath. Their exported outputs are provided.
