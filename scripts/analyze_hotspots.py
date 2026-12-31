import argparse
import json
import os
import sys
import numpy as np
import pandas as pd
import geopandas as gpd
from scipy.stats import norm

sys.path.append(os.path.dirname(__file__))
from generate_sample_grid import build_sample_grid


def classify_hotspot(z: float) -> str:
    if z >= 2.58:
        return "Hotspot - 99% Confidence"
    if z >= 1.96:
        return "Hotspot - 95% Confidence"
    if z >= 1.65:
        return "Hotspot - 90% Confidence"
    if z <= -2.58:
        return "Coldspot - 99% Confidence"
    if z <= -1.96:
        return "Coldspot - 95% Confidence"
    if z <= -1.65:
        return "Coldspot - 90% Confidence"
    return "Not Significant"


def compute_getis_ord_gi_star(gdf: gpd.GeoDataFrame, target_col: str, weights_type: str = "queen", distance_m: float = 1000.0) -> gpd.GeoDataFrame:
    gdf = gdf.reset_index(drop=True)
    n = len(gdf)
    if n < 3:
        raise ValueError("Dataset must contain at least 3 spatial features for Getis-Ord Gi* analysis.")

    y = gdf[target_col].astype(float).values
    y_mean = float(np.mean(y))
    y_std = float(np.std(y))

    if y_std == 0:
        raise ValueError(f"Target column '{target_col}' has zero variance; cannot compute Z-scores.")

    if weights_type == "distance":
        utm_crs = gdf.estimate_utm_crs() if gdf.crs else "EPSG:3857"
        geom_proj = gdf.to_crs(utm_crs).geometry.centroid
    else:
        geom_proj = gdf.geometry

    z_scores = np.zeros(n)
    neighbor_counts = np.zeros(n, dtype=int)

    for i in range(n):
        geom_i = geom_proj.iloc[i]
        if weights_type == "queen":
            nbrs = gdf.index[geom_proj.intersects(geom_i)].tolist()
        elif weights_type == "rook":
            nbrs = [
                j for j in range(n)
                if j == i or geom_proj.iloc[j].intersection(geom_i).length > 0
            ]
        elif weights_type == "distance":
            nbrs = gdf.index[geom_proj.distance(geom_i) <= distance_m].tolist()
        else:
            raise ValueError(f"Unsupported weights type: {weights_type}. Choose 'queen', 'rook', or 'distance'.")

        if i not in nbrs:
            nbrs.append(i)

        sum_w = float(len(nbrs))
        sum_w_sq = float(len(nbrs))
        neighbor_counts[i] = len(nbrs) - 1

        local_sum = float(np.sum(y[nbrs]))
        numerator = local_sum - (y_mean * sum_w)
        denom_inner = (n * sum_w_sq - (sum_w ** 2)) / (n - 1)
        denominator = y_std * np.sqrt(max(denom_inner, 0.0))

        z_scores[i] = (numerator / denominator) if denominator != 0 else 0.0

    p_values = 2.0 * (1.0 - norm.cdf(np.abs(z_scores)))

    gdf["gi_z_score"] = np.round(z_scores, 4)
    gdf["p_value"] = np.round(p_values, 6)
    gdf["neighbor_count"] = neighbor_counts
    gdf["hotspot_category"] = [classify_hotspot(float(z)) for z in z_scores]
    return gdf


def main():
    parser = argparse.ArgumentParser(description="Spatial Hotspot Analyzer (Getis-Ord Gi* CLI)")
    parser.add_argument("--input", type=str, default=None, help="Input .geojson, .gpkg, or .shp file")
    parser.add_argument("--column", type=str, default=None, help="Numerical column to analyze")
    parser.add_argument("--weights", type=str, default="queen", choices=["queen", "rook", "distance"], help="Spatial weights topology")
    parser.add_argument("--distance-m", type=float, default=1000.0, help="Distance threshold in meters (for --weights distance)")
    parser.add_argument("--output", type=str, default="hotspot_results.geojson", help="Output file path")
    args = parser.parse_args()

    if args.input:
        gdf = gpd.read_file(args.input)
    else:
        gdf = build_sample_grid()

    num_cols = gdf.select_dtypes(include=[np.number]).columns.tolist()
    if not num_cols:
        raise ValueError("Input spatial dataset does not contain any numerical columns.")

    target_col = args.column if args.column else num_cols[0]
    if target_col not in gdf.columns:
        raise ValueError(f"Column '{target_col}' not found. Available numerical columns: {num_cols}")

    result_gdf = compute_getis_ord_gi_star(
        gdf=gdf,
        target_col=target_col,
        weights_type=args.weights,
        distance_m=args.distance_m,
    )

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    out_lower = args.output.lower()
    if out_lower.endswith(".csv"):
        pd.DataFrame(result_gdf.drop(columns=["geometry"], errors="ignore")).to_csv(args.output, index=False)
    elif out_lower.endswith(".gpkg"):
        result_gdf.to_file(args.output, driver="GPKG")
    else:
        result_gdf.to_file(args.output, driver="GeoJSON")

    counts = result_gdf["hotspot_category"].value_counts().to_dict()
    id_col = "zone_id" if "zone_id" in result_gdf.columns else result_gdf.columns[0]
    top_hotspots = (
        result_gdf[result_gdf["gi_z_score"] >= 1.65]
        .sort_values("gi_z_score", ascending=False)[id_col]
        .astype(str)
        .head(5)
        .tolist()
    )

    summary = {
        "status": "success",
        "features_analyzed": int(len(result_gdf)),
        "target_variable": target_col,
        "weights_matrix": args.weights,
        "global_mean": round(float(result_gdf[target_col].mean()), 3),
        "cluster_breakdown": {
            "Hotspot - 99% Confidence": int(counts.get("Hotspot - 99% Confidence", 0)),
            "Hotspot - 95% Confidence": int(counts.get("Hotspot - 95% Confidence", 0)),
            "Hotspot - 90% Confidence": int(counts.get("Hotspot - 90% Confidence", 0)),
            "Not Significant": int(counts.get("Not Significant", 0)),
            "Coldspot - 90% Confidence": int(counts.get("Coldspot - 90% Confidence", 0)),
            "Coldspot - 95% Confidence": int(counts.get("Coldspot - 95% Confidence", 0)),
            "Coldspot - 99% Confidence": int(counts.get("Coldspot - 99% Confidence", 0)),
        },
        "top_hotspot_ids": top_hotspots,
        "output_file": args.output,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
