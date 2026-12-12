# Execution and validation

The project was built locally on Windows in the selected study directory. Standalone Python 3.13 was inspected before processing. Existing GeoPandas, rasterio, xarray, pandas, NumPy, pyproj, Shapely and Matplotlib were reused. The Zarr codec and a PDF renderer were installed into project-local scratch folders under `work/`. The ArcGIS-managed Python environment was used as installed.

## Completed

- NOAA source CSV extracted to 37 original JTWC fixes, with 77 reconstructed geometries across the three wind thresholds. Motion, signed changes, rapid intensification and per-quadrant availability are recorded.
- NASA IMERG public service yielded 288 verified native-grid slices in the event window. Every cell in the 700 × 300 analysis grid had all 241 rolling windows represented.
- WeatherBench 2 supplied 432 original ERA5 field chunks for 144 hours and three variables. The subset, vectors, wind speed, meteorological direction, pressure and quadrant summaries were executed.
- WorldPop 2013 raster was verified against its complete 188,957,150-byte download. Population scenarios and spatial overlap were executed on native counts with the distinct wind and compound tables. The ArcGIS exposure poster map aggregates 12 × 12 native pixels for display only. Its summed count agrees with the native result to within one person.
- Aqua MODIS high-resolution original, Natural Earth v5.1.1 countries, A2 PDF/PNG exports and a 37-frame GIF were verified.
- The initially blocked standalone ArcPy launcher was worked around through the licensed ArcGIS Pro Python window with ArcGIS Pro 3.5.3 Basic (ProductInfo ArcView). The installed blank template produced the APRX, local FGDB, PAGX and 300 dpi exports. Reopening the APRX verified four live map frames, four temporal layers, six research maps, A2 dimensions, expected feature counts and zero broken layers. The local project package was extracted and reopened with no broken data sources.
- Six Python validation checks passed. The Leaflet site was served locally and verified in-browser with the slider, replay, wind threshold toggles, intensity charts, exposure table and IMERG overlay. The bundled web app can be deployed from `/docs` on GitHub Pages.
- Provider citations, settings and hashes are in `Documentation/Sources.md`, `config.json` and `Results/`.

## Errors and resolution

- Initial public HTTPS failed under restricted network. Public downloads ran after network permission was granted.
- Initial WorldPop transfers hit the configured 180-second timeout and a probe range request returned the full resource. A longer single transfer completed, then file size and raster metadata were verified.
- GDAL inherited a PostgreSQL PROJ database of an older schema. The scripts use the rasterio wheel's PROJ database within each standalone process. The WorldPop CRS comparison ignores axis-order metadata while confirming WGS84. Raster-producing stages were rerun.
- The initial ArcPy import through `propy.bat` and direct executable both returned “The Product License has not been initialized.” ArcPy initialized inside the active desktop ArcGIS Pro Python window, and the build succeeded there.
- A headless Chrome DevTools test could not connect. The live in-app browser verified the interactions on the locally served site.
- The installed pyogrio reported a Shapely deprecation warning and the NetCDF import reported a NumPy binary-header warning. All data integration tests passed. The optional vector-only file geodatabase run initially warned about conversion of 64-bit integers to doubles, with no loss for this range. The production FGDB was built in ArcPy.
- The requested account checks ran without printing secrets. The Copernicus CDS identity endpoint accepted the locally configured token; a minimal authenticated ERA5 request returned HTTP 403 with a terms-related response. NASA native HDF5 returned HTTP 401. Earthdata browser authorization had been reported by the user, and no Earthdata token, cookie jar or netrc profile was available to the shell. The public routes supplied both study datasets.

## Remaining optional checks

The native NASA HDF5 download and CDS-hosted sample were unavailable in the authenticated checks. For a direct-source comparison, set up an Earthdata shell credential using NASA's documented Windows procedure, and verify the ERA5 single-level dataset terms using the CDS account that issued the local token. The public datasets, analytical results and the completed ArcGIS project are available locally. No GitHub repository or live Pages deployment was created.

