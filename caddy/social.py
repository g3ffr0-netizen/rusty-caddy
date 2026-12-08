"""Aussie social golf novelty games, Cut Level presets, and 1-click clubhouse presentation tally."""
from __future__ import annotations

import hashlib
import random
from typing import Any

from caddy import formats as G
from caddy import handicap as H
from caddy import settlement as S
from caddy.models import Course, N_HOLES, Round

# ---------------------------------------------------------------------------
# Beer-Count "Cut Level" UI Profiles
# ---------------------------------------------------------------------------
CUT_LEVELS: list[dict[str, Any]] = [
    {
        "level": 0,
        "label": "☕ 0 Beers — Organiser",
        "short": "☕ 0 Beers",
        "prompt": "Full controls unlocked: course setup, live weather, caddy, stats, games & 19th-hole tally.",
        "btn_rem": 3.35,
        "font_rem": 1.05,
        "score_rem": 1.75,
    },
    {
        "level": 1,
        "label": "🍺 2 Beers — Easy Social",
        "short": "🍺 2 Beers",
        "prompt": "Keep it simple: tap + for Par, tap any Long Drive / NTP winner, hit Next Hole.",
        "btn_rem": 3.65,
        "font_rem": 1.15,
        "score_rem": 1.95,
    },
    {
        "level": 2,
        "label": "🍺🍺 6 Beers — Half-Cut",
        "short": "🍺🍺 6 Beers",
        "prompt": "BIG BUTTONS ON. Tap + or − for your score. Tap NEXT HOLE.",
        "btn_rem": 4.25,
        "font_rem": 1.35,
        "score_rem": 2.25,
    },
    {
        "level": 3,
        "label": "🍺🍺🍺 10+ Beers — Full Pisshead",
        "short": "🍺🍺🍺 Full Send",
        "prompt": "TAP SCORE. WALK. NEXT HOLE.",
        "btn_rem": 5.00,
        "font_rem": 1.60,
        "score_rem": 2.70,
    },
]


def cut_profile(level: int) -> dict[str, Any]:
    idx = max(0, min(len(CUT_LEVELS) - 1, int(level)))
    return CUT_LEVELS[idx]


# ---------------------------------------------------------------------------
# Default Novelty Hole Selection
# ---------------------------------------------------------------------------
def default_ntp_holes(course: Course) -> list[int]:
    """All Par 3 holes on the course (fallback: [3, 7, 12, 16])."""
    par3s = [h.number for h in course.holes if h.par == 3]
    return par3s or [3, 7, 12, 16]


def default_long_drive_holes(course: Course) -> list[int]:
    """Longest Par 4/5 on Front 9 and longest Par 4/5 on Back 9."""
    front = [h for h in course.holes if h.number <= 9 and h.par >= 4]
    back = [h for h in course.holes if h.number > 9 and h.par >= 4]
    picks: list[int] = []
    if front:
        picks.append(max(front, key=lambda h: (h.effective_distance_m, h.par)).number)
    if back:
        picks.append(max(back, key=lambda h: (h.effective_distance_m, h.par)).number)
    return picks or [5, 14]


def ensure_social_prizes(rnd: Round) -> dict[str, Any]:
    """Ensure round.social_prizes has all novelty containers initialized."""
    sp = rnd.social_prizes
    if "ntp_holes" not in sp:
        sp["ntp_holes"] = default_ntp_holes(rnd.course)
    if "ld_holes" not in sp:
        sp["ld_holes"] = default_long_drive_holes(rnd.course)
    sp.setdefault("ntps", {})        # {str(hole): {"player": str, "note": str}}
    sp.setdefault("long_drives", {}) # {str(hole): {"player": str, "note": str}}
    sp.setdefault("bbb", {})         # {str(hole): {"bingo": str, "bango": str, "bongo": str}}
    sp.setdefault("secret_nine", []) # list[int] of 9 hidden holes
    return sp


def set_ntp_winner(rnd: Round, hole: int, player: str, note: str = "") -> None:
    sp = ensure_social_prizes(rnd)
    key = str(int(hole))
    if not player:
        sp["ntps"].pop(key, None)
    else:
        sp["ntps"][key] = {"player": player, "note": note.strip()}


def set_long_drive_winner(rnd: Round, hole: int, player: str, note: str = "") -> None:
    sp = ensure_social_prizes(rnd)
    key = str(int(hole))
    if not player:
        sp["long_drives"].pop(key, None)
    else:
        sp["long_drives"][key] = {"player": player, "note": note.strip()}


def set_bbb_point(rnd: Round, hole: int, slot: str, player: str) -> None:
    """slot in ('bingo', 'bango', 'bongo')."""
    if slot not in ("bingo", "bango", "bongo"):
        raise ValueError(f"Invalid Bingo Bango Bongo slot: {slot}")
    sp = ensure_social_prizes(rnd)
    entry = sp["bbb"].setdefault(str(int(hole)), {})
    if not player:
        entry.pop(slot, None)
    else:
        entry[slot] = player


# ---------------------------------------------------------------------------
# Standings: Bingo Bango Bongo, Secret Nine, NAGA (Wooden Spoon)
# ---------------------------------------------------------------------------
def bbb_standings(rnd: Round) -> list[dict[str, Any]]:
    sp = ensure_social_prizes(rnd)
    counts = {p.name: {"bingo": 0, "bango": 0, "bongo": 0} for p in rnd.players}
    for entry in sp["bbb"].values():
        for slot in ("bingo", "bango", "bongo"):
            who = entry.get(slot)
            if who in counts:
                counts[who][slot] += 1
    rows = []
    for name, c in counts.items():
        tot = c["bingo"] + c["bango"] + c["bongo"]
        rows.append({
            "Player": name,
            "Points": tot,
            "Bingo (1st on)": c["bingo"],
            "Bango (Closest)": c["bango"],
            "Bongo (1st in)": c["bongo"],
        })
    rows.sort(key=lambda r: (-r["Points"], r["Player"]))
    return rows


def draw_secret_nine(rnd: Round, seed: int | None = None) -> list[int]:
    """Randomly draw 9 hidden holes (4–5 front, 4–5 back) and save to the round."""
    sp = ensure_social_prizes(rnd)
    if seed is None:
        digest = hashlib.sha256(f"{rnd.round_id}:{len(sp['secret_nine'])}".encode()).hexdigest()
        rng = random.Random(int(digest[:8], 16))
    else:
        rng = random.Random(seed)
    front = rng.sample(range(1, 10), 4)
    back = rng.sample(range(10, N_HOLES + 1), 5)
    holes = sorted(front + back)
    sp["secret_nine"] = holes
    return holes


def secret_nine_standings(rnd: Round) -> tuple[list[int], list[dict[str, Any]]]:
    """Stableford points over the 9 secret holes only."""
    sp = ensure_social_prizes(rnd)
    holes = list(sp.get("secret_nine") or [])
    if len(holes) != 9:
        holes = draw_secret_nine(rnd)

    rows = []
    for p in rnd.players:
        pts = 0
        played = 0
        for h_num in holes:
            if not rnd.has_score(p.name, h_num):
                continue
            played += 1
            gross = rnd.gross(p.name, h_num)
            if gross is None:
                continue
            hole = rnd.course.hole(h_num)
            ph = H.playing_handicap(p.handicap, 1.0)
            recv = H.strokes_on_hole(ph, hole.stroke_index)
            pts += H.stableford_points(gross, hole.par, recv)
        rows.append({"Player": p.name, "Secret 9 Pts": pts, "Secret Holes Played": played})
    rows.sort(key=lambda r: (-r["Secret 9 Pts"], r["Player"]))
    return holes, rows


def naga_award(rnd: Round) -> dict[str, Any] | None:
    """Crown the NAGA / Bradman Trophy (lowest Stableford / highest gross among players with scores)."""
    candidates = []
    for p in rnd.players:
        gross_tot, played, pickups = rnd.total_gross(p.name)
        if played == 0:
            continue
        pts = 0
        for h_num in range(1, N_HOLES + 1):
            if not rnd.has_score(p.name, h_num):
                continue
            g = rnd.gross(p.name, h_num)
            if g is None:
                continue
            hole = rnd.course.hole(h_num)
            ph = H.playing_handicap(p.handicap, 1.0)
            recv = H.strokes_on_hole(ph, hole.stroke_index)
            pts += H.stableford_points(g, hole.par, recv)
        candidates.append({
            "player": p.name,
            "stableford_pts": pts,
            "gross": gross_tot,
            "played": played,
            "pickups": pickups,
        })
    if not candidates:
        return None
    # Lowest Stableford points wins the wooden spoon (tie-break: more pickups, higher gross)
    candidates.sort(key=lambda c: (c["stableford_pts"], -c["pickups"], -c["gross"], c["player"]))
    return candidates[0]


# ---------------------------------------------------------------------------
# 1-Click Clubhouse Presentation Sheet
# ---------------------------------------------------------------------------
def clubhouse_presentation_text(rnd: Round, fines_mode: str = "kitty") -> str:
    """Clean, ready-to-read clubhouse presentation & WhatsApp summary."""
    sp = ensure_social_prizes(rnd)
    lines = [
        f"🏆 CLUBHOUSE PRESENTATION — {rnd.course.name}",
        "=" * 48,
    ]

    # Main game winners (Stableford, Ambrose, Skins, etc.)
    for res in G.compute_all(rnd):
        if res.error or not res.standings:
            continue
        top = res.standings[0]
        top_name = top.get("Player") or top.get("Team") or top.get("Side") or "?"
        score_key = next((k for k in ("Points", "Net", "Skins", "Score") if k in top), None)
        score_str = f" ({top[score_key]} {score_key})" if score_key else ""
        lines.append(f"🥇 {res.title}: {top_name}{score_str}")
        if len(res.standings) > 1:
            second = res.standings[1]
            sec_name = second.get("Player") or second.get("Team") or second.get("Side") or "?"
            sec_str = f" ({second[score_key]} {score_key})" if score_key and score_key in second else ""
            lines.append(f"   🥈 Runner-Up: {sec_name}{sec_str}")

    # Longest Drives
    if sp["long_drives"]:
        lines.append("")
        lines.append("💥 LONGEST DRIVE:")
        for h_key in sorted(sp["long_drives"], key=int):
            entry = sp["long_drives"][h_key]
            note = f" ({entry['note']})" if entry.get("note") else ""
            lines.append(f"   • Hole {h_key}: {entry['player']}{note}")

    # Nearest the Pin
    if sp["ntps"]:
        lines.append("")
        lines.append("🎯 NEAREST THE PIN (NTP):")
        for h_key in sorted(sp["ntps"], key=int):
            entry = sp["ntps"][h_key]
            note = f" ({entry['note']})" if entry.get("note") else ""
            lines.append(f"   • Hole {h_key}: {entry['player']}{note}")

    # Bingo Bango Bongo
    bbb = bbb_standings(rnd)
    if bbb and bbb[0]["Points"] > 0:
        lines.append("")
        lines.append(f"🔔 BINGO BANGO BONGO: {bbb[0]['Player']} ({bbb[0]['Points']} pts)")

    # Secret Nine (only if scores exist)
    if sp.get("secret_nine"):
        holes, s9 = secret_nine_standings(rnd)
        if s9 and s9[0]["Secret Holes Played"] > 0:
            hole_list = ", ".join(str(h) for h in holes)
            lines.append("")
            lines.append(f"🎲 SECRET NINE ({hole_list}): {s9[0]['Player']} ({s9[0]['Secret 9 Pts']} pts)")

    # NAGA / Bradman
    naga = naga_award(rnd)
    if naga and len(rnd.players) >= 2:
        lines.append("")
        lines.append(
            f"🥄 NAGA / BRADMAN TROPHY: {naga['player']} "
            f"({naga['stableford_pts']} Stableford pts, {naga['gross']} gross)"
        )

    # Fines & 19th-Hole Settlement
    settlement = S.settle(rnd, fines_mode)
    if settlement.shouts or settlement.transfers:
        lines.append("")
        lines.append("🍻 19TH-HOLE BAR TAB & SETTLEMENT:")
        for sh in settlement.shouts:
            lines.append(f"   • SHOUT OWED: {sh['player']} ({sh['label']})")
        for t in settlement.transfers:
            lines.append(f"   • {t.payer} → {t.payee}: {S.money(t.cents)}")

    return "\n".join(lines)
