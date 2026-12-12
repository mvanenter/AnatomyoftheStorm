# From an agent-generated project to a human-led GIS portfolio

## Why I tried agentic AI
Following RiverFreedom, I wanted to explore a different kind of geospatial problem and a different way of building it. This was my first use of Codex as a GIS project-building agent in this portfolio workflow. Instead of requesting separate scripts for every operation, I gave it a research objective and asked it to inspect my environment, retrieve historical datasets, execute analyses, create GIS outputs and validate the deliverables. I retained responsibility for the research direction, interpretation and final cartography.

## Workflow chronology
| Stage | Agent contribution (reported) | My decisions / human-led work |
|---|---|---|
| Research brief | Codex received a detailed master prompt | Selected Haiyan and required real data, ArcGIS Basic, no paid extensions or credits |
| Environment | Inspected Python; used available libraries; attempted ArcPy | Opened licensed ArcGIS Pro; worked through account access |
| Data access | NOAA track, MODIS, WorldPop and precipitation/wind inputs; alternate public services | Configured NASA authorization and local CDS token; kept credentials private |
| Analytical build | Reported 37 track fixes, wind footprints, rainfall fields, wind vectors, exposure and six tests | Reviewed findings and identified where verification was needed |
| Initial presentation | Reported project, layout, animation and web app | Rejected the initial poster aesthetic; chose to use processed outputs and make a new design |
| Handover problem | APRX/PPKX initially appeared blank; diagnosed empty template Map view and repaired startup map | Confirmed the project opened and requested a GIS-ready folder rather than discarding the data |
| Manual mapping | Produced longer display-only wind vectors and chart on request | Reclassified storm intensity, styled each raster, selected map extents, improved basemap and labels, built layout and inset |
| Graphic refinement | ChatGPT helped with concepts, icons, artwork, legend templates | Inspected maps, identified inconsistent legends, asked for corrected units and identical 90 mm sizing |
| Release preparation | Original archive recovered; documentation integrated, original code retained | Checked archive hashes and table consistency; verify final legends and data terms before publication |

## What went wrong and how it was handled
- ArcPy initially returned “The Product License has not been initialized.” Codex later reported it initialized inside the licensed desktop session.
- NASA native access returned HTTP 401 because the shell lacked Earthdata credentials. CDS token identity passed, but ERA5 access returned a terms-related HTTP 403. Codex reported using NASA's public IMERG Final service and the public WeatherBench 2 ERA5 archive instead. No authentication bypass or secret sharing was requested.
- The empty inherited Map tab made both saved project formats appear blank. Codex reported reopening the repaired APRX and extracting/reopening the rebuilt PPKX, both with six populated maps and zero broken sources. Windows held the root APRX open, so it could not be overwritten in place.
- The initial agent-designed layout was functional but not the intended cinematic portrait composition. I made a separate editable A2 portrait layout, preserving the original analysis and maps.
- Generated timeline artwork had fabricated or incorrect axes and curves. I rejected it and used a chart derived from the actual JTWC series. AI imagery is not a source of scientific observations.
- Generated legends had inconsistent sizing, wrong wind units and sometimes inconsistent colours/classes. I identified the discrepancies and requested consistent, programmatic 90 mm transparent graphics. Final legend-to-layer verification remains a release gate.

## Roles and accountability
Codex acted as an execution and automation assistant: it reportedly performed data preparation, model calculations, project assembly and checks. ChatGPT acted as a planning, visual concept, troubleshooting and documentation assistant. I acted as the GIS analyst and cartographer: I specified the research, judged the output, chose the visual narrative, refined the maps and assessed how the results should be communicated. No agent's claim of a successful run substitutes for review of the actual code, data and validation outputs.

## What I learned
Agentic AI can reduce repetitive setup and processing, but the handover, visual hierarchy and interpretation still require domain judgement. A technically populated project is not necessarily a well-designed map; a visually striking diagram is not necessarily a valid chart. Keeping scientific data, model assumptions and decorative imagery separate is essential. Clear prompts, small follow-up tasks, explicit units and reproducible checks are more useful than asking an agent to produce a finished result without oversight.

## Original-source handover
The exported archive contained 67 entries, including the original Python pipeline, seven CSVs, public data manifests, original tests, web application and chart/vector scripts. All 66 listed file hashes matched on receipt. The merged repository keeps the original execution pipeline, rather than replacing it with the earlier reconstructed scripts. Three original algorithm tests were rerun; the raw-data-dependent tests cannot run from this lightweight archive alone. See [archive review](../ARCHIVE_REVIEW.md) for the precise checks and open issues.
