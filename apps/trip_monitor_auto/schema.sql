-- Team Standard: schema for trip_monitor_auto persistence

-- Schema for saved filters and trip alerts
CREATE SCHEMA IF NOT EXISTS trip_monitor AUTHORIZATION CURRENT_USER;

CREATE TABLE IF NOT EXISTS trip_monitor.saved_filters (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  criteria JSONB NOT NULL,
  owner TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS trip_monitor.trip_alerts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name TEXT NOT NULL,
  definition JSONB NOT NULL,
  severity TEXT NOT NULL DEFAULT 'warning',
  is_active BOOLEAN NOT NULL DEFAULT true,
  owner TEXT,
  created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_saved_filters_name ON trip_monitor.saved_filters (name);
CREATE INDEX IF NOT EXISTS idx_trip_alerts_name ON trip_monitor.trip_alerts (name);
