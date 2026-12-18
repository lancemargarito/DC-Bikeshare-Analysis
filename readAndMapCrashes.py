from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import osmnx as ox

CRASHES_CSV = Path("Crashes_in_DC.csv")
ROUTE_MAPS = Path("CaBi_Maps")
DC = "Washington, District of Columbia, USA"
YEARS = range(2015, 2024)

# DC's bounding box
LATITUDE_BOUND = (38.79, 38.996)
LONGITUDE_BOUND = (-77.12, -76.909)

BIKE_INJURIES = {
    "Fatal": "FATAL_BICYCLIST",
    "Major injury": "MAJORINJURIES_BICYCLIST",
    "Minor injury": "MINORINJURIES_BICYCLIST",
    "Unknown injury": "UNKNOWNINJURIES_BICYCLIST",
}

INJURY_COLUMNS = list(BIKE_INJURIES.values())

MAPPED_INJURY_COLUMNS = {
    "No reported injury": "#9aa0a6",
    "Unknown injury": "#b388ff",
    "Minor injury": "#39ff14",
    "Major injury": "#00e5ff",
    "Fatal": "#ff3df2",
}

SIZES = {"Fatal": 45, "Major injury": 30}
DEFAULT_SIZE = 14

COUNT_COLUMNS = INJURY_COLUMNS + ["TOTAL_BICYCLES"]
USECOLS = ["LATITUDE", "LONGITUDE", "FROMDATE", "REPORTDATE"] + COUNT_COLUMNS


def headerRowExists(path): # For header at top.
    with open(path, encoding="utf-8-sig") as file:
        first_line = file.readline()

    if first_line.startswith("X,Y"):
        return 0
    return 1

# Takes first match for a column (organized by most severe).
def crash_type(df):
    conditions = []
    for column in INJURY_COLUMNS:
        conditions.append(df[column] > 0)

    return np.select(conditions, list(BIKE_INJURIES), default="No reported injury")


def load_bike_crashes(path=CRASHES_CSV):
    df = pd.read_csv(path, skiprows=headerRowExists(path), encoding="utf-8-sig", usecols=USECOLS)

    for column in COUNT_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)

    # Keep crashes that involve a bicycle or an injured bicyclist
    df = df[df[COUNT_COLUMNS].sum(axis=1) > 0]

    for column in ["LATITUDE", "LONGITUDE"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    inside_lat = df.LATITUDE.between(*LATITUDE_BOUND)
    inside_lng = df.LONGITUDE.between(*LONGITUDE_BOUND)
    df = df[inside_lat & inside_lng]

    # FROMDATE is when the crash happened, REPORTDATE is when it was filed
    when = pd.to_datetime(df.FROMDATE.fillna(df.REPORTDATE), utc=True, errors="coerce")
    year = when.dt.tz_convert("America/New_York").dt.year

    df = df.assign(year=year, crash_type=crash_type(df))
    df = df.dropna(subset=["year"])
    df["year"] = df["year"].astype(int)
    df = df[df.year.isin(YEARS)]

    crashes_by_year = {}
    for year, group in df.groupby("year"):
        crashes_by_year[year] = group

    return crashes_by_year


def plot_crashes(ax, crashes):
    for kind, color in MAPPED_INJURY_COLUMNS.items():
        part = crashes[crashes.crash_type == kind]

        ax.scatter(part.LONGITUDE, part.LATITUDE, s=SIZES.get(kind, DEFAULT_SIZE),

        c=color, edgecolors="black", linewidths=0.3, alpha=0.9, zorder=3,
        label=f"{kind} ({len(part):,})")

    legend = ax.legend(loc="lower left", facecolor="black", edgecolor="#555555",
    labelcolor="white", fontsize=9, title="Bicyclist crashes", title_fontsize=10)

    legend.get_title().set_color("white")


def plot_year(year, crashes, edges=None):
    fig, ax = plt.subplots(figsize=(12, 12), facecolor="black")
    ax.set_facecolor("black")

    if edges is not None:
        edges.plot(ax=ax, color="#2b2b2b", linewidth=0.4)

    plot_crashes(ax, crashes)

    ax.set_aspect(1 / np.cos(np.radians(38.9)))

    ax.set_title(f"Bicyclist crashes in DC, {year} ({len(crashes):,} total)", color="white")
    ax.set_axis_off()

    fig.savefig(ROUTE_MAPS / f"crashes_{year}.png", dpi=300, facecolor="black", bbox_inches="tight")
    plt.close(fig)


def main():
    ROUTE_MAPS.mkdir(exist_ok=True)
    crashes = load_bike_crashes()

    for year, df in crashes.items():
        print(f"{year}: {len(df):,} bicyclist crashes")

    G = ox.graph_from_place(DC, network_type="bike")
    edges = ox.graph_to_gdfs(G, nodes=False)

    for year, df in crashes.items():
        plot_year(year, df, edges)


if __name__ == "__main__":
    main()
