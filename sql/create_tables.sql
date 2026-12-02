PRAGMA foreign_keys = ON;
DROP VIEW IF EXISTS energy_weather_hourly_join;
DROP TABLE IF EXISTS energy_hourly;
DROP TABLE IF EXISTS open_meteo_weather_hourly;
CREATE TABLE energy_hourly (
    datetime TEXT PRIMARY KEY,
    temperature REAL NOT NULL,
    humidity REAL NOT NULL,
    wind_speed REAL NOT NULL,
    general_diffuse_flows REAL NOT NULL,
    diffuse_flows REAL NOT NULL,
    zone_1_consumption REAL NOT NULL,
    zone_2_consumption REAL NOT NULL,
    zone_3_consumption REAL NOT NULL
);
CREATE TABLE open_meteo_weather_hourly (
    datetime TEXT PRIMARY KEY,
    cloud_cover REAL,
    precipitation REAL,
    dew_point_2m REAL,
    surface_pressure REAL,
    shortwave_radiation REAL,
    direct_radiation REAL,
    diffuse_radiation REAL
);
