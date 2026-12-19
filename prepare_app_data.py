# prepare_app_data.py  (Final-term: notebook-er cleaned data -> app)
# Checkpoint 2 notebook stop naam clean kore dataset/processed/stops_clean.csv banay
# (jemon "Mirpur(10)" -> "Mirpur-10"). Ei script shei clean naam app-er data-te boshay,
# jate app ar data analysis ek-i data use kore.
#
# Chalano:  python prepare_app_data.py
# Admin-er lekha operator ar bus type thik thake, shudhu stop-er naam bodlay.

import csv
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))
CLEAN_STOPS = os.path.join(BASE, "dataset", "processed", "stops_clean.csv")
CLUSTERS = os.path.join(BASE, "dataset", "processed", "route_clusters.csv")
BUS_FILE = os.path.join(BASE, "data", "buses.json")
FEEDBACK_FILE = os.path.join(BASE, "data", "feedback.json")
HISTORY_FILE = os.path.join(BASE, "data", "history.json")


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main():
    # 1) clean CSV porchi: {route_code: [row, row, ...]} (stop_order onujayi)
    clean = {}
    with open(CLEAN_STOPS, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            clean.setdefault(row["route_code"], []).append(row)
    for code in clean:
        clean[code].sort(key=lambda r: int(r["stop_order"]))

    # 2) app-er route-e clean naam boshai, purono -> notun naam-er dictionary banai
    routes = read_json(BUS_FILE)
    renamed = {}   # {purono naam: notun naam}
    for route in routes:
        rows = clean.get(route["code"])
        if rows is None or len(rows) != len(route["stops"]):
            print("Skipped (not in cleaned data):", route["code"])
            continue
        for stop, row in zip(route["stops"], rows):
            if stop["name"] != row["stop_name_en"]:
                renamed[stop["name"]] = row["stop_name_en"]
                stop["name"] = row["stop_name_en"]
    # 2b) Checkpoint 3-er K-Means group protita route-e boshai
    groups = {}
    if os.path.exists(CLUSTERS):
        with open(CLUSTERS, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                groups[row["route_code"]] = row["cluster_key"]
    for route in routes:
        route["cluster"] = groups.get(route["code"], "")
    write_json(BUS_FILE, routes)

    # 3) feedback ar history-te-o purono naam thakle bodlai
    for path in (FEEDBACK_FILE, HISTORY_FILE):
        if not os.path.exists(path):
            continue
        items = read_json(path)
        for item in items:
            for key in ("from", "to"):
                if item.get(key) in renamed:
                    item[key] = renamed[item[key]]
        write_json(path, items)

    names = set()
    for route in routes:
        for stop in route["stops"]:
            names.add(stop["name"])
    print("Renamed stop names:", len(renamed))
    for old in sorted(renamed):
        print("  ", old, "->", renamed[old])
    print("Unique stops in app now:", len(names))
    print("Routes with a group (cluster):", len(groups))


if __name__ == "__main__":
    main()
