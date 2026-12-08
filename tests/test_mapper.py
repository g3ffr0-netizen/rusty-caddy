from __future__ import annotations

import json

from caddy import courses as CR
from caddy import mapper as MP
from caddy import rangefinder as RF
from caddy.models import Course, Hole


def test_hole_gps_roundtrip_and_legacy_compat() -> None:
    legacy = {"number": 1, "par": 4, "stroke_index": 5, "distance_m": 340}
    h_leg = Hole.from_dict(legacy)
    assert not h_leg.has_green_gps
    assert "green_lat" not in h_leg.to_dict()

    c = Course()
    MP.record_pin(c, 1, "tee", -33.292000, 151.237000, elev_m=285.0, mirror_9_to_18=False)
    MP.record_pin(c, 1, "middle", -33.289000, 151.237000, elev_m=292.0, mirror_9_to_18=False)
    raw = json.loads(CR.export_course_json(c))
    c2 = CR.load_course_dict(raw)
    h1 = c2.hole(1)
    assert h1.has_green_gps
    assert h1.tee_lat == -33.292
    assert h1.green_lat == -33.289
    assert h1.tee_elev_m == 285.0
    assert h1.green_elev_m == 292.0
    assert h1.bearing_deg is not None and (h1.bearing_deg < 2.0 or h1.bearing_deg > 358.0)


def test_record_pin_mirror_9_to_18_and_rangefinder_targets() -> None:
    c = Course()
    MP.record_pin(c, 2, "tee", -33.2925, 151.2375, elev_m=280.0, mirror_9_to_18=True)
    MP.record_pin(c, 2, "front", -33.2892, 151.2375, mirror_9_to_18=True)
    MP.record_pin(c, 2, "middle", -33.2890, 151.2375, elev_m=288.0, mirror_9_to_18=True)
    MP.record_pin(c, 2, "back", -33.2888, 151.2375, mirror_9_to_18=True)

    assert MP.mapping_progress(c, nine_hole=True) == (1, 9)
    assert MP.mapping_progress(c, nine_hole=False) == (2, 18)
    assert c.hole(11).green_lat == c.hole(2).green_lat
    assert c.hole(11).green_elev_m == 288.0

    targets = MP.hole_green_targets(c.hole(11))
    assert targets is not None
    player = RF.GPSFix(lat=-33.2903, lon=151.2375, accuracy_m=4.0, elevation_m=282.0)
    reading = RF.compute_rangefinder_reading(player, targets)
    assert reading.front_m < reading.middle_m < reading.back_m
    assert reading.elevation_delta_m == 6.0

    markers = MP.hole_markers(c.hole(2), player_fix=player)
    assert len(markers) == 5

    MP.clear_hole_pins(c, 2, mirror_9_to_18=True)
    assert not c.hole(2).has_green_gps
    assert not c.hole(11).has_green_gps
