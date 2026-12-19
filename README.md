# GPS to 3D Terrain

A short GIS tutorial that visualizes a **GPX track in 3D on top of a digital
elevation model (DEM)**. One clear idea, one concrete example: the Schöckl loop
in Styria, Austria.

The goal is to give a classmate the tools to do the same with their own track
and DEM.

## What the tutorial does

1. **Reads a GPX track** (`gpxpy`) and extracts latitude, longitude, and elevation.
2. **Reprojects** the track from WGS84 (EPSG:4326) into the DEM's coordinate
   reference system (`pyproj`).
3. **Crops the DEM** to the track's bounding box (+ 200 m buffer) with `rasterio`.
4. **Samples the terrain height** under every track point.
5. **Renders an interactive 3D plot** (`plotly`): the terrain as a colored
   surface, the track as a line floating slightly above it.

## Repository contents

```
.
├── scripts/main.py              # the marimo notebook (the tutorial)
├── data/
│   ├── DEM_full_25m.tif         # DEM used by the notebook
│   └── example/                 # example GPX track
├── pyproject.toml               # environment / dependencies (uv)
├── uv.lock
└── .python-version              # Python 3.15
```

## Data

- **DEM** — `data/DEM_full_25m.tif`
  - 25 m resolution, single band, float32
  - CRS: **EPSG:31287** (MGI / Austria Gauss-Krüger Zone 4)
  - Cropped to the Schöckl region so the repository stays small.
  - Source: [data.gv.at](https://data.gv.at) (Austrian open geodata)
- **GPX** — `data/example/Schöcklrunde über Schöcklkreuz-121495341.gpx`
  - Example hiking track (Schöckl loop), WGS84.

## How to run it

Prerequisites: [uv](https://docs.astral.sh/uv/) installed and Python 3.15.

```bash
# 1. install the environment
uv sync

# 2. start the notebook (editable)
uv run marimo edit scripts/main.py
```

`marimo` opens the notebook in your browser. Run the cells top to bottom.
For a read-only view use `uv run marimo run scripts/main.py` instead.

## Using your own data

- **Own track:** point `gpx_path` in the first data cell to your `.gpx` file.
- **Own DEM:** point `dem_path` to your raster. The notebook reprojects the track
  to whatever CRS the DEM uses, so it works with other regions too — just make
  sure the DEM covers your track.

## Things to watch out for

- **CRS:** track and DEM must share the same coordinate system; the notebook
  handles this with `pyproj`, but a mismatched DEM will break the mapping.
- **Vertical exaggeration:** real terrain often looks flat in 3D; multiply the
  z-values (or the DEM) to make relief visible.
- **DEM resolution:** a coarse DEM smooths out ridges and valleys; check the
  resolution before drawing conclusions from the heights.