# Source register

Provider dates and times are UTC. The desktop project date is 11 December 2026 in Auckland. Input SHA-256 digests and public service manifests in `Results/` identify retrieved files.

## NOAA NCEI IBTrACS v04r01

- [Dataset, DOI 10.25921/82ty-9e16](https://www.ncei.noaa.gov/products/international-best-track-archive) and [field documentation](https://www.ncei.noaa.gov/sites/default/files/2025-09/IBTrACS_v04r01_column_documentation.pdf). NOAA publicly distributes the archive and requests attribution. Agency data and attribution are described in the technical release. This analysis republishes a single extracted storm plus derived results.
- [Western Pacific CSV](https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv/ibtracs.WP.list.v04r01.csv). The archive is revised within v04r01. Preserve the hash for a precise snapshot.
- Haiyan SID 2013306N07162. Validate the CSV units row for degrees north/east, knots, millibars and nautical miles. Record JTWC fixes and radii coverage in the results.

## NASA GES DISC IMERG Final half-hourly 0.1° V07

- [Product DOI 10.5067/GPM/IMERG/3B-HH/07](https://doi.org/10.5067/GPM/IMERG/3B-HH/07) and [V07B archive information and CC BY 4.0 licence](https://registry.opendata.aws/nasa-gpm3imerghh/). The historical Final record starts in 1998 in the catalog.
- [NASA public GES DISC ImageServer](https://gis.earthdata.nasa.gov/portal/rest/services/GESDISC/GPM_3IMERGHH/ImageServer) and [Final V07 service item](https://www.arcgis.com/home/item.html?id=a5ebead79c1b4e989d8ad840f2afffd3). Direct HTTPS requests to this public NASA service do not require ArcGIS Online credentials or credits. Variable `precipitation` is the calibrated half-hourly rate in mm/h. GeoTIFF serialization does not supply a units tag; the interpretation comes from the product variable definition. The service identifies the product as V07 and dates were verified against its StdTime axis; the native CMR granule manifests identify V07B for this window.
- Native HDF5 links come from CMR concept C2723754847-GES_DISC, and native file download requires Earthdata authorization. The study requires 288 half-hourly slices covering 5–10 November inclusive.

## Copernicus ERA5 hourly single levels

- [Dataset and terms, DOI 10.24381/cds.adbb2d47](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels). Contains modified Copernicus Climate Change Service information (ERA5, 2013). CC BY licence per catalogue. ECMWF ERA5 is a global hourly reanalysis and the CDS archive covers 1940 onward.
- [WeatherBench 2 data guide](https://weatherbench2.readthedocs.io/en/latest/data-guide.html) documents the public hourly 0.25° archive `1959-2023_01_10-full_37-1h-0p25deg-chunk-1.zarr`. Use only the single-level 10 m wind components (`m s**-1`) and MSLP (`Pa`). The script validates archive coordinate and time chunks and records hashes for original compressed field chunks. NetCDF contains only the study bounds and hours.
- A CDS API request is available as an alternative and requires local CDS credentials and acceptance of provider terms.

## NASA Aqua MODIS

- [NASA Earth Observatory scene 82341](https://science.nasa.gov/earth/earth-observatory/super-typhoon-haiyan-82341/), acquired 7 November 2013 at 04:25 UTC, natural colour. Source JPEG `Haiyan_amo_2013311_lrg.jpg`, credited to LANCE/EOSDIS MODIS Rapid Response Team at NASA GSFC. Published scene used as a visual with [NASA media attribution guidance](https://www.nasa.gov/nasa-brand-center/images-and-media/). The native JPEG is a published image, with no quantitative bands or georeferencing claimed. The website has a resized copy.

## WorldPop Philippines 2013

- [2000–2020 individual countries, unconstrained, 100 m](https://hub.worldpop.org/geodata/listing?id=29). Population per pixel, approximately 3 arc seconds on WGS84, one band, area cells, Float32. The file is the 2013 PHL slice. [WorldPop licensing](https://www.worldpop.org/faq/) is CC BY 4.0. Cite WorldPop and CIESIN (2018), Global High Resolution Population Denominators Project. Raster source is in the study configuration. The raw raster remains local.

## Natural Earth

- [1:50m Admin 0 countries](https://www.naturalearthdata.com/downloads/50m-cultural-vectors/) release 5.1.1 confirmed from the enclosed version file. Public domain per [Natural Earth terms](https://www.naturalearthdata.com/about/terms-of-use/). Retain ADMIN and ADM0_A3 and clip to the study domain for an offline regional basemap.

Leaflet 1.9.4 is included under its BSD 2-Clause licence. See `docs/Leaflet-LICENSE.txt`.

