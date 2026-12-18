"""REST API endpoints for viewing and searching bus routes and their stops."""

from flask import Blueprint, jsonify, request
from app.database.db import get_connection

# Create a Blueprint for all /api/routes endpoints
routes_bp = Blueprint("routes", __name__, url_prefix="/api/routes")

# Allowed route status values matching the CHECK constraint in schema.sql
VALID_ROUTE_STATUSES = ("active", "inactive")


def _escape_like(value: str) -> str:
    """Escape SQL LIKE wildcard characters so user input is matched literally."""
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@routes_bp.route("", methods=["GET"])
def get_routes():
    """Return all bus routes, with optional 'search' and 'status' filters.

    Query parameters:
        search: Case-insensitive text matched against route number, route name,
                start/end points, and any stop name along the route.
        status: Filter by 'active' or 'inactive'. Invalid values return HTTP 400.
    """
    search_term = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "").strip().lower()

    if status_filter and status_filter not in VALID_ROUTE_STATUSES:
        return jsonify(
            {
                "status": "error",
                "message": "Invalid status value. Allowed values are 'active' or 'inactive'.",
            }
        ), 400

    # Build the SQL query safely using parameterized conditions (no string formatting of values)
    query = """
        SELECT
            r.id,
            r.route_number,
            r.route_name,
            r.start_point,
            r.end_point,
            r.status,
            r.created_at
        FROM routes r
    """
    conditions: list[str] = []
    params: list[str] = []

    if status_filter:
        conditions.append("r.status = ?")
        params.append(status_filter)

    if search_term:
        pattern = f"%{_escape_like(search_term.lower())}%"
        conditions.append(
            """
            (
                LOWER(r.route_number) LIKE ? ESCAPE '\\'
                OR LOWER(r.route_name) LIKE ? ESCAPE '\\'
                OR LOWER(r.start_point) LIKE ? ESCAPE '\\'
                OR LOWER(r.end_point) LIKE ? ESCAPE '\\'
                OR EXISTS (
                    SELECT 1
                    FROM stops s
                    WHERE s.route_id = r.id
                      AND LOWER(s.stop_name) LIKE ? ESCAPE '\\'
                )
            )
            """
        )
        params.extend([pattern, pattern, pattern, pattern, pattern])

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY r.id ASC"

    conn = get_connection()
    try:
        rows = conn.execute(query, params).fetchall()
        routes = [dict(row) for row in rows]
    finally:
        conn.close()

    return jsonify(
        {
            "status": "success",
            "count": len(routes),
            "routes": routes,
        }
    ), 200


@routes_bp.route("/<int:route_id>", methods=["GET"])
def get_route_by_id(route_id: int):
    """Return details for a single bus route by its ID."""
    conn = get_connection()
    try:
        row = conn.execute(
            """
            SELECT
                id,
                route_number,
                route_name,
                start_point,
                end_point,
                status,
                created_at
            FROM routes
            WHERE id = ?
            """,
            (route_id,),
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        return jsonify(
            {
                "status": "error",
                "message": "Route not found",
            }
        ), 404

    return jsonify(
        {
            "status": "success",
            "route": dict(row),
        }
    ), 200


@routes_bp.route("/<int:route_id>/stops", methods=["GET"])
def get_route_stops(route_id: int):
    """Return all bus stops for a specific route ordered by stop_order ASC."""
    conn = get_connection()
    try:
        route_row = conn.execute(
            "SELECT id, route_number, route_name FROM routes WHERE id = ?",
            (route_id,),
        ).fetchone()

        if route_row is None:
            return jsonify(
                {
                    "status": "error",
                    "message": "Route not found",
                }
            ), 404

        stop_rows = conn.execute(
            """
            SELECT
                id,
                route_id,
                stop_name,
                latitude,
                longitude,
                stop_order
            FROM stops
            WHERE route_id = ?
            ORDER BY stop_order ASC
            """,
            (route_id,),
        ).fetchall()
        stops = [dict(row) for row in stop_rows]
    finally:
        conn.close()

    return jsonify(
        {
            "status": "success",
            "route_id": route_row["id"],
            "route_number": route_row["route_number"],
            "count": len(stops),
            "stops": stops,
        }
    ), 200


@routes_bp.route("/<int:route_id>/buses", methods=["GET"])
def get_route_buses(route_id: int):
    """Return all buses assigned to a specific route ordered by bus ID."""
    conn = get_connection()
    try:
        route_row = conn.execute(
            "SELECT id, route_number, route_name FROM routes WHERE id = ?",
            (route_id,),
        ).fetchone()

        if route_row is None:
            return jsonify(
                {
                    "status": "error",
                    "message": "Route not found",
                }
            ), 404

        bus_rows = conn.execute(
            """
            SELECT
                b.id,
                b.bus_number,
                b.route_id,
                r.route_number,
                r.route_name,
                b.capacity,
                b.avg_speed_kmh,
                b.status,
                b.created_at
            FROM buses b
            LEFT JOIN routes r ON b.route_id = r.id
            WHERE b.route_id = ?
            ORDER BY b.id ASC
            """,
            (route_id,),
        ).fetchall()
        buses = [dict(row) for row in bus_rows]
    finally:
        conn.close()

    return jsonify(
        {
            "status": "success",
            "route_id": route_row["id"],
            "route_number": route_row["route_number"],
            "count": len(buses),
            "buses": buses,
        }
    ), 200
