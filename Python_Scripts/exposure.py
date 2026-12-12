"""Potential exposure on native WorldPop cell centres, counted once per metric."""
import geopandas as gpd
import numpy as np
import pandas as pd
from raster_runtime import rasterio
from pyproj import CRS
from rasterio.features import geometry_mask
from rasterio.windows import Window, from_bounds
from shapely.ops import unary_union

from common import CFG, DATA, RAW, RESULTS
from track import THRESHOLDS


def run(with_rain=False):
    footprints = gpd.read_file(DATA / "footprints.gpkg")
    stamp = pd.to_datetime(footprints.utc, utc=True)
    keep = (stamp >= pd.Timestamp(CFG["exposure_wind_start"],tz="UTC")) & (
        stamp < pd.Timestamp(CFG["exposure_wind_end_exclusive"],tz="UTC"))
    footprints = footprints[keep]
    unions = {k: unary_union(footprints.geometry[footprints.wind_kt.eq(k)]) for k in THRESHOLDS}
    assert all(not g.is_empty for g in unions.values())
    gpd.GeoDataFrame({"wind_kt": list(unions)}, geometry=list(unions.values()), crs=4326).to_file(
        DATA / "exposure_zones.gpkg", layer="wind_unions")
    rainfall = None
    if with_rain:
        with rasterio.open(DATA / "rain_max24.tif") as rain, rasterio.open(DATA / "rain_valid_windows.tif") as valid:
            assert rain.crs.to_epsg() == 4326 and rain.transform == valid.transform and rain.shape == valid.shape
            values = rain.read(1, masked=True).filled(np.nan)
            all_windows = valid.read(1) == round((pd.Timestamp(CFG["rain_end_exclusive"]) -
                                                  pd.Timestamp(CFG["rain_start"]))/pd.Timedelta(minutes=30))-47
            rainfall = np.where(all_windows, values, np.nan)
            rain_transform = rain.transform
    with rasterio.open(RAW / "phl_ppp_2013.tif") as src:
        assert CRS.from_wkt(src.crs.to_wkt()).equals(CRS.from_epsg(4326), ignore_axis_order=True) and src.count == 1
        window = from_bounds(*unary_union(list(unions.values())).bounds, src.transform)
        left, top = map(int, np.floor([window.col_off, window.row_off]))
        right, bottom = map(int, np.ceil([window.col_off+window.width, window.row_off+window.height]))
        if with_rain:
            left, top, right, bottom = 0, 0, src.width, src.height
        window = Window(left, top, right-left, bottom-top).intersection(Window(0,0,src.width,src.height))
        profile = src.profile
        profile.update(width=int(window.width), height=int(window.height),
                       transform=src.window_transform(window), tiled=True,
                       blockxsize=256, blockysize=256, dtype="float32", nodata=-99999,
                       compress="deflate")
        counts = {f"wind_{k}_kt": 0.0 for k in unions}
        if with_rain:
            counts.update({f"wind_{k}_kt_and_rain": 0.0 for k in unions})
            counts.update({f"wind_{k}_kt_rain_unknown": 0.0 for k in unions})
            counts["rain_threshold_any_wind_status"] = 0.0
            counts["rain_coverage_unknown"] = 0.0
            counts["any_wind_and_rain"] = 0.0
            counts["any_wind_or_rain"] = 0.0
        counts["any_wind_threshold"] = 0.0
        filename = "potential_exposed_wind_or_rain.tif" if with_rain else "potential_exposed_wind.tif"
        with rasterio.open(DATA / filename, "w", **profile) as out:
            out.set_band_unit(1, "people per cell")
            for _, block in out.block_windows(1):
                source_window = Window(window.col_off+block.col_off, window.row_off+block.row_off,
                                       block.width, block.height)
                grid = src.read(1, window=source_window, masked=True).filled(np.nan)
                valid = np.isfinite(grid) & (grid >= 0)
                transform = src.window_transform(source_window)
                rain_hit = np.zeros(grid.shape, bool)
                rain_known = np.zeros(grid.shape, bool)
                if with_rain:
                    x = transform.c+(np.arange(grid.shape[1])+.5)*transform.a
                    y = transform.f+(np.arange(grid.shape[0])+.5)*transform.e
                    c = np.floor((x-rain_transform.c)/rain_transform.a).astype(int)
                    r = np.floor((y-rain_transform.f)/rain_transform.e).astype(int)
                    within = (r[:,None]>=0)&(r[:,None]<rainfall.shape[0])&(c>=0)&(c<rainfall.shape[1])
                    rain = rainfall[np.clip(r,0,rainfall.shape[0]-1)[:,None], np.clip(c,0,rainfall.shape[1]-1)]
                    rain_known = within & np.isfinite(rain)
                    rain_hit = rain_known & (rain >= CFG["rain_threshold_24h_mm"])
                    counts["rain_threshold_any_wind_status"] += grid[valid & rain_hit].sum(dtype="float64")
                    counts["rain_coverage_unknown"] += grid[valid & ~rain_known].sum(dtype="float64")
                any_wind = np.zeros(grid.shape, bool)
                for k, geometry in unions.items():
                    hit = geometry_mask([geometry], grid.shape, transform, invert=True)
                    counts[f"wind_{k}_kt"] += grid[valid & hit].sum(dtype="float64")
                    any_wind |= hit
                    if with_rain:
                        counts[f"wind_{k}_kt_and_rain"] += grid[valid & hit & rain_hit].sum(dtype="float64")
                        counts[f"wind_{k}_kt_rain_unknown"] += grid[valid & hit & ~rain_known].sum(dtype="float64")
                counts["any_wind_threshold"] += grid[valid & any_wind].sum(dtype="float64")
                if with_rain:
                    counts["any_wind_and_rain"] += grid[valid & any_wind & rain_hit].sum(dtype="float64")
                    counts["any_wind_or_rain"] += grid[valid & (any_wind | rain_hit)].sum(dtype="float64")
                out.write(np.where(valid & (any_wind | rain_hit), grid, -99999), 1, window=block)
    filename = "exposure_with_rain.csv" if with_rain else "exposure.csv"
    pd.DataFrame(counts.items(), columns=["scenario", "estimated_people"]).to_csv(RESULTS / filename, index=False)
    print(counts)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-rain", action="store_true")
    run(parser.parse_args().with_rain)




