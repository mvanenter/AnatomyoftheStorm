"""Aggregate native exposed resident counts to 12x12-cell display pixels."""
import math

import numpy as np
from affine import Affine
from rasterio.windows import Window

from common import DATA
from raster_runtime import rasterio


def run():
    factor = 12
    with rasterio.open(DATA/"potential_exposed_wind.tif") as src:
        h,w = [math.ceil(n/factor) for n in src.shape]
        profile = src.profile
        profile.update(height=h,width=w,transform=src.transform*Affine.scale(factor),
                       nodata=-99999,compress="deflate")
        with rasterio.open(DATA/"potential_exposed_wind_1km.tif","w",**profile) as target:
            target.set_band_unit(1,"estimated exposed people per display cell")
            for row in range(0,h,24):
                rows=min(24,h-row)
                values=src.read(1,window=Window(0,row*factor,w*factor,rows*factor),
                                boundless=True,fill_value=-99999,masked=True)
                groups=values.reshape(rows,factor,w,factor)
                total=groups.sum(axis=(1,3),dtype="float64")
                target.write(total.filled(-99999).astype("float32"),1,window=Window(0,row,w,rows))


if __name__ == "__main__":
    run()

