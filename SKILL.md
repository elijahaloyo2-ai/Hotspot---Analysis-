---
name: spatial-hotspot-analyzer
description: Statistical spatial clustering and Getis-Ord Gi* hotspot analysis engine that evaluates GeoJSON, GeoPackage, or Shapefile datasets using Queen, Rook, or Distance-Band spatial weights to identify statistically significant hotspots and coldspots at 90%, 95%, and 99% confidence levels.
---

# Spatial Hotspot Analyzer (Getis-Ord Gi*)

This skill executes local spatial autocorrelation using the **Getis-Ord $Gi^*$ statistic** to detect statistically significant spatial clusters of high values (**hotspots**) and low values (**coldspots**) across polygon or point geometries.

## Prerequisites & Setup

Ensure Python 3.9+ is installed, then install the required dependencies:

```bash
pip install -r requirements.txt
```

## Available Scripts

All scripts are located in the `scripts/` directory:

1. **`scripts/analyze_hotspots.py` (Primary Execution Script):** Loads `.geojson`, `.gpkg`, `.shp`, or `.json` spatial layers, constructs spatial weights (`queen`, `rook`, or `distance` band in projected UTM meters), computes exact $Gi^*$ Z-scores and two-tailed p-values (`scipy.stats`), classifies clusters at 90%, 95%, and 99% confidence thresholds, and exports the enriched spatial dataset plus a JSON summary.
2. **`scripts/generate_sample_grid.py`:** Generates a synthetic 6x6 spatial grid (`data/sample_zones.geojson`) with realistic high-value urban core clusters and low-value peripheral clusters for instant testing.

## Usage Instructions

### 1. Run Getis-Ord Gi* Hotspot Analysis
To analyze spatial clustering on a geospatial dataset (if `--input` is omitted, the script generates and analyzes a 36-zone sample grid automatically):

```bash
python scripts/analyze_hotspots.py --input path/to/zones.geojson --column crime_rate --weights queen --output hotspot_results.geojson
```

**Arguments:**
* `--input` (Optional): Path to input `.geojson`, `.gpkg`, `.shp`, or `.json` file. If omitted, generates a 36-polygon synthetic cluster grid.
* `--column` (Optional): Name of the numerical attribute column to analyze. If omitted, automatically selects the first valid numerical column with non-zero variance.
* `--weights` (Optional): Spatial weights method: `queen` (shared edge or vertex), `rook` (shared edge only), or `distance` (metric UTM distance band). Defaults to `queen`.
* `--distance-m` (Optional): Distance threshold in meters when `--weights distance` is selected. Defaults to `1000.0`.
* `--output` (Optional): Path to save the analyzed output file (`.geojson`, `.gpkg`, or `.csv`). Defaults to `hotspot_results.geojson`.

### 2. Generate Sample Spatial Grid (Optional)
To generate a standalone sample GeoJSON grid with embedded spatial clusters:

```bash
python scripts/generate_sample_grid.py --out data/sample_zones.geojson
```

## Output Schema & Deliverables
* Appends `gi_z_score` (float), `p_value` (float), `neighbor_count` (int), and `hotspot_category` (`Hotspot - 99% Confidence`, `Hotspot - 95% Confidence`, `Hotspot - 90% Confidence`, `Not Significant`, `Coldspot - 90% Confidence`, `Coldspot - 95% Confidence`, `Coldspot - 99% Confidence`) to every feature.
* Prints a structured JSON summary to `stdout` including cluster counts by confidence level, top hotspot feature IDs, global mean/std, and output file path.
