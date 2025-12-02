#!/usr/bin/env python3
"""
Raster smoothing script for land cover data.
Applies optional smoothing to reduce noise before polygonization.
"""

import argparse
import numpy as np
from scipy.ndimage import convolve

try:
    from osgeo import gdal
except ImportError:
    import gdal


def smooth_raster(input_path: str, output_path: str, 
                  method: str = "mode", window_size: int = 3) -> None:
    """
    Apply smoothing to raster data using mode filter (majority filter).
    
    This is particularly useful for categorical data like land cover
    to reduce noise while preserving class boundaries.
    
    Args:
        input_path: Path to input GeoTIFF
        output_path: Path to output GeoTIFF
        method: Smoothing method ('mode' or 'none')
        window_size: Size of the smoothing window (must be odd)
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
    
    if method == "none":
        # No smoothing - just copy
        smoothed = data.copy()
    elif method == "mode":
        # Apply mode filter (majority filter) for categorical data
        # This replaces each pixel with the most common value in its neighborhood
        smoothed = apply_mode_filter(data, window_size)
    else:
        raise ValueError(f"Unknown smoothing method: {method}")
    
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
    dst_band.WriteArray(smoothed)
    if nodata is not None:
        dst_band.SetNoDataValue(nodata)
    
    # Close datasets
    src_ds = None
    dst_ds = None
    
    print(f"Smoothed raster saved to: {output_path}")


def apply_mode_filter(data: np.ndarray, window_size: int) -> np.ndarray:
    """
    Apply mode (majority) filter to categorical raster data.
    
    Args:
        data: Input array
        window_size: Size of the filter window (must be odd)
        
    Returns:
        Filtered array
    """
    # Ensure window size is odd
    if window_size % 2 == 0:
        window_size += 1
    
    # For small datasets or no smoothing needed
    if window_size == 1:
        return data.copy()
    
    # Get unique values
    unique_vals = np.unique(data)
    
    # Create footprint for the filter
    footprint = np.ones((window_size, window_size))
    
    # For each unique value, count occurrences in neighborhood
    counts = np.zeros((*data.shape, len(unique_vals)), dtype=np.int32)
    
    for i, val in enumerate(unique_vals):
        mask = (data == val).astype(np.int32)
        counts[:, :, i] = convolve(mask, footprint, mode='nearest')
    
    # Find the value with maximum count
    max_indices = np.argmax(counts, axis=2)
    smoothed = unique_vals[max_indices].astype(data.dtype)
    
    return smoothed


def main():
    parser = argparse.ArgumentParser(
        description="Apply smoothing to land cover raster"
    )
    parser.add_argument("input", help="Input GeoTIFF path")
    parser.add_argument("output", help="Output GeoTIFF path")
    parser.add_argument(
        "--method", 
        choices=["mode", "none"],
        default="mode",
        help="Smoothing method (default: mode)"
    )
    parser.add_argument(
        "--window-size",
        type=int,
        default=3,
        help="Smoothing window size (default: 3)"
    )
    
    args = parser.parse_args()
    smooth_raster(args.input, args.output, args.method, args.window_size)


if __name__ == "__main__":
    main()
