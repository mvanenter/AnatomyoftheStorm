# Codex prompts and agent instructions

The first prompt below is the full master prompt supplied in the chat. Later prompts reproduce the instructions issued during the workflow; the final handover prompt below is the instruction actually sent to Codex. Original Codex conversation transcripts and tool logs are not included.

## 1. Original master build prompt

```text
Build a complete, reproducible geospatial research project called Anatomy of the Storm, focusing on Super Typhoon Haiyan (November 2013), in the current local project directory.

I am a GIS analyst using Windows, ArcGIS Pro 3.5.3 Basic, ArcPy and Python. Do not require Spatial Analyst, Image Analyst, paid APIs or ArcGIS Online credits. Use open-source Python libraries where necessary. Inspect my local Python environment before installing dependencies and do not modify the default ArcGIS Pro environment unnecessarily.

Use genuine historical datasets only. Verify dataset versions, download endpoints, licences, fields, units and temporal coverage. Never fabricate data or analytical results.

DATA SOURCES:
1. NOAA IBTrACS v04r01, Haiyan SID 2013306N07162. Use consistent agency intensity estimates.
2. NASA IMERG historical precipitation for November 2013.
3. Copernicus ERA5 hourly wind components and mean sea-level pressure.
4. Genuine NASA MODIS satellite imagery of Haiyan.
5. Historical WorldPop Philippines population counts.
6. Natural Earth administrative boundaries.

ANALYSIS:
Extract storm track, calculate movement speed, changes in central pressure and maximum sustained winds, identify rapid intensification, reconstruct asymmetric 34/50/64-knot wind footprints from quadrant radii where available, calculate storm-period rainfall accumulation and maximum 24-hour rainfall, derive ERA5 wind speed and direction, investigate storm-relative wind asymmetry, calculate potential population exposure without double counting, identify overlapping wind and rainfall hazards, and generate a temporal storm animation. Distinguish best-track observations, satellite estimates, reanalysis and modelled hazard footprints. Do not treat exposure as observed impacts.

ARCGIS PRO:
Create or populate an ArcGIS Pro project using a valid local project template, a file geodatabase, time-enabled storm track layers, wind footprint polygons, precipitation rasters, wind vectors, population exposure layers and separate maps. Use ArcPy where supported and rasterio, xarray, numpy, pandas, pyproj, shapely and geopandas as appropriate. Handle missing values, coordinate systems, units and licensing carefully.

POSTER:
Create an editable A2 landscape layout (594 x 420 mm) with the title Anatomy of the Storm. Use dark navy #061821, cream #F4E8D2, cyan #45E6EB, coral #FF806B and gold #E7AC61. Use Libre Baskerville for headings and Source Sans 3 for body text if installed. Include a genuine satellite image, storm track, rainfall, wind field, population exposure, storm structure diagram, intensity timeline, key findings, legends, sources and limitations. Preserve editable live map frames. Export PAGX and high-resolution PNG or PDF where supported. Do not generate false satellite imagery or geographic features.

DELIVERABLES:
Create Raw_Data, Processed_Data, Python_Scripts, Background, Icons, Exports, Results, Documentation and tests folders. Build reusable scripts, a configuration file, a README, detailed methodology, rationale, source register, limitations, results tables, validation tests, and a GitHub-ready project structure. Exclude large raw datasets, credentials and local geodatabases from Git.

Also create an interactive GitHub Pages-compatible web application with real storm data, a time slider, storm track, wind footprint toggles, intensity charts, rainfall and population exposure results. Use Leaflet or MapLibre and no paid hosting requirements.

EXECUTION:
Perform the build, not merely provide instructions. Start by inspecting the local environment and checking data availability. Complete and validate each stage before proceeding. If a data provider requires authentication, explain the exact action needed from me and continue with independent stages. Never bypass authentication or expose credentials. Do not claim completion of unexecuted analyses. Record all errors and outstanding requirements. Keep all outputs in the selected project folder. Do not modify RiverFreedom or other existing projects.
```

This was the original research brief, not proof every requested analysis was completed. The later human-led design changed the page orientation to portrait. In particular, movement-speed and storm-relative asymmetry analyses were requested but are not confirmed by the supplied results.

## 2. Environment and access follow-ups

```text
ArcGIS Pro is open and my Basic licence is active. Please retry ArcPy licence initialisation and confirm whether you can access it.
```

```text
I have registered and authorised NASA Earthdata GES DISC, accepted the ERA5 dataset terms and configured my CDS API token locally in my Windows user directory. Please test authentication for both services without displaying or logging any credentials, and continue the analysis if access is successful.
```

The latter was the suggested reply; the agent subsequently reported that the CDS request still returned a terms-related 403 and the shell lacked NASA credentials. Never infer that authorization succeeded from a prompt.

## 3. Repair the blank project

```text
Both the APRX and PPKX files open as blank projects in ArcGIS Pro.

Please investigate why this is happening and verify the saved project contents, not just the in-memory project.

I want to build the cartography and poster manually in ArcGIS Pro, so please focus on preparing the actual spatial datasets.

Please:
- Confirm the absolute local project directory.
- Verify that the file geodatabase exists and contains populated feature classes.
- Provide the locations of all processed raster datasets, satellite imagery and CSV files.
- Check feature counts, coordinate systems and raster extents.
- Repair the APRX and PPKX files if necessary.
- Create a separate organised folder containing all GIS-ready datasets that I can manually add to ArcGIS Pro.

Do not redesign the poster or modify the original analytical results.
```

## 4. Extend the display wind vectors

```text
Create a new display-only feature class called wind_vectors_display in my Haiyan geodatabase using the existing ERA5 wind_vectors layer.

Preserve the original vector locations, wind speed attributes and airflow directions. Increase the displayed line lengths to approximately 60% of the vector grid spacing so the rotational airflow is clearly visible at poster scale.

Use appropriate geodesic calculations and verify that the vectors point in the direction of airflow. Do not modify the original data, analysis, APRX or layout. Report the output feature class location so I can add it manually to ArcGIS Pro.
```

## 5. Replace the generated timeline with a data-derived chart

```text
Using the existing validated JTWC Haiyan storm-track CSV, create a standalone high-resolution transparent PNG and SVG chart showing central pressure (hPa) and one-minute sustained wind speed (kt) against observation time (UTC).

Use coral #FF806B for pressure, cyan #45E6EB for wind speed, cream #F4E8D2 for text, and subtle grey gridlines #718A91.

Use the actual observation values and timestamps. Annotate the first peak wind observation and the minimum central pressure at their correct times. Do not invent or smooth the observations.

Use a transparent background, no external border, and a compact chart suitable for a 135 mm wide poster panel. Export at 600 DPI into the Exports folder.

Do not modify my APRX or layout.
```

## 6. Original-source export request

```text
Please create an export ZIP named AnatomyOfTheStorm_Original_Codex_Source.zip from my existing local Haiyan project.

Include the exact original Python scripts, validation tests, methodology, configuration files with credentials removed, dependency versions, data source register, execution records, all seven original results CSVs, interactive web application source, intensity chart and wind vector display script.

Include the exact ERA5 timestamp, IMERG analysis period, population raster version, exposure thresholds and calculation methodology.

Do not modify my ArcGIS Pro project, layout or analytical results.

Exclude large raw datasets, geodatabases, project packages, passwords, API tokens and other credentials.

Verify the ZIP contents and provide its local file location. Do not push anything to GitHub yet.
```
