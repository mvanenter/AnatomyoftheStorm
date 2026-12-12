"""Create an offline vector File Geodatabase using GDAL OpenFileGDB."""
import geopandas as gpd
import pandas as pd
import pyogrio
from shapely.geometry import LineString

from common import DATA


def run():
    gdb = DATA / "Haiyan_vectors.gdb"
    layers = {"track":"track","footprints":"footprints","countries":"countries",
              "exposure_zones":"wind_unions","era5_vectors":"wind_vectors",
              "compound_hazards":"compound_hazards"}
    for package, layer in layers.items():
        frame = gpd.read_file(DATA/f"{package}.gpkg",layer=layer)
        if "utc" in frame:
            frame["time_utc"] = pd.to_datetime(frame["utc"],utc=True).dt.tz_localize(None)
        pyogrio.write_dataframe(frame,gdb,layer=layer,driver="OpenFileGDB",
                                promote_to_multi=frame.geom_type.str.startswith("Multi").any(),
                                layer_options={"TARGET_ARCGIS_VERSION":"ARCGIS_PRO_3_2_OR_LATER"})
        if layer == "track":
            route = gpd.GeoDataFrame({"name":["Haiyan JTWC best track"]},
                                      geometry=[LineString(frame.sort_values("time_utc").geometry)],crs=4326)
            pyogrio.write_dataframe(route,gdb,layer="track_path",driver="OpenFileGDB")
    for row in pyogrio.list_layers(gdb):
        print(*row)


if __name__ == "__main__":
    run()


