"""Database seed script with Coimbatore-based DEMO transit data.

IMPORTANT:
All routes, stop coordinates, bus numbers, and initial positions in this file
are simulated DEMO data created for prototyping and testing this application.
They are NOT official Coimbatore bus routes or live transit schedules.

This script is idempotent: it is safe to run multiple times without creating
duplicate routes, stops, buses, or initial bus location records.
"""

import sys
from pathlib import Path

# Support running directly (`python app/database/seed.py`) or as a
# package module (`python -m app.database.seed`) from the backend/ directory.
try:
    from app.database.db import get_connection, init_db
except ImportError:
    BACKEND_DIR = Path(__file__).resolve().parents[2]
    if str(BACKEND_DIR) not in sys.path:
        sys.path.insert(0, str(BACKEND_DIR))
    from app.database.db import get_connection, init_db


# ----------------------------------------------------------------------------
# DEMO DATA DEFINITIONS (Coimbatore-area prototype data)
# ----------------------------------------------------------------------------
DEMO_ROUTES = [
    {
        "route_number": "DEMO-101",
        "route_name": "Demo: Gandhipuram - Peelamedu Corridor",
        "start_point": "Gandhipuram Demo Hub",
        "end_point": "SITRA Airport Demo Terminal",
        "status": "active",
        "stops": [
            {"stop_name": "Gandhipuram Demo Hub", "latitude": 11.0183, "longitude": 76.9689, "stop_order": 1},
            {"stop_name": "Lakshmi Mills Demo Stop", "latitude": 11.0132, "longitude": 76.9838, "stop_order": 2},
            {"stop_name": "Nava India Demo Stop", "latitude": 11.0176, "longitude": 76.9958, "stop_order": 3},
            {"stop_name": "Peelamedu Demo Stop", "latitude": 11.0247, "longitude": 77.0074, "stop_order": 4},
            {"stop_name": "Hopes College Demo Stop", "latitude": 11.0273, "longitude": 77.0185, "stop_order": 5},
            {"stop_name": "SITRA Airport Demo Terminal", "latitude": 11.0315, "longitude": 77.0320, "stop_order": 6},
        ],
    },
    {
        "route_number": "DEMO-102",
        "route_name": "Demo: Ukkadam - Saravanampatti Corridor",
        "start_point": "Ukkadam Demo Stand",
        "end_point": "Saravanampatti Demo Park",
        "status": "active",
        "stops": [
            {"stop_name": "Ukkadam Demo Stand", "latitude": 10.9905, "longitude": 76.9612, "stop_order": 1},
            {"stop_name": "Town Hall Demo Stop", "latitude": 10.9968, "longitude": 76.9602, "stop_order": 2},
            {"stop_name": "RS Puram Demo Stop", "latitude": 11.0094, "longitude": 76.9510, "stop_order": 3},
            {"stop_name": "Gandhipuram Cross Demo Stop", "latitude": 11.0183, "longitude": 76.9689, "stop_order": 4},
            {"stop_name": "Ganapathy Demo Stop", "latitude": 11.0410, "longitude": 76.9825, "stop_order": 5},
            {"stop_name": "Saravanampatti Demo Park", "latitude": 11.0760, "longitude": 77.0005, "stop_order": 6},
        ],
    },
    {
        "route_number": "DEMO-103",
        "route_name": "Demo: Singanallur - Vadavalli Corridor",
        "start_point": "Singanallur Demo Stand",
        "end_point": "Vadavalli Demo Terminal",
        "status": "active",
        "stops": [
            {"stop_name": "Singanallur Demo Stand", "latitude": 10.9998, "longitude": 77.0245, "stop_order": 1},
            {"stop_name": "Ramanathapuram Demo Stop", "latitude": 11.0008, "longitude": 76.9950, "stop_order": 2},
            {"stop_name": "Sungam Demo Stop", "latitude": 10.9985, "longitude": 76.9742, "stop_order": 3},
            {"stop_name": "Coimbatore Junction Demo Stop", "latitude": 10.9975, "longitude": 76.9665, "stop_order": 4},
            {"stop_name": "Lawley Road Demo Stop", "latitude": 11.0135, "longitude": 76.9390, "stop_order": 5},
            {"stop_name": "Vadavalli Demo Terminal", "latitude": 11.0245, "longitude": 76.9010, "stop_order": 6},
        ],
    },
]

DEMO_BUSES = [
    {
        "bus_number": "DEMO-CBE-01",
        "route_number": "DEMO-101",
        "capacity": 45,
        "avg_speed_kmh": 28.0,
        "status": "active",
        "initial_stop_order": 1,
        "next_stop_order": 2,
        "direction": 1,
        "speed_kmh": 28.0,
    },
    {
        "bus_number": "DEMO-CBE-02",
        "route_number": "DEMO-101",
        "capacity": 45,
        "avg_speed_kmh": 26.0,
        "status": "active",
        "initial_stop_order": 5,
        "next_stop_order": 4,
        "direction": -1,
        "speed_kmh": 26.0,
    },
    {
        "bus_number": "DEMO-CBE-03",
        "route_number": "DEMO-102",
        "capacity": 50,
        "avg_speed_kmh": 30.0,
        "status": "active",
        "initial_stop_order": 2,
        "next_stop_order": 3,
        "direction": 1,
        "speed_kmh": 30.0,
    },
    {
        "bus_number": "DEMO-CBE-04",
        "route_number": "DEMO-102",
        "capacity": 40,
        "avg_speed_kmh": 25.0,
        "status": "active",
        "initial_stop_order": 5,
        "next_stop_order": 4,
        "direction": -1,
        "speed_kmh": 25.0,
    },
    {
        "bus_number": "DEMO-CBE-05",
        "route_number": "DEMO-103",
        "capacity": 45,
        "avg_speed_kmh": 27.0,
        "status": "active",
        "initial_stop_order": 2,
        "next_stop_order": 3,
        "direction": 1,
        "speed_kmh": 27.0,
    },
    {
        # Unassigned spare bus to demonstrate nullable Buses.route_id
        "bus_number": "DEMO-CBE-06",
        "route_number": None,
        "capacity": 40,
        "avg_speed_kmh": 30.0,
        "status": "stopped",
        "initial_stop_order": None,
        "next_stop_order": None,
        "direction": 1,
        "speed_kmh": 0.0,
    },
]


def seed_database(db_path: str | Path | None = None) -> dict[str, int]:
    """Ensure tables exist and insert Coimbatore demo data idempotently.

    Returns a summary dictionary showing how many new records were inserted
    during this run (0 for every table if the demo data already existed).
    """
    # Step 1: Make sure all tables and indexes exist before inserting rows.
    init_db(db_path)

    inserted = {"routes": 0, "stops": 0, "buses": 0, "bus_locations": 0}
    conn = get_connection(db_path)

    try:
        # Maps used to look up inserted/existing IDs for foreign keys:
        #   route_ids["DEMO-101"] -> route id
        #   stop_lookup[("DEMO-101", 1)] -> {"id": ..., "latitude": ..., "longitude": ...}
        route_ids: dict[str, int] = {}
        stop_lookup: dict[tuple[str, int], dict[str, float | int]] = {}

        # Step 2: Insert demo routes and their ordered stops.
        for route in DEMO_ROUTES:
            existing_route = conn.execute(
                "SELECT id FROM routes WHERE route_number = ?",
                (route["route_number"],),
            ).fetchone()

            if existing_route:
                route_id = existing_route["id"]
            else:
                cursor = conn.execute(
                    """
                    INSERT INTO routes (route_number, route_name, start_point, end_point, status)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        route["route_number"],
                        route["route_name"],
                        route["start_point"],
                        route["end_point"],
                        route["status"],
                    ),
                )
                route_id = cursor.lastrowid
                inserted["routes"] += 1

            route_ids[route["route_number"]] = route_id

            for stop in route["stops"]:
                existing_stop = conn.execute(
                    """
                    SELECT id, latitude, longitude
                    FROM stops
                    WHERE route_id = ? AND stop_order = ?
                    """,
                    (route_id, stop["stop_order"]),
                ).fetchone()

                if existing_stop:
                    stop_id = existing_stop["id"]
                    stop_lat = existing_stop["latitude"]
                    stop_lon = existing_stop["longitude"]
                else:
                    cursor = conn.execute(
                        """
                        INSERT INTO stops (route_id, stop_name, latitude, longitude, stop_order)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (
                            route_id,
                            stop["stop_name"],
                            stop["latitude"],
                            stop["longitude"],
                            stop["stop_order"],
                        ),
                    )
                    stop_id = cursor.lastrowid
                    stop_lat = stop["latitude"]
                    stop_lon = stop["longitude"]
                    inserted["stops"] += 1

                stop_lookup[(route["route_number"], stop["stop_order"])] = {
                    "id": stop_id,
                    "latitude": stop_lat,
                    "longitude": stop_lon,
                }

        # Step 3: Insert demo buses and initial simulated GPS locations.
        for bus in DEMO_BUSES:
            route_number = bus["route_number"]
            assigned_route_id = route_ids[route_number] if route_number is not None else None

            existing_bus = conn.execute(
                "SELECT id FROM buses WHERE bus_number = ?",
                (bus["bus_number"],),
            ).fetchone()

            if existing_bus:
                bus_id = existing_bus["id"]
            else:
                cursor = conn.execute(
                    """
                    INSERT INTO buses (bus_number, route_id, capacity, avg_speed_kmh, status)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        bus["bus_number"],
                        assigned_route_id,
                        bus["capacity"],
                        bus["avg_speed_kmh"],
                        bus["status"],
                    ),
                )
                bus_id = cursor.lastrowid
                inserted["buses"] += 1

            # Skip creating an initial GPS point for unassigned buses or buses
            # that already have at least one location record in bus_locations.
            if route_number is None or bus["initial_stop_order"] is None:
                continue

            existing_location_count = conn.execute(
                "SELECT COUNT(*) AS total FROM bus_locations WHERE bus_id = ?",
                (bus_id,),
            ).fetchone()["total"]

            if existing_location_count == 0:
                start_stop = stop_lookup[(route_number, bus["initial_stop_order"])]
                next_stop_order = bus["next_stop_order"]
                next_stop_id = (
                    stop_lookup[(route_number, next_stop_order)]["id"]
                    if next_stop_order is not None
                    else None
                )

                conn.execute(
                    """
                    INSERT INTO bus_locations (
                        bus_id,
                        latitude,
                        longitude,
                        speed_kmh,
                        current_stop_order,
                        next_stop_id,
                        direction
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        bus_id,
                        start_stop["latitude"],
                        start_stop["longitude"],
                        bus["speed_kmh"],
                        bus["initial_stop_order"],
                        next_stop_id,
                        bus["direction"],
                    ),
                )
                inserted["bus_locations"] += 1

        # Commit all changes together as one atomic transaction.
        conn.commit()
    except Exception:
        # Roll back everything if any error occurs so the DB stays consistent.
        conn.rollback()
        raise
    finally:
        conn.close()

    return inserted


if __name__ == "__main__":
    summary = seed_database()
    print("Demo seed complete. Newly inserted records:", summary)
