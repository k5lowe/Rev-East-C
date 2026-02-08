from osgeo import gdal
import os

INPUT_FOLDER = r"data\raw"
OUTPUT_FOLDER = r"data\processed"
TARGET_LAYER_CONTAINS = "LST_Day_1km"   # the band you want
REPROJECT_TO_WGS84 = True              # set False to keep MODIS sinusoidal

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def pick_subdataset(hdf_path: str, contains: str) -> str:
    ds = gdal.Open(hdf_path, gdal.GA_ReadOnly)
    if ds is None:
        raise RuntimeError(f"Could not open: {hdf_path}")
    subs = ds.GetSubDatasets()
    matches = [s for (s, desc) in subs if contains in s or contains in desc]
    if not matches:
        # Print options to help debug
        print("Available subdatasets:")
        for s, desc in subs[:10]:
            print(" -", desc)
        raise RuntimeError(f"No subdataset matching '{contains}' in {hdf_path}")
    return matches[0]

def hdf_to_tif(hdf_path: str) -> str:
    base = os.path.splitext(os.path.basename(hdf_path))[0]

    sub = pick_subdataset(hdf_path, TARGET_LAYER_CONTAINS)
    sub_ds = gdal.Open(sub, gdal.GA_ReadOnly)
    if sub_ds is None:
        raise RuntimeError(f"Could not open subdataset: {sub}")

    native_tif = os.path.join(OUTPUT_FOLDER, f"{base}_{TARGET_LAYER_CONTAINS}_native.tif")

    # 1) Translate: keep native georeferencing (DO NOT force EPSG:4326 here)
    gdal.Translate(
        native_tif,
        sub_ds,
        format="GTiff",
        creationOptions=["TILED=YES", "COMPRESS=DEFLATE"]
    )

    if not REPROJECT_TO_WGS84:
        print("Wrote:", native_tif)
        return native_tif

    # 2) Warp: reproject to EPSG:4326 (lat/lon)
    wgs84_tif = os.path.join(OUTPUT_FOLDER, f"{base}_{TARGET_LAYER_CONTAINS}_EPSG4326.tif")
    gdal.Warp(
        wgs84_tif,
        native_tif,
        dstSRS="EPSG:4326",
        resampleAlg="bilinear",
        creationOptions=["TILED=YES", "COMPRESS=DEFLATE"]
    )

    print("Wrote:", wgs84_tif)
    return wgs84_tif

# Convert all HDFs in the folder
for fn in os.listdir(INPUT_FOLDER):
    if fn.lower().endswith(".hdf"):
        hdf_to_tif(os.path.join(INPUT_FOLDER, fn))