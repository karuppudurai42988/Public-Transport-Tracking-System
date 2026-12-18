-- ============================================================================
-- Public Transport Tracking System - SQLite Database Schema
-- ============================================================================
-- This file defines the 4 core tables, relationships, constraints, and index
-- used by our backend.
--
-- Note on SQLite data types:
--   INTEGER -> whole numbers (IDs, stop order, capacity, direction)
--   REAL    -> decimal numbers (GPS latitude/longitude, speed in km/h)
--   TEXT    -> strings and ISO-8601 timestamps
-- ============================================================================

-- Enforce foreign key constraints whenever this script runs.
PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- 1. ROUTES TABLE
-- Stores bus routes used for route search, map polylines, and bus assignment.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS routes (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    route_number TEXT    NOT NULL UNIQUE,
    route_name   TEXT    NOT NULL,
    start_point  TEXT    NOT NULL,
    end_point    TEXT    NOT NULL,
    status       TEXT    NOT NULL DEFAULT 'active'
                         CHECK (status IN ('active', 'inactive')),
    created_at   TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

-- ----------------------------------------------------------------------------
-- 2. STOPS TABLE
-- Stores ordered bus stops along each route with GPS coordinates.
-- - ON DELETE CASCADE: deleting a route automatically removes its stops.
-- - UNIQUE(route_id, stop_order): prevents duplicate stop positions on a route.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS stops (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    route_id   INTEGER NOT NULL,
    stop_name  TEXT    NOT NULL,
    latitude   REAL    NOT NULL,
    longitude  REAL    NOT NULL,
    stop_order INTEGER NOT NULL,
    FOREIGN KEY (route_id) REFERENCES routes(id) ON DELETE CASCADE,
    UNIQUE (route_id, stop_order)
);

-- ----------------------------------------------------------------------------
-- 3. BUSES TABLE
-- Stores fleet buses, their typical speed, and optional route assignment.
-- - route_id is nullable because a bus may temporarily be unassigned.
-- - ON DELETE SET NULL: deleting a route unassigns the bus instead of failing.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS buses (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    bus_number    TEXT    NOT NULL UNIQUE,
    route_id      INTEGER,
    capacity      INTEGER NOT NULL DEFAULT 40,
    avg_speed_kmh REAL    NOT NULL DEFAULT 30.0,
    status        TEXT    NOT NULL DEFAULT 'active'
                          CHECK (status IN ('active', 'stopped', 'maintenance')),
    created_at    TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    FOREIGN KEY (route_id) REFERENCES routes(id) ON DELETE SET NULL
);

-- ----------------------------------------------------------------------------
-- 4. BUS_LOCATIONS TABLE
-- Stores timestamped simulated GPS history (multiple rows per bus).
-- - direction: 1 = moving forward (stop 1 -> N), -1 = return trip (N -> 1).
-- - next_stop_id: immediate upcoming stop for direct ETA calculation.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bus_locations (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    bus_id             INTEGER NOT NULL,
    latitude           REAL    NOT NULL,
    longitude          REAL    NOT NULL,
    speed_kmh          REAL    NOT NULL DEFAULT 0.0,
    current_stop_order INTEGER NOT NULL DEFAULT 1,
    next_stop_id       INTEGER,
    direction          INTEGER NOT NULL DEFAULT 1
                               CHECK (direction IN (1, -1)),
    updated_at         TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    FOREIGN KEY (bus_id) REFERENCES buses(id) ON DELETE CASCADE,
    FOREIGN KEY (next_stop_id) REFERENCES stops(id) ON DELETE SET NULL
);

-- ----------------------------------------------------------------------------
-- INDEXES
-- Speeds up retrieving the latest GPS record and location history per bus.
-- ----------------------------------------------------------------------------
CREATE INDEX IF NOT EXISTS idx_bus_locations_bus_updated
    ON bus_locations (bus_id, updated_at);
