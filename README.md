# glcvp

**glcvp: Global Land Cover Vectorization Pipeline**

Converts Copernicus Global Land Cover (LCFM GeoTIFF 10m) data into vector polygons and packages as PMTiles for efficient web delivery.

## Features

- **Class Remapping**: Converts FAO LCCS classification to simplified classes for visualization
- **Raster Smoothing**: Optional mode filter to reduce noise before polygonization
- **Polygonization**: Converts raster data to vector polygons using GDAL
- **Geometry Simplification**: Douglas-Peucker simplification using Shapely
- **PMTiles Generation**: Creates efficient vector tiles using Tippecanoe
- **Web Viewer**: MapLibre GL JS viewer for visualizing the output

## Requirements

### System Dependencies

- [GDAL](https://gdal.org/) (>= 3.0)
- [Tippecanoe](https://github.com/felt/tippecanoe)
- [Just](https://github.com/casey/just) (command runner)
- Python 3.8+

### Installation

```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt-get install gdal-bin libgdal-dev

# Install Tippecanoe
git clone https://github.com/felt/tippecanoe.git
cd tippecanoe
make -j
sudo make install

# Install Just
cargo install just
# or: brew install just (macOS)
# or: sudo apt install just (recent Ubuntu)

# Install Python dependencies
pip install -r requirements.txt
```

## Usage

### Quick Start

Place your Copernicus Global Land Cover GeoTIFF as `input.tif` in the project root, then run:

```bash
# Run the complete pipeline
just doit

# Upload to cloud storage (configure as needed)
just upload
```

### Individual Steps

```bash
# Show available commands
just

# Create output directory
just setup

# Step 1: Remap classes
just remap

# Step 2: Smooth raster (optional, reduces noise)
just smooth

# Step 3: Polygonize
just polygonize

# Step 4: Simplify geometries
just simplify

# Step 5: Generate PMTiles
just pmtiles

# Serve viewer locally
just serve

# Clean output files
just clean
```

### Custom Input/Output

You can override the default paths:

```bash
just input_raster=my_landcover.tif doit
just output_dir=my_output doit
```

## Pipeline Steps

### 1. Class Remapping

Converts Copernicus Global Land Cover LCCS classes to simplified visualization classes:

| Original LCCS | Simplified | Description |
|--------------|------------|-------------|
| 20 | 1 | Shrubs |
| 30 | 2 | Herbaceous vegetation |
| 40 | 3 | Cultivated |
| 50 | 4 | Urban |
| 60 | 5 | Bare/sparse vegetation |
| 70 | 6 | Snow and ice |
| 80 | 7 | Permanent water |
| 90 | 8 | Herbaceous wetland |
| 100 | 9 | Moss and lichen |
| 111-116 | 10-15 | Closed forest types |
| 121-126 | 16-21 | Open forest types |
| 200 | 22 | Oceans, seas |

### 2. Raster Smoothing

Applies a mode (majority) filter to reduce noise in the categorical data. This is optional but recommended for cleaner polygon boundaries.

### 3. Polygonization

Uses GDAL's `gdal.Polygonize()` to convert raster pixels to vector polygons. Each polygon includes:
- `class`: Numeric class ID
- `name`: Human-readable class name
- `color`: Suggested display color (hex)

### 4. Geometry Simplification

Applies Douglas-Peucker simplification using Shapely to reduce vertex count while preserving shape topology.

### 5. PMTiles Generation

Uses Tippecanoe to create efficient vector tiles in PMTiles format:
- Zoom levels 0-14
- Shared border detection
- Automatic simplification per zoom level
- Coalescing for dense areas

## Web Viewer

The `/docs` folder contains a MapLibre GL JS viewer for visualizing PMTiles output. It can be:

1. **Hosted on GitHub Pages**: Enable Pages in repository settings, pointing to `/docs`
2. **Run locally**: `just serve` then open http://localhost:8000

### Using the Viewer

1. Enter your PMTiles URL in the input field
2. Click "Load" to display the data
3. Hover over polygons to see class information

You can also pass the PMTiles URL as a query parameter:
```
https://your-site.github.io/glcvp/?pmtiles=https://your-storage.com/landcover.pmtiles
```

## Data Source

[Copernicus Global Land Cover](https://land.copernicus.eu/global/products/lc)

The Copernicus Global Land Service provides global land cover maps at 100m resolution, with discrete classification aligned with the FAO Land Cover Classification System (LCCS).

## License

CC0 1.0 Universal - See [LICENSE](LICENSE)
