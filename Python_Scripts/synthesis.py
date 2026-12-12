"""Summarize reference locations, ERA5 asymmetry and overlapping hazard geometry."""
import geopandas as gpd
import numpy as np
import pandas as pd
from shapely import orient_polygons
from shapely.geometry import shape
from shapely.ops import unary_union

from common import CFG, DATA, RESULTS, write_json
from raster_runtime import rasterio
from rasterio.features import geometry_mask, shapes
from track import GEOD, THRESHOLDS


def run():
    countries = gpd.read_file(DATA / "countries.gpkg")
    philippines = unary_union(countries.loc[countries.ADM0_A3.eq("PHL"),"geometry"])
    metrics = []
    for name in ("rain_total","rain_max24"):
        with rasterio.open(DATA / f"{name}.tif") as grid:
            values = grid.read(1,masked=True).filled(np.nan)
            land = geometry_mask([philippines], values.shape, grid.transform, invert=True)
            for domain, mask in [("study_domain",np.ones(grid.shape,bool)),("PHL_admin0_cell_centers",land)]:
                y,x = np.unravel_index(np.nanargmax(np.where(mask,values,np.nan)),grid.shape)
                lon,lat = grid.xy(y,x)
                metrics.append(dict(metric=name,domain=domain,maximum_mm=float(values[y,x]),lon=lon,lat=lat))
    pd.DataFrame(metrics).to_csv(RESULTS / "rain_maxima.csv",index=False)
    quadrant = pd.read_csv(RESULTS / "era5_asymmetry.csv")
    summaries = []
    for kind in ("earth_relative_mean_mps","storm_relative_mean_mps"):
        pivot = quadrant.pivot(index="utc",columns="quadrant",values=kind).dropna()
        fronts = (pivot.front_right+pivot.rear_right-pivot.front_left-pivot.rear_left)/2
        leaders = pivot.idxmax(axis=1).value_counts()
        summaries.append(dict(reference=kind,paired_fixes=len(pivot),
                              median_right_minus_left_mps=float(fronts.median()),
                              right_stronger_fixes=int((fronts>0).sum()),
                              highest_quadrant_counts={k:int(v) for k,v in leaders.items()}))
    write_json(RESULTS / "era5_asymmetry_summary.json",summaries)

    footprints = gpd.read_file(DATA / "footprints.gpkg")
    stamps = pd.to_datetime(footprints.utc,utc=True)
    period = (stamps >= pd.Timestamp(CFG["exposure_wind_start"],tz="UTC")) & (
        stamps < pd.Timestamp(CFG["exposure_wind_end_exclusive"],tz="UTC"))
    with rasterio.open(DATA / "rain_max24.tif") as grid, rasterio.open(DATA / "rain_valid_windows.tif") as coverage:
        expected = len(pd.date_range(CFG["rain_start"],CFG["rain_end_exclusive"],
                                     inclusive="left",freq="30min"))-47
        rate = grid.read(1,masked=True).filled(np.nan)
        hit = (rate>=CFG["rain_threshold_24h_mm"]) & (coverage.read(1)==expected)
        rain_regions = unary_union([shape(g) for g,v in shapes(hit.astype("uint8"),
                                                               mask=hit,transform=grid.transform)])
    rows = []
    for threshold in THRESHOLDS:
        wind = unary_union(footprints.loc[period & footprints.wind_kt.eq(threshold),"geometry"])
        shared = wind.intersection(rain_regions).intersection(philippines)
        area = abs(GEOD.geometry_area_perimeter(orient_polygons(shared))[0])/1e6
        rows.append(dict(wind_kt=threshold,max24_mm=CFG["rain_threshold_24h_mm"],
                         area_km2=area,geometry=shared))
    overlap = gpd.GeoDataFrame(rows,crs=4326)
    overlap.to_file(DATA / "compound_hazards.gpkg",layer="compound_hazards")
    pd.DataFrame(overlap.drop(columns="geometry")).to_csv(RESULTS/"compound_area.csv",index=False)
    print(pd.DataFrame(overlap.drop(columns="geometry")).to_string(index=False))


if __name__ == "__main__":
    run()

