# Original archive review and release checks

## Scope
The user supplied the 67-entry original Codex ZIP. All 66 SHA-256 entries matched the extracted archive; the remaining entry is the checksum manifest itself. Original Python scripts, CSVs, tests, web data and chart assets remain unchanged. README and .gitignore were replaced for the integrated repository; the originals are preserved under Provenance. The saved-project audit has its private absolute Windows path replaced by a relative path. The prior reconstructed Python pipeline is intentionally omitted to avoid duplicate implementations.

## Checks independently executed during integration

Re-run the archived output checks from the root with `python Provenance/check_archived_results.py` (pandas, NumPy and Shapely required).
- Three original algorithm tests passed: quadrant orientation/nautical miles, meteorological wind-from direction, 48-slice rainfall and missing-data handling.
- Archived track CSV: 37 unique UTC fixes from JTWC; exact 24-hour timestamp matching reproduces 60 kt maximum increase and eight qualifying endpoints; peak 170 kt, minimum 895 hPa.
- Web GeoJSON: 37 fixes match archived CSV locations, UTC and winds; 77 valid footprint geometries (29/26/22 by threshold), all with matching fix timestamps.
- Public data manifests: 288 consecutive half-hour IMERG timestamps and 432 unique ERA5 field chunks (144 × 3). These hashes identify original downloads; their underlying bytes were not supplied for verification.
- Exposure CSV: union inclusion-exclusion agrees (wind + rainfall − overlap); compound exposure is a subset of wind exposure; zero unknown rainfall coverage reported.
- Rain maxima CSV: Philippines maximum 241.8249969 mm; full domain 343.5249939 mm.
- ERA5 quadrant table: 24 matched fixes; median right-minus-left contrasts reproduce +3.97 m/s earth-relative and −6.18 m/s storm-relative.
- Web results JSON agrees with archived peak and compound totals.

## Not independently reproduced
The original execution record reports six tests passed, a licensed ArcGIS build, repaired saved projects and browser interaction checks. The other three original tests depend on absent processed GeoPackage/GeoTIFF/NetCDF files. Raw NOAA, IMERG, ERA5 and WorldPop downloads, the FGDB, APRX, PPKX and final live layer properties were intentionally excluded. Thus this is a source and result consistency review, not a full independent historical rerun. No deployment or GitHub push was performed here.

## Publication gates
1. Check final poster legend colours/classes against live ArcGIS layers; include people per display cell on exposure legend and 7 Nov 18:00 UTC on ERA5 panel. Label the inset's 34/50/64 kt thresholds and verify its selected UTC fix.
2. Replace `assets/poster-latest-supplied.webp` with the final export after the latest 90 mm legends. The current image is the most recent supplied version, not confirmed post-replacement.
3. Re-run the original workflow against matching input hashes and compare all outputs; check the source terms and attribution before public redistribution. IMERG event-window rainfall is not exclusively attributable to Haiyan; compound exposure is spatial overlap, not simultaneous impact.
4. Original repair notes refer to GIS-ready inventory CSVs and APRX/PPKX not present in the archive; retain those locally.
5. Original web app uses vendored Leaflet and small derived display data. Its time control advances by fix, not uniform elapsed time. It contains the storm track, radii, intensity plots, rainfall overlay and exposure table, not an hourly ERA5 visualization. Test it on the published host before announcing it.
6. Decide code and artistic asset licence separately; no blanket third-party licence assigned.
