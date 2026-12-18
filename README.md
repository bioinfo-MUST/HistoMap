# HistoMap
<img src="figures/logo.svg" align="right" width="150px" />
HistoMap is a Python library for analyzing and visualizing histological annotations alongside spatially resolved transcriptomics data (Visium, VisiumHD and Xenium). It provides tools for processing, analyzing, and visualizing GeoJSON-based tissue annotations with spatial transcriptomics spot data.  
It is integrated with QuPath and ImageJ annotations, and interface with scanpy, squidpy and Seurat through either SpatialData or generation of MetaData.  
  
  
**Documentation is available here :** https://histomaptx.readthedocs.io/en/latest/

## Installation

```bash
pip install histomaptx
```

## Supported Technologies

HistoMap works with any spatially resolved transcriptomics platform exposed through a [SpatialData](https://spatialdata.scverse.org/) object. The unit that annotations are overlapped against depends on the platform:

| Technology | `spatial_type` | Overlap unit |
|---|---|---|
| Visium | `'visium'` | Circular spot |
| Visium HD | `'visium_hd'` | Square bin (configurable bin size) |
| Xenium | `'xenium'` | Cell segmentation polygon |

More platforms can be added upon request - please open an issue on the GitHub repository describing your data.

## Core Functionality

### Loading and Processing Annotations

HistoMap automatically processes annotation files in geojson format from QuPath and extracts key information:

```python
import histomaptx as hm
# Initialize with a GeoJSON file
histo = hm.HistoMap("annotations.geojson", visium_spatial_data, '/path/to/image.tiff')

```

Spaces in annotation names are replaced with underscores, so `Immune cells` in QuPath becomes `Immune_cells`. The examples below assume a file with three annotations: `Tumor`, `Stroma` and `Immune_cells`. Lists of colors and plot orders must cover every annotation in your file.

### Generating Statistical Summaries

Get comprehensive morphological statistics about each annotation:

```python
# Generate a summary DataFrame with key metrics
summary = histo.generate_summary()
print(summary)
```

The summary includes metrics such as:
- Total area and perimeter
- Mean aspect ratio, circularity, and compactness
- Centroid coordinates
- Solidity and extent
- Polygon counts

### Visualization

HistoMap offers multiple visualization options:

#### Basic Annotation Plot

```python
# Plot annotations with default settings
hm.plot_annotations(histo)

# Customize fill and contour colors
hm.plot_annotations(histo, fill=True, contour="black")

# Specify custom colors for each annotation
hm.plot_annotations(histo, fill=["red", "blue", "green"], contour=["black", "black", "black"])
```

#### 3D Visualization by Annotation Order

```python
# Create a 3D plot with annotations at different z-levels
hm.plot_annotation_order(histo)
```

### Controlling Annotation Order

The order in which annotations are plotted can be crucial for generating the final map:

```python
# Display current plot order
histo.display_plot_order()

# Change plot order (annotations listed first will be on top)
histo.change_plot_order(["Tumor", "Stroma", "Immune_cells"])
```

### Compute overlap of annotation with spatial units

Compute the overlap between histological annotations and Visium spots:

```python
# Compute overlap between annotations and spots
histo.compute_annotation_overlap("all")

# Visualize spots colored by their overlap with a specific annotation
hm.plot_annotation_overlay(histo, "Tumor")

# Find spots that overlap with two different annotations
hm.plot_combined_annotation_overlap(histo, "Tumor", "Immune_cells")
```

### Generate the annotation map 

Once overlaps are computed and positivity threshold set, we can generate the final annotation map

```python
histo.generate_annotation_map(annotate_all=True)  

hm.plot_annotation_map(histo, resolution='lowres') 
```

## Advanced Usage

### Custom Annotation Colors

You can customize the colors used for annotations to make your visualizations match your publication style:

```python
# Define custom colors
annotation_colors = {
    "Tumor": "#E41A1C",
    "Stroma": "#377EB8",
    "Immune_cells": "#4DAF4A"
}

# Use a color list matching the annotation order
annotations = histo.data_exploded['Annotation'].unique()
color_list = [annotation_colors[ann] for ann in annotations]

# Plot with custom colors
hm.plot_annotations(histo, fill=color_list, contour="black")
```

### Exporting Results

```python
# Generate and save a summary to CSV
summary = histo.generate_summary()
summary.to_csv("annotation_summary.csv", index=False)

# Save the figure
hm.plot_annotations(histo, save="annotations.png")
```

## Reproducing the manuscript figures

The figure notebooks are in [`reproducibility/`](reproducibility/README.md). The annotation files are in [`data/`](data/README.md), with the sources of the public datasets and a list of what is not redistributed.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Citation

If you use HistoMap in your research, please cite:

```
Unpublished
```

## Contact

For questions and feedback, please open an issue on the GitHub repository