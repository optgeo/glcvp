# Global Land Cover Vectorization Pipeline
# Converts Copernicus Global Land Cover (LCFM GeoTIFF 10m) data into vector polygons
# and packages as PMTiles for efficient web delivery.

# Configuration variables
input_raster := "input.tif"
output_dir := "output"
pmtiles_file := "output/landcover.pmtiles"
simplified_geojson := "output/landcover_simplified.geojson"

# Default recipe - show available commands
default:
    @just --list

# Install Python dependencies
install-deps:
    pip install -r requirements.txt

# Run the complete pipeline: remap → smooth → polygonize → simplify → pmtiles
doit: setup remap smooth polygonize simplify pmtiles
    @echo "Pipeline complete! Output: {{pmtiles_file}}"

# Create output directory
setup:
    mkdir -p {{output_dir}}

# Step 1: Class remapping (FAO LCCS → simplified classes)
remap:
    python scripts/remap_classes.py {{input_raster}} {{output_dir}}/remapped.tif

# Step 2: Raster smoothing (optional - reduces noise)
smooth:
    python scripts/smooth_raster.py {{output_dir}}/remapped.tif {{output_dir}}/smoothed.tif

# Step 3: Polygonization using GDAL
polygonize:
    python scripts/polygonize.py {{output_dir}}/smoothed.tif {{output_dir}}/landcover.geojson

# Step 4: Geometry simplification using Shapely
simplify:
    python scripts/simplify_geometry.py {{output_dir}}/landcover.geojson {{simplified_geojson}}

# Step 5: PMTiles generation using Tippecanoe
pmtiles:
    tippecanoe -o {{pmtiles_file}} \
        --force \
        --layer=landcover \
        --minimum-zoom=0 \
        --maximum-zoom=14 \
        --simplification=10 \
        --detect-shared-borders \
        --coalesce-densest-as-needed \
        --extend-zooms-if-still-dropping \
        {{simplified_geojson}}

# Upload PMTiles to cloud storage (customize as needed)
upload:
    @echo "Uploading {{pmtiles_file}} to cloud storage..."
    @echo "Please configure your upload destination (e.g., S3, GCS, Azure Blob)"
    @echo "Example: aws s3 cp {{pmtiles_file}} s3://your-bucket/landcover.pmtiles"

# Serve the viewer locally for testing
serve:
    cd docs && python -m http.server 8000

# Clean output files
clean:
    rm -rf {{output_dir}}
