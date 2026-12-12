"""Pure-Python Tour Mental Coach Engine: Think Box / Play Box, 10-Sec Flush & Routine Commitment."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


THINK_BOX_STEPS: List[str] = [
    "1. Check wind, lie & real carry distance.",
    "2. Pick ONE tiny target (never 'don't go left').",
    "3. Commit 100% to one club & swing shape.",
]

PLAY_BOX_STEPS: List[str] = [
    "1. Set grip — rotate & realign dead square.",
    "2. Lock dominant eye 1\" ahead (irons) / back of ball (driver).",
    "3. Zero swing thoughts — Turn -> Drop -> Post.",
]

FLUSH_PROMPTS: List[str] = [
    "The next golf ball has zero memory of your last shot.",
    "10 seconds up — park the double, stick to your routine on the next tee.",
    "Don't bring a bogey onto a fresh tee box. Fresh breath, tiny target.",
    "Commit 100% or step away and reset. Zero half-hearted swings.",
    "Bad swings happen when you skip the Play Box. Back to your checklist.",
    "Drop your shoulders on the exhale — let leverage and gravity swing it.",
]


@dataclass(frozen=True)
class RoutineSummary:
    tracked_holes: int
    committed_holes: int
    skipped_holes: int
    pct: float
    current_streak: int
    grade: str


def summarize_commitment(records: Dict[int, bool]) -> RoutineSummary:
    """Summarize per-hole pre-shot routine adherence across logged holes."""
    if not records:
        return RoutineSummary(
            tracked_holes=0,
            committed_holes=0,
            skipped_holes=0,
            pct=0.0,
            current_streak=0,
            grade="Start Tracking",
        )

    ordered_holes = sorted(records.keys())
    committed = sum(1 for h in ordered_holes if records[h])
    tracked = len(ordered_holes)
    skipped = tracked - committed
    pct = round((committed / tracked) * 100.0, 1)

    streak = 0
    for h in reversed(ordered_holes):
        if records[h]:
            streak += 1
        else:
            break

    if pct >= 90.0:
        grade = "Tour Locked (90%+)"
    elif pct >= 75.0:
        grade = "Solid (75–89%)"
    else:
        grade = "Refocus (<75%)"

    return RoutineSummary(
        tracked_holes=tracked,
        committed_holes=committed,
        skipped_holes=skipped,
        pct=pct,
        current_streak=streak,
        grade=grade,
    )
