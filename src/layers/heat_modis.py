from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Tuple, List

import numpy as np
import pandas as pd
import rasterio
from rasterio.merge import merge
from pyproj import Transformer


def _find_subdataset(hdf_path: str, name_contains: str = "LST_Day_1km") -> str:
    """
    MODIS HDF is a container; this finds the internal subdataset path for LST_Day_1km.
    """
    with rasterio.open(hdf_path) as src:
        subs = src.subdatasets

    matches = [s for s in subs if name_contains in s]
    if not matches:
        raise ValueError(f"Could not find subdataset containing '{name_contains}' in {hdf_path}")

    # Usually only one match
    return matches[0]


@dataclass
class MosaicRaster:
    array: np.ndarray          # shape (1, H, W)
    transform: rasterio.Affine
    crs: rasterio.crs.CRS
    nodata: float | None


def load_mosaic_lst_day(hdf_paths: List[str]) -> MosaicRaster:
    """
    Mosaics multiple MODIS tiles for LST_Day_1km into a single raster (native MODIS CRS).
    Returns raw scaled values (still need scaling to Celsius).
    """
    subdatasets = [_find_subdataset(p, "LST_Day_1km") for p in hdf_paths]
    srcs = [rasterio.open(sd) for sd in subdatasets]

    try:
        mosaic, out_transform = merge(srcs)  # mosaic shape: (bands=1, height, width)
        out_crs = srcs[0].crs
        out_nodata = srcs[0].nodata
    finally:
        for s in srcs:
            s.close()

    return MosaicRaster(array=mosaic, transform=out_transform, crs=out_crs, nodata=out_nodata)


def modis_lst_raw_to_celsius(raw: np.ndarray) -> np.ndarray:
    """
    MODIS LST scale factor is 0.02 (Kelvin). Convert to Celsius.
    """
    return raw.astype(np.float32) * 0.02 - 273.15


def sample_raster_at_latlon(
    raster: MosaicRaster,
    lats: np.ndarray,
    lons: np.ndarray,
    fill_value: float = np.nan
) -> np.ndarray:
    """
    Samples the mosaicked raster at (lat, lon) points.

    The raster is in MODIS sinusoidal projection (or similar). We transform
    WGS84 lon/lat -> raster CRS, then sample pixels.

    Returns an array of sampled values (raw scaled values).
    """
    if lats.shape != lons.shape:
        raise ValueError("lats and lons must have same shape")

    # Transform points from WGS84 to raster CRS
    transformer = Transformer.from_crs("EPSG:4326", raster.crs, always_xy=True)
    xs, ys = transformer.transform(lons.tolist(), lats.tolist())

    # Convert world coords -> row/col indices
    inv = ~raster.transform
    cols, rows = inv * (np.array(xs), np.array(ys))
    cols = np.round(cols).astype(int)
    rows = np.round(rows).astype(int)

    band = raster.array[0]
    H, W = band.shape

    out = np.full(lats.shape, fill_value, dtype=np.float32)

    valid = (rows >= 0) & (rows < H) & (cols >= 0) & (cols < W)
    out[valid] = band[rows[valid], cols[valid]]

    # Mask nodata if present
    if raster.nodata is not None:
        out[out == raster.nodata] = fill_value

    return out



def add_heat_modis(df: pd.DataFrame, hdf_paths: list[str]) -> pd.DataFrame:
    """
    df must contain columns: lat, lon
    Adds:
      - heat_c : temperature in Celsius
      - heat   : same value (used downstream & normalized)
    """
    raster = load_mosaic_lst_day(hdf_paths)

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