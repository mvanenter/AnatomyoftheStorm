"""Compute rainfall metrics and ERA5 winds from authenticated historical inputs."""
import re

import geopandas as gpd
import numpy as np
import pandas as pd
from raster_runtime import rasterio
import xarray as xr
from rasterio.transform import from_origin
from shapely.geometry import LineString

from common import CFG, DATA, RAW, RESULTS, write_json
from track import GEOD


def geotiff(path, values, x, y, units):
    dx, dy = float(x[1]-x[0]), float(y[0]-y[1])
    if dx <= 0 or dy <= 0 or not np.allclose(np.diff(x), dx, atol=1e-5) or not np.allclose(
            -np.diff(y), dy, atol=1e-5):
        raise ValueError("Expected regular north-up longitude/latitude grid")
    with rasterio.open(path, "w", driver="GTiff", count=1, dtype="float32",
                       width=len(x), height=len(y), crs="EPSG:4326", nodata=-9999,
                       compress="deflate", transform=from_origin(x[0]-dx/2, y[0]+dy/2, dx, dy)) as out:
        out.write(np.where(np.isfinite(values), values, -9999).astype("float32"), 1)
        out.set_band_unit(1, units)


def rainfall_metrics(depth):
    """Integrate complete half-hour cells and all complete rolling 48-step windows."""
    finite = np.isfinite(depth)
    total = np.where(finite.all(axis=0), np.nansum(depth, axis=0), np.nan)
    sums = np.concatenate([np.zeros_like(depth[:1]), np.cumsum(np.nan_to_num(depth), axis=0)])
    counts = np.concatenate([np.zeros_like(depth[:1], dtype=np.int16),
                             np.cumsum(finite, axis=0, dtype=np.int16)])
    windows = np.where(counts[48:]-counts[:-48] == 48, sums[48:]-sums[:-48], -np.inf)
    maximum = windows.max(axis=0)
    return total, np.where(np.isfinite(maximum), maximum, np.nan), np.sum(np.isfinite(windows), axis=0)


def rain():
    files = sorted((RAW / "IMERG").glob("*.V07B.HDF5"))
    times = [pd.to_datetime(re.search(r"\.(\d{8})-S(\d{6})-", p.name).group(1) +
                            re.search(r"\.(\d{8})-S(\d{6})-", p.name).group(2),
                            format="%Y%m%d%H%M%S") for p in files]
    expected = pd.date_range(CFG["rain_start"], CFG["rain_end_exclusive"],
                             freq="30min", inclusive="left")
    if not pd.DatetimeIndex(times).equals(expected):
        raise ValueError(f"IMERG requires exactly {len(expected)} V07B granules in the configured window; found {len(files)}")
    w, s, e, n = CFG["bounds"]
    frames = []
    for i, path in enumerate(files):
        with xr.open_dataset(path, group="Grid", engine="netcdf4") as ds:
            rate = ds["precipitation"].sortby("lon").sortby("lat", ascending=False)
            rate = rate.sel(lon=slice(w,e), lat=slice(n,s)).transpose("time","lat","lon")
            if rate.units.replace(" ", "") not in {"mm/hr", "mm/hour", "mm/h", "mmhr-1", "mmh-1"}:
                raise ValueError(f"Unexpected precipitation units in {path.name}")
            if rate.sizes["time"] != 1 or pd.Timestamp(rate.time.values[0]) != expected[i]:
                raise ValueError(f"Unexpected internal time in {path.name}")
            if not frames:
                x, y = rate.lon.values, rate.lat.values
            if not np.array_equal(x, rate.lon.values) or not np.array_equal(y, rate.lat.values):
                raise ValueError(f"IMERG grid changes in {path.name}")
            values = rate.values[0]
            frames.append(np.where(np.isfinite(values) & (values >= 0), values * .5, np.nan))
    write_rain(frames,x,y,"NASA GES DISC IMERG Final V07B HDF5")


def write_rain(frames, x, y, source):
    depth = np.stack(frames)
    parts = [rainfall_metrics(depth[:, i:i+24, :].astype("float64"))
             for i in range(0,depth.shape[1],24)]
    total, maximum, windows = [np.concatenate(fields,axis=0) for fields in zip(*parts)]
    geotiff(DATA / "rain_total.tif", total, x, y, "mm")
    geotiff(DATA / "rain_max24.tif", maximum, x, y, "mm")
    geotiff(DATA / "rain_valid_windows.tif", windows, x, y, "windows")
    write_json(RESULTS / "rain_summary.json", {
        "start_utc": CFG["rain_start"], "end_exclusive_utc": CFG["rain_end_exclusive"],
        "domain_max_total_mm": float(np.nanmax(total)),
        "domain_max_24h_mm": float(np.nanmax(maximum)), "granules": len(frames), "source": source,
        "complete_total_cells": int(np.isfinite(total).sum()),
        "all_windows_valid_cells": int((windows == len(frames)-47).sum()),
    })


def wind_from(u, v):
    return np.where(np.hypot(u, v) > 0, np.degrees(np.arctan2(-u, -v)) % 360, np.nan)


def era():
    with xr.open_dataset(RAW / "era5.nc") as raw:
        t = "valid_time" if "valid_time" in raw.coords else "time"
        ds = raw[["u10", "v10", "msl"]].sortby("longitude").sortby("latitude", ascending=False).load()
    expected = pd.date_range(CFG["rain_start"], CFG["rain_end_exclusive"], freq="h", inclusive="left")
    if not pd.DatetimeIndex(ds[t].values).equals(expected):
        raise ValueError("ERA5 hours do not match configured event period")
    for field, allowed in {"u10": {"ms**-1", "ms-1", "m/s"}, "v10": {"ms**-1", "ms-1", "m/s"},
                           "msl": {"Pa"}}.items():
        if ds[field].attrs.get("units", "").replace(" ", "") not in allowed:
            raise ValueError(f"Unexpected ERA5 units for {field}")
    u, v, p = [ds[field].transpose(t, "latitude", "longitude").values for field in ("u10", "v10", "msl")]
    ds = ds.assign(speed=(ds.u10.dims, np.hypot(ds.u10, ds.v10).values),
                   from_direction=(ds.u10.dims, wind_from(ds.u10.values, ds.v10.values)),
                   msl_hpa=ds.msl/100)
    for field, units in {"speed": "m s-1", "from_direction": "degree", "msl_hpa": "hPa"}.items():
        ds[field].attrs["units"] = units
    ds.to_netcdf(DATA / "era5_derived.nc")
    x, y = ds.longitude.values, ds.latitude.values
    xx, yy = np.meshgrid(x, y)
    slot = expected.get_loc(pd.Timestamp(CFG["poster_era5_hour"]))
    geotiff(DATA / "era5_speed.tif", np.hypot(u[slot],v[slot]), x, y, "m/s")
    geotiff(DATA / "era5_msl.tif", p[slot]/100, x, y, "hPa")
    vectors = []
    for j in range(0, len(y), 3):
        for i in range(0, len(x), 3):
            east, north = u[slot,j,i], v[slot,j,i]
            speed = np.hypot(east, north)
            if not np.isfinite(speed) or speed < .05:
                continue
            direction = wind_from(east, north).item()
            lon, lat, _ = GEOD.fwd(x[i], y[j], (direction+180)%360, speed*1400)
            vectors.append(dict(speed_mps=speed, from_deg=direction,
                                geometry=LineString([(x[i],y[j]),(lon,lat)])))
    gpd.GeoDataFrame(vectors, crs=4326).to_file(DATA / "era5_vectors.gpkg", layer="wind_vectors")
    fixes = pd.read_csv(RESULTS / "track.csv")
    rows = []
    for row in fixes.itertuples():
        moment = pd.Timestamp(row.utc).tz_localize(None)
        if moment not in expected or not np.isfinite(row.motion_kmh) or row.motion_kmh <= 0:
            continue
        index = expected.get_loc(moment)
        az, _, d = GEOD.inv(np.full(xx.shape,row.lon), np.full(yy.shape,row.lat), xx, yy)
        angle = np.radians(row.bearing_deg)
        storm_speed = row.motion_kmh / 3.6
        relative = np.hypot(u[index]-storm_speed*np.sin(angle), v[index]-storm_speed*np.cos(angle))
        delta = (az-row.bearing_deg)%360
        for label, lower in [("front_right",0),("rear_right",90),("rear_left",180),("front_left",270)]:
            use = (d >= 50000) & (d <= 300000) & (delta >= lower) & (delta < lower+90) & np.isfinite(relative)
            count = int(use.sum())
            weights = np.cos(np.radians(yy[use]))
            rows.append(dict(utc=row.utc, quadrant=label, n_grid_cells=count,
                             storm_relative_mean_mps=np.average(relative[use], weights=weights) if count else np.nan,
                             earth_relative_mean_mps=np.average(np.hypot(u[index],v[index])[use], weights=weights) if count else np.nan))
    pd.DataFrame(rows).to_csv(RESULTS / "era5_asymmetry.csv", index=False)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["rain", "era"])
    globals()[parser.parse_args().stage]()



