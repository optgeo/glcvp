#!/usr/bin/env python3
"""
Class remapping script for Copernicus Global Land Cover data.
Remaps FAO LCCS classification to simplified classes for visualization.
"""

import argparse
import numpy as np

try:
    from osgeo import gdal
except ImportError:
    import gdal


# Copernicus Global Land Cover classification mapping
# Original classes: https://land.copernicus.eu/global/products/lc
# Mapping to simplified classes for visualization

LCCS_TO_SIMPLIFIED = {
    # Original LCCS Value: (Simplified Value, Description)
    0: (0, "No data"),
    20: (1, "Shrubs"),
    30: (2, "Herbaceous vegetation"),
    40: (3, "Cultivated"),
    50: (4, "Urban"),
    60: (5, "Bare/sparse vegetation"),
    70: (6, "Snow and ice"),
    80: (7, "Permanent water"),
    90: (8, "Herbaceous wetland"),
    100: (9, "Moss and lichen"),
    111: (10, "Closed forest, evergreen needle leaf"),
    112: (11, "Closed forest, evergreen broad leaf"),
    113: (12, "Closed forest, deciduous needle leaf"),
    114: (13, "Closed forest, deciduous broad leaf"),
    115: (14, "Closed forest, mixed"),
    116: (15, "Closed forest, unknown"),
    121: (16, "Open forest, evergreen needle leaf"),
    122: (17, "Open forest, evergreen broad leaf"),
    123: (18, "Open forest, deciduous needle leaf"),
    124: (19, "Open forest, deciduous broad leaf"),
    125: (20, "Open forest, mixed"),
    126: (21, "Open forest, unknown"),
    200: (22, "Oceans, seas"),
}

# Simplified class groupings for easier visualization
SIMPLIFIED_CLASSES = {
    0: {"name": "No data", "color": "#000000"},
    1: {"name": "Shrubs", "color": "#CCBA7C"},
    2: {"name": "Herbaceous vegetation", "color": "#DCF064"},
    3: {"name": "Cultivated", "color": "#FAFA64"},
    4: {"name": "Urban", "color": "#FA0000"},
    5: {"name": "Bare/sparse vegetation", "color": "#B4B4B4"},
    6: {"name": "Snow and ice", "color": "#FFFFFF"},
    7: {"name": "Permanent water", "color": "#0096DC"},
    8: {"name": "Herbaceous wetland", "color": "#0096A0"},
    9: {"name": "Moss and lichen", "color": "#FAE6A0"},
    10: {"name": "Closed forest, evergreen needle leaf", "color": "#006400"},
    11: {"name": "Closed forest, evergreen broad leaf", "color": "#00A000"},
    12: {"name": "Closed forest, deciduous needle leaf", "color": "#003C00"},
    13: {"name": "Closed forest, deciduous broad leaf", "color": "#286400"},
    14: {"name": "Closed forest, mixed", "color": "#285000"},
    15: {"name": "Closed forest, unknown", "color": "#1E4D2B"},
    16: {"name": "Open forest, evergreen needle leaf", "color": "#788200"},
    17: {"name": "Open forest, evergreen broad leaf", "color": "#8CA000"},
    18: {"name": "Open forest, deciduous needle leaf", "color": "#BE9600"},
    19: {"name": "Open forest, deciduous broad leaf", "color": "#966400"},
    20: {"name": "Open forest, mixed", "color": "#784B00"},
    21: {"name": "Open forest, unknown", "color": "#5A3C00"},
    22: {"name": "Oceans, seas", "color": "#0064C8"},
}


def remap_classes(input_path: str, output_path: str) -> None:
    """
    Remap FAO LCCS classes to simplified classes.
    
    Args:
        input_path: Path to input GeoTIFF
        output_path: Path to output GeoTIFF
    """
    # Open input raster
    src_ds = gdal.Open(input_path)
    if src_ds is None:
        raise FileNotFoundError(f"Cannot open input raster: {input_path}")
    
    # Read raster data
    band = src_ds.GetRasterBand(1)
    data = band.ReadAsArray()
    
    # Get raster properties
    geotransform = src_ds.GetGeoTransform()
    projection = src_ds.GetProjection()
    nodata = band.GetNoDataValue()
    
    # Create output array
    remapped = np.zeros_like(data, dtype=np.uint8)
    
    # Apply remapping
    for original_class, (simplified_class, _) in LCCS_TO_SIMPLIFIED.items():
        remapped[data == original_class] = simplified_class
    
    # Create output raster
    driver = gdal.GetDriverByName('GTiff')
    dst_ds = driver.Create(
        output_path,
        src_ds.RasterXSize,
        src_ds.RasterYSize,
        1,
        gdal.GDT_Byte,
        options=['COMPRESS=LZW', 'TILED=YES']
    )
    
    dst_ds.SetGeoTransform(geotransform)
    dst_ds.SetProjection(projection)
    
    dst_band = dst_ds.GetRasterBand(1)
    dst_band.WriteArray(remapped)
    dst_band.SetNoDataValue(0)
    
    # Close datasets
    src_ds = None
    dst_ds = None
    
    print(f"Remapped classes saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Remap FAO LCCS classes to simplified classes"
    )
    parser.add_argument("input", help="Input GeoTIFF path")
    parser.add_argument("output", help="Output GeoTIFF path")
    
    args = parser.parse_args()
    remap_classes(args.input, args.output)


if __name__ == "__main__":
    main()
