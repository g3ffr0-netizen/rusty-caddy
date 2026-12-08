"""Pure-Python course GPS mapping, 9-to-18 mirroring, and Open-Meteo elevation lookup."""
from __future__ import annotations

import json
import math
import urllib.request
from typing import Any

from caddy import rangefinder as RF
from caddy.models import Course, Hole

PIN_TYPES = ("tee", "front", "middle", "back")


def fetch_elevation_m(lat: float, lon: float, timeout: float = 5.0) -> float | None:
    """Fail-soft elevation lookup in metres above sea level via Open-Meteo DEM."""
    if not (math.isfinite(lat) and math.isfinite(lon)):
        return None
    url = f"https://api.open-meteo.com/v1/elevation?latitude={lat:.6f}&longitude={lon:.6f}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "rusty-caddy/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        elevs = payload.get("elevation")
        if isinstance(elevs, list) and elevs and elevs[0] is not None:
            return round(float(elevs[0]), 1)
    except Exception:
        return None
    return None


def hole_green_targets(hole: Hole) -> RF.GreenTargets | None:
    """Build GreenTargets from a mapped Hole, or None if green middle GPS isn't set."""
    if not hole.has_green_gps:
        return None
    return RF.GreenTargets(
        middle_lat=float(hole.green_lat),
        middle_lon=float(hole.green_lon),
        front_lat=hole.front_lat,
        front_lon=hole.front_lon,
        back_lat=hole.back_lat,
        back_lon=hole.back_lon,
        green_elevation_m=hole.green_elev_m,
    )


def _twin_hole(course: Course, hole_num: int) -> Hole | None:
    twin = hole_num + 9 if hole_num <= 9 else hole_num - 9
    if 1 <= twin <= len(course.holes):
        return course.hole(twin)
    return None


def _apply_pin_to_hole(hole: Hole, pin_type: str, lat: float, lon: float, elev_m: float | None) -> None:
    lat_r = round(float(lat), 6)
    lon_r = round(float(lon), 6)
    elev_r = round(float(elev_m), 1) if elev_m is not None and math.isfinite(elev_m) else None

    if pin_type == "tee":
        hole.tee_lat = lat_r
        hole.tee_lon = lon_r
        if elev_r is not None:
            hole.tee_elev_m = elev_r
    elif pin_type == "front":
        hole.front_lat = lat_r
        hole.front_lon = lon_r
    elif pin_type == "middle":
        hole.green_lat = lat_r
        hole.green_lon = lon_r
        if elev_r is not None:
            hole.green_elev_m = elev_r
    elif pin_type == "back":
        hole.back_lat = lat_r
        hole.back_lon = lon_r

    if hole.tee_lat is not None and hole.tee_lon is not None and hole.green_lat is not None and hole.green_lon is not None:
        hole.bearing_deg = round(RF.bearing_deg(hole.tee_lat, hole.tee_lon, hole.green_lat, hole.green_lon), 1)
        if not hole.distance_m:
            hole.distance_m = int(round(RF.haversine_m(hole.tee_lat, hole.tee_lon, hole.green_lat, hole.green_lon)))


def record_pin(
    course: Course,
    hole_num: int,
    pin_type: str,
    lat: float,
    lon: float,
    elev_m: float | None = None,
    mirror_9_to_18: bool = True,
) -> Hole:
    """Save a mapped GPS pin onto the hole (and optionally mirror 9-hole twins 1-9 <-> 10-18)."""
    if pin_type not in PIN_TYPES:
        raise ValueError(f"pin_type must be one of {PIN_TYPES}, got {pin_type!r}")
    if not (-90.0 <= float(lat) <= 90.0 and -180.0 <= float(lon) <= 180.0):
        raise ValueError("Latitude/longitude out of range.")

    hole = course.hole(hole_num)
    _apply_pin_to_hole(hole, pin_type, lat, lon, elev_m)

    if mirror_9_to_18:
        twin = _twin_hole(course, hole_num)
        if twin is not None:
            _apply_pin_to_hole(twin, pin_type, lat, lon, elev_m)
    return hole


def clear_hole_pins(course: Course, hole_num: int, mirror_9_to_18: bool = True) -> None:
    """Clear all mapped GPS coordinates on a hole (and twin hole if mirrored)."""
    targets = [course.hole(hole_num)]
    if mirror_9_to_18:
        twin = _twin_hole(course, hole_num)
        if twin is not None:
            targets.append(twin)
    for h in targets:
        for fld in (
            "tee_lat",
            "tee_lon",
            "tee_elev_m",
            "front_lat",
            "front_lon",
            "green_lat",
            "green_lon",
            "green_elev_m",
            "back_lat",
            "back_lon",
        ):
            setattr(h, fld, None)


def mapping_progress(course: Course, nine_hole: bool = True) -> tuple[int, int]:
    """Return (mapped_greens_count, total_holes_to_map)."""
    holes = course.holes[:9] if nine_hole else course.holes
    return sum(1 for h in holes if h.has_green_gps), len(holes)


def hole_markers(hole: Hole, player_fix: RF.GPSFix | None = None) -> list[dict[str, Any]]:
    """Return Leaflet marker descriptors for the current hole + optional player fix."""
    markers: list[dict[str, Any]] = []
    specs = [
        ("tee", "Tee", "#2563EB", hole.tee_lat, hole.tee_lon),
        ("front", "Front", "#D97706", hole.front_lat, hole.front_lon),
        ("middle", "Green Mid", "#16A34A", hole.green_lat, hole.green_lon),
        ("back", "Back", "#DC2626", hole.back_lat, hole.back_lon),
    ]
    for kind, label, color, lat, lon in specs:
        if lat is not None and lon is not None:
            markers.append({"kind": kind, "label": f"H{hole.number} {label}", "color": color, "lat": lat, "lon": lon})
    if player_fix is not None:
        markers.append(
            {"kind": "player", "label": "You (GPS)", "color": "#06B6D4", "lat": player_fix.lat, "lon": player_fix.lon}
        )
    return markers
