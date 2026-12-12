"""Build the ArcGIS Pro 3.5 project from a local blank template using Basic tools."""
import argparse
import csv
import json
from datetime import datetime
from pathlib import Path

import arcpy

from common import CFG, DATA, EXPORTS, RESULTS, ROOT, WEB

NAVY = (6,24,33)
CREAM = (244,232,210)
CYAN = (69,230,235)
GOLD = (231,172,97)
CORAL = (255,128,107)


def rectangle(x,y,w,h):
    return arcpy.Polygon(arcpy.Array([arcpy.Point(a,b) for a,b in
                         [(x,y),(x,y+h),(x+w,y+h),(x+w,y),(x,y)]]))


def set_symbol(layer, color, outline=None, opacity=100):
    sym = layer.symbology
    symbol = sym.renderer.symbol
    symbol.color = {"RGB":[*color,opacity]}
    if outline is not None:
        symbol.outlineColor = {"RGB":[*outline,90]}
        symbol.outlineWidth = .6
    layer.symbology = sym


def dated(path):
    arcpy.management.AddField(path, "time_utc", "DATE")
    with arcpy.da.UpdateCursor(path, ["utc","time_utc"]) as cursor:
        for stamp, _ in cursor:
            cursor.updateRow((stamp,datetime.fromisoformat(stamp.replace("Z",""))))


def run(template, reuse=False):
    if not template.is_file():
        raise FileNotFoundError(f"ArcGIS Pro blank project template: {template}")
    arcpy.env.overwriteOutput = True
    gdb = DATA / "Haiyan.gdb"
    if not arcpy.Exists(str(gdb)):
        arcpy.management.CreateFileGDB(str(DATA),gdb.name)
    paths = {}
    for name, geometry in [("track","POINT"),("footprints","POLYGON"),("countries","POLYGON")]:
        output = str(gdb / name)
        if not reuse or not arcpy.Exists(output):
            arcpy.conversion.JSONToFeatures(str(WEB / f"{name}.geojson"),output,geometry)
            if name != "countries":
                dated(output)
        paths[name] = output

    route = str(gdb / "track_path")
    if not reuse or not arcpy.Exists(route):
        arcpy.management.PointsToLine(paths["track"],route,Sort_Field="time_utc")
    paths["track_path"] = route
    for package, feature in [("exposure_zones","wind_unions"),("era5_vectors","wind_vectors"),
                             ("compound_hazards","compound_hazards")]:
        source = DATA / f"{package}.gpkg"
        if source.exists():
            candidates = [child for child in arcpy.Describe(str(source)).children
                          if child.name.rsplit(".",1)[-1] == feature]
            if not candidates:
                raise RuntimeError(f"Feature class {feature} missing in {source.name}")
            target = str(gdb / feature)
            if not reuse or not arcpy.Exists(target):
                arcpy.management.CopyFeatures(candidates[0].catalogPath,target)
            paths[feature] = target
    for name in ["potential_exposed_wind", "potential_exposed_wind_or_rain",
                 "potential_exposed_wind_1km","rain_total","rain_max24","rain_valid_windows","era5_speed","era5_msl"]:
        raster = DATA / (name+".tif")
        if raster.is_file():
            target = str(gdb / name)
            if not reuse or not arcpy.Exists(target):
                arcpy.management.CopyRaster(str(raster),target)
            paths[name] = target

    project = arcpy.mp.ArcGISProject(str(template))
    sr = arcpy.SpatialReference(4326)
    summaries = json.loads((RESULTS / "track_summary.json").read_text())
    colors = {34:CYAN,50:GOLD,64:CORAL}

    def new_map(name, filled=True):
        m = project.createMap(name,"MAP")
        for layer in m.listLayers():
            m.removeLayer(layer)
        m.spatialReference = sr
        countries = m.addDataFromPath(paths["countries"])
        countries.name = "Natural Earth countries"
        set_symbol(countries,(56,79,87),(117,145,150), opacity=100 if filled else 0)
        return m

    def winds(m, peak=False):
        for speed in (34,50,64):
            layer = m.addDataFromPath(paths["footprints"])
            layer.name = f"{speed} kt modelled sectors"
            clause = f"wind_kt = {speed}"
            if peak:
                stamp = summaries["peak_utc"].replace("T"," ").replace("Z","")
                clause += f" AND time_utc = timestamp '{stamp}'"
            layer.definitionQuery = clause
            set_symbol(layer,colors[speed],colors[speed])
            layer.transparency = 58
            if not peak:
                layer.enableTime("time_utc")

    temporal = new_map("01 | Time-enabled best track")
    winds(temporal)
    points = temporal.addDataFromPath(paths["track"])
    points.enableTime("time_utc")
    set_symbol(points,CORAL)
    analysis = new_map("02 | Best track and peak sectors")
    winds(analysis,peak=True)
    set_symbol(analysis.addDataFromPath(route),CORAL)
    set_symbol(analysis.addDataFromPath(paths["track"]),GOLD)
    precip = new_map("03 | IMERG rainfall", filled=False)
    era = new_map("04 | ERA5 wind and pressure", filled=False)
    exposure = new_map("05 | Potential population exposure", filled=False)
    compound = new_map("06 | Spatial wind and rainfall overlap", filled=False)
    colors_raster = [(34,83,109),CYAN,GOLD,CORAL]
    raster_breaks = {"rain_max24":[25,100,200,500],
                     "era5_speed":[5,10,20,100],
                     "potential_exposed_wind_1km":[100,1000,5000,100000]}
    for m, names in [(precip,["rain_total","rain_max24"]),
                     (era,["era5_msl","era5_speed","wind_vectors"]),
                     (exposure,["potential_exposed_wind","potential_exposed_wind_or_rain",
                                "potential_exposed_wind_1km"]),
                     (compound,["compound_hazards"])]:
        for name in names:
            if name not in paths:
                continue
            layer = m.addDataFromPath(paths[name])
            if name in raster_breaks:
                symbology = layer.symbology
                symbology.updateColorizer("RasterClassifyColorizer")
                colorizer = symbology.colorizer
                colorizer.breakCount = 4
                colorizer.noDataColor = {"RGB":[0,0,0,0]}
                for class_break, limit, shade in zip(colorizer.classBreaks,raster_breaks[name],colors_raster):
                    class_break.upperBound = limit
                    class_break.label = f"at most {limit:g}"
                    class_break.color = {"RGB":[*shade,100]}
                layer.symbology = symbology
            elif name == "wind_vectors":
                set_symbol(layer,CREAM)
                layer.transparency = 58
            elif name == "compound_hazards":
                set_symbol(layer,GOLD,CORAL)
                layer.transparency = 45
            else:
                layer.visible = False

    layout = project.createLayout(594,420,"MILLIMETER","Anatomy of the Storm | A2")
    background = project.createGraphicElement(layout,rectangle(0,0,594,420),name="Navy background")
    bg = background.getDefinition("V3")
    bg.graphic.symbol.symbol.symbolLayers[-1].color.values = [*NAVY,100]
    background.setDefinition(bg)

    requested_fonts = Path.home() / "AppData/Local/Microsoft/Windows/Fonts"
    system_fonts = Path("C:/Windows/Fonts")
    font_files = [p.name.lower().replace(" ","") for folder in (requested_fonts,system_fonts)
                  if folder.is_dir() for p in folder.glob("*.*")]
    heading = "Libre Baskerville" if any("librebaskerville" in x for x in font_files) else "Georgia"
    body = "Source Sans 3" if any("sourcesans3" in x for x in font_files) else "Arial"

    def label(x,y,w,h,value,size,font=None,color=CREAM):
        r,g,b = color
        return project.createTextElement(layout,rectangle(x,y,w,h),"POLYGON",
                     f'<CLR red="{r}" green="{g}" blue="{b}">{value}</CLR>',
                     size,font or body,"Regular",name=value[:65])

    def picture(x,y,w,h,path,name):
        return project.createPictureElement(layout,rectangle(x,y,w,h),str(path),
                                            name,lock_aspect_ratio=True)

    def frame(x,y,w,h,m,title,bounds):
        label(x,y+h+2,w,11,title,16,heading)
        result = layout.createMapFrame(rectangle(x,y,w,h),m,title)
        result.camera.setExtent(arcpy.Extent(*bounds,spatial_reference=sr))
        return result

    label(24,363,550,52,"Anatomy of the Storm",54,heading)
    label(25,354,550,17,"SUPER TYPHOON HAIYAN  ·  NOVEMBER 2013",16,color=CYAN)
    picture(24,199,157,150,ROOT/"Background/Haiyan_MODIS.jpg","Genuine Aqua MODIS true colour")
    label(24,187,157,12,"NASA Aqua MODIS · 7 Nov 2013, 04:25 UTC",10)
    frame(194,223,242,111,analysis,"Best track and peak wind sectors",(104,2,167,28))
    for i,(speed,color) in enumerate(colors.items()):
        label(194+i*72,206,72,14,f"{speed} kt sector",13,color=color)
    picture(445,228,124,103,EXPORTS/"structure.png","Storm structure diagram")
    label(445,205,124,18,"Storm structure · schematic",14,heading)
    picture(24,85,251,100,EXPORTS/"intensity.png","JTWC intensity timeline")
    label(24,176,251,16,"JTWC intensity through time",16,heading)
    for x,map_obj,title,key in [(282,precip,"IMERG max 24 h","rain_max24"),
                                (381,era,"ERA5 10 m wind","era5_speed"),
                                (480,exposure,"Potential exposure","potential_exposed_wind_1km")]:
        frame(x,96,90,72,map_obj,title,(116,4,129,22))
        ranges = {"rain_max24":["0-25","25-100","100-200","200+","mm"],
                  "era5_speed":["0-5","5-10","10-20","20+","m/s"],
                  "potential_exposed_wind_1km":["0-100","100-1k","1k-5k","5k+","people / display cell"]}
        for idx,(entry,shade) in enumerate(zip(ranges[key][:4],colors_raster)):
            label(x+idx*21,81,22,12,entry,10,color=shade if idx else (118,166,189))
        label(x,73,90,9,ranges[key][-1],9)
    label(24,48,545,27,f'{summaries["peak_wind_kt"]:g} kt peak   ·   '
          f'{summaries["minimum_pressure_hpa"]:g} hPa minimum   ·   '
          f'+{summaries["greatest_rise_24h_kt"]:g} kt in 24 hours',24,heading,color=GOLD)
    risk = RESULTS / "exposure_with_rain.csv"
    if risk.is_file():
        with risk.open(encoding="utf-8",newline="") as stream:
            estimates = {row["scenario"]:float(row["estimated_people"]) for row in csv.DictReader(stream)}
        label(24,37,545,11,f'{estimates["any_wind_threshold"]/1e6:.2f} million in archived wind sectors | '
              f'{estimates["any_wind_and_rain"]/1e6:.2f} million also in the 100 mm / 24 h rainfall scenario',13,color=CYAN)
    label(24,26,545,13,"Sources  NOAA IBTrACS v04r01/JTWC · NASA MODIS and IMERG · Copernicus ERA5 · WorldPop 2013 · Natural Earth",11)
    label(24,14,545,13,"Discrete wind sectors approximate archived radii. Modelled population exposure cannot establish observed impacts.",11)
    project.defaultGeodatabase = str(gdb)
    staging = ROOT / "Anatomy of the Storm.build.aprx"
    project.saveACopy(str(staging))
    staging.replace(ROOT / "Anatomy of the Storm.aprx")
    layout.exportToPAGX(str(EXPORTS / "Anatomy_of_the_Storm.pagx"))
    layout.exportToPDF(str(EXPORTS / "Anatomy_of_the_Storm_ArcGIS.pdf"),resolution=300)
    layout.exportToPNG(str(EXPORTS / "Anatomy_of_the_Storm_ArcGIS.png"),resolution=300)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template",type=Path,default=Path(CFG["arcgis_template"]))
    run(parser.parse_args().template)




