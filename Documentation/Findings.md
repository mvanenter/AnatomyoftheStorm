# Results

## Intensity and motion

Haiyan reached **170 kt** in JTWC's original 12:00 UTC fix on 7 November and remained at that value at 18:00 UTC. Minimum central pressure was **895 hPa**. The largest exact-24-hour increase was **60 kt**, first reached at 00:00 UTC on 6 November. Eight overlapping windows met the 30 kt rapid-intensification threshold. The 37 original fixes and their segment speeds, bearings and signed pressure/wind changes are in `Results/track.csv`.

## Rainfall

All 288 half-hours were retrieved through NASA's public IMERG Final service. All 210,000 study cells had complete coverage. The maximum period accumulation and rolling 24-hour total in the full domain were **413.0 mm** and **343.5 mm**. They occurred outside the Philippine Admin 0 mask. Among cells centred within that mask, the corresponding maxima were **299.1 mm** and **241.8 mm**. Coordinates and the selection domain are in `Results/rain_maxima.csv`. These are estimates at native grid-cell scale for the chosen event window.

## ERA5 wind asymmetry

All 144 hourly ERA5 frames are available. The quadrant comparison uses 24 matched, original fixes and a 50–300 km annulus. Across those fixes, the median right-minus-left contrast was **+3.97 m/s** for earth-relative winds and **−6.18 m/s** after subtracting best-track translation. The rear-right quadrant ranked highest in 22 earth-relative frames, and the front-left quadrant ranked highest in 20 storm-relative frames. The result describes this annulus, coarse reanalysis and translation convention. `Results/era5_asymmetry.csv` contains quadrant means and cell counts.

## Potential population exposure

In the 2013 Philippines WorldPop model, about **25.40 million residents** fall within at least one archived wind sector during the wind analysis window. About **11.66 million** fall in the 50 kt sector union and **6.79 million** in the 64 kt union. Under the 100 mm in 24 hours cutoff, about **17.36 million residents** fall within both the wind union and the qualifying rainfall cells. The wind-or-rain union covers **45.08 million** on the modelled population grid. Scenario totals overlap. Each union counts each population pixel once. The intersected wind/rain geometry is also available as polygons clipped to Natural Earth Philippines Admin 0. These are potential resident exposures and cannot establish observed impacts.

