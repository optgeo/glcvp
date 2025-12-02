#!/usr/bin/env python3
"""
Geometry simplification script for land cover polygons.
Uses Shapely for Douglas-Peucker simplification.
"""

import argparse
import json
from typing import Any

from shapely.geometry import shape, mapping
from shapely.validation import make_valid


def simplify_geometry(input_path: str, output_path: str, 
                      tolerance: float = 0.0001,
                      preserve_topology: bool = True) -> None:
    """
    Simplify GeoJSON geometries using Douglas-Peucker algorithm.
    
    Args:
        input_path: Path to input GeoJSON
        output_path: Path to output GeoJSON
        tolerance: Simplification tolerance in coordinate units
        preserve_topology: Whether to preserve topology
    """
    # Read input GeoJSON
    with open(input_path, 'r') as f:
        geojson = json.load(f)
    
    features = geojson.get("features", [])
    simplified_features = []
    
    total = len(features)
    print(f"Simplifying {total} features...")
    
    for i, feature in enumerate(features):
        if (i + 1) % 1000 == 0:
            print(f"  Processed {i + 1}/{total} features...")
        
        try:
            geom = shape(feature["geometry"])
            
            # Make valid if needed
            if not geom.is_valid:
                geom = make_valid(geom)
            
            # Skip empty geometries
            if geom.is_empty:
                continue
            
            # Simplify geometry
            simplified = geom.simplify(tolerance, preserve_topology=preserve_topology)
            
            # Skip if simplified to empty
            if simplified.is_empty:
                continue
            
            # Create new feature with simplified geometry
            new_feature = {
                "type": "Feature",
                "geometry": mapping(simplified),
                "properties": feature.get("properties", {})
            }
            simplified_features.append(new_feature)
            
        except Exception as e:
            print(f"  Warning: Error processing feature {i}: {e}")
            continue
    
    # Create output GeoJSON
    output_geojson = {
        "type": "FeatureCollection",
        "features": simplified_features
    }
    
    # Add CRS if present in input
    if "crs" in geojson:
        output_geojson["crs"] = geojson["crs"]
    
    # Write output with compact formatting to reduce file size
    with open(output_path, 'w') as f:
        json.dump(output_geojson, f, separators=(',', ':'))
    
    print(f"Simplified {len(simplified_features)} features saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Simplify GeoJSON geometries"
    )
    parser.add_argument("input", help="Input GeoJSON path")
    parser.add_argument("output", help="Output GeoJSON path")
    parser.add_argument(
        "--tolerance",
        type=float,
        default=0.0001,
        help="Simplification tolerance in coordinate units (default: 0.0001)"
    )
    parser.add_argument(
        "--no-preserve-topology",
        action="store_true",
        help="Don't preserve topology (faster but may create invalid geometries)"
    )
    
    args = parser.parse_args()
    simplify_geometry(
        args.input, 
        args.output, 
        tolerance=args.tolerance,
        preserve_topology=not args.no_preserve_topology
    )


if __name__ == "__main__":
    main()
