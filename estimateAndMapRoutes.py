import capitalBikeshareData as trips_data
from readAndMapCrashes import load_bike_crashes, plot_crashes

from pathlib import Path
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import osmnx as ox
import pandas as pd
import shapely
from matplotlib.colors import LogNorm

MAPS = Path("CaBi_Maps")
CACHE = Path("cabi_cache")
PLACE = "Washington, District of Columbia, USA"
ENDS = ["start", "end"]
COORDS = ["start_lat", "start_lng", "end_lat", "end_lng"]
FIRST_YEAR_WITH_COORDS = 2020


def load_graph():
    CACHE.mkdir(exist_ok=True)
    path = CACHE / "dc_bike.graphml"

    if path.exists():
        return ox.load_graphml(path)

    G = ox.graph_from_place(PLACE, network_type="bike")
    ox.save_graphml(G, path)
    return G # saving node ids


def station_lookup(zip_files):
    parts = []

    for year in trips_data.YEARS:
        if year < FIRST_YEAR_WITH_COORDS:
            continue

        df = trips_data.load_year(year, zip_files)

        for end in ENDS:
            part = df[[f"{end}_station_id", f"{end}_station_name",
                       f"{end}_lat", f"{end}_lng"]]
            part.columns = ["id", "name", "lat", "lng"]
            parts.append(part.dropna(subset=["lat", "lng"]))

    stations = pd.concat(parts)

    lookup = {}
    for key in ["id", "name"]:
        lookup[key] = stations.groupby(key)[["lat", "lng"]].median()

    return lookup


def fill_coords(df, lookup):
    for end in ENDS:
        for key in ["id", "name"]:
            for coord in ["lat", "lng"]:
                found = df[f"{end}_station_{key}"].map(lookup[key][coord])
                column = f"{end}_{coord}"
                df[column] = df[column].fillna(found.astype(float))

    return df


def count_pairs(df, G, boundary):
    total = len(df)
    df = df.dropna(subset=COORDS)

    inside = np.ones(len(df), dtype=bool)

    for end in ENDS:
        lng = df[f"{end}_lng"].to_numpy(float)
        lat = df[f"{end}_lat"].to_numpy(float)
        inside &= shapely.contains_xy(boundary, lng, lat)

    df = df[inside]
    print(f"{len(df):,} / {total:,} trips") # cant find coords for some stations so i dont have a choice but to get ri dof them

    nodes = {}

    for end in ENDS:
        lng = df[f"{end}_lng"].to_numpy(float)
        lat = df[f"{end}_lat"].to_numpy(float)
        nodes[end] = ox.distance.nearest_nodes(G, lng, lat)

    pairs = pd.DataFrame(nodes)
    pairs = pairs[pairs["start"] != pairs["end"]]

    return pairs.value_counts().reset_index(name="trips")


def pairs_path(year):
    return CACHE / f"pairs_{year}.pkl"


def load_pairs_by_year(G, years):
    CACHE.mkdir(exist_ok=True)

    missing = []
    for year in years:
        if not pairs_path(year).exists():
            missing.append(year)

    if missing:
        boundary = ox.geocode_to_gdf(PLACE).geometry.iloc[0]
        zip_files = trips_data.find_zip_files()
        print("finding station coordinates")
        lookup = station_lookup(zip_files)

        for year in missing:
            print(f"matching {year} trips to the street network")
            df = fill_coords(trips_data.load_year(year, zip_files), lookup)
            count_pairs(df, G, boundary).to_pickle(pairs_path(year))

    pairs_by_year = {}
    for year in years:
        pairs_by_year[year] = pd.read_pickle(pairs_path(year))

    return pairs_by_year


def path_edges(path):
    edges = []
# one street regardless of direction
    for u, v in zip(path[:-1], path[1:]):
        edges.append((min(u, v), max(u, v)))

    return edges


def routes_for_pairs(pairs, G):
    for origin, group in pairs.groupby("start"):
        paths = nx.single_source_dijkstra_path(G, origin, weight="length")

        for destination, trips in zip(group["end"], group["trips"]):
            path = paths.get(destination)
            if path is not None:
                yield path_edges(path), trips


def count_edges(pairs, G):
    usage = {}

    for edges, trips in routes_for_pairs(pairs, G):
        for edge in edges:
            usage[edge] = usage.get(edge, 0) + trips

    return usage


def plot_year(year, usage, edges, vmax, crashes=None):
    trips = []

    for u, v, _ in edges.index:
        trips.append(usage.get((min(u, v), max(u, v)), 0))

    data = edges.assign(trips=trips).sort_values("trips")

    fig, ax = plt.subplots(figsize=(12, 12), facecolor="black")

    data[data.trips == 0].plot(ax=ax, color="black", linewidth=0.3)
    data[data.trips > 0].plot(ax=ax, column="trips", cmap="inferno", norm=LogNorm(vmin=1, vmax=vmax), linewidth=0.8)

    ax.set_title(f"Capital Bikeshare Estimated Routes, {year}", color="white")
    ax.set_axis_off()

    if crashes is not None:
        plot_crashes(ax, crashes)

    fig.savefig(MAPS / f"routes_{year}.png", dpi=300, facecolor="black", bbox_inches="tight")
    
    plt.close(fig)


def main():
    crashes = load_bike_crashes()
    MAPS.mkdir(exist_ok=True)

    G = load_graph()
    edges = ox.graph_to_gdfs(G, nodes=False)
    pairs_by_year = load_pairs_by_year(G, trips_data.YEARS)

    usage_by_year = {}
    for year, pairs in pairs_by_year.items():
        print(f"routing {year}")
        usage_by_year[year] = count_edges(pairs, G)

    # Same color scale
    vmax = 1
    for usage in usage_by_year.values():
        for trips in usage.values():
            vmax = max(vmax, trips)

    for year, usage in usage_by_year.items():
        plot_year(year, usage, edges, vmax, crashes.get(year))


if __name__ == "__main__":
    main()
