"""Algorithm and local-data validation, using repository outputs."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / "Python_Scripts"))
import geopandas as gpd
import numpy as np
import pandas as pd

from common import DATA, RESULTS, WEB
from grids import rainfall_metrics, wind_from
from raster_runtime import rasterio
from track import GEOD, footprint


class Calculations(unittest.TestCase):
    def test_quadrant_orientation_and_nautical_miles(self):
        from shapely.geometry import Point
        shape = footprint(125,10,[50,0,np.nan,0])
        x,y,_ = GEOD.fwd(125,10,45,49*1852)
        self.assertTrue(shape.contains(Point(x,y)))
        x,y,_ = GEOD.fwd(125,10,45,51*1852)
        self.assertFalse(shape.contains(Point(x,y)))
        x,y,_ = GEOD.fwd(125,10,225,10*1852)
        self.assertFalse(shape.contains(Point(x,y)))

    def test_meteorological_from_direction(self):
        result = wind_from(np.array([0,1,0,-1,0]),np.array([-1,0,1,0,0]))
        np.testing.assert_allclose(result,[0,270,180,90,np.nan],equal_nan=True)

    def test_rolling_24_hours_and_missing(self):
        depth = np.ones((50,1,3))
        depth[0,0,1] = np.nan
        depth[22,0,2] = np.nan
        total, peak, windows = rainfall_metrics(depth)
        np.testing.assert_allclose(total,[[50,np.nan,np.nan]],equal_nan=True)
        np.testing.assert_allclose(peak,[[48,48,np.nan]],equal_nan=True)
        np.testing.assert_array_equal(windows,[[3,2,0]])

    def test_observed_track_and_published_shapes(self):
        fixes = pd.read_csv(RESULTS / "track.csv")
        wind = gpd.read_file(DATA / "footprints.gpkg")
        published = json.loads((WEB / "track.geojson").read_text())
        self.assertEqual(len(fixes),37)
        self.assertEqual(set(fixes.USA_AGENCY),{"jtwc_wp"})
        self.assertEqual(fixes.wind_kt.max(),170)
        self.assertEqual(fixes.pressure_hpa.min(),895)
        self.assertEqual(fixes.wind_change_24h_kt.max(),60)
        self.assertEqual(wind.groupby("wind_kt").size().to_dict(),{34:29,50:26,64:22})
        self.assertTrue(wind.is_valid.all())
        self.assertEqual(len(published["features"]),len(fixes))
        self.assertTrue(set(wind.utc).issubset(fixes.utc))

    def test_real_imerg_grid_and_era5_time_coverage(self):
        rain = json.loads((RESULTS/"rain_summary.json").read_text())
        self.assertEqual(rain["granules"],288)
        self.assertEqual(rain["all_windows_valid_cells"],210000)
        self.assertGreater(rain["domain_max_total_mm"], rain["domain_max_24h_mm"])
        with rasterio.open(DATA/"rain_max24.tif") as grid:
            self.assertEqual(grid.shape,(300,700))
            self.assertEqual(grid.units,("mm",))
            self.assertAlmostEqual(float(grid.read(1,masked=True).max()),343.525,places=2)
        import xarray as xr
        with xr.open_dataset(DATA/"era5_derived.nc") as winds:
            t = "valid_time" if "valid_time" in winds.coords else "time"
            self.assertEqual(winds.sizes[t],144)
            self.assertEqual(winds["msl_hpa"].attrs["units"],"hPa")
            tile = winds.isel({t:0})
            np.testing.assert_allclose(tile.speed,np.hypot(tile.u10,tile.v10))

    def test_potential_exposure_union(self):
        path = RESULTS / "exposure.csv"
        if not path.is_file():
            self.skipTest("WorldPop output absent")
        counts = pd.read_csv(path).set_index("scenario").estimated_people
        thresholds = counts.drop("any_wind_threshold")
        union = counts["any_wind_threshold"]
        self.assertGreaterEqual(union,thresholds.max()-1e-5)
        self.assertLessEqual(union,thresholds.sum())
        self.assertGreater(union,0)
        overlap = pd.read_csv(RESULTS/"exposure_with_rain.csv").set_index("scenario").estimated_people
        self.assertAlmostEqual(overlap.any_wind_or_rain, union+
            overlap.rain_threshold_any_wind_status-overlap.any_wind_and_rain,places=5)
        self.assertLess(overlap.any_wind_and_rain,union)
        self.assertEqual(overlap.rain_coverage_unknown,0)
        with rasterio.open(DATA/"potential_exposed_wind_1km.tif") as grid:
            display_total = float(grid.read(1,masked=True).sum(dtype="float64"))
        self.assertAlmostEqual(display_total,union,places=1)


if __name__ == "__main__":
    unittest.main()


