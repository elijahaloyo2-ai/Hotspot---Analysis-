import argparse
import os
import numpy as np
import geopandas as gpd
from shapely.geometry import Polygon, mapping


def build_sample_grid(rows: int = 6, cols: int = 6) -> gpd.GeoDataFrame:
    rng = np.random.default_rng(42)
    features = []
    idx = 1
    for r in range(rows):
        for c in range(cols):
            min_lng = 36.80 + (c * 0.005)
            max_lat = -1.28 - (r * 0.005)
            poly = Polygon([
                (min_lng, max_lat),
                (min_lng + 0.005, max_lat),
                (min_lng + 0.005, max_lat - 0.005),
                (min_lng, max_lat - 0.005),
                (min_lng, max_lat),
            ])
            if r <= 1 and c <= 1:
                val = round(float(rng.uniform(82.0, 98.0)), 2)
            elif r >= 4 and c >= 4:
                val = round(float(rng.uniform(8.0, 22.0)), 2)
            else:
                val = round(float(rng.uniform(42.0, 58.0)), 2)

            features.append({
                "type": "Feature",
                "geometry": mapping(poly),
                "properties": {
                    "zone_id": f"ZN-{idx:03d}",
                    "metric_value": val,
                },
            })
            idx += 1

    return gpd.GeoDataFrame.from_features(features, crs="EPSG:4326")


def main():
    parser = argparse.ArgumentParser(description="Generate synthetic spatial grid for Getis-Ord Gi* testing")
    parser.add_argument("--out", type=str, default="data/sample_zones.geojson", help="Output GeoJSON path")
    args = parser.parse_args()

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    gdf = build_sample_grid()
    gdf.to_file(args.out, driver="GeoJSON")
    print(f"Generated {len(gdf)} spatial zones at {args.out}")


if __name__ == "__main__":
    main()
