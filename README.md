# Anatomy of the Storm

**Super Typhoon Haiyan | Western North Pacific | November 2013**  
Independent geospatial portfolio project by **Melanie van Enter** (2026).

<a href="assets/poster-latest-supplied.webp"><img src="assets/poster-latest-supplied.webp" alt="Anatomy of the Storm, the A2 portrait Haiyan poster" width="100%"></a>

[Open the full-resolution supplied poster](assets/poster-latest-supplied.webp)

*Latest supplied manual poster. Final legend-to-layer verification and timestamp annotation remain release checks. The dramatic cyclone and ocean artwork are conceptual, not satellite observations.*

## Research question

How can storm evolution, rainfall, near-surface airflow and potential population exposure be analysed and communicated together using historical geospatial datasets? This study combines NOAA IBTrACS/JTWC, NASA IMERG and MODIS, ERA5, WorldPop and Natural Earth. It uses ArcGIS Pro 3.5.3 Basic and Python without paid extensions or hosted analysis credits.

## My first experience using agentic AI for GIS

Following RiverFreedom, I wanted to explore whether an agent could support an entire research workflow rather than simply generate isolated scripts. I provided Codex with a detailed research prompt, genuine-data requirements, licensing constraints and validation criteria. Codex inspected my local environment, acquired and processed data, built analytical outputs and an initial ArcGIS project, and produced a web application.

The process was not seamless. ArcPy licence initialization failed outside the desktop session, direct NASA and Copernicus requests encountered authentication or terms errors, and the project initially opened to an empty template map. We resolved the issues using the licensed desktop session, documented public data services and a repaired startup view.

The initial poster was functional but did not match my design concept. I decided to retain the analysis and rebuild the cartography manually. I refined storm intensity classification, basemaps, rainfall and wind symbology, geographic labels, map extents and a peak-sector inset. I requested longer display-only wind vectors and a chart using actual JTWC observations. I rejected inaccurate generative charts and inconsistent legends and worked toward a common 90 mm graphic template.

The result is a human-led GIS project supported by agentic AI, not a claim that AI independently validated the research. Codex contributed execution and automation; ChatGPT supported planning, design and documentation; I directed the research and made the final cartographic decisions.

## Key findings

| Metric | Archived result |
|---|---:|
| JTWC peak one-minute sustained wind | 170 kt (≈315 km/h) |
| First peak wind | 7 Nov 2013, 12:00 UTC |
| Minimum central pressure | 895 hPa |
| Greatest exact 24-hour wind increase | +60 kt |
| Philippines maximum rolling 24-hour rain | 241.8 mm |
| Full-domain maximum rolling 24-hour rain | 343.5 mm |
| Potential exposure, any reconstructed wind threshold | 25.40 million residents |
| Potential exposure, 50 kt union | 11.66 million |
| Potential exposure, 64 kt union | 6.79 million |
| Potential overlapping wind and ≥100 mm/24 h rain exposure | 17.36 million |
| Potential wind OR rain exposure | 45.08 million |

Population values are estimated residential exposure, not recorded impacts or casualties; overlapping scenarios cannot be added. The source CSVs are in [Results](Results/). Track figures were independently recomputed from the archived CSV; raw raster analyses were not independently rerun.

## Analytical design

- 37 original JTWC fixes and 77 geodesic quadrant footprints (34/50/64 kt).
- IMERG Final V07, 5 November 00:00 to 11 November 00:00 UTC (exclusive), 288 half-hour slices, 241 rolling 24-hour windows, 0.1° grid, 100–170°E / 0–30°N.
- ERA5 via WeatherBench 2, 144 hourly frames, 0.25° grid; poster snapshot **7 November 2013, 18:00 UTC**. Storm-relative wind asymmetry evaluated at 24 fixes in a 50–300 km annulus.
- WorldPop Philippines 2013 unconstrained native counts, 3 arc seconds; wind footprint window 6 November 00:00 to 10 November 00:00 UTC (end exclusive), native cell-centre selection and deduplicated unions. Rainfall overlap requires complete coverage and ≥100 mm/24 h.
- ERA5 grid winds and JTWC peak winds are different quantities. Event-window overlap does not imply simultaneous exposure.

## Interactive storm explorer

[Launch the interactive storm explorer](https://mvanenter.github.io/AnatomyoftheStorm/)

The original Leaflet application is in [`docs/`](docs/). It includes the actual best-track fixes, wind radii, time slider, playback, intensity curves, rainfall overlay and exposure table. It uses local assets rather than paid map services.

```powershell
python -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Open [the local preview](http://127.0.0.1:8000/). The GitHub Pages publishing source is `main` and `/docs`.

## Documentation and reproducibility

| Resource | Purpose |
|---|---|
| [Original methodology](Documentation/Methodology.md) | Exact analytical workflow |
| [Original findings](Documentation/Findings.md) | Full results including ERA5 asymmetry |
| [Source register](Documentation/Sources.md) | Data provenance and attribution |
| [Execution record](Documentation/Execution.md) | Original run and validation |
| [Agentic AI workflow](Documentation/Human_Workflow/AGENTIC_AI_WORKFLOW.md) | Research and manual refinement journey |
| [Codex prompts](prompts/CODEX_PROMPTS.md) | Master prompt and follow-up instructions |
| [Cartography guide](Documentation/Human_Workflow/CARTOGRAPHY.md) | Manual ArcGIS Pro A2 build |
| [Editable project report](Documentation/Human_Workflow/Project_Build_Record.docx) | Human-led workflow and research narrative |
| [Archive review](Documentation/ARCHIVE_REVIEW.md) | Independent consistency checks and release gates |
| [Limitations and future research](Documentation/Human_Workflow/LIMITATIONS.md) | Scientific scope and extensions |
| [Reproduction instructions](Documentation/REPRODUCE.md) | Run the original code on local data |
| [Original code](Python_Scripts/) · [Tests](tests/) | Actual archived implementation |
| [Provenance](Provenance/README.md) | Original checksums and integration changes |

This repository includes the original Codex pipeline, not reconstructed replacements. All original archive checksums matched on receipt; three original algorithm tests passed in the review environment. The original six-test success and ArcGIS/browser checks are documented in the execution record, but the full raw-data workflow was not rerun here. Large raw inputs and GIS project files are intentionally excluded.

## Attribution

See [source register](Documentation/Sources.md) for provider citations and terms. NASA Aqua MODIS is genuine imagery in the original web application; poster background and cyclone anatomy are AI-assisted conceptual artwork. Third-party data remain subject to their respective terms. No blanket code or artwork licence has been assigned.
