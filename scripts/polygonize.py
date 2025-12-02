#!/usr/bin/env python3
"""
Polygonization script for land cover raster data.
Converts raster data to vector polygons using GDAL.
"""

import argparse
import json

try:
    from osgeo import gdal, ogr, osr
except ImportError:
    import gdal
    import ogr
    import osr


# Land cover class metadata for GeoJSON properties
LAND_COVER_CLASSES = {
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


def polygonize_raster(input_path: str, output_path: str, 
                      exclude_nodata: bool = True) -> None:
    """
    Convert raster to vector polygons using GDAL.
    
    Args:
        input_path: Path to input GeoTIFF
        output_path: Path to output GeoJSON
        exclude_nodata: Whether to exclude no-data (0) values
    """
    # Open input raster
    src_ds = gdal.Open(input_path)
    if src_ds is None:
        raise FileNotFoundError(f"Cannot open input raster: {input_path}")
    
    band = src_ds.GetRasterBand(1)
    
    # Get projection
    src_srs = osr.SpatialReference()
    src_srs.ImportFromWkt(src_ds.GetProjection())
    
    # Create output GeoJSON driver
    drv = ogr.GetDriverByName("GeoJSON")
    dst_ds = drv.CreateDataSource(output_path)
    
    # Create output layer
    dst_layer = dst_ds.CreateLayer("landcover", srs=src_srs, geom_type=ogr.wkbPolygon)
    
    # Add fields
    class_field = ogr.FieldDefn("class", ogr.OFTInteger)
    dst_layer.CreateField(class_field)
    
    name_field = ogr.FieldDefn("name", ogr.OFTString)
    name_field.SetWidth(100)
    dst_layer.CreateField(name_field)
    
    color_field = ogr.FieldDefn("color", ogr.OFTString)
    color_field.SetWidth(10)
    dst_layer.CreateField(color_field)
    
    # Create mask band to exclude no-data
    mask_band = None
    if exclude_nodata:
        mask_band = band.GetMaskBand()
    
    # Polygonize
    print("Polygonizing raster...")
    gdal.Polygonize(band, mask_band, dst_layer, 0, [], callback=gdal.TermProgress_nocb)
    
    # Add class names and colors to features
    print("Adding class metadata...")
    dst_layer.ResetReading()
    for feature in dst_layer:
        class_val = feature.GetField("class")
        if class_val in LAND_COVER_CLASSES:
            meta = LAND_COVER_CLASSES[class_val]
            feature.SetField("name", meta["name"])
            feature.SetField("color", meta["color"])
            dst_layer.SetFeature(feature)
    
    # Close datasets
    src_ds = None
    dst_ds = None
    
    print(f"Polygonized output saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Polygonize land cover raster to GeoJSON"
    )
    parser.add_argument("input", help="Input GeoTIFF path")
    parser.add_argument("output", help="Output GeoJSON path")
    parser.add_argument(
        "--include-nodata",
        action="store_true",
        help="Include no-data (class 0) polygons"
    )
    
    args = parser.parse_args()
    polygonize_raster(args.input, args.output, exclude_nodata=not args.include_nodata)


if __name__ == "__main__":
    main()
