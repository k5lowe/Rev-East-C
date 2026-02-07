# src/grid.py
import pandas as pd
import numpy as np

def make_bbox_grid(bbox: dict, step_deg: float = 0.01) -> pd.DataFrame:
    """
    Simple lat/lon grid inside a bbox.
    step_deg ~ 0.01 ≈ 1.1 km in latitude (close to MODIS 1km).
    """
    lats = np.arange(bbox["south"], bbox["north"] + 1e-12, step_deg)
    lons = np.arange(bbox["west"], bbox["east"] + 1e-12, step_deg)

    rows = []
    cell_id = 0
    for lat in lats:
        for lon in lons:
            rows.append({"cell_id": cell_id, "lat": float(lat), "lon": float(lon)})
            cell_id += 1

    return pd.DataFrame(rows)