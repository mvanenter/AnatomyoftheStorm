from pathlib import Path

import geopandas as gpd
import numpy as np
import pyogrio
import shapely
from pyproj import Geod

gdb = Path("Processed_Data/Haiyan.gdb").resolve()
target = "wind_vectors_display"
source = pyogrio.read_dataframe(gdb, layer="wind_vectors")

assert source.crs.to_epsg() == 4326 and len(source) == 3854
parts = shapely.get_geometry(source.geometry.array, 0)
assert np.all(shapely.get_num_geometries(source.geometry.array) == 1)
start = shapely.get_coordinates(shapely.get_point(parts, 0))
end = shapely.get_coordinates(shapely.get_point(parts, -1))
lon, lat = start.T
def step(values):
    unique = np.unique(np.round(values, 6))
    intervals = np.diff(unique)
    assert np.allclose(intervals, np.median(intervals))
    return float(np.median(intervals))

dlon, dlat = step(lon), step(lat)
assert np.allclose([dlon, dlat], [0.75, 0.75])
geod = Geod(ellps="WGS84")
azimuth, _, original_m = geod.inv(lon, lat, *end.T)
flow = (source.from_deg.to_numpy() + 180) % 360
def difference(a, b):
    return np.abs((a - b + 180) % 360 - 180)

assert difference(azimuth, flow).max() < .001
east_spacing = geod.inv(lon, lat, lon + dlon, lat)[2]
north_spacing = geod.inv(lon, lat, lon, lat + dlat)[2]
spacing = np.minimum(east_spacing, north_spacing)
length = spacing * .60
assert np.all(length > original_m)
x, y, _ = geod.fwd(lon, lat, flow, length)
lines = shapely.linestrings(np.stack((start, np.column_stack((x,y))), axis=1))
out = gpd.GeoDataFrame(source[["speed_mps","from_deg"]].copy(), geometry=lines, crs=source.crs)
out["flow_to_deg"] = flow
out["display_m"] = length
if target not in pyogrio.list_layers(gdb)[:, 0]:
    pyogrio.write_dataframe(out, gdb, layer=target, driver="OpenFileGDB",
                        layer_options={"TARGET_ARCGIS_VERSION":"ARCGIS_PRO_3_2_OR_LATER"})
saved = pyogrio.read_dataframe(gdb, layer=target)
assert len(saved)==len(source) and saved.crs==source.crs
assert saved[["speed_mps","from_deg"]].equals(source[["speed_mps","from_deg"]])
segments=shapely.get_geometry(saved.geometry.array,0)
actual_start=shapely.get_coordinates(shapely.get_point(segments,0))
actual_end=shapely.get_coordinates(shapely.get_point(segments,-1))
np.testing.assert_allclose(actual_start,start,rtol=0,atol=1e-10)
heading,_,measured=geod.inv(*actual_start.T,*actual_end.T)
assert difference(heading,flow).max()<.00001 and difference(heading,azimuth).max()<.001
np.testing.assert_allclose(measured/spacing,.60,atol=1e-7)
assert source.equals(pyogrio.read_dataframe(gdb,layer="wind_vectors"))
print(gdb / target)
print(f"{len(saved):,} features; {dlon:g} x {dlat:g} degree grid; {measured.min()/1000:.2f}-{measured.max()/1000:.2f} km line lengths")
print(f"Max airflow bearing error: {difference(heading,flow).max():.8f} degrees")

