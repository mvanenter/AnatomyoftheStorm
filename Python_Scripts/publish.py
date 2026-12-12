"""Build the GitHub Pages data bundle and georeferenced rainfall image."""
import json

import matplotlib as mpl
import numpy as np
import pandas as pd
from raster_runtime import rasterio
from PIL import Image, ImageOps

from common import DATA, RESULTS, ROOT, WEB, write_json


def run():
    with Image.open(ROOT / "Background/Haiyan_MODIS.jpg") as source:
        image = ImageOps.exif_transpose(source)
        image.thumbnail((1500,1500), Image.Resampling.LANCZOS)
        image.convert("RGB").save(WEB / "modis.jpg", quality=88, optimize=True)
    results = {"track": json.loads((RESULTS / "track_summary.json").read_text()),
               "exposure": None, "rain": None}
    for name in ("exposure_with_rain.csv", "exposure.csv"):
        path = RESULTS / name
        if path.is_file():
            results["exposure"] = pd.read_csv(path).to_dict(orient="records")
            break
    if (RESULTS / "rain_summary.json").is_file():
        results["rain"] = json.loads((RESULTS / "rain_summary.json").read_text())
        with rasterio.open(DATA / "rain_max24.tif") as ds:
            grid = ds.read(1, masked=True)
            cmap = mpl.colors.LinearSegmentedColormap.from_list("rain", ["#45e6eb","#e7ac61","#ff806b"])
            rgba = cmap(np.nan_to_num(grid.filled(np.nan))/400, bytes=True)
            rgba[:,:,3] = np.where(grid.mask,0,np.clip(grid.filled(0)/50,0,1)*255).astype("uint8")
            Image.fromarray(rgba).save(WEB / "rain_max24.png")
            b = ds.bounds
            results["rain_overlay"] = [[b.bottom,b.left],[b.top,b.right]]
    write_json(WEB / "results.json", results)


if __name__ == "__main__":
    run()


