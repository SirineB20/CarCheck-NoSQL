CREATE KEYSPACE IF NOT EXISTS carcheck WITH replication = {'class':'SimpleStrategy','replication_factor':1};
USE carcheck;
CREATE TABLE IF NOT EXISTS vehicle_telemetry_by_car_day (
  car_id text,
  event_day date,
  event_time timestamp,
  log_id text,
  engine_rpm int,
  vehicle_speed_kmh double,
  engine_temp_c double,
  battery_voltage_v double,
  engine_load_pct double,
  throttle_pct double,
  diagnostic_code text,
  PRIMARY KEY ((car_id, event_day), event_time, log_id)
) WITH CLUSTERING ORDER BY (event_time DESC, log_id ASC);
