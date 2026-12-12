"""Extract JTWC fixes, compute geodesic motion, and reconstruct archived sectors."""
import geopandas as gpd
import numpy as np
import pandas as pd
from pyproj import Geod
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from common import CFG, DATA, RAW, RESULTS, WEB, write_json

GEOD = Geod(ellps="WGS84")
THRESHOLDS = (34, 50, 64)
QUADRANTS = ("NE", "SE", "SW", "NW")


def footprint(lon, lat, radii):
    sectors = []
    for index, radius in enumerate(radii):
        if np.isfinite(radius) and radius > 0:
            bearings = np.linspace(index * 90, (index + 1) * 90, 46)
            x, y, _ = GEOD.fwd(np.full(46, lon), np.full(46, lat), bearings,
                               np.full(46, radius * 1852))
            sectors.append(Polygon([(lon, lat), *zip(x, y), (lon, lat)]))
    return unary_union(sectors)


def run():
    source = RAW / "ibtracs.WP.list.v04r01.csv"
    radii = [f"USA_R{k}_{q}" for k in THRESHOLDS for q in QUADRANTS]
    columns = ["SID", "ISO_TIME", "USA_AGENCY", "IFLAG", "TRACK_TYPE", "USA_LAT",
               "USA_LON", "USA_WIND", "USA_PRES", *radii]
    units = pd.read_csv(source, nrows=1)
    for field, unit in {"USA_LAT": "degrees_north", "USA_LON": "degrees_east",
                        "USA_WIND": "kts", "USA_PRES": "mb",
                        **dict.fromkeys(radii, "nmile")}.items():
        assert units.loc[0, field].strip() == unit, field
    chunks = pd.read_csv(source, skiprows=[1], usecols=columns, dtype=str, chunksize=50000)
    fixes = pd.concat([chunk.loc[chunk.SID.eq(CFG["sid"])] for chunk in chunks])
    fixes = fixes[fixes.USA_AGENCY.str.strip().eq(CFG["agency"]) &
                  fixes.IFLAG.str.startswith("O") & fixes.TRACK_TYPE.str.strip().eq("main")].copy()
    fixes["utc"] = pd.to_datetime(fixes.ISO_TIME, utc=True)
    fixes = fixes.sort_values("utc").reset_index(drop=True)
    assert len(fixes) > 1 and fixes.utc.is_unique
    fixes = fixes.rename(columns={"USA_LAT": "lat", "USA_LON": "lon",
                                  "USA_WIND": "wind_kt", "USA_PRES": "pressure_hpa"})
    for field in ["lat", "lon", "wind_kt", "pressure_hpa", *radii]:
        v = pd.to_numeric(fixes[field], errors="coerce")
        fixes[field] = v.mask(v < 0) if field not in ("lat", "lon") else v
    assert fixes.lat.between(-90, 90).all() and fixes.lon.between(-180, 180).all()
    bearing, _, distance = GEOD.inv(fixes.lon[:-1], fixes.lat[:-1], fixes.lon[1:], fixes.lat[1:])
    fixes["elapsed_h"] = fixes.utc.diff().dt.total_seconds() / 3600
    fixes["motion_kmh"] = np.r_[np.nan, distance / 1000] / fixes.elapsed_h
    fixes["bearing_deg"] = np.r_[np.nan, bearing % 360]
    fixes["wind_change_kt"] = fixes.wind_kt.diff()
    fixes["pressure_change_hpa"] = fixes.pressure_hpa.diff()
    wind = fixes.set_index("utc").wind_kt
    fixes["wind_change_24h_kt"] = wind.to_numpy() - wind.reindex(wind.index-pd.Timedelta(hours=24)).to_numpy()
    fixes["ri_24h"] = fixes.wind_change_24h_kt.ge(CFG["ri_threshold_kt_24h"]).where(
        fixes.wind_change_24h_kt.notna(), pd.NA).astype("boolean")
    fixes["utc"] = fixes.utc.dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    fixes.to_csv(RESULTS / "track.csv", index=False)
    points = gpd.GeoDataFrame(fixes, geometry=gpd.points_from_xy(fixes.lon, fixes.lat), crs=4326)
    points.to_file(DATA / "track.gpkg", layer="track")
    (WEB / "track.geojson").write_text(points.to_json(drop_id=True), encoding="utf-8")
    polygons, coverage = [], []
    for _, row in fixes.iterrows():
        for k in THRESHOLDS:
            values = row[[f"USA_R{k}_{q}" for q in QUADRANTS]].to_numpy(dtype=float)
            status = dict(utc=row.utc, wind_kt=k, known_quadrants=int(np.isfinite(values).sum()),
                          positive_quadrants=int((values > 0).sum()))
            coverage.append(status)
            shape = footprint(row.lon, row.lat, values)
            if not shape.is_empty:
                polygons.append(dict(**status, geometry=shape))
    pd.DataFrame(coverage).to_csv(RESULTS / "radii_coverage.csv", index=False)
    sectors = gpd.GeoDataFrame(polygons, crs=4326)
    assert sectors.is_valid.all()
    sectors.to_file(DATA / "footprints.gpkg", layer="footprints")
    (WEB / "footprints.geojson").write_text(sectors.to_json(drop_id=True), encoding="utf-8")
    boundary = gpd.read_file(RAW / "ne_50m_admin_0_countries.zip", bbox=tuple(CFG["bounds"]))
    region = boundary[["ADMIN", "ADM0_A3", "geometry"]].clip(box(*CFG["bounds"]))
    region.to_file(DATA / "countries.gpkg", layer="countries")
    (WEB / "countries.geojson").write_text(region.to_json(drop_id=True), encoding="utf-8")
    peak = fixes.loc[fixes.wind_kt.idxmax()]
    max_ri = fixes.loc[fixes.wind_change_24h_kt.idxmax()]
    summary = dict(fixes=len(fixes), peak_wind_kt=float(peak.wind_kt), peak_utc=peak.utc,
                   minimum_pressure_hpa=float(fixes.pressure_hpa.min()),
                   greatest_rise_24h_kt=float(max_ri.wind_change_24h_kt),
                   greatest_rise_end_utc=max_ri.utc, ri_endpoints=int(fixes.ri_24h.sum()),
                   footprint_counts={str(k): int(sectors.wind_kt.eq(k).sum()) for k in THRESHOLDS})
    write_json(RESULTS / "track_summary.json", summary)
    print(summary)


if __name__ == "__main__":
    run()

