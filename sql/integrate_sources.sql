DROP VIEW IF EXISTS energy_weather_hourly_join;
CREATE VIEW energy_weather_hourly_join AS
SELECT e.datetime, e.temperature, e.humidity, e.wind_speed,
       e.general_diffuse_flows, e.diffuse_flows,
       e.zone_1_consumption, e.zone_2_consumption, e.zone_3_consumption,
       w.cloud_cover, w.precipitation, w.dew_point_2m, w.surface_pressure,
       w.shortwave_radiation, w.direct_radiation, w.diffuse_radiation
FROM energy_hourly AS e
LEFT JOIN open_meteo_weather_hourly AS w ON e.datetime = w.datetime;
