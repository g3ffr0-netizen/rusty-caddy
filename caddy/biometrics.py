"""Pure-Python Swing Biometrics, Hand/Eye Dominance & Progressive Man-in-Black Motion Engine."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class DominanceProfile:
    swing_side: str
    dominant_hand: str
    dominant_eye: str
    archetype: str
    grip_cue: str
    eye_head_cue: str
    footwork_cue: str
    release_cue: str
    putting_cue: str
    recommended_start_level: int
    pro_summary: str


@dataclass(frozen=True)
class MotionLesson:
    lesson_id: str
    level: int
    level_label: str
    title: str
    feel_overlay: str
    key_motion: str
    pro_focus: str


@dataclass(frozen=True)
class FulcrumPoint:
    fulcrum_id: str
    title: str
    lever_role: str
    plain_cue: str


FULCRUM_POINTS: List[FulcrumPoint] = [
    FulcrumPoint(
        fulcrum_id="little_rock",
        title="Little Rock (Posted Lead Leg)",
        lever_role="Ground Anchor",
        plain_cue="Solid anchor on your lead heel at impact so the lever stops sliding and whips the clubhead.",
    ),
    FulcrumPoint(
        fulcrum_id="shoulder_hub",
        title="Fulcrum #1 (Lead Shoulder Hub)",
        lever_role="Main Pivot",
        plain_cue="Main top pivot pulling the lead arm smoothly down and round through the 45° slot.",
    ),
    FulcrumPoint(
        fulcrum_id="crowbar_hinge",
        title="Fulcrum #2 (Wrist Hinge / Crowbar)",
        lever_role="Speed Whip",
        plain_cue="Stays loaded through the vertical drop, then whips dead square automatically via centrifugal force.",
    ),
]


MAN_IN_BLACK_LESSONS: List[MotionLesson] = [
    MotionLesson(
        lesson_id="first_timer_brush",
        level=0,
        level_label="Level 0 · First-Timer",
        title="0. First-Timer: Brush & Go",
        feel_overlay="STAND ATHLETIC. BRUSH GRASS.",
        key_motion="Stand like catching a footy. Don't scoop — brush the grass at 60% speed.",
        pro_focus="Zero-jargon starter cue for total beginners & Ambrose days.",
    ),
    MotionLesson(
        lesson_id="grip_quiet",
        level=1,
        level_label="Level 1 · Foundations",
        title="1. Quiet Address Lock",
        feel_overlay="SET ONCE. ZERO FLIP.",
        key_motion="Set grip at address. Turn chest back. Pull straight back through.",
        pro_focus="Grip torque balance (strong lead + quiet trail stops face roll).",
    ),
    MotionLesson(
        lesson_id="chin_swivel",
        level=1,
        level_label="Level 1 · Foundations",
        title="2. The Eye & Chin Clear",
        feel_overlay="CLEAR CHIN. LOCK EYE.",
        key_motion="Tiny chin turn away before takeaway so lead shoulder clears freely.",
        pro_focus="Lead-eye tracking through backswing without short-turning.",
    ),
    MotionLesson(
        lesson_id="x_pattern",
        level=2,
        level_label="Level 2 · X-Force & Whip",
        title="3. The X-Pattern Load",
        feel_overlay="LOAD X. FIRE HEEL.",
        key_motion="Backswing: front-lead + back-trail. Downswing: fire back-lead heel.",
        pro_focus="Diagonal ground torque (X-trace) replacing passive upper-body lunges.",
    ),
    MotionLesson(
        lesson_id="fulcrum_whip",
        level=2,
        level_label="Level 2 · X-Force & Whip",
        title="4. Lead-Shoulder Whip",
        feel_overlay="PULL HUB. LET IT WHIP.",
        key_motion="Pull lead shoulder down and round; centrifugal force squares the club.",
        pro_focus="Zero-flip double-pendulum release & long post-impact extension.",
    ),
    MotionLesson(
        lesson_id="lead_leg_brake",
        level=3,
        level_label="Level 3 · Tour Post-Up",
        title="5. Lead-Leg Ground Brake",
        feel_overlay="PRESS HEEL. POST STRAIGHT.",
        key_motion="Land on lead heel, then snap lead knee straight through the strike.",
        pro_focus="Ground Reaction Force (GRF) vertical post converting coil into clubhead speed.",
    ),
]


def classify_dominance(
    swing_side: str = "Right",
    dominant_hand: str = "Left",
    dominant_eye: str = "Left",
) -> DominanceProfile:
    """Classify hand + eye dominance into minimal-word feel cues for player & pro."""
    s = swing_side.strip().title()
    h = dominant_hand.strip().title()
    e = dominant_eye.strip().title()
    if s not in ("Right", "Left"):
        raise ValueError(f"Unsupported swing_side: {swing_side!r}")
    if h not in ("Left", "Right", "Ambidextrous"):
        raise ValueError(f"Unsupported dominant_hand: {dominant_hand!r}")
    if e not in ("Left", "Right"):
        raise ValueError(f"Unsupported dominant_eye: {dominant_eye!r}")

    lead_side = "Left" if s == "Right" else "Right"
    trail_side = "Right" if s == "Right" else "Left"
    lead_hand_dom = (h == lead_side)
    lead_eye_dom = (e == lead_side)

    if lead_hand_dom:
        archetype = "Cross-Dominant Lead-Side"
        grip_cue = f"Strong {lead_side} + Weak {trail_side} — Zero Flip"
        release_cue = f"Pull {lead_side} Shoulder Hub — Let It Whip"
        start_lvl = 1
        hand_note = f"{lead_side}-hand strong puller swinging {s}-handed (Couples / Trevino match)."
    elif h == "Ambidextrous":
        archetype = "Ambidextrous Lead-Led"
        grip_cue = f"Slightly Strong {lead_side} + Neutral-Weak {trail_side}"
        release_cue = f"Lead-Side Pull — Quiet {trail_side} Guide"
        start_lvl = 1
        hand_note = f"Ambidextrous wiring swinging {s}-handed — anchor handle cleanly with lead hand."
    else:
        archetype = "Same-Side Trail-Dominant"
        grip_cue = f"Neutral {lead_side} + Relaxed {trail_side} Under"
        release_cue = f"Match {trail_side} Forearm Throw With Body Turn"
        start_lvl = 1
        hand_note = f"{trail_side}-hand dominant swinging {s}-handed — classic rotational release."

    if lead_eye_dom:
        eye_head_cue = "Subtle Chin Turn Back — Lock Lead Eye"
        putting_cue = f"Ball Directly Under {lead_side} Eye"
        eye_note = f"{lead_side}-eye dominant (Nicklaus / Tiger lead-eye view)."
    else:
        eye_head_cue = "Square Chin — Clear Trail Shoulder"
        putting_cue = f"Ball Under Inner {trail_side} Eye Line"
        eye_note = f"{trail_side}-eye dominant — open view on approach into impact."

    footwork_cue = f"X-Pattern: Front-{lead_side} / Back-{trail_side} -> Back-{lead_side} Heel"
    pro_summary = f"{hand_note} {eye_note}"

    return DominanceProfile(
        swing_side=s,
        dominant_hand=h,
        dominant_eye=e,
        archetype=archetype,
        grip_cue=grip_cue,
        eye_head_cue=eye_head_cue,
        footwork_cue=footwork_cue,
        release_cue=release_cue,
        putting_cue=putting_cue,
        recommended_start_level=start_lvl,
        pro_summary=pro_summary,
    )


def get_lessons_by_level(max_level: int = 3, include_beginner: bool = True) -> List[MotionLesson]:
    """Return lessons unlocked up to `max_level` (0, 1, 2, or 3)."""
    min_level = 0 if include_beginner else 1
    return [l for l in MAN_IN_BLACK_LESSONS if min_level <= l.level <= max_level]


def format_remote_lesson_card(
    student_name: str,
    pro_name: str,
    profile: DominanceProfile,
    selected_lessons: List[MotionLesson],
    club_used: str,
    notes: str,
) -> str:
    """Build a crisp, player-friendly Remote Coaching Card (minimal muscle jargon)."""
    student = student_name.strip() or "Player"
    pro = pro_name.strip() or "Club Pro"
    lesson_lines = "\n".join(
        f"- [{l.level_label}] {l.title}: **{l.feel_overlay}** — {l.key_motion}"
        for l in selected_lessons
    ) or "- [Level 1] Quiet Address Lock: **SET ONCE. ZERO FLIP.**"
    extra = notes.strip() or "Trust your grip at address and sweep smoothly through the bottom."

    return (
        f"REMOTE SWING BIOMETRICS CARD\n"
        f"========================================\n"
        f"Player: {student} | Coach: {pro}\n"
        f"Club Reviewed: {club_used.strip() or 'Driver / 7 Iron'}\n"
        f"Wiring: {profile.swing_side} Swing | {profile.dominant_hand} Hand Dom | {profile.dominant_eye} Eye Dom ({profile.archetype})\n\n"
        f"YOUR 4 NON-NEGOTIABLE SETUP & FEEL CUES:\n"
        f"1. Grip: {profile.grip_cue}\n"
        f"2. Eye & Head: {profile.eye_head_cue}\n"
        f"3. Footwork: {profile.footwork_cue}\n"
        f"4. Putting Alignment: {profile.putting_cue}\n\n"
        f"ASSIGNED MAN-IN-BLACK MOTIONS:\n"
        f"{lesson_lines}\n\n"
        f"COACH NOTE:\n"
        f"{extra}\n"
    )


def lesson_dict_list() -> List[Dict[str, object]]:
    """Serialize lessons safely for client-side HTML/JS studio."""
    return [
        {
            "id": l.lesson_id,
            "level": l.level,
            "level_label": l.level_label,
            "title": l.title,
            "feel": l.feel_overlay,
            "motion": l.key_motion,
            "pro_focus": l.pro_focus,
        }
        for l in MAN_IN_BLACK_LESSONS
    ]


def fulcrum_dict_list() -> List[Dict[str, str]]:
    """Serialize fulcrum points safely for the Man-in-Black visual studio."""
    return [
        {
            "id": fp.fulcrum_id,
            "title": fp.title,
            "role": fp.lever_role,
            "cue": fp.plain_cue,
        }
        for fp in FULCRUM_POINTS
    ]
