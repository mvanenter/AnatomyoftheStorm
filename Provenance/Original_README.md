# Anatomy of the Storm

A reproducible study of Super Typhoon Haiyan, November 2013, for Windows and ArcGIS Pro 3.5.3 Basic. The project uses the JTWC series archived in NOAA IBTrACS, NASA IMERG and MODIS, Copernicus ERA5, WorldPop and Natural Earth. It requires no paid API, ArcGIS Online credits or Spatial Analyst/Image Analyst extension.

- Read [methodology and rationale](../Documentation/Methodology.md), [source register](../Documentation/Sources.md) and [execution status](../Documentation/Execution.md). See the [findings](../Documentation/Findings.md) for the measured summaries.
- The interactive application lives in `docs/`. Start `python -m http.server 8000 --bind 127.0.0.1 --directory docs` and open [the local app](http://127.0.0.1:8000/). For GitHub Pages, select the repository branch and its `/docs` directory under Settings → Pages. Leaflet and the basemap are vendored.
- The poster proof, animation and ArcGIS exports when licensing permits are in `Exports/`. Result tables and manifests are in `Results/`. Preserve the ArcGIS project alongside its geodatabase and assets.

## Rebuild on Windows

Run from this directory. Standalone Python 3.13 is used for data processing. In the inspected Windows installation the analytical dependencies were already present; `numcodecs` was added only in `work/era5-deps`. On a clean machine, create a project-local venv and install `requirements.txt`. Keep the ArcGIS-managed environment separate.

```powershell
python -m venv .venv
& .venv/Scripts/python.exe -m pip install -r requirements.txt
$studyPython = Join-Path $PWD '.venv/Scripts/python.exe'
& $studyPython Python_Scripts/acquire.py public
& $studyPython Python_Scripts/track.py
& $studyPython Python_Scripts/acquire.py imerg_links
& $studyPython Python_Scripts/imerg_public.py
& $studyPython Python_Scripts/era5_public.py
& $studyPython Python_Scripts/grids.py era
& $studyPython Python_Scripts/exposure.py
& $studyPython Python_Scripts/exposure.py --with-rain
& $studyPython Python_Scripts/exposure_display.py
& $studyPython Python_Scripts/synthesis.py
& $studyPython Python_Scripts/publish.py
& $studyPython Python_Scripts/visuals.py
& $studyPython Python_Scripts/acquire.py hashes
& $studyPython -m unittest discover -s tests -v
```

The standalone GIS scripts write GeoPackages, GeoTIFFs and NetCDF. For the editable GIS project, activate ArcGIS Pro Basic under the same Windows account, close any prior copy of the generated project, and run:

```powershell
& 'C:/Program Files/ArcGIS/Pro/bin/Python/Scripts/propy.bat' Python_Scripts/arcgis_project.py
```

The default template path points to an installed blank APRX. If missing or incompatible, create a blank local project in ArcGIS Pro, save and close it, then pass its APRX path as `--template`. The builder creates an APRX, local FGDB, separate maps, time-enabled layers and an editable layout with live map frames, and requests PAGX and 300 dpi exports. The PDF proof and the ArcGIS layout export are separate products. When a licensed ArcGIS Pro session is active but the standalone launcher still cannot initialize the licence, use the ArcGIS Pro Python window to import the local Python_Scripts directory and call arcgis_project.run with the configured template Path. The in-app path was used on this Windows installation.

## Official archive alternatives

- **NASA native granules.** Sign into [Earthdata Login](https://urs.earthdata.nasa.gov/), authorize NASA GES DISC under Applications → Authorized Apps, then use the [NASA download procedure](https://urs.earthdata.nasa.gov/documentation/for_users/data_access/curl_and_wget) on `Results/imerg_urls.txt`. Save the 288 original `.V07B.HDF5` files to `Raw_Data/IMERG/`. Run `Python_Scripts/grids.py rain` in place of the ImageServer step.
- **Copernicus direct download.** Sign into the [CDS ERA5 dataset page](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=download), accept the CC-BY dataset terms, and follow [CDS API setup](https://cds.climate.copernicus.eu/how-to-api) to set up your local profile. Run `Python_Scripts/acquire.py era5` instead of the public mirror script, then run the same derivation. The script checks NetCDF variables, units and the complete hourly axis.

Keep credentials outside the project and Git history. Check the return code after each stage. The date bounds, domain and reporting thresholds live in `config.json`.


