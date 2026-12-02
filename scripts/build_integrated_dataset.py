#!/usr/bin/env python3
"""Aggregate original 10-minute energy observations and join hourly Open-Meteo data."""
import argparse
import csv
import sqlite3
from collections import defaultdict
from datetime import datetime
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
ENERGY_DEFAULT = PROJECT / "data/raw/Tetuan City power consumption.csv"
WEATHER_DEFAULT = PROJECT / "data/external/open_meteo_tetouan_hourly_2017.csv"
DB_DEFAULT = PROJECT / "data/processed/tetouan_energy_weather.sqlite"
OUT_DEFAULT = PROJECT / "data/processed/tetouan_energy_weather_hourly_2017.csv"
ENERGY_FIELDS = [
    ("Temperature", "temperature"), ("Humidity", "humidity"), ("Wind Speed", "wind_speed"),
    ("general diffuse flows", "general_diffuse_flows"), ("diffuse flows", "diffuse_flows"),
    ("Zone 1 Power Consumption", "zone_1_consumption"),
    ("Zone 2  Power Consumption", "zone_2_consumption"),
    ("Zone 3  Power Consumption", "zone_3_consumption"),
]
WEATHER_FIELDS = ["cloud_cover", "precipitation", "dew_point_2m", "surface_pressure",
                  "shortwave_radiation", "direct_radiation", "diffuse_radiation"]


def load_energy(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        records = list(csv.DictReader(f))
    raw, buckets = [], defaultdict(list)
    for row in records:
        # The source has naive month/day/year timestamps. No timezone conversion is inferred.
        t = datetime.strptime(row["DateTime"].strip(), "%m/%d/%Y %H:%M")
        values = [float(row[source]) for source, _ in ENERGY_FIELDS]
        raw.append((t.strftime("%Y-%m-%d %H:%M:%S"), *values))
        buckets[t.replace(minute=0).strftime("%Y-%m-%d %H:%M:%S")].append(values)
    hourly = [(t, *[sum(v[i] for v in rows) / len(rows) for i in range(8)])
              for t, rows in sorted(buckets.items())]
    return raw, hourly


def load_weather(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        expected = {"timestamp", *WEATHER_FIELDS}
        if set(reader.fieldnames or []) != expected:
            raise ValueError(f"Expected weather columns {sorted(expected)}, found {reader.fieldnames}")
        rows = []
        for r in reader:
            # Preserve API wall-clock timestamps exactly; do not shift or force-match.
            t = datetime.strptime(r["timestamp"], "%Y-%m-%dT%H:%M")
            rows.append((t.strftime("%Y-%m-%d %H:%M:%S"),
                         *[float(r[k]) if r[k] not in ("", None) else None for k in WEATHER_FIELDS]))
    return rows


def run(energy_path, weather_path, database, output):
    raw, energy = load_energy(energy_path)
    weather = load_weather(weather_path)
    database.parent.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    schema = PROJECT / "sql/create_tables.sql"
    join_sql = PROJECT / "sql/integrate_sources.sql"
    with sqlite3.connect(database) as db:
        db.executescript(schema.read_text(encoding="utf-8"))
        db.executemany("INSERT INTO energy_hourly VALUES (?,?,?,?,?,?,?,?,?)", energy)
        db.executemany("INSERT INTO open_meteo_weather_hourly VALUES (?,?,?,?,?,?,?,?)", weather)
        db.executescript(join_sql.read_text(encoding="utf-8"))
        names = [x[0] for x in db.execute("SELECT * FROM energy_weather_hourly_join LIMIT 0").description]
        joined = db.execute("SELECT * FROM energy_weather_hourly_join ORDER BY datetime").fetchall()
        count = lambda q: db.execute(q).fetchone()[0]
        report = {
            "original_energy_records": len(raw),
            "hourly_energy_records": count("SELECT COUNT(*) FROM energy_hourly"),
            "external_weather_records": count("SELECT COUNT(*) FROM open_meteo_weather_hourly"),
            "energy_duplicate_timestamps": count("SELECT COUNT(*) FROM (SELECT datetime FROM energy_hourly GROUP BY datetime HAVING COUNT(*)>1)"),
            "weather_duplicate_timestamps": count("SELECT COUNT(*) FROM (SELECT datetime FROM open_meteo_weather_hourly GROUP BY datetime HAVING COUNT(*)>1)"),
            "joined_records": len(joined),
            "energy_unmatched": count("SELECT COUNT(*) FROM energy_hourly e LEFT JOIN open_meteo_weather_hourly w USING(datetime) WHERE w.datetime IS NULL"),
            "weather_unmatched": count("SELECT COUNT(*) FROM open_meteo_weather_hourly w LEFT JOIN energy_hourly e USING(datetime) WHERE e.datetime IS NULL"),
            "joined_missing_cells": count("SELECT COUNT(*) FROM energy_weather_hourly_join WHERE " + " OR ".join(f'"{c}" IS NULL' for c in names)),
            "row_multiplication": len(joined) - count("SELECT COUNT(*) FROM energy_hourly"),
            "columns": len(names),
        }
        if report["original_energy_records"] != 52416 or report["hourly_energy_records"] != 8736:
            raise AssertionError(f"Unexpected energy row counts: {report}")
        if report["external_weather_records"] != 8736 or report["joined_records"] != 8736 or report["columns"] != 16:
            raise AssertionError(f"Expected 8,736 × 16 output: {report}")
        if any(report[k] for k in ["energy_duplicate_timestamps", "weather_duplicate_timestamps",
                                   "energy_unmatched", "weather_unmatched", "row_multiplication",
                                   "joined_missing_cells"]):
            raise AssertionError(f"Integration integrity check failed: {report}")
        with output.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(names)
            writer.writerows(joined)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--energy", type=Path, default=ENERGY_DEFAULT)
    parser.add_argument("--weather", type=Path, default=WEATHER_DEFAULT)
    parser.add_argument("--database", type=Path, default=DB_DEFAULT)
    parser.add_argument("--output", type=Path, default=OUT_DEFAULT)
    args = parser.parse_args()
    for p in [args.energy, args.weather]:
        if not p.exists():
            raise FileNotFoundError(p)
    report = run(args.energy, args.weather, args.database, args.output)
    print("Integration validation passed")
    for key, value in report.items():
        print(f"{key}: {value}")
    print(f"output: {args.output}")


if __name__ == "__main__":
    main()
