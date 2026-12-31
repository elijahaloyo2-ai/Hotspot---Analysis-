![System Architecture](assets/architecture.png)

# Spatial Hotspot Analyzer (Getis-Ord Gi*)

An automated spatial autocorrelation and statistical clustering engine built with **GeoPandas**, **NumPy**, and **SciPy**. It computes local **Getis-Ord $Gi^*$ Z-scores** and **two-tailed p-values** across polygon or point geometries using **Queen**, **Rook**, or metric **UTM Distance-Band** spatial weights to classify statistically significant hotspots and coldspots at **90%, 95%, and 99% confidence levels**.

> **AI Agent Ready:** This tool is also packaged as an autonomous AI coding agent skill on **Agensi.io** (`spatial-hotspot-analyzer`).

---

## System Architecture

![System Architecture](assets/architecture.png)

The pipeline processes spatial vector data across four modular stages:

1. **Input Ingestion Layer:** Accepts polygon or point layers (`.geojson`, `.gpkg`, `.shp`, or `.json`) with any numerical target variable (`--column`), or automatically generates a 36-zone synthetic cluster grid when no input is provided.
2. **Spatial Weights Topology Engine:** Constructs spatial neighborhood matrices using **Queen contiguity** (shared edges or vertices), **Rook contiguity** (shared edges only), or a **metric UTM distance band** (`--distance-m`).
3. **Getis-Ord $Gi^*$ Statistical Core:** Evaluates local spatial sums against global mean and standard deviation to compute standardized **`gi_z_score`**, exact **`p_value`** (`scipy.stats.norm`), and **`neighbor_count`**, classifying features into 7 statistical confidence tiers.
4. **Deliverables & Agent Output:** Exports enriched vector layers (`.geojson`, `.gpkg`) or tabular rolls (`.csv`) alongside a structured `stdout` JSON summary for automated AI agent workflows.

---

## Repository Structure

```text
spatial-hotspot-analyzer/
├── README.md                         # Project documentation & system architecture
├── SKILL.md                          # AI coding agent instructions (Agensi.io)
├── requirements.txt                  # Python dependencies (geopandas, numpy, scipy, shapely, pandas)
├── assets/
│   └── architecture.png              # System architecture diagram
├── data/
│   └── sample_zones.geojson          # Sample 36-zone spatial cluster dataset
└── scripts/
    ├── analyze_hotspots.py           # Core CLI Getis-Ord Gi* clustering engine
    └── generate_sample_grid.py       # Synthetic 6x6 spatial grid generator
```

---

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run on Sample Spatial Grid (Zero-Config Demo)
```bash
python scripts/analyze_hotspots.py --weights queen --output hotspot_results.geojson
```

### 3. Run on Custom Spatial Data
```bash
python scripts/analyze_hotspots.py \
  --input data/sample_zones.geojson \
  --column metric_value \
  --weights distance \
  --distance-m 1000 \
  --output outputs/hotspot_results.geojson
```

---

## Output Schema

| Column | Type | Description |
| :--- | :--- | :--- |
| `zone_id` | `string` | Unique identifier for the spatial zone |
| `metric_value` | `float` | Observed numerical variable evaluated |
| `gi_z_score` | `float` | Standardized Getis-Ord $Gi^*$ Z-score |
| `p_value` | `float` | Two-tailed statistical significance p-value |
| `neighbor_count` | `int` | Number of spatial neighbors in the weights window |
| `hotspot_category` | `string` | Confidence tier (`Hotspot` / `Coldspot` at 90%, 95%, 99%, or `Not Significant`) |

---

## Author
**Elijah Aloyo** — Geospatial Data Scientist & Developer (BSc Geoinformatics)  
GitHub: [@elijahaloyo2-ai](https://github.com/elijahaloyo2-ai)
