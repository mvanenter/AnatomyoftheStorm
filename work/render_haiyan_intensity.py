from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "Exports"
STEM = "Haiyan_JTWC_Intensity"
CORAL, CYAN, CREAM, GREY = "#FF806B", "#45E6EB", "#F4E8D2", "#718A91"
matplotlib.rcParams.update({"font.family": "Arial", "svg.fonttype": "none"})

fixes = pd.read_csv(ROOT / "Results/track.csv", parse_dates=["utc"]).sort_values("utc")
assert fixes.utc.is_unique and set(fixes.USA_AGENCY) == {"jtwc_wp"}
wind = fixes.loc[fixes.wind_kt.eq(fixes.wind_kt.max())].iloc[0]
pressure = fixes.loc[fixes.pressure_hpa.eq(fixes.pressure_hpa.min())]
first_low = pressure.iloc[0]
fig = plt.figure(figsize=(135/25.4, 76/25.4), dpi=600)
ax = fig.add_axes([.095, .205, .81, .545])
right = ax.twinx()

fig.text(.095, .94, "Haiyan intensity", fontsize=13, color=CREAM, weight="bold", va="top")
fig.text(.095, .855, "JTWC best track  /  2–11 November 2013", fontsize=7, color=CREAM, va="top")
fig.text(.127, .787, "Central pressure (hPa)", color=CREAM, fontsize=7.4, weight="bold", va="bottom")
fig.text(.874, .787, "One-minute sustained wind (kt)", color=CREAM, fontsize=7.4,
         ha="right", weight="bold", va="bottom")

for start, stop, shade in [(.095, .117, CORAL), (.883, .905, CYAN)]:
    fig.add_artist(plt.Line2D([start, stop], [.805, .805], color=shade,
                             lw=1.5, transform=fig.transFigure))

for panel in (ax, right):
    panel.patch.set_visible(False)
    panel.spines[:].set_visible(False)
    panel.tick_params(axis="both", colors=CREAM, labelsize=6.6, length=0, pad=4)

ax.set_xlim(pd.Timestamp("2013-11-02T00:00Z"), pd.Timestamp("2013-11-11T16:00Z"))
ax.set_ylim(880, 1030)
ax.set_yticks([900, 925, 950, 975, 1000, 1025])
right.set_ylim(0, 200)
right.set_yticks([0, 40, 80, 120, 160, 200])
ax.set_xticks(pd.date_range("2013-11-02", "2013-11-10", freq="2D", tz="UTC"))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b", tz="UTC"))
ax.set_xlabel("Observation time (UTC)", color=CREAM, fontsize=7.6, labelpad=6)
ax.grid(axis="both", color=GREY, alpha=.35, linewidth=.52)
ax.set_axisbelow(True)

for panel, field, shade in [(ax, "pressure_hpa", CORAL), (right, "wind_kt", CYAN)]:
    panel.plot(fixes.utc, fixes[field], color=shade, lw=1.2, marker="o",
               ms=1.9, markeredgewidth=0, gid=field, zorder=3)

for record in pressure.itertuples():
    ax.plot(record.utc, record.pressure_hpa, "o", ms=4, mfc=CORAL,
            mec=CREAM, mew=.55, zorder=5)
right.plot(wind.utc, wind.wind_kt, "o", ms=4, mfc=CYAN, mec=CREAM, mew=.55, zorder=5)
arrow = dict(arrowstyle="-", lw=.65, shrinkA=3, shrinkB=4)
first_peak_time = wind.utc.strftime("%d %b, %H:%M").lstrip("0")
right.annotate(f"{wind.wind_kt:g} kt · first peak\n{first_peak_time} UTC", xy=(wind.utc, wind.wind_kt),
               xytext=(.66, .86), textcoords="axes fraction", color=CREAM,
               fontsize=6.7, va="bottom", ha="left", linespacing=1.18,
               arrowprops=dict(**arrow, color=CYAN), clip_on=False)
day = first_low.utc.strftime("%d %b").lstrip("0")
times = " & ".join(t.strftime("%H:%M") for t in pressure.utc)
ax.annotate(f"{first_low.pressure_hpa:g} hPa · minimum\n{day}, {times} UTC",
            xy=(pressure.iloc[-1].utc, first_low.pressure_hpa),
            xytext=(.67, .055), textcoords="axes fraction", color=CREAM,
            fontsize=6.7, va="bottom", ha="left", linespacing=1.18,
            arrowprops=dict(**arrow, color=CORAL), clip_on=False)

for ext in ["png", "svg"]:
    fig.savefig(EX / f"{STEM}.{ext}", transparent=True, dpi=600)
plt.close(fig)



