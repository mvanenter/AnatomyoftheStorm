# Manual ArcGIS Pro cartographic workflow

## Project setup
Open the repaired project, not the empty Map view. Connect `outputs/GIS_Ready`; preserve the original maps and layout. Insert a new A2 portrait layout, 420 × 594 mm, named `Anatomy of the Storm - Final A2`. Place the artistic background at bottom-left (0,0), full page, and lock it. The background is generated artwork, not a NASA image. Original NASA Aqua MODIS image is a separate, unreferenced picture available in the handoff.

## Typography and hierarchy
Use cream #F4E8D2, deep ocean #061821, cyan #45E6EB, coral #FF806B. Main title Libre Baskerville Bold, initial 72 pt; split “Storm” into coral. Subtitle Libre Baskerville Italic, initially 20 pt. Source Sans 3 for method descriptions, labels and metrics. Method headings and body were initially 19 and 15 pt; adjust by eye for final export. Four method icons and a conceptual anatomy illustration are decorative. Keep bottom ocean unobstructed where possible.

## Basemap
Use full Natural Earth 1:50m land/country polygons rather than the clipped original country layer. Add GRAY_50M_SR.tif shaded relief below the data; initial 80% layer transparency, brightness -10, contrast 10. Ocean #061821, land #203D32 with about 55% fill transparency, country outline #A6BDB5 at 0.3–0.5 pt. For raster maps use no-fill boundaries above data to avoid hiding values. Country labels from ADMIN, limited to Philippines, Vietnam, China, Taiwan, Malaysia and Indonesia, Source Sans 3, 8–9 pt with dark halo.

## Track map
Open `02 | Best track and peak sectors`. Classify `track` using wind knots and speed-equivalent categories. Use Unique Values and the following symbol settings, with cream 0.5 pt outlines.

| Class | HEX | Size (pt) |
|---|---|---:|
| TD | #278EAD | 4 |
| TS | #45E6EB | 5 |
| C1 | #FFF0BA | 6 |
| C2 | #E7AC61 | 7 |
| C3 | #FFAA75 | 8 |
| C4 | #FF806B | 9 |
| C5 | #E94B56 | 10 |

Place track above path above peak sectors (64, 50, 34 kt). Use cream track line 0.8 pt as proposed; actual screenshot retains a warm line in places. Sector fills: cyan 34 kt (85% transparency), gold 50 kt (70%), coral 64 kt (50%), matching outlines. An inset was later added to show peak-sector detail; add an explicit inset key and UTC time before release. Full trajectory runs east to west then northwest. Do not infer formation or landfall precisely from unlabeled points.

## Rainfall map
Open `03 | IMERG rainfall`; display `rain_max24`, not `rain_total`. Select Classify, Equal Interval to set seven classes, then Manual Interval. Upper breaks: 10, 25, 50, 100, 150, 200, actual maximum. Colors in order: #061821, #176797, #23C5E5, #F8E49B, #FF806B, #E94B56, #C63264. Display rainfall with roughly 5–15% transparency according to legibility. Do not smooth away the actual grid. Zoom to the Philippines and surrounding rainfall corridor while avoiding visible artificial raster edges where feasible.

## Wind field
Open `04 | ERA5 wind and pressure`; display `era5_speed` with `wind_vectors_display` over it, leaving `era5_msl` off. Proposed speed breaks 5, 10, 15, 20, 25, raster maximum (m/s); colors #102D45, #176797, #45E6EB, #F8E49B, #FF806B, #C63264. Confirm actual final class breaks and maximum. Direction arrows #D4F5F4, approximately 0.4 pt, 2 pt arrowhead and 20% transparency. Display geometry extended to approximately 60% of grid spacing; length is not wind magnitude. The archived configuration confirms 7 November 2013 at 18:00 UTC; annotate this on the poster.

## Exposure
Open `05 | Potential population exposure`; display `potential_exposed_wind_1km`. Proposed six-class ramp: 0–100 #203D45, >100–500 #278EAD, >500–1000 #45E6EB, >1000–2500 #F8E49B, >2500–5000 #FF806B, >5000 #E94B56, conditional on actual max. Earlier original four-class screenshot instead showed ≤100, ≤1000, ≤5000 and ≤100000 with dark blue/cyan/gold/coral. The latest poster legend still shows four classes; do not silently replace with six. Inspect actual raster symbology, determine people per cell from metadata and update legend accordingly. Population exposure is not observed impacts.

## Layout and legends
Create four live map frames approximately 93 × 100 mm with aligned top edges and 0.5 pt muted borders. Initial top-left positions X 12,113,214,315 mm; Y 301 mm (ArcGIS page coordinates measured from bottom). Adjust to actual layout; preserve distinct geographic extents. Add scale bars if feasible. Use one common 90 × 25 mm transparent legend template, identical typography and symbol-row alignment; never stretch individually to fit. Storm circles should reflect graduated sizes; wind units m/s; all legend swatches exactly match actual layer colors. Earlier image-generated assets were not consistent. The supplied matching legend files are draft assets until compared to the layer properties.

## Bottom panels and export
Add three sections: storm structure (conceptual illustration), intensification timeline (actual JTWC observations, not generative art), and key findings. Use dark #061821 rectangles with about 20% transparency behind panels, same top/bottom alignment, no heavy borders. Include data sources, limitations and author attribution. Export final WebP/PNG at high resolution and optionally PDF; retain the APRX/PAGX locally. Verify footer legibility and exact legend matches at print scale. Replace the included poster with the user's final verified export.

## Confirmed original analysis settings
- Exposure display is a sum of 12 × 12 native 3-arc-second WorldPop pixels (approximately 1 km display cells); the legend unit is estimated exposed people per display cell, not density.
- Display arrows are 60% of the smaller local geodesic grid spacing on a 0.75° sampled grid, with original directions retained. ERA5 raster resolution is 0.25°.
- The track inset depicts reconstructed threshold sectors; the original peak-sector map selects the first tied peak fix at 12:00 UTC. Check the inset definition query before printing this timestamp.
- The supplied poster predates confirmation of the latest legend replacements. Check all four final legends against the live layers.
