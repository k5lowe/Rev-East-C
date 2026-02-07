import pandas as pd
from src.config import MODIS_HDF_PATHS, CAIRO_BBOX
from src.grid import make_bbox_grid
from src.layers.heat_modis import add_heat_modis  # your function name from screenshot

df = make_bbox_grid(CAIRO_BBOX, step_deg=0.01)
df = add_heat_modis(df, MODIS_HDF_PATHS)

print(df["heat_c"].describe())
print("NaN %:", df["heat_c"].isna().mean())
print(df.head())




# src/pipeline.py
from src.config import MODIS_HDF_PATHS, CAIRO_BBOX
from src.grid import make_bbox_grid
from src.layers.heat_modis import add_heat_modis
from src.scoring import score  # whatever your scoring module is called

def run_pipeline(wH=0.33, wF=0.33, wP=0.34, step_deg=0.01):
    df = make_bbox_grid(CAIRO_BBOX, step_deg=step_deg)

    # real heat
    df = add_heat_modis(df, MODIS_HDF_PATHS)

    # TEMP: proxies until you add real flood/pollution
    df["flood"] = 0.0
    df["pollution"] = 0.0

    df = score(df, wH=wH, wF=wF, wP=wP)
    return df