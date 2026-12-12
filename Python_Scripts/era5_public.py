"""Read documented public hourly ERA5 Zarr chunks and save only the event subset."""
import argparse
import hashlib
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import xarray as xr
from numcodecs import Blosc
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from common import CFG, RAW, RESULTS, write_json

BASE = ("https://storage.googleapis.com/weatherbench2/datasets/era5/"
        "1959-2023_01_10-full_37-1h-0p25deg-chunk-1.zarr")
VARIABLES = {"10m_u_component_of_wind":"u10", "10m_v_component_of_wind":"v10",
             "mean_sea_level_pressure":"msl"}
LOCAL = threading.local()


def fetch(key):
    if not hasattr(LOCAL,"session"):
        LOCAL.session = requests.Session()
        retry = Retry(total=4,backoff_factor=.6,status_forcelist=[429,500,502,503,504])
        LOCAL.session.mount("https://",HTTPAdapter(max_retries=retry))
    response = LOCAL.session.get(BASE+"/"+key,timeout=(15,75))
    response.raise_for_status()
    return response.content


def decode(data, spec, shape):
    if spec["compressor"]["id"] != "blosc" or spec["filters"] is not None:
        raise ValueError("Unexpected published Zarr codec")
    return np.frombuffer(Blosc().decode(data),dtype=spec["dtype"]).reshape(shape)


def run(workers, cache):
    cache.mkdir(parents=True,exist_ok=True)
    metadata = json.loads(fetch(".zmetadata"))["metadata"]
    coords = {}
    for key in ("latitude","longitude"):
        spec = metadata[key+"/.zarray"]
        coords[key] = decode(fetch(key+"/0"),spec,tuple(spec["shape"]))
    t = metadata["time/.zarray"]
    epoch = pd.Timestamp(metadata["time/.zattrs"]["units"].split(" since ")[1])
    hours = pd.date_range(CFG["rain_start"],CFG["rain_end_exclusive"],freq="h",inclusive="left")
    indices = ((hours-epoch)/pd.Timedelta(hours=1)).astype(int)
    for chunk in sorted(set(indices//t["chunks"][0])):
        axis = decode(fetch(f"time/{chunk}"),t,tuple(t["chunks"]))
        use = indices[indices//t["chunks"][0]==chunk]
        np.testing.assert_array_equal(axis[use%t["chunks"][0]],use)
    w,s,e,n = CFG["bounds"]
    yi = np.flatnonzero((coords["latitude"]>=s)&(coords["latitude"]<=n))
    xi = np.flatnonzero((coords["longitude"]>=w)&(coords["longitude"]<=e))
    outputs = {k:np.empty((len(hours),len(yi),len(xi)),dtype="float32") for k in VARIABLES}

    def crop(job):
        variable, i = job
        key = f"{variable}/{indices[i]}.0.0"
        spec = metadata[variable+"/.zarray"]
        assert spec["chunks"] == [1,721,1440]
        path = cache / f"{VARIABLES[variable]}_{indices[i]}_{s}_{n}_{w}_{e}.npz"
        if not path.is_file():
            payload = fetch(key)
            frame = decode(payload,spec,(721,1440))[np.ix_(yi,xi)].copy()
            tmp = path.with_suffix(".part")
            with tmp.open("wb") as stream:
                np.savez_compressed(stream,frame=frame,sha256=hashlib.sha256(payload).hexdigest())
            tmp.replace(path)
        with np.load(path) as record:
            return variable,i,key,record["frame"],str(record["sha256"])

    jobs = [(var,i) for i in range(len(hours)) for var in VARIABLES]
    archive = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for variable,i,key,frame,digest in pool.map(crop,jobs):
            outputs[variable][i] = frame
            archive.append({"chunk":key,"sha256":digest})
            if len(archive)%72 == 0:
                print(f"{len(archive)}/{len(jobs)} ERA5 chunks validated",flush=True)
    dataset = xr.Dataset(
        {short:(("valid_time","latitude","longitude"),outputs[key],
                {k:v for k,v in metadata[key+"/.zattrs"].items() if not k.startswith("_")})
         for key,short in VARIABLES.items()},
        coords=dict(valid_time=hours,latitude=coords["latitude"][yi],longitude=coords["longitude"][xi]),
        attrs=dict(source="Copernicus ERA5 via WeatherBench 2 hourly archive",archive=BASE))
    target = RAW / "era5.nc"
    tmp = target.with_suffix(".part")
    dataset.to_netcdf(tmp,encoding={key:dict(zlib=True,complevel=4) for key in VARIABLES.values()})
    tmp.replace(target)
    write_json(RESULTS/"era5_public_manifest.json",{"archive":BASE,"chunks":archive})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers",type=int,default=16)
    parser.add_argument("--cache",type=Path,default=Path("work/era5-cache"))
    args = parser.parse_args()
    run(args.workers,args.cache)

