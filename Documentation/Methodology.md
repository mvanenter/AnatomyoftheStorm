# Methodology and rationale

## Event and analytical domains

The track and intensity timeline use all original JTWC fixes archived for Haiyan. The precipitation and reanalysis window is 5 November 00:00 through 11 November 00:00 UTC, end exclusive, within 100–170°E and 0–30°N. It brackets the Philippine crossing and stays separate from the full track. For Philippine exposure the wind fix window is 6 November 00:00 through 10 November 00:00 UTC. Rainfall sources in the domain include any weather occurring during the window. Total accumulation and rolling maxima are event-window metrics.

## Best track and intensity

Filter SID 2013306N07162, TRACK_TYPE main, USA_AGENCY jtwc_wp and the original USA `IFLAG` character `O`. Use USA_LAT, USA_LON, USA_WIND and USA_PRES. USA wind is JTWC one-minute sustained wind, in knots. Pressure in millibars is numerically equal to hPa. Convert UTC timestamps explicitly. Leave missing and negative sentinels unset. Derive consecutive-fix distance and forward azimuth with WGS84 inverse geodesics. Divide distance by actual elapsed hours. Compute signed changes relative to the preceding fix and exact 24-hour change by timestamp join. Rapid intensification uses a 30 kt inclusive increase over 24 hours. Adjacent qualifying windows overlap and are reported as endpoints. The reported peak uses the first tied original fix.

## Asymmetric wind footprints

Treat archived NE, SE, SW and NW radii as nominal earth-relative quadrants. For each threshold, construct arcs at 2-degree azimuth intervals at the reported nautical-mile radius (1 nmi = 1852 m), then connect each arc to the storm centre. Dissolve the pieces within each threshold and timestamp. A blank radius means unknown, while a recorded zero adds no area. Map the resulting geometries as modelled threshold sectors. They do not interpolate between fixes or enforce nested radii. The coverage table includes even timestamps/thresholds with no geometry. The GIF steps through actual fixes and scales frame durations to the interval, with a display minimum and a short final hold.

## NASA precipitation estimates

Use the calibrated Final Run `precipitation` rate at 0.1° and half-hourly cadence. The public path retrieves 32-bit float GeoTIFFs at the native grid and checks all requested timestamps against the service axis. The native V07B alternative verifies the filename and internal timestamp, grid alignment and rate units. Multiply mm/h by 0.5 h to obtain mm per interval. Compute period accumulation only for fully covered cells. Scan all 241 rolling 48-slice windows and record the maximum of valid windows and their count. Require all 241 valid windows for classification into the ≥100 mm in 24 hours exposure scenario. This cutoff is an analytical threshold and has no official warning status.

## ERA5 reanalysis

Use hourly 0.25° u10, v10 (m/s) and mean sea-level pressure (Pa, divided by 100 for hPa). Speed is the vector magnitude. Direction is the meteorological direction wind blows from, clockwise from north, with calm undefined. Display MSLP and winds at 18:00 UTC on 7 November, a peak-intensity fix in this archive. Vector segment lengths scale with wind speed and point downwind.

For storm-relative comparisons, take the JTWC arrival motion bearing and speed at each original fix in the ERA5 period. Subtract the east and north components of translation from the ERA5 vector. Within a 50–300 km geodesic annulus, assign each cell to a 90-degree motion-relative quadrant and compare cosine-latitude weighted mean earth-relative and storm-relative magnitudes. The annulus excludes the least-resolved inner core and avoids interpreting grid speed as JTWC intensity. Track/report time, coastline interaction and quadrant coverage can affect asymmetry. A steady translation subtraction approximates storm-relative flow.

## Population and compound hazards

Use the native WorldPop 2013 Philippines unconstrained counts. Each valid nonnegative pixel represents estimated residents. Dissolve all applicable timestamp footprints per threshold and use the native population cell centre to assign each pixel. Evaluate thresholds independently, and OR masks for the deduplicated any-wind result. No population counts are interpolated or reprojected. Assign rainfall by the containing IMERG cell under the population pixel centre. AND the wind mask and rainfall threshold for compound scenarios. This tests spatial co-location over the reporting windows. Hazard coincidence in time, individual presence, damage, mortality, evacuation and storm surge are outside this estimate. Threshold totals overlap and must never be added.

## Cartography and limitations

Best-track winds/pressure are retrospective agency estimates. MODIS is true-colour optical satellite imagery (display only). IMERG is a satellite/gauge precipitation estimate. ERA5 is a model-assimilated reanalysis. Wind sectors are a geometric reconstruction. WorldPop is a gridded model of residential population. The natural-colour MODIS scene is a separate image panel and has no role in georeferencing or measurement. The structure diagram is schematic. Natural Earth supplies small-scale context; use a locally appropriate administrative dataset for any future subnational attribution. No exposure was assigned by administrative unit in this study.

Discrete fixes and unknown radii can omit exposed cells. Abrupt quadrant edges reflect the reporting convention. A peak best-track wind and coarse ERA5 surface wind are distinct estimates at different scales. IMERG extremes and mountain/coastal rainfall carry sampling and retrieval uncertainty. Grid-cell classifications depend on native centroid assignment, the chosen threshold and the time window. Potential resident exposure cannot establish actual impacts.

