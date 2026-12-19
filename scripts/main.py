import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell
def _():
    import gpxpy 
    import pandas as pd
    from pathlib import Path
    import plotly as pl 
    import numpy as np 
    import rasterio
    from rasterio.windows import from_bounds

    return Path, from_bounds, gpxpy, np, pd, pl, rasterio


@app.cell
def _(Path, gpxpy, pd):
    # Import the gpx-file
    # Change the path if you want to use your own gpx data accordingly
    gpx_path = Path(__file__).resolve().parents[1] / "data" / "example" / "Schöcklrunde über Schöcklkreuz-121495341.gpx"
    gpx = gpxpy.parse(gpx_path.open(encoding="utf-8"))

    # Next step is to extract the points within the gpx file for visualisation
    track_points = []
    for track in gpx.tracks:
        for segment in track.segments:
            for point in segment.points:
                track_points.append({ "lat": point.latitude, "lon": point.longitude, "ele": point.elevation, "time": point.time,
                })

    # Save the extracted points in a dataframe
    track_data  = pd.DataFrame(track_points)
    track_data
    return (track_data,)


@app.cell
def _(Path, rasterio):
    # Import DEM
    dem_path = Path(__file__).resolve().parents[1] / "data" / "DEM_full_25m.tif"
    dem = rasterio.open(dem_path)
    print(dem.crs)
    return (dem,)


@app.cell
def _(dem, track_data):
    from pyproj import Transformer 
    # Addressing CRS
    # gpx data CRS is usually in WGS84. We will convert it to match the DEM-CRS
    transformer = Transformer.from_crs("EPSG:4326", dem.crs, always_xy=True)
    track_data["x"], track_data["y"] = transformer.transform(track_data["lon"], track_data["lat"])
    return


@app.cell
def _(dem, from_bounds, track_data):
    # Cut the DEM based on the extent of our track.

    # 1) Define bounding box of the track with a buffer
    buf = 200  # meters
    minx, miny = track_data["x"].min() - buf, track_data["y"].min() - buf
    maxx, maxy = track_data["x"].max() + buf, track_data["y"].max() + buf

    # 2) Determine the window in pixel coordinates
    window = from_bounds(minx, miny, maxx, maxy, transform=dem.transform)
    window = window.round_offsets().round_lengths()

    # 3) Read only this subset and store the corresponding transform
    dem_arr = dem.read(1, window=window)
    dem_tf = dem.window_transform(window)
    return dem_arr, dem_tf


@app.cell
def _(dem_arr, dem_tf, np, track_data):
    # Get the height information for each point from our track, according to the DEM
    col, row = ~dem_tf * (track_data["x"], track_data["y"])
    rows = np.floor(row).astype(int)
    cols = np.floor(col).astype(int)

    # Add height value to each track point
    track_data["z_dem"] = dem_arr[rows, cols]
    return


@app.cell
def _(dem_arr, dem_tf, np, pl, track_data):
    # Derive axis coordinates in meters from the window transform
    x = dem_tf.c + dem_tf.a * (np.arange(dem_arr.shape[1]) + 0.5)
    y = dem_tf.f + dem_tf.e * (np.arange(dem_arr.shape[0]) + 0.5)

    fig = pl.graph_objs.Figure(data=[
    # Terrain
    pl.graph_objs.Surface(
        z=dem_arr, x=x, y=y, colorscale="earth", opacity=0.9,
        contours=dict(z=dict(show=True, usecolormap=True, highlightcolor="#42f2ec", project=dict(z=True)))),
    # GPX-Track (offset above DEM surface)
    pl.graph_objs.Scatter3d(
        x=track_data["x"], y=track_data["y"], z=track_data["z_dem"] + 10,
        mode="lines", line=dict(width=5, color="crimson")),
    ])
    fig.update_layout(
    scene=dict(xaxis_title="East [m]", yaxis_title="North [m]", zaxis_title="Height [m]"),
    margin=dict(l=0, r=0, t=30, b=0))
    fig.show()
    return


if __name__ == "__main__":
    app.run()
