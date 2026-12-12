"""Check archived tabular and web outputs, without raw rasters or ArcPy."""
from pathlib import Path
import json
import pandas as pd
import numpy as np
from shapely.geometry import shape

D=Path(__file__).resolve().parents[1]
r=D/'Results'; t=pd.read_csv(r/'track.csv',parse_dates=['utc']).sort_values('utc'); assert len(t)==37 and t.utc.is_unique and set(t.USA_AGENCY)=={'jtwc_wp'}
w=t.set_index('utc').wind_kt; delta=w-w.reindex(w.index-pd.Timedelta(hours=24)).set_axis(w.index); assert np.allclose(delta,t.wind_change_24h_kt,equal_nan=True); assert w.max()==170 and t.pressure_hpa.min()==895 and delta.max()==60 and (delta>=30).sum()==8
foot=json.loads((D/'docs/footprints.geojson').read_text())['features']; ftrack=json.loads((D/'docs/track.geojson').read_text())['features']; assert len(foot)==77 and len(ftrack)==37; assert all(shape(f['geometry']).is_valid for f in foot); from collections import Counter
assert Counter(f['properties']['wind_kt'] for f in foot)=={34:29,50:26,64:22}; assert set(f['properties']['utc'] for f in foot)<=set(f['properties']['utc'] for f in ftrack)
for f,(_,row) in zip(ftrack,t.iterrows()):
 assert pd.Timestamp(f['properties']['utc'])==row.utc and np.allclose(f['geometry']['coordinates'],[row.lon,row.lat]) and f['properties']['wind_kt']==row.wind_kt
im=json.loads((r/'imerg_public_manifest.json').read_text()); er=json.loads((r/'era5_public_manifest.json').read_text()); assert len(im['slices'])==288 and len(er['chunks'])==432; assert pd.DatetimeIndex(pd.to_datetime([s['utc'] for s in im['slices']])).equals(pd.date_range('2013-11-05',periods=288,freq='30min',tz='UTC')); assert len({s['chunk'] for s in er['chunks']})==432
ex=pd.read_csv(r/'exposure_with_rain.csv').set_index('scenario').estimated_people; assert abs(ex.any_wind_or_rain-(ex.any_wind_threshold+ex.rain_threshold_any_wind_status-ex.any_wind_and_rain))<1e-5; assert ex.any_wind_and_rain<=ex.any_wind_threshold and ex.rain_coverage_unknown==0
rain=pd.read_csv(r/'rain_maxima.csv'); assert round(rain.query("metric=='rain_max24' and domain=='PHL_admin0_cell_centers'").maximum_mm.iloc[0],1)==241.8
asym=pd.read_csv(r/'era5_asymmetry.csv'); assert asym.utc.nunique()==24
for k,val in [('earth_relative_mean_mps',3.965147125),('storm_relative_mean_mps',-6.179771114905572)]:
 pivot=asym.pivot(index='utc',columns='quadrant',values=k); contrast=(pivot.front_right+pivot.rear_right-pivot.front_left-pivot.rear_left)/2; assert np.isclose(contrast.median(),val)
web=json.loads((D/'docs/results.json').read_text()); assert web['track']['peak_wind_kt']==170 and abs(next(x['estimated_people'] for x in web['exposure'] if x['scenario']=='any_wind_and_rain')-ex.any_wind_and_rain)<1e-5

print("Archived track, footprint, time coverage, exposure, rainfall, asymmetry and web checks passed.")
