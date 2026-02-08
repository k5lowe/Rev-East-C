# src/config.py

MODIS_HDF_PATHS = [
    r"data\processed\MYD11A1.A2026035.h20v05.061.2026036172600_LST_Day_1km_EPSG4326.tif",
    r"data\processed\MYD11A1.A2026035.h20v06.061.2026036172602_LST_Day_1km_EPSG4326.tif",
]

# Cairo-ish bounding box (tweak later)
CAIRO_BBOX = {
    "south": 29.85,
    "north": 30.35,
    "west": 31.05,
    "east": 31.55,
}