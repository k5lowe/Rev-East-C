# src/config.py

MODIS_HDF_PATHS = [
    r"data\raw\MYD11A1.A2026035.h20v06.061.2026036172602.hdf",
    r"data\raw\MYD11A1.A2026035.h20v05.061.2026036172600.hdf",
]

# Cairo-ish bounding box (tweak later)
CAIRO_BBOX = {
    "south": 29.85,
    "north": 30.35,
    "west": 31.05,
    "east": 31.55,
}