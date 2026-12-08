from __future__ import annotations

from caddy import social as SOC
from caddy.models import Course, Player, Round


def _sample_round() -> Round:
    r = Round(
        course=Course(),
        players=[Player("Rusty", 18.0), Player("Dazza", 24.0), Player("Shazza", 12.0)],
    )
    # Give everyone 18 holes of scores
    for h in range(1, 19):
        par = r.course.hole(h).par
        r.set_score("Shazza", h, par)       # ~36 pts
        r.set_score("Rusty", h, par + 1)    # ~36 pts
        r.set_score("Dazza", h, par + 3)    # lowest -> NAGA
    return r


def test_long_drive_and_ntp_roundtrip() -> None:
    r = _sample_round()
    SOC.set_long_drive_winner(r, 5, "Rusty", "265m bomb")
    SOC.set_ntp_winner(r, 3, "Shazza", "1.4m")

    restored = Round.from_dict(r.to_dict())
    sp = SOC.ensure_social_prizes(restored)
    assert sp["long_drives"]["5"]["player"] == "Rusty"
    assert sp["ntps"]["3"]["player"] == "Shazza"


def test_bingo_bango_bongo_and_secret_nine_and_naga() -> None:
    r = _sample_round()
    SOC.set_bbb_point(r, 1, "bingo", "Rusty")
    SOC.set_bbb_point(r, 1, "bango", "Rusty")
    SOC.set_bbb_point(r, 1, "bongo", "Shazza")

    bbb = SOC.bbb_standings(r)
    assert bbb[0]["Player"] == "Rusty" and bbb[0]["Points"] == 2

    holes, s9 = SOC.secret_nine_standings(r)
    assert len(holes) == 9 and len(set(holes)) == 9
    assert s9[0]["Secret Holes Played"] == 9

    naga = SOC.naga_award(r)
    assert naga is not None and naga["player"] == "Dazza"

    text = SOC.clubhouse_presentation_text(r)
    assert "LONGEST DRIVE" not in text  # none set yet
    SOC.set_long_drive_winner(r, 5, "Rusty")
    text2 = SOC.clubhouse_presentation_text(r)
    assert "LONGEST DRIVE" in text2
    assert "NAGA / BRADMAN TROPHY: Dazza" in text2
    assert "SECRET NINE" in text2
