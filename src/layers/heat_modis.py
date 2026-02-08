"""
MODIS LST (MYD11A1) heat layer
-----------------------------

Reads one or more GeoTIFFs corresponding to the MODIS
LST_Day_1km band, mosaics them if needed, samples values
at lat/lon grid points, and returns heat in Celsius.

Expected input:
- GeoTIFF(s) already extracted from HDF:
  LST_Day_1km only

Output:
- Adds columns:
    heat_c : temperature in Celsius
    heat   : same value (used downstream & normalized)
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import rasterio
from rasterio.merge import merge
from pyproj import Transformer
from dataclasses import dataclass
from typing import List


# ---------------------------
# Data container
# ---------------------------

@dataclass
class Raster:
    array: np.ndarray           # shape: (1, H, W)
    transform: rasterio.Affine
    crs: rasterio.crs.CRS
    nodata: float | None


# ---------------------------
# Raster loading
# ---------------------------

def load_mosaic_geotiff(paths: List[str]) -> Raster:
    """
    Load and mosaic one or more GeoTIFF files.
    """
    srcs = [rasterio.open(p) for p in paths]

    try:
        mosaic, transform = merge(srcs)
        crs = srcs[0].crs
        nodata = srcs[0].nodata
    finally:
        for s in srcs:
            s.close()

    return Raster(
        array=mosaic,
        transform=transform,
        crs=crs,
        nodata=nodata,
    )


# ---------------------------
# MODIS scaling
# ---------------------------

def modis_lst_raw_to_celsius(raw: np.ndarray) -> np.ndarray:
    """
    MODIS MYD11A1 scaling:
      Kelvin = raw * 0.02
      Celsius = Kelvin - 273.15
    """
    return raw.astype(np.float32) * 0.02 - 273.15


# ---------------------------
# Sampling
# ---------------------------

def sample_raster_at_latlon(
    raster: Raster,
    lats: np.ndarray,
    lons: np.ndarray,
    fill_value: float = np.nan,
) -> np.ndarray:
    """
    Sample raster values at WGS84 lat/lon points.
    """

    if lats.shape != lons.shape:
        raise ValueError("lats and lons must have the same shape")

    # Transform WGS84 -> raster CRS
    transformer = Transformer.from_crs(
        "EPSG:4326", raster.crs, always_xy=True
    )
    xs, ys = transformer.transform(lons.tolist(), lats.tolist())

    # World coords -> pixel indices
    inv = ~raster.transform
    cols, rows = inv * (np.array(xs), np.array(ys))
    cols = np.round(cols).astype(int)
    rows = np.round(rows).astype(int)

    band = raster.array[0]
    H, W = band.shape

    out = np.full(lats.shape, fill_value, dtype=np.float32)

    valid = (
        (rows >= 0) & (rows < H) &
        (cols >= 0) & (cols < W)
    )

    out[valid] = band[rows[valid], cols[valid]]

    if raster.nodata is not None:
        out[out == raster.nodata] = fill_value

    return out


# ---------------------------
# Public API
# ---------------------------

def add_heat_modis(
    df: pd.DataFrame,
    geotiff_paths: List[str],
) -> pd.DataFrame:
    """
    Add MODIS daytime land surface temperature to a grid.

    df must contain:
      - lat
      - lon

    Adds:
      - heat_c (Celsius)
      - heat   (same value)
    """

    if not {"lat", "lon"}.issubset(df.columns):
        raise ValueError("df must contain 'lat' and 'lon' columns")

    raster = load_mosaic_geotiff(geotiff_paths)

    raw = sample_raster_at_latlon(
        raster,
        lats=df["lat"].to_numpy(),
        lons=df["lon"].to_numpy(),
    )

    heat_c = modis_lst_raw_to_celsius(raw)

    out = df.copy()
    out["heat_c"] = heat_c
    out["heat"] = heat_c

    return out