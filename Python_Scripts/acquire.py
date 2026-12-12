"""Fetch public inputs or submit the authenticated CDS request."""
import argparse
import hashlib
import shutil
from urllib.request import urlopen

import pandas as pd
import requests

from common import CFG, RAW, RESULTS, ROOT, write_json


def public():
    for name, url in CFG["public_inputs"].items():
        path = ROOT / name
        path.parent.mkdir(exist_ok=True)
        if not path.is_file() or not path.stat().st_size:
            tmp = path.with_suffix(".part")
            with urlopen(url, timeout=120) as response, tmp.open("wb") as handle:
                shutil.copyfileobj(response, handle)
            tmp.replace(path)


def hashes():
    paths = [ROOT / p for p in CFG["public_inputs"]]
    paths += sorted((RAW / "IMERG").glob("*.HDF5"))
    paths += [RAW / "era5.nc"] if (RAW / "era5.nc").is_file() else []
    manifest = []
    for path in paths:
        if not path.is_file():
            continue
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        manifest.append(dict(file=path.relative_to(ROOT).as_posix(), bytes=path.stat().st_size,
                             sha256=digest))
    write_json(RESULTS / "input_checksums.json", manifest)


def imerg_links():
    response = requests.get("https://cmr.earthdata.nasa.gov/search/granules.json", params={
        "concept_id": "C2723754847-GES_DISC", "page_size": 2000,
        "temporal": CFG["rain_start"]+"Z,"+CFG["rain_end_exclusive"]+"Z",
    }, timeout=60)
    response.raise_for_status()
    urls = sorted({link["href"] for g in response.json()["feed"]["entry"]
                   for link in g["links"] if link.get("href", "").startswith(
                       "https://data.gesdisc.earthdata.nasa.gov/data/") and
                   link["href"].endswith(".V07B.HDF5") and
                   CFG["rain_start"][:10].replace("-", "") <=
                   link["href"].split(".3IMERG.")[1][:8] <
                   CFG["rain_end_exclusive"][:10].replace("-", "")})
    expected = len(pd.date_range(CFG["rain_start"], CFG["rain_end_exclusive"],
                                 freq="30min", inclusive="left"))
    if len(urls) != expected:
        raise ValueError(f"CMR returned {len(urls)} unique V07B URLs, expected {expected}")
    (RESULTS / "imerg_urls.txt").write_text("\n".join(urls) + "\n", encoding="utf-8")


def era5():
    import cdsapi

    times = pd.date_range(CFG["rain_start"], CFG["rain_end_exclusive"],
                          freq="h", inclusive="left")
    if len(set(times.strftime("%Y-%m"))) != 1:
        raise ValueError("This event request requires one calendar month.")
    w, s, e, n = CFG["bounds"]
    path = RAW / "era5.nc"
    tmp = path.with_suffix(".part")
    cdsapi.Client().retrieve("reanalysis-era5-single-levels", {
        "product_type": ["reanalysis"],
        "variable": ["10m_u_component_of_wind", "10m_v_component_of_wind",
                     "mean_sea_level_pressure"],
        "year": [str(times[0].year)], "month": [times[0].strftime("%m")],
        "day": sorted(set(times.strftime("%d"))), "time": sorted(set(times.strftime("%H:%M"))),
        "area": [n, w, s, e], "data_format": "netcdf", "download_format": "unarchived",
    }).download(str(tmp))
    tmp.replace(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["public", "imerg_links", "era5", "hashes"])
    globals()[parser.parse_args().stage]()

