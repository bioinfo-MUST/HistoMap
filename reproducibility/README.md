# Reproducing the manuscript figures

| Figure | Notebook |
|---|---|
| 1 | Schematic drawn by hand; no code |
| 2 | `Figure_2.ipynb` |
| 3 | `Figure_3.ipynb` (A-C, E, F, H), then `Figure_3_UMAP.ipynb` (D, G, I) |
| 4 | `Figure_4.ipynb` |
| 5 | `../docs/notebooks/3_Mapping_annotations_Xenium.ipynb` |
| S1 | `Figure_S1.ipynb` |

The notebooks regenerate the data panels. Final layout, fonts and some label names were edited in a vector graphics editor.

1. Create an environment with Python 3.14 and install the versions used for the manuscript. From the repository root:

   ```bash
   pip install -r reproducibility/requirements.txt
   pip install .
   ```

2. Download the public datasets as described in [`data/README.md`](../data/README.md).
3. Run a notebook:

   ```bash
   jupyter nbconvert --to notebook --execute --inplace reproducibility/Figure_2.ipynb
   ```
