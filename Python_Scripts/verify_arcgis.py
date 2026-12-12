"""Reopen the generated APRX in ArcPy and verify layout links and temporal layers."""
import arcpy

from common import CFG, DATA, RESULTS, ROOT, write_json


def run():
    project = arcpy.mp.ArcGISProject(str(ROOT/"Anatomy of the Storm.aprx"))
    maps = project.listMaps()
    layout = project.listLayouts("Anatomy of the Storm*")[0]
    frames = layout.listElements("MAPFRAME_ELEMENT")
    broken = [f"{m.name} / {layer.name}" for m in maps for layer in m.listBrokenDataSources()]
    temporal = project.listMaps("01 |*")[0]
    timed = []
    for layer in temporal.listLayers():
        if layer.name in {"track","34 kt modelled sectors","50 kt modelled sectors","64 kt modelled sectors"}:
            assert layer.time.startTimeField.lower() == "time_utc"
            timed.append(layer.name)
    counts = {name:int(arcpy.management.GetCount(str(DATA/"Haiyan.gdb"/name))[0])
              for name in ("track","footprints","wind_vectors","compound_hazards")}
    assert counts["track"] == 37 and counts["footprints"] == 77
    assert counts["wind_vectors"] and counts["compound_hazards"] == 3
    assert len(timed) == 4 and len(frames) == 4 and len(maps) >= 6 and not broken
    assert layout.pageWidth == 594 and layout.pageHeight == 420
    write_json(RESULTS/"arcgis_validation.json",{
        "arcgis_version":arcpy.GetInstallInfo()["Version"],"licence":arcpy.ProductInfo(),
        "maps":[m.name for m in maps],"live_map_frames":[f.name for f in frames],
        "time_enabled_layers":timed,"feature_counts":counts,
        "page_mm":[layout.pageWidth,layout.pageHeight],"broken_layers":broken})


if __name__ == "__main__":
    run()

