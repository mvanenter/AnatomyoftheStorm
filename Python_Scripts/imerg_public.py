"""Retrieve native-grid Final IMERG rate slices from NASA's public ImageServer."""
import argparse
import hashlib
import threading
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
from raster_runtime import rasterio
import requests
from pyproj import CRS
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from common import CFG, RAW, RESULTS, write_json
from grids import write_rain

SERVICE = "https://gis.earthdata.nasa.gov/portal/rest/services/GESDISC/GPM_3IMERGHH/ImageServer"
LOCAL = threading.local()


def get(path, params):
    if not hasattr(LOCAL,"session"):
        LOCAL.session = requests.Session()
        retry = Retry(total=4,backoff_factor=.7,status_forcelist=[429,500,502,503,504])
        LOCAL.session.mount("https://",HTTPAdapter(max_retries=retry))
    response = LOCAL.session.get(SERVICE+path,params=params,timeout=(15,70))
    response.raise_for_status()
    return response


def run(workers):
    directory = RAW / "IMERG_public"
    directory.mkdir(exist_ok=True)
    times = pd.date_range(CFG["rain_start"],CFG["rain_end_exclusive"],freq="30min",
                          inclusive="left",tz="UTC")
    epochs = times.asi8//1_000_000
    variables = get("/multiDimensionalInfo", {"f":"json"}).json()["multidimensionalInfo"]["variables"]
    rate = next(v for v in variables if v["name"] == "precipitation")
    time_axis = next(d for d in rate["dimensions"] if d["field"] == "StdTime")
    assert set(epochs).issubset(time_axis["values"])
    w,s,e,n = CFG["bounds"]
    width,height = round((e-w)*10),round((n-s)*10)
    expected = from_origin(w,n,.1,.1)
    info = get("",{"f":"json"}).json()
    assert info["pixelType"] == "F32" and np.isclose(info["pixelSizeX"],.1)
    write_json(directory/"service_metadata.json",info)

    def retrieve(job):
        stamp,epoch = job
        target = directory / f'{stamp.strftime("%Y%m%dT%H%MZ")}.tif'
        cached = target.is_file()
        if cached:
            payload = target.read_bytes()
        else:
            response = get("/exportImage",{"f":"image","bbox":f"{w},{s},{e},{n}",
                           "bboxSR":4326,"imageSR":4326,"size":f"{width},{height}","time":int(epoch),
                           "format":"tiff","pixelType":"F32","interpolation":"RSP_NearestNeighbor",
                           "noData":-9999})
            payload = response.content
        with MemoryFile(payload) as memory, memory.open() as grid:
            assert grid.shape == (height,width) and grid.transform.almost_equals(expected)
            assert CRS.from_wkt(grid.crs.to_wkt()).equals(CRS.from_epsg(4326),ignore_axis_order=True)
            assert grid.count == 1 and grid.dtypes[0] == "float32"
            value = grid.read(1,masked=True).filled(np.nan)
            assert np.nanmax(value) <= 300 and np.isfinite(value).any(), stamp
        if not cached:
            temp = target.with_suffix(".part")
            temp.write_bytes(payload)
            temp.replace(target)
        return np.where(np.isfinite(value)&(value>=0),value*.5,np.nan), {
            "utc":stamp.isoformat(),"file":target.name,"sha256":hashlib.sha256(payload).hexdigest()}

    frames, manifest = [], []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for frame,record in pool.map(retrieve,zip(times,epochs)):
            frames.append(frame)
            manifest.append(record)
            if len(frames)%48 == 0:
                print(f"{len(frames)}/{len(times)} IMERG slices validated",flush=True)
    assert len({r["sha256"] for r in manifest}) == len(times), "Identical raster responses"
    write_json(RESULTS / "imerg_public_manifest.json",{
        "source":SERVICE,"variable":"precipitation","source_units":"mm/hour",
        "dataset":"IMERG Final V07","slices":manifest})
    write_rain(frames,w+(np.arange(width)+.5)*.1,n-(np.arange(height)+.5)*.1,
               "NASA GES DISC IMERG Final public ImageServer")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers",type=int,default=8)
    run(parser.parse_args().workers)


