# Limitations and future research

- This is one historical cyclone, not representative of all tropical cyclones.
- Agency best-track estimates have uncertainty and differ between agencies and averaging intervals. Do not combine values from a multi-agency summary with JTWC pressure or wind without explicit attribution.
- Discrete quadrant sectors approximate wind extent; they are not continuous wind fields. Missing quadrants/time intervals can omit exposure; interpolation and asymmetric shapes need sensitivity tests.
- ERA5's resolution cannot resolve all inner-core features or reproduce peak one-minute sustained winds. The arrows are equal-length display vectors showing direction, not magnitude.
- IMERG satellite estimates can have retrieval bias; rolling 24-hour maxima depend on time window, nodata rules and geographic mask. Regional rainfall is not necessarily all caused by Haiyan.
- Population counts estimate residential location, not actual movement, building vulnerability, evacuation or observed impacts. Native cell-centre assignment and coarse rainfall overlay introduce boundary uncertainty. The archived configuration confirms the 34/50/64 kt union and the unconstrained WorldPop 2013 product.
- Event-level wind/rain overlap does not imply hazards were simultaneous. Storm surge, flooding, landslides and infrastructure were not assessed in the reported results. Do not infer them from rainfall alone.
- Decorative cyclone and ocean imagery and conceptual structure diagram are AI-assisted illustrations, not observed satellite imagery or quantitative weather fields.
- The original source and archived result tables are included. Three original algorithm tests passed on review; full historical reruns still require the raw source snapshots and local ArcGIS environment.

## Proposed extensions (not completed)
1. Extend the already computed 34/50/64 kt scenarios with time interpolation and missing-radii sensitivity; compare native-cell and fractional-area allocation.
2. Compare IMERG with station observations where available and test alternative rainfall windows/thresholds (50, 100, 150 mm/24h).
3. Compare ERA5 winds and pressure with JTWC estimates, document spatial averaging and test alternative reanalysis resolution.
4. Examine genuinely simultaneous wind/rain exposure using aligned hourly/half-hourly time steps rather than event unions.
5. Add coastal storm-surge modelling only with appropriate bathymetry, elevation, boundary conditions and validated hydrodynamic data. No flood or surge claims from current maps.
6. Extend the interactive explorer with time controls, provenance, uncertainty and explicit hazard thresholds; compare additional historical cyclones with consistent methods.
