import networkx as nx
import numpy as np
import osmnx as ox
import pandas as pd

import readAndMapCrashes as crash_data
import estimateAndMapRoutes as routes

# ACS five year estimates: 
POPULATION = {
    2015: 647_484, 2016: 659_009, 2017: 672_391, 2018: 684_498, 2019: 692_683,
    2020: 701_974, 2021: 683_154, 2022: 670_587, 2023: 672_079,
}

PER = 100_000
CRASH_BUFFER_M = 20  # a crash this close to the corridor line counts as on it



def corridor_path(G, start, end):
    start_node = ox.distance.nearest_nodes(G, start[1], start[0])
    end_node = ox.distance.nearest_nodes(G, end[1], end[0])
    return nx.shortest_path(G, start_node, end_node, weight="length")


def path_length(G, path):
    length = 0

    for u, v in zip(path[:-1], path[1:]):
        # Two nodes can be joined by more than one edge, so take the shortest
        shortest = float("inf")
        for data in G[u][v].values():
            shortest = min(shortest, data.get("length", 0))
        length += shortest

    return length


def trips_through(G, pairs, corridor_edges):
    total = 0

    for edges, trips in routes.routes_for_pairs(pairs, G):
        for edge in edges:
            if edge in corridor_edges:
                total += trips
                break  # count each trip only once

    return int(total)


def to_meters(lat, lng, lat0, lng0):
    x = (np.asarray(lng, float) - lng0) * np.cos(np.radians(lat0)) * 111_320
    y = (np.asarray(lat, float) - lat0) * 110_540
    return x, y


def distance_to_line(lat, lng, line_lat, line_lng):
    lat0 = float(np.mean(line_lat))
    lng0 = float(np.mean(line_lng))
    px, py = to_meters(lat, lng, lat0, lng0)
    lx, ly = to_meters(line_lat, line_lng, lat0, lng0)

    best = np.full(len(px), np.inf)

    for i in range(len(lx) - 1):
        ax, ay = lx[i], ly[i]
        dx = lx[i + 1] - ax
        dy = ly[i + 1] - ay
        length_squared = dx * dx + dy * dy

        if length_squared == 0:
            t = np.zeros(len(px))
        else:
            t = np.clip(((px - ax) * dx + (py - ay) * dy) / length_squared, 0, 1)

        distance = np.hypot(px - (ax + t * dx), py - (ay + t * dy))
        best = np.minimum(best, distance)

    return best


def crash_counts(crashes, line_lat, line_lng, buffer_m=CRASH_BUFFER_M):
    if crashes is None or len(crashes) == 0:
        return 0, 0

    distance = distance_to_line(crashes.LATITUDE, crashes.LONGITUDE, line_lat, line_lng)
    near = crashes[distance <= buffer_m]
    injuries = near[crash_data.INJURY_COLUMNS].sum(axis=1)

    return int(injuries.sum()), int((injuries > 0).sum())


def build_table(years, traffic, injuries, injured_crashes):
    rows = []

    for year in years:
        population = POPULATION[year]

        if traffic[year]:
            injury_rate = injuries[year] / traffic[year] * PER
        else:
            injury_rate = float("nan")

        rows.append({
            "year": year,
            "population": population,
            "trips": traffic[year],
            "trips_per_100k": traffic[year] / population * PER,
            "bike_injuries": injuries[year],
            "bike_injuries_per_100k": injury_rate,  # per 100k trips
            "injury_crashes": injured_crashes[year],
        })

    by_year = pd.DataFrame(rows).set_index("year")

    all_trips = by_year.trips.sum()
    all_injuries = by_year.bike_injuries.sum()
    resident_years = by_year.population.sum()  # gives an average annual rate

    if all_trips:
        injury_rate = float(all_injuries / all_trips * PER)
    else:
        injury_rate = float("nan")

    total = {
        "years": f"{years[0]}-{years[-1]}",
        "trips": int(all_trips),
        "trips_per_100k": float(all_trips / resident_years * PER),
        "bike_injuries": int(all_injuries),
        "bike_injuries_per_100k": injury_rate,
        "injury_crashes": int(by_year.injury_crashes.sum()),
    }

    return by_year, total


def corridor_stats(start, end, start_year, end_year):
    years = list(range(start_year, end_year + 1))

    for year in years:
        if year not in POPULATION:
            raise ValueError(f"No population figure for {year}; add it to POPULATION.")

    G = routes.load_graph()
    path = corridor_path(G, start, end)
    corridor_edges = set(routes.path_edges(path))

    line_lat = []
    line_lng = []
    for node in path:
        line_lat.append(G.nodes[node]["y"])
        line_lng.append(G.nodes[node]["x"])

    pairs_by_year = routes.load_pairs_by_year(G, years)
    crashes = crash_data.load_bike_crashes()

    traffic = {}
    injuries = {}
    injured_crashes = {}

    for year in years:
        print(f"{year}: routing trips through the corridor")
        traffic[year] = trips_through(G, pairs_by_year[year], corridor_edges)
        injuries[year], injured_crashes[year] = crash_counts(
            crashes.get(year), line_lat, line_lng)

    by_year, total = build_table(years, traffic, injuries, injured_crashes)

    return {
        "by_year": by_year,
        "total": total,
        "corridor_length_m": round(path_length(G, path)),
    }

# Latitudes and longitudes.
PROJECTS = {
    "15th St. DDOT Project": {
        "start": (38.89876761224541, -77.0336428861649),  # Pennsylvania Ave and 15th
        "end": (38.88436254649949, -77.0337452799426),  # Maine Ave and 15th
        "first_year": 2018,
        "last_year": 2023,
    },
    "Reno Road Lane": {
        "start": (38.93735475985173, -77.0663968283396),  # Porter and 34th NW
        "end": (38.94315348138387, -77.06928858914075),  # Reno Rd and Van Ness St NW
        "first_year": 2016,
        "last_year": 2023,
    },
    "Warder St. Lane": {
        "start": (38.92938640235005, -77.01958214484644),  # Warder and Irving St NW
        "end": (38.93701199805657, -77.02139494764549),  # Rock Creek Church Rd and Warder
        "first_year": 2019,
        "last_year": 2023,
    },
    "17th St. Lane": {
        "start": (38.90257958327421, -77.0385011618558),  # 17th and K St NW
        "end": (38.91558253343477, -77.03850614637368),  # 17th and T St NW
        "first_year": 2019,
        "last_year": 2023,
    },
    "Virginia Ave Lane": {
        "start": (38.900951300601136, -77.05721174728833),  # Rock Creek Pkwy and Virginia
        "end": (38.8925991323501, -77.04173736620804),  # 18th and Virginia Ave NW
        "first_year": 2019,
        "last_year": 2023,
    },
}


def main():
    for name, project in PROJECTS.items():
        result = corridor_stats(project["start"], project["end"],
                                project["first_year"], project["last_year"])
        print(name)
        print(result["total"])
        print(result["by_year"].round(1).to_string())
        print()


if __name__ == "__main__":
    main()
