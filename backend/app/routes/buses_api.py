"""REST API endpoints for viewing and filtering fleet buses."""

from flask import Blueprint, jsonify, request
from app.database.db import get_connection
from app.routes.routes_api import _escape_like

# Create a Blueprint for all /api/buses endpoints
buses_bp = Blueprint("buses", __name__, url_prefix="/api/buses")

# Allowed bus status values matching the CHECK constraint in schema.sql
VALID_BUS_STATUSES = ("active", "stopped", "maintenance")

BUS_SELECT_QUERY = """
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
"""


@buses_bp.route("", methods=["GET"])
def get_buses():
    """Return all buses, with optional 'status', 'route_id', and 'search' filters.

    Query parameters:
        status:   Filter by 'active', 'stopped', or 'maintenance'. Invalid values return HTTP 400.
        route_id: Filter by a positive integer route ID. Invalid values return HTTP 400.
        search:   Case-insensitive substring match against bus_number.
    """
    status_filter = request.args.get("status", "").strip().lower()
    route_id_raw = request.args.get("route_id", "").strip()
    search_term = request.args.get("search", "").strip()

    if status_filter and status_filter not in VALID_BUS_STATUSES:
        return jsonify(
            {
                "status": "error",
                "message": "Invalid status value. Allowed values are 'active', 'stopped', or 'maintenance'.",
            }
        ), 400

    route_id_filter: int | None = None
    if route_id_raw:
        try:
            route_id_filter = int(route_id_raw)
        except ValueError:
            route_id_filter = None

        if route_id_filter is None or route_id_filter <= 0:
            return jsonify(
                {
                    "status": "error",
                    "message": "Invalid route_id value. It must be a positive integer.",
                }
            ), 400

    conditions: list[str] = []
    params: list[str | int] = []

    if status_filter:
        conditions.append("b.status = ?")
        params.append(status_filter)

    if route_id_filter is not None:
        conditions.append("b.route_id = ?")
        params.append(route_id_filter)

    if search_term:
        pattern = f"%{_escape_like(search_term.lower())}%"
        conditions.append("LOWER(b.bus_number) LIKE ? ESCAPE '\\'")
        params.append(pattern)

    query = BUS_SELECT_QUERY
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY b.id ASC"

    conn = get_connection()
    try:
        rows = conn.execute(query, params).fetchall()
        buses = [dict(row) for row in rows]
    finally:
        conn.close()

    return jsonify(
        {
            "status": "success",
            "count": len(buses),
            "buses": buses,
        }
    ), 200


@buses_bp.route("/<int:bus_id>", methods=["GET"])
def get_bus_by_id(bus_id: int):
    """Return details for a single bus by its ID (including unassigned buses)."""
    conn = get_connection()
    try:
        row = conn.execute(
            BUS_SELECT_QUERY + " WHERE b.id = ?",
            (bus_id,),
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        return jsonify(
            {
                "status": "error",
                "message": "Bus not found",
            }
        ), 404

    return jsonify(
        {
            "status": "success",
            "bus": dict(row),
        }
    ), 200
