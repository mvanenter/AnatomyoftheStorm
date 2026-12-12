"""Render the A2 research poster proof and time-stepped storm GIF."""
import json

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from raster_runtime import rasterio
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.font_manager import fontManager
from matplotlib.patches import Circle, Wedge
from PIL import Image
from rasterio.plot import plotting_extent

from common import DATA, EXPORTS, RESULTS, ROOT

NAVY, CREAM, CYAN, CORAL, GOLD = "#061821", "#F4E8D2", "#45E6EB", "#FF806B", "#E7AC61"
COLORS = {34: CYAN, 50: GOLD, 64: CORAL}
FONTS = {item.name for item in fontManager.ttflist}
HEADING = "Libre Baskerville" if "Libre Baskerville" in FONTS else "Georgia"
BODY = "Source Sans 3" if "Source Sans 3" in FONTS else "DejaVu Sans"
plt.rcParams.update({"font.family":BODY, "axes.labelcolor":CREAM, "xtick.color":CREAM,
                     "ytick.color":CREAM, "text.color":CREAM, "axes.edgecolor":"#36535e",
                     "axes.facecolor":"#0c2834", "figure.facecolor":NAVY, "pdf.fonttype":42})


def maps(ax, countries, bounds):
    countries.plot(ax=ax, color="#294552", edgecolor="#64828b", linewidth=.55, aspect=None)
    ax.set(xlim=bounds[0:2], ylim=bounds[2:4], aspect="equal")
    ax.tick_params(labelsize=8, length=0)
    ax.grid(color="#54727f", alpha=.3, linewidth=.6)


def show_footprints(ax, wind):
    for k, color in COLORS.items():
        selection = wind[wind.wind_kt.eq(k)]
        if len(selection):
            selection.plot(ax=ax, color=color, edgecolor=color, alpha=.34, linewidth=1.1, aspect=None)


def timeline(ax, fixes):
    dates = pd.to_datetime(fixes.utc, utc=True)
    ax.plot(dates, fixes.wind_kt, color=CYAN, lw=2.2)
    flags = fixes.ri_24h.astype("boolean").fillna(False)
    ax.scatter(dates[flags], fixes.wind_kt[flags], color=GOLD, s=15, zorder=3)
    right = ax.twinx()
    right.plot(dates, fixes.pressure_hpa, color=CORAL, lw=1.6)
    ax.set_ylabel("JTWC wind (kt)",color=CYAN,fontsize=10)
    right.set_ylabel("Pressure (hPa)",color=CORAL,fontsize=10)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d Nov"))
    ax.tick_params(labelsize=9)
    right.tick_params(labelsize=9)
    ax.grid(alpha=.2)


def structure(ax):
    ax.set_axis_off()
    ax.set(xlim=(-1.65,1.65), ylim=(-1.03,1.03), aspect="equal")
    for radius, width, color in [(0.85,.12,CYAN),(.58,.12,GOLD),(.30,.10,CORAL)]:
        ax.add_patch(Wedge((0,0),radius,15,330,width=width,color=color,alpha=.84))
    ax.add_patch(Circle((0,0),.12,facecolor=CREAM,edgecolor="none"))
    for label, start, end in [("Eye",(-1.22,-.62),(-.11,-.05)),
                              ("Eyewall",(.88,.10),(.29,.13)),
                              ("Rainbands",(.66,.72),(.49,.64))]:
        ax.annotate(label, xy=end, xytext=start, fontsize=13, color=CREAM,
                    arrowprops={"arrowstyle":"-","color":CREAM})


def raster_panel(ax, path, vmax=None, alpha=.8):
    with rasterio.open(path) as ds:
        arr = ds.read(1, masked=True, out_shape=(min(1200,ds.height),min(1600,ds.width)))
        extent = plotting_extent(ds)
    colors = LinearSegmentedColormap.from_list("storm", ["#183e56",CYAN,GOLD,CORAL])
    if vmax is None:
        vmax = float(np.percentile(arr.compressed(),98)) if arr.count() else 1
    return ax.imshow(arr,extent=extent,cmap=colors,vmin=0,vmax=max(vmax,1),alpha=alpha,zorder=2)


def run(animate=True):
    fixes = pd.read_csv(RESULTS / "track.csv")
    stats = json.loads((RESULTS / "track_summary.json").read_text())
    wind = gpd.read_file(DATA / "footprints.gpkg")
    countries = gpd.read_file(DATA / "countries.gpkg")
    fig = plt.figure(figsize=(594/25.4, 420/25.4))
    fig.text(.042,.953,"Anatomy of the Storm",fontfamily=HEADING,fontsize=55,va="top")
    fig.text(.045,.887,"SUPER TYPHOON HAIYAN  /  WESTERN NORTH PACIFIC  /  NOVEMBER 2013",
             color=CYAN,fontsize=15,fontweight="bold")

    def panel(l,b,w,h,title):
        fig.text(l,b+h+.012,title,fontsize=20,fontfamily=HEADING)
        return fig.add_axes([l,b,w,h])

    satellite = panel(.045,.505,.265,.335,"Aqua MODIS")
    with Image.open(ROOT / "Background/Haiyan_MODIS.jpg") as image:
        image.thumbnail((1800,1800))
        satellite.imshow(image)
    satellite.axis("off")
    fig.text(.045,.489,"7 NOV 2013, 04:25 UTC · NASA EARTH OBSERVATORY",color=CYAN,fontsize=9)
    ax = panel(.342,.552,.39,.288,"Best track and wind radii")
    maps(ax,countries,(104,166,2,27))
    show_footprints(ax,wind[wind.utc.eq(stats["peak_utc"])])
    ax.plot(fixes.lon,fixes.lat,color=CREAM,lw=1.4,marker=".",ms=3)
    peak = fixes[fixes.utc.eq(stats["peak_utc"])].iloc[0]
    ax.scatter(peak.lon,peak.lat,s=54,c=CORAL,edgecolor=NAVY,zorder=6)
    for i, (k,color) in enumerate(COLORS.items()):
        fig.text(.348+i*.093,.532,f"{k} kt sector",color=color,fontsize=12)
    fig.text(.348,.512,"Modelled footprint at first peak · line connects JTWC fixes",fontsize=10)
    ax = panel(.764,.554,.185,.286,"Storm structure")
    structure(ax)
    fig.text(.764,.542,"Conceptual diagram · plan view, schematic",fontsize=10)
    ax = panel(.065,.267,.405,.168,"Intensity from the JTWC best track")
    timeline(ax,fixes)
    fig.text(.065,.239,"Gold dots mark ≥30 kt increase over an exact 24 hours.",color=GOLD,fontsize=11)

    fig.text(.521,.445,"Potential exposure and rainfall",fontsize=20,fontfamily=HEADING)
    exp = DATA / "potential_exposed_wind.tif"
    if exp.is_file():
        ax = fig.add_axes([.52,.224,.196,.201])
        maps(ax,countries,(116,127,5,20))
        image = raster_panel(ax,exp)
        fig.colorbar(image,ax=ax,fraction=.04,label="Estimated people / cell")
        table = pd.read_csv(RESULTS / "exposure.csv").set_index("scenario")
        count = round(table.loc["any_wind_threshold","estimated_people"])
        compound = RESULTS / "exposure_with_rain.csv"
        fig.text(.52,.204,f"{count/1e6:.2f} million in the union of wind scenarios",fontsize=11)
        if compound.is_file():
            both = pd.read_csv(compound).set_index("scenario").loc["any_wind_and_rain","estimated_people"]
            fig.text(.52,.186,f"{both/1e6:.2f} million also in the ≥100 mm/24 h scenario",fontsize=11,color=GOLD)
    else:
        fig.text(.52,.333,"WorldPop exposure pending.",fontsize=13)
    rain = DATA / "rain_max24.tif"
    era = DATA / "era5_speed.tif"
    for i, (path, label, unit) in enumerate([(rain,"IMERG max 24 h","mm"),(era,"ERA5 10 m wind","m/s")]):
        y = .337-i*.117
        if path.is_file():
            ax=fig.add_axes([.745,y,.19,.089])
            maps(ax,countries,(108,148,0,26))
            image=raster_panel(ax,path)
            if path == era:
                vectors = gpd.read_file(DATA / "era5_vectors.gpkg")
                vectors.plot(ax=ax, color=CREAM, linewidth=.32, alpha=.8,
                             aspect=None, zorder=4)
            fig.colorbar(image,ax=ax,fraction=.04,label=unit)
            fig.text(.748,y-.015,label,fontsize=10)
        else:
            fig.text(.746,y+.046,label,fontsize=14,color=CREAM)
            fig.text(.746,y+.018,"Authenticated input pending",fontsize=11,color=GOLD)

    fig.text(.045,.150,f'{stats["peak_wind_kt"]:g} kt',fontsize=32,color=CYAN,fontfamily=HEADING)
    fig.text(.325,.150,f'{stats["minimum_pressure_hpa"]:g} hPa',fontsize=32,color=CORAL,fontfamily=HEADING)
    fig.text(.607,.150,f'+{stats["greatest_rise_24h_kt"]:g} kt / 24 h',fontsize=32,color=GOLD,fontfamily=HEADING)
    fig.text(.045,.120,"Peak JTWC 1-minute sustained wind",fontsize=13)
    fig.text(.325,.120,"Minimum JTWC central pressure",fontsize=13)
    fig.text(.607,.120,"Largest exact 24-hour strengthening",fontsize=13)
    fig.text(.045,.083,"Sources  NOAA NCEI IBTrACS v04r01 (JTWC) · NASA Aqua MODIS and IMERG Final V07 · Copernicus ERA5 · WorldPop 2013 · Natural Earth",fontsize=12)
    fig.text(.045,.056,"Limitations  Wind sectors approximate archived radii at discrete times. Missing sectors and intervals can omit exposure. Modelled resident exposure cannot establish impacts.",fontsize=12)
    fig.savefig(EXPORTS / "Anatomy_of_the_Storm_A2.pdf",dpi=300)
    fig.savefig(EXPORTS / "Anatomy_of_the_Storm_A2.png",dpi=300)
    plt.close(fig)

    fig = plt.figure(figsize=(7,2.35))
    timeline(fig.add_axes([.12,.23,.75,.71]),fixes)
    fig.savefig(EXPORTS / "intensity.png",dpi=220)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(4,2.35))
    structure(ax)
    fig.savefig(EXPORTS / "structure.png",dpi=220)
    plt.close(fig)

    if not animate:
        return
    frames = []
    for row in fixes.itertuples():
        fig, ax = plt.subplots(figsize=(8.4,4.5),dpi=95)
        maps(ax,countries,(102,166,1,27))
        ax.plot(fixes.lon,fixes.lat,color="#92a9ad",lw=1.2,ls="--")
        show_footprints(ax,wind[wind.utc.eq(row.utc)])
        ax.scatter(row.lon,row.lat,s=75,c=CORAL,edgecolor=NAVY,zorder=6)
        ax.set_title(f"Haiyan · {row.utc.replace('T',' ').replace('Z',' UTC')} · {row.wind_kt:g} kt",
                     color=CREAM,fontsize=16)
        for index,(k,color) in enumerate(COLORS.items()):
            fig.text(.18+.225*index,.041,f"{k} kt sector",color=color,fontsize=10)
        fig.canvas.draw()
        frames.append(Image.fromarray(np.asarray(fig.canvas.buffer_rgba()).copy()).convert("P",palette=Image.Palette.ADAPTIVE))
        plt.close(fig)
    durations = pd.Series(pd.to_datetime(fixes.utc,utc=True)).diff().dt.total_seconds().iloc[1:].tolist()
    frames[0].save(EXPORTS / "Haiyan_track.gif",save_all=True,append_images=frames[1:],
                   duration=[max(120,round(s/45)) for s in durations]+[800],loop=0,disposal=2)


if __name__ == "__main__":
    run()




