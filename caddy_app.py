"""Social Golf Day: Streamlit UI with 3 clean modes. All logic lives in the tested `caddy` engine package."""
from __future__ import annotations

import copy
import html
import os
import time
from pathlib import Path

import streamlit as st

import gps_ui as GPS
import mental_coach_ui as MC
import swing_biometrics_ui as SB
from caddy import clubs as C
from caddy import courses as CR
from caddy import fines as F
from caddy import formats as G
from caddy import mapper as MP
from caddy import rangefinder as RF
from caddy import settlement as S
from caddy import social as SOC
from caddy import stats as ST
from caddy import weather as W
from caddy.models import (
    DEFAULT_SWING_CUE,
    N_HOLES,
    Course,
    Hole,
    Player,
    new_round,
    normalise_swing_cue,
)
from caddy.storage import Store

DATA_DIR = Path(os.environ.get("RUSTY_CADDY_DATA") or Path(__file__).with_name("data"))
USER_COURSES_DIR = DATA_DIR / "courses"

st.set_page_config(page_title="Social Golf Day", page_icon="⛳", layout="wide")

# Clean, modern, sunlight-readable clubhouse theme
CLUBHOUSE_CSS = """
<style>
  html, body, [data-testid="stAppViewContainer"] {
    background-color: #F7FAF8;
    color: #0F172A;
  }
  .block-container {
    padding-top: 1.0rem;
    padding-bottom: 3rem;
    max-width: 920px;
  }
  /* Crisp thumb-friendly tap targets */
  .stButton > button,
  .stLinkButton > a,
  .stDownloadButton > button {
    min-height: 3.45rem;
    font-size: 1.08rem;
    font-weight: 700;
    border-radius: 12px;
    border: 1.5px solid #CBD5E1;
    touch-action: manipulation;
    letter-spacing: 0.01em;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.06);
  }
  .stButton > button[kind="primary"] {
    background-color: #0F5132;
    border-color: #0A3622;
    color: #FFFFFF;
  }
  .stButton > button[kind="primary"]:hover {
    background-color: #0B3D26;
  }
  .stButton > button[kind="secondary"] {
    background-color: #FFFFFF;
    color: #0F172A;
    border-color: #CBD5E1;
  }
  .stButton > button[kind="secondary"]:hover {
    background-color: #EEF5F0;
  }
  .stButton > button:disabled {
    opacity: 0.42;
  }
  /* Top Mode Tabs */
  .stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 2px solid #D1DDD6;
    margin-bottom: 0.65rem;
  }
  .stTabs [data-baseweb="tab"] {
    min-height: 3.0rem;
    padding: 0.5rem 1.0rem;
    font-weight: 800;
    font-size: 1.0rem;
    color: #1E293B;
    background-color: #E8F0EB;
    border-radius: 10px 10px 0 0;
    border: 1px solid #D1DDD6;
  }
  .stTabs [aria-selected="true"] {
    background-color: #0F5132 !important;
    color: #FFFFFF !important;
    border-color: #0A3622 !important;
  }
  /* Hole Banner */
  .hole-banner {
    background: linear-gradient(135deg, #0F5132 0%, #0A3622 100%);
    color: #FFFFFF;
    border-radius: 14px;
    padding: 0.65rem 0.9rem;
    text-align: center;
    font-weight: 800;
    box-shadow: 0 2px 8px rgba(15, 81, 50, 0.18);
  }
  .hole-banner-title {
    font-size: 1.4rem;
    line-height: 1.15;
  }
  .hole-banner-sub {
    font-size: 0.95rem;
    color: #FDE047;
    font-weight: 700;
  }
  /* Score Readout Card */
  .score-box {
    background: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 12px;
    padding: 0.25rem 0.4rem;
    text-align: center;
    min-height: 3.45rem;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .score-num {
    font-size: 1.85rem;
    font-weight: 900;
    line-height: 1.05;
    color: #0F172A;
  }
  .score-sub {
    font-size: 0.78rem;
    font-weight: 700;
    color: #475569;
    text-transform: uppercase;
  }
  /* Pre-Shot Routine card in Pro Mode */
  .swing-cue-card {
    background: #0F5132;
    color: #FFFFFF;
    border-radius: 14px;
    padding: 1rem 1.25rem;
    margin-bottom: 0.75rem;
    text-align: center;
    box-shadow: 0 2px 8px rgba(15, 81, 50, 0.16);
  }
  .swing-cue-label {
    font-size: 0.8rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #FDE047;
    margin-bottom: 0.2rem;
  }
  .swing-cue-text {
    font-size: 1.75rem;
    font-weight: 900;
    line-height: 1.2;
    color: #FFFFFF;
  }
  /* Stats Grid */
  .stats-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
    gap: 8px;
    margin: 0.4rem 0 0.6rem 0;
  }
  .stat-tile {
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 12px;
    padding: 0.55rem 0.65rem;
    text-align: center;
  }
  .stat-tile.fines-tile {
    background: #FEF3C7;
    border-color: #D97706;
  }
  .stat-label {
    font-size: 0.75rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #475569;
  }
  .stat-val {
    font-size: 1.25rem;
    font-weight: 900;
    color: #0F172A;
    line-height: 1.2;
  }
  .stat-sub {
    font-size: 0.76rem;
    font-weight: 600;
    color: #64748B;
  }
  .wind-pill {
    background: #E0F2FE;
    border: 1.5px solid #0284C7;
    border-radius: 10px;
    padding: 0.55rem 0.85rem;
    color: #0C4A6E;
    font-weight: 700;
    margin-bottom: 0.6rem;
  }
  [data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 12px;
    padding: 0.65rem 0.85rem;
  }
  [data-testid="stMetricLabel"] {
    color: #475569 !important;
    font-weight: 700 !important;
  }
  [data-testid="stMetricValue"] {
    color: #0F172A !important;
    font-weight: 900 !important;
  }
</style>
"""
st.markdown(CLUBHOUSE_CSS, unsafe_allow_html=True)

store = Store(DATA_DIR)
ss = st.session_state
if "settings" not in ss:
    ss.settings = store.load_settings()
if "round" not in ss:
    ss.round = store.load_round() or new_round(ss.settings)
    store.save_round(ss.round)


def save_round() -> None:
    store.save_round(ss.round)


def save_settings() -> None:
    store.save_settings(ss.settings)


def ingest_gps_fix(comp_res) -> RF.GPSFix | None:
    """Capture a fresh phone GPS fix from a CCv2 component result into session_state."""
    fix_raw = getattr(comp_res, "fix", None) if comp_res is not None else None
    if isinstance(fix_raw, dict) and fix_raw.get("ts") and fix_raw["ts"] != ss.get("_last_gps_ts"):
        ss._last_gps_ts = fix_raw["ts"]
        lat_v = float(fix_raw["lat"])
        lon_v = float(fix_raw["lon"])
        acc_v = float(fix_raw.get("accuracy_m") or 10.0)
        elev_v = fix_raw.get("altitude_m")
        if elev_v is None:
            elev_v = MP.fetch_elevation_m(lat_v, lon_v)
        ss.live_gps_fix = RF.GPSFix(
            lat=lat_v,
            lon=lon_v,
            accuracy_m=acc_v,
            elevation_m=float(elev_v) if elev_v is not None else None,
        )
    return ss.get("live_gps_fix")


def apply_mapped_pin(payload: dict | None, hole_num: int, mirror: bool, ts_key: str) -> str | None:
    """Record a Walk-and-Tap or Satellite-Click pin once per unique trigger timestamp."""
    if not isinstance(payload, dict) or not payload.get("ts"):
        return None
    if payload["ts"] == ss.get(ts_key):
        return None
    ss[ts_key] = payload["ts"]
    pin_type = str(payload.get("pin_type") or "middle")
    lat_v = float(payload["lat"])
    lon_v = float(payload["lon"])
    elev_v = MP.fetch_elevation_m(lat_v, lon_v)
    if elev_v is None and payload.get("altitude_m") is not None:
        elev_v = float(payload["altitude_m"])

    MP.record_pin(cfg.course, hole_num, pin_type, lat_v, lon_v, elev_m=elev_v, mirror_9_to_18=mirror)
    MP.record_pin(rnd.course, hole_num, pin_type, lat_v, lon_v, elev_m=elev_v, mirror_9_to_18=mirror)
    save_settings()
    save_round()
    twin_note = f" (& twin H{hole_num + 9 if hole_num <= 9 else hole_num - 9})" if mirror else ""
    elev_note = f" @ {elev_v:.0f}m elev" if elev_v is not None else ""
    return f"Saved H{hole_num} {pin_type.upper()}{twin_note}: {lat_v:.5f}, {lon_v:.5f}{elev_note}"


rnd = ss.round
cfg = ss.settings
sp = SOC.ensure_social_prizes(rnd)

# Default to Level 1 (🍺 Easy) for a friendly, uncluttered social landing screen
if "cut_level" not in ss:
    ss.cut_level = 1

cut = SOC.cut_profile(ss.cut_level)
if cut["level"] >= 2:
    st.markdown(
        f"""
        <style>
          .stButton > button {{
            min-height: {cut['btn_rem']:.2f}rem !important;
            font-size: {cut['font_rem']:.2f}rem !important;
          }}
          .score-box {{
            min-height: {cut['btn_rem']:.2f}rem !important;
          }}
          .score-num {{
            font-size: {cut['score_rem']:.2f}rem !important;
          }}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------------ callbacks
def cb_adjust(name: str, delta: int, team: bool) -> None:
    ss.round.adjust_score(name, ss.round.current_hole, delta, team)
    save_round()


def cb_pickup(name: str, team: bool) -> None:
    ss.round.set_score(name, ss.round.current_hole, None, team)
    save_round()


def cb_clear(name: str, team: bool) -> None:
    ss.round.clear_score(name, ss.round.current_hole, team)
    save_round()


def cb_hole(delta: int) -> None:
    ss.round.go_to_hole(ss.round.current_hole + delta)
    save_round()


def cb_toggle_fir(name: str, value: bool) -> None:
    ss.round.toggle_fir(name, ss.round.current_hole, value)
    save_round()


def cb_toggle_gir(name: str, value: bool) -> None:
    ss.round.toggle_gir(name, ss.round.current_hole, value)
    save_round()


def cb_adjust_putts(name: str, delta: int) -> None:
    ss.round.adjust_putts(name, ss.round.current_hole, delta)
    save_round()


def cb_adjust_penalties(name: str, delta: int) -> None:
    ss.round.adjust_penalties(name, ss.round.current_hole, delta)
    save_round()


def cb_save_cue_inline(input_key: str) -> None:
    cue = normalise_swing_cue(ss.get(input_key))
    ss.settings.swing_cue = cue
    ss.round.swing_cue = cue
    save_settings()
    save_round()


def cb_wolf_pick(hole: int, key: str) -> None:
    val = ss[key]
    ss.round.wolf_picks[hole] = "" if val == "🐺 Lone Wolf" else val
    save_round()


def cb_finish() -> None:
    ss.round.finished_at = time.time()
    save_round()


def cb_new_round() -> None:
    old = ss.round
    if old.scores or old.team_scores or old.fines or old.hole_stats:
        store.archive_round(old)
    ss.round = new_round(ss.settings, games=old.games)
    save_round()


def cb_thunder() -> None:
    ss.round.lightning_last = time.time()
    save_round()


def cb_clear_lightning() -> None:
    ss.round.lightning_last = None
    save_round()


def cb_fine(player: str, fine_type: dict) -> None:
    F.add_fine(ss.round, player, fine_type, ss.round.current_hole)
    save_round()


def cb_undo_fine() -> None:
    F.undo_last(ss.round)
    save_round()


# ------------------------------------------------------------------ weather (cached, fail-soft)
@st.cache_data(ttl=600, show_spinner=False)
def cached_open_meteo(lat: float, lon: float) -> dict | None:
    try:
        return W.fetch_open_meteo(lat, lon, timeout=8)
    except Exception:
        return None


@st.cache_data(ttl=600, show_spinner=False)
def cached_bom(state: str) -> str | None:
    try:
        return W.fetch_bom_xml(state, timeout=8)
    except Exception:
        return None


def gather_weather() -> tuple[list[W.Alert], dict | None]:
    alerts: list[W.Alert] = []
    conditions = None
    if cfg.latitude is not None and cfg.longitude is not None:
        data = cached_open_meteo(round(cfg.latitude, 3), round(cfg.longitude, 3))
        if data:
            alerts += W.evaluate_open_meteo(data)
            conditions = W.current_conditions(data)
        else:
            alerts.append(W.Alert("info", "system", "Open-Meteo forecast unavailable (offline?)"))
    xml = cached_bom(cfg.bom_state) if cfg.bom_state in W.BOM_FEEDS else None
    if xml:
        try:
            alerts += W.classify_bom(W.parse_bom_rss(xml), cfg.bom_district)
        except Exception:
            alerts.append(W.Alert("info", "system", "Couldn't read the BOM warnings feed."))
    elif cfg.bom_state in W.BOM_FEEDS:
        alerts.append(W.Alert("info", "system", "BOM warnings unavailable (offline?)"))
    return W.sort_alerts(alerts), conditions


ALERT_FN = {"danger": st.error, "warning": st.warning, "caution": st.warning, "info": st.info}


@st.fragment(run_every="15s")
def lightning_panel() -> None:
    r = ss.round
    stop, remaining = W.lightning_status(r.lightning_last, time.time())
    c1, c2, c3 = st.columns([2, 1.3, 1.1])
    with c1:
        if stop:
            st.error(f"⚡ **STOP PLAY: SEEK SHELTER.** All clear in **{W.format_countdown(remaining)}** (resets on every new strike/thunder).")
        elif r.lightning_last:
            st.success("✅ 30 minutes since the last thunder/lightning. All clear (check the sky and club siren).")
        else:
            st.caption("If you hear thunder, you're within striking distance. Tap to start the 30-minute timer.")
    with c2:
        st.button("⚡ Heard Thunder", on_click=cb_thunder, type="primary", key="btn_thunder", width="stretch")
    with c3:
        phone = W.normalise_phone(cfg.pro_shop_phone or r.course.pro_shop_phone)
        if phone:
            msg = W.pro_shop_message(r.current_hole, r.course.name, time.strftime("%H:%M"))
            st.link_button("📞 Call Pro Shop", W.tel_link(phone), width="stretch")
            st.link_button("💬 SMS Pro Shop", W.sms_link(phone, msg), width="stretch")
        else:
            st.caption("📞 Add Pro Shop in ⚙️ Organiser.")
    if stop:
        with st.expander("False alarm?"):
            if st.checkbox("I'm sure it was a false alarm", key="chk_false_alarm"):
                st.button("Clear lightning timer", on_click=cb_clear_lightning, key="btn_clear_lightning")


def render_weather_banner(alerts: list[W.Alert], conditions: dict | None) -> None:
    with st.container(border=True):
        if conditions:
            st.markdown(
                f"**🌡️ {conditions['temp_c']}°C** (feels {conditions['feels_c']}°C) · "
                f"**💨 {conditions['wind_kmh']} km/h {W.compass(conditions['wind_dir_deg'])}** "
                f"(gusts {conditions['gust_kmh']}) · **☀️ UV {conditions['uv']}**"
                + (f" · {cfg.location_name}" if cfg.location_name else "")
            )
        elif cfg.latitude is None:
            st.caption("📍 Set your course location or load a course JSON in 🏆 Organiser Mode for live wind & weather alerts.")
        top = [a for a in alerts if a.level != "info"][:3]
        for a in top:
            ALERT_FN[a.level](f"**{a.title}**" + (f": {a.message}" if a.message else "") + (f" [details]({a.link})" if a.link else ""))
        rest = [a for a in alerts if a not in top]
        if rest:
            with st.expander(f"{len(rest)} more weather notice(s)"):
                for a in rest:
                    st.write(f"- {a.title}" + (f": {a.message}" if a.message else ""))
        lightning_panel()
        st.caption("Not a safety device. The club siren, BOM warnings and your own judgement come first.")


def render_round_stats_card(r, player_name: str | None = None) -> None:
    """Render the Round Stats summary (GIR/FIR/putts/penalties + Fines & Shouts)."""
    s = ST.round_stats_summary(r, player_name)
    score_val = f"{s.gross_total} ({ST.format_to_par(s.to_par)})" if s.par_played else "—"
    score_sub = f"thru {s.holes_scored} · {s.blow_ups} blow-up{'s' if s.blow_ups != 1 else ''}"
    fir_val = ST.format_ratio(s.fir_hit, s.fir_tracked)
    gir_val = ST.format_ratio(s.gir_hit, s.gir_tracked)
    putts_val = str(s.total_putts) if s.putts_tracked else "—"
    putts_sub = f"{s.putts_per_hole:.2f}/hole · {s.three_putts}x 3-putt" if s.putts_tracked else "tap below to log"
    pen_val = str(s.total_penalties)
    fines_val = S.money(s.fines_total_cents)
    shouts_txt = f"{s.shouts_count} shout{'s' if s.shouts_count != 1 else ''}"
    fines_sub = f"{s.fines_count} fine{'s' if s.fines_count != 1 else ''} · {shouts_txt}"

    header = f"📊 Round Stats — {html.escape(s.player)}" if s.player else "📊 Round Stats"
    st.markdown(f"**{header}**")
    st.markdown(
        f"""
        <div class="stats-grid">
          <div class="stat-tile">
            <div class="stat-label">Score</div>
            <div class="stat-val">{html.escape(score_val)}</div>
            <div class="stat-sub">{html.escape(score_sub)}</div>
          </div>
          <div class="stat-tile">
            <div class="stat-label">GIR</div>
            <div class="stat-val">{html.escape(gir_val)}</div>
            <div class="stat-sub">Greens in reg</div>
          </div>
          <div class="stat-tile">
            <div class="stat-label">Fairways</div>
            <div class="stat-val">{html.escape(fir_val)}</div>
            <div class="stat-sub">Par 4/5 only</div>
          </div>
          <div class="stat-tile">
            <div class="stat-label">Putts</div>
            <div class="stat-val">{html.escape(putts_val)}</div>
            <div class="stat-sub">{html.escape(putts_sub)}</div>
          </div>
          <div class="stat-tile">
            <div class="stat-label">Penalties</div>
            <div class="stat-val">{html.escape(pen_val)}</div>
            <div class="stat-sub">Penalty strokes</div>
          </div>
          <div class="stat-tile fines-tile">
            <div class="stat-label">Fines &amp; Shouts</div>
            <div class="stat-val">{html.escape(fines_val)}</div>
            <div class="stat-sub">{html.escape(fines_sub)}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if s.shouts:
        shout_names = ", ".join(f"{sh['player']} (H{sh['hole']})" if sh.get("hole") else sh["player"] for sh in s.shouts)
        st.info(f"🍻 **Shouts on the board:** {shout_names}")


# Pre-compute weather silently so Player Mode stays spotless unless a lightning stop-play is active
weather_alerts, weather_conditions = gather_weather()
live_wind = W.extract_wind(weather_conditions)

# ------------------------------------------------------------------ Clean Header
st.title("⛳ Social Golf Day")
course_meta = f"{rnd.course.name} · Par {rnd.course.par} · {rnd.course.total_distance_m} m"
if rnd.course.tee:
    course_meta += f" ({rnd.course.tee})"
st.caption(course_meta)

# Only show lightning alert at top when active
stop_play_now, rem_sec_now = W.lightning_status(rnd.lightning_last, time.time())
if stop_play_now:
    st.error(f"⚡ **STOP PLAY: SEEK SHELTER.** All clear in **{W.format_countdown(rem_sec_now)}** (manage in 🧠 Pro & Weather).")

# 4 Clean Top-Level Modes
mode_player, mode_org, mode_pro, mode_bio = st.tabs(
    ["🍺 Player", "🏆 Organiser", "🧠 Pro & Weather", "🕶️ Swing Lab"]
)


# ==============================================================================
# MODE 1: PLAYER MODE (Clean, Friendly, Pisshead-Proof Fairway View)
# ==============================================================================
with mode_player:
    ss.setdefault("round_type", "friendly")
    ss.setdefault("money_involved", False)

    top_l, top_m, top_r = st.columns([1.5, 1.0, 1.7])
    chosen_rt = top_l.pills(
        "Round Type",
        ["friendly", "event"],
        default=ss.round_type,
        format_func=lambda k: "🤝 Friendly" if k == "friendly" else "🏆 Social Event",
        selection_mode="single",
        key="round_type_pills",
        label_visibility="collapsed",
    )
    if chosen_rt is not None and chosen_rt != ss.round_type:
        ss.round_type = chosen_rt
        st.rerun()

    money_on = top_m.toggle("💵 Money / Fines", value=ss.money_involved, key="money_involved_toggle")
    if money_on != ss.money_involved:
        ss.money_involved = money_on
        st.rerun()

    beer_opts = [1, 2, 3]
    default_beer = ss.cut_level if ss.cut_level in beer_opts else 1
    chosen_beer = top_r.pills(
        "Beer Level",
        beer_opts,
        default=default_beer,
        format_func=lambda lvl: SOC.cut_profile(lvl)["short"],
        selection_mode="single",
        key="cut_level_pills",
        label_visibility="collapsed",
    )
    if chosen_beer is not None and chosen_beer != ss.cut_level:
        ss.cut_level = chosen_beer
        st.rerun()

    round_type = ss.round_type
    cut = SOC.cut_profile(ss.cut_level)
    cut_level = cut["level"]

    if cut_level == 3:
        st.markdown(
            f"<div class='swing-cue-card' style='background:#7C2D12;padding:0.65rem 1rem;'>"
            f"<div class='swing-cue-label'>🍺🍺🍺 FULL SEND</div>"
            f"<div class='swing-cue-text' style='font-size:1.45rem;'>{html.escape(cut['prompt'])}</div>"
            f"</div>",
            unsafe_allow_html=True,
        )
    elif cut_level == 2:
        st.caption(f"🍺🍺 **Half-Cut:** {cut['prompt']}")

    # 10-second Quick-Start card only when starting fresh on the generic default club
    if cut_level <= 1 and not rnd.scores and not rnd.team_scores and rnd.course.name == "My Club":
        with st.container(border=True):
            st.markdown("**👋 Quick Start**")
            qc1, qc2 = st.columns([1.4, 2.0])
            mangrove_path = CR.DEFAULT_COURSES_DIR / "mangrove_mountain.json"
            if mangrove_path.exists() and qc1.button(
                "⛳ Load Mangrove Mountain",
                key="qs_load_mangrove",
                type="primary",
                width="stretch",
            ):
                loaded_c = CR.load_course_file(mangrove_path)
                CR.apply_course_to_settings(cfg, loaded_c, rnd)
                save_settings()
                save_round()
                st.rerun()
            with qc2:
                qa1, qa2, qa3 = st.columns([2, 1.1, 1.1])
                mate_name = qa1.text_input("Add mate", placeholder="Mate's name", key="qs_mate_name", label_visibility="collapsed")
                mate_hcp = qa2.number_input("HCP", 0.0, 54.0, 18.0, 1.0, key="qs_mate_hcp", label_visibility="collapsed")
                if qa3.button("➕ Add", key="qs_add_mate", width="stretch") and mate_name.strip():
                    clean_mate = mate_name.strip()
                    if clean_mate not in rnd.player_names:
                        rnd.players.append(Player(clean_mate, float(mate_hcp)))
                        cfg.players = copy.deepcopy(rnd.players)
                        save_settings()
                        save_round()
                        st.rerun()

    h = rnd.current_hole
    hole = rnd.course.hole(h)
    team = rnd.is_team_scoring

    # Hole Navigation Banner
    n1, n2, n3 = st.columns([1.1, 2.2, 1.1])
    n1.button("◀ Prev", on_click=cb_hole, args=(-1,), disabled=h <= 1, key="btn_prev", width="stretch")
    bearing_txt = f" · {C.nearest_compass_point(hole.bearing_deg)}" if hole.bearing_deg is not None else ""
    n2.markdown(
        f"<div class='hole-banner'>"
        f"<div class='hole-banner-title'>Hole {h} · Par {hole.par}</div>"
        f"<div class='hole-banner-sub'>{hole.effective_distance_m} m · HCP {hole.stroke_index}{bearing_txt}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )
    n3.button("Next ▶", on_click=cb_hole, args=(1,), disabled=h >= N_HOLES, key="btn_next", type="primary", width="stretch")

    # Compact Live GPS strip (only shown when green GPS is mapped)
    if cut_level <= 2 and hole.has_green_gps:
        with st.expander("📍 Live GPS Distance to Green", expanded=cut_level <= 1):
            card_gps_res = GPS.gps_locator_widget(
                show_mapper_buttons=False,
                hole_label=f"Hole {h}",
                key=f"card_gps_{h}",
            )
            cur_fix = ingest_gps_fix(card_gps_res)
            targets = MP.hole_green_targets(hole)
            if cur_fix is not None and targets is not None:
                rd = RF.compute_rangefinder_reading(
                    cur_fix,
                    targets,
                    wind_kmh=live_wind["wind_kmh"] if live_wind else 0.0,
                    wind_dir_deg=live_wind["wind_dir_deg"] if live_wind else None,
                )
                rc1, rc2, rc3, rc4 = st.columns(4)
                rc1.metric("Front", f"{rd.front_m} m", f"plays {rd.plays_like_front_m} m", delta_color="off")
                rc2.metric("Middle", f"{rd.middle_m} m", f"plays {rd.plays_like_middle_m} m", delta_color="off")
                rc3.metric("Back", f"{rd.back_m} m", f"plays {rd.plays_like_back_m} m", delta_color="off")
                rc4.metric("GPS", rd.compass, rd.accuracy_badge, delta_color="off")

    if "wolf" in rnd.games:
        order = list(rnd.games["wolf"].get("order") or rnd.player_names)
        if len(order) == 4:
            wolf_name = G.wolf_for_hole(order, h)
            opts = ["🐺 Lone Wolf"] + [p for p in order if p != wolf_name]
            cur = rnd.wolf_picks.get(h)
            idx = 0 if cur in (None, "") else (opts.index(cur) if cur in opts else 0)
            key = f"wolf_{rnd.round_id}_{h}"
            st.radio(
                f"🐺 {wolf_name} is the Wolf. Partner:",
                opts,
                index=idx if h in rnd.wolf_picks else None,
                key=key,
                horizontal=True,
                on_change=cb_wolf_pick,
                args=(h, key),
            )

    # Clean Player Score Cards
    entities = rnd.scoring_entities()
    if not entities:
        st.warning("Set up Ambrose teams or add players in 🏆 Organiser Mode.")
    for i, name in enumerate(entities):
        has = rnd.has_score(name, h, team)
        val = rnd.gross(name, h, team) if has else None
        strokes_txt = "—" if not has else ("P/U" if val is None else str(val))
        sub = ""
        if has and val is not None:
            diff = val - hole.par
            sub = {-3: "albatross", -2: "eagle", -1: "birdie", 0: "par", 1: "bogey", 2: "double"}.get(
                diff, f"+{diff}" if diff > 0 else str(diff)
            )
        tot, played, _ = rnd.total_gross(name, team)

        with st.container(border=True):
            hdr_l, hdr_r = st.columns([2, 1])
            hdr_l.markdown(f"**{name}**")
            hdr_r.markdown(
                f"<div style='text-align:right;color:#475569;font-weight:700;'>{tot} thru {played}</div>",
                unsafe_allow_html=True,
            )
            sc1, sc2, sc3 = st.columns([1.2, 1.4, 1.2])
            sc1.button("−", key=f"minus_{i}", on_click=cb_adjust, args=(name, -1, team), width="stretch")
            sc2.markdown(
                f"<div class='score-box'><div class='score-num'>{strokes_txt}</div>"
                f"<div class='score-sub'>{sub or '&nbsp;'}</div></div>",
                unsafe_allow_html=True,
            )
            sc3.button("+", key=f"plus_{i}", on_click=cb_adjust, args=(name, 1, team), type="primary", width="stretch")

            if cut_level <= 1:
                ac1, ac2 = st.columns(2)
                ac1.button("Pick Up (P/U)", key=f"pu_{i}", on_click=cb_pickup, args=(name, team), width="stretch")
                ac2.button("Clear", key=f"clr_{i}", on_click=cb_clear, args=(name, team), width="stretch")

    # 1-Tap Novelty Prizes right on the hole ONLY in Social Event mode
    if round_type == "event":
        if h in sp.get("ld_holes", []) and rnd.player_names:
            cur_ld = sp["long_drives"].get(str(h), {}).get("player")
            pick_ld = st.pills(
                f"💥 Longest Drive — Hole {h}",
                rnd.player_names,
                default=cur_ld if cur_ld in rnd.player_names else None,
                selection_mode="single",
                key=f"sc_ld_{h}",
            )
            if pick_ld != cur_ld:
                SOC.set_long_drive_winner(rnd, h, pick_ld or "")
                save_round()
                st.rerun()

        if h in sp.get("ntp_holes", []) and rnd.player_names:
            cur_ntp = sp["ntps"].get(str(h), {}).get("player")
            pick_ntp = st.pills(
                f"🎯 Nearest the Pin (NTP) — Hole {h}",
                rnd.player_names,
                default=cur_ntp if cur_ntp in rnd.player_names else None,
                selection_mode="single",
                key=f"sc_ntp_{h}",
            )
            if pick_ntp != cur_ntp:
                SOC.set_ntp_winner(rnd, h, pick_ntp or "")
                save_round()
                st.rerun()

    done = len(rnd.holes_complete(team=team))
    st.progress(done / N_HOLES, text=f"{done}/{N_HOLES} holes complete")
    if rnd.is_complete():
        if rnd.finished_at:
            st.success("🏁 Round finished! Check **🏆 Organiser** or toggle **💵 Money / Fines** to settle up.")
        else:
            st.button("🏁 Finish Round", on_click=cb_finish, type="primary", key="btn_finish", width="stretch")

    # Clean collapsed drawers: adapted to Friendly vs Social Event and Money ON/OFF
    if round_type == "event" and cut_level <= 2:
        with st.expander("🏆 Live Prizes, Secret 9 & Leaderboards", expanded=False):
            for res in G.compute_all(rnd):
                st.markdown(f"**{res.title}**")
                if res.error:
                    st.caption(res.error)
                elif res.standings:
                    st.dataframe(res.standings, hide_index=True, width="stretch")
                for n in res.notes:
                    st.caption(n)

            with st.expander("🔔 Bingo Bango Bongo (Current Hole)", expanded=False):
                cur_bbb = sp["bbb"].get(str(h), {})
                bc1, bc2, bc3 = st.columns(3)
                for col, slot, title in (
                    (bc1, "bingo", f"Bingo H{h} (1st on)"),
                    (bc2, "bango", f"Bango H{h} (Closest)"),
                    (bc3, "bongo", f"Bongo H{h} (1st in)"),
                ):
                    val = col.selectbox(
                        title,
                        ["—"] + rnd.player_names,
                        index=(rnd.player_names.index(cur_bbb[slot]) + 1) if cur_bbb.get(slot) in rnd.player_names else 0,
                        key=f"bbb_{h}_{slot}",
                    )
                    if (val != "—" and val != cur_bbb.get(slot)) or (val == "—" and cur_bbb.get(slot)):
                        SOC.set_bbb_point(rnd, h, slot, "" if val == "—" else val)
                        save_round()
                bbb_rows = SOC.bbb_standings(rnd)
                if bbb_rows:
                    st.dataframe(bbb_rows, hide_index=True, width="stretch")

            naga = SOC.naga_award(rnd)
            if naga:
                st.info(f"🥄 **NAGA / Wooden Spoon Leader:** {naga['player']} ({naga['stableford_pts']} pts)")
    elif len(entities) >= 2 and cut_level <= 2:
        with st.expander("📊 Group Leaderboard", expanded=False):
            lb_rows = []
            for name in entities:
                tot, played, pus = rnd.total_gross(name, team)
                lb_rows.append({"Player": name, "Gross": tot, "Holes": played, "P/U": pus})
            lb_rows.sort(key=lambda r: (-r["Holes"], r["Gross"]))
            st.dataframe(lb_rows, hide_index=True, width="stretch")

    if money_on:
        with st.expander("🍻 Fines, Shouts & 19th-Hole Settlement", expanded=False):
            tally = ST.fines_and_shouts_tally(rnd)
            fc1, fc2, fc3 = st.columns(3)
            fc1.metric("Running Fines", S.money(tally["total_cents"]))
            fc2.metric("Offences", str(tally["count"]))
            fc3.metric("Shouts Owed", str(tally["shouts_count"]))

            catalog = F.normalise_catalog(cfg.fines_catalog)
            who = st.pills("Who copped it?", rnd.player_names, selection_mode="single", key="fine_who")
            cols = st.columns(2)
            for i, ft in enumerate(catalog):
                cols[i % 2].button(
                    F.describe(ft),
                    key=f"fine_{ft['key']}",
                    disabled=not who,
                    on_click=cb_fine,
                    args=(who, ft) if who else None,
                    type="primary" if ft.get("shout") else "secondary",
                    width="stretch",
                )
            if rnd.fines:
                last = rnd.fines[-1]
                st.button(
                    f"↩️ Undo last ({last['player']}: {last['label']})",
                    on_click=cb_undo_fine,
                    key="btn_undo_fine",
                    width="stretch",
                )

            st.divider()
            st.markdown("**🏆 1-Click Clubhouse Presentation Sheet**")
            st.code(SOC.clubhouse_presentation_text(rnd, cfg.fines_mode), language=None)

            settlement = S.settle(rnd, cfg.fines_mode)
            if settlement.transfers:
                st.markdown(f"**Fewest payments ({len(settlement.transfers)}):**")
                for t in settlement.transfers:
                    st.markdown(f"- {t.payer} → **{t.payee}**: {S.money(t.cents)}")
            else:
                st.success("All square. Nobody owes anything (yet).")


# ==============================================================================
# MODE 2: ORGANISER MODE (Course Setup, GPS Mapping, Games & Presentation)
# ==============================================================================
with mode_org:
    st.subheader("🏆 Organiser & Clubhouse Control")

    # Clubhouse Mic & New Round
    with st.container(border=True):
        st.markdown("**🎤 Clubhouse Presentation & Secret Nine**")
        s9_c1, s9_c2 = st.columns([1.2, 2])
        if s9_c1.button("🎲 Draw New Secret 9", key="btn_draw_s9", width="stretch"):
            SOC.draw_secret_nine(rnd, seed=int(time.time() * 1000))
            save_round()
            st.rerun()
        reveal_s9 = s9_c2.checkbox("Reveal the 9 Secret Holes (Clubhouse Mic)", value=False, key="chk_reveal_s9")
        s9_holes, s9_rows = SOC.secret_nine_standings(rnd)
        if reveal_s9:
            st.success(f"🎲 **Secret 9 Holes:** {', '.join(str(x) for x in s9_holes)}")
            st.dataframe(s9_rows, hide_index=True, width="stretch")

        with st.expander("📋 Open Presentation Mic Sheet", expanded=False):
            st.code(SOC.clubhouse_presentation_text(rnd, cfg.fines_mode), language=None)
        st.button("🔄 Start new round (archives this one)", on_click=cb_new_round, key="btn_new_round", width="stretch")

    # Local Course Data Loader
    with st.container(border=True):
        st.markdown("**📂 Local Course Loader (JSON)**")
        course_files = CR.list_course_files([CR.DEFAULT_COURSES_DIR, USER_COURSES_DIR])
        lc1, lc2 = st.columns([2.6, 1.4])
        if course_files:
            labels = {str(p): CR.course_label(p) for p in course_files}
            selected_path = lc1.selectbox(
                "Choose a saved course template",
                list(labels.keys()),
                format_func=lambda p: labels[p],
                key="course_loader_select",
            )
            if lc2.button("📥 Load course", key="btn_load_course", type="primary", width="stretch"):
                try:
                    loaded_course = CR.load_course_file(selected_path)
                    CR.apply_course_to_settings(cfg, loaded_course, rnd)
                    save_settings()
                    save_round()
                    st.success(f"Loaded {loaded_course.name} (Par {loaded_course.par}, {loaded_course.total_distance_m} m).")
                    st.rerun()
                except Exception as exc:
                    st.error(f"Could not load course: {exc}")
        else:
            st.caption("No local JSON course files found in courses/.")

        up_col, dl_col = st.columns([2, 1.2])
        uploaded = up_col.file_uploader("Upload a course JSON file", type=["json"], key="course_upload")
        if uploaded is not None and up_col.button("💾 Save & load uploaded course", key="btn_upload_course", width="stretch"):
            try:
                loaded_course = CR.load_course_json(uploaded.getvalue())
                saved_to = CR.save_course_file(loaded_course, USER_COURSES_DIR)
                CR.apply_course_to_settings(cfg, loaded_course, rnd)
                save_settings()
                save_round()
                st.success(f"Loaded & saved {loaded_course.name} to {saved_to.name}.")
                st.rerun()
            except Exception as exc:
                st.error(f"Invalid course JSON: {exc}")

        dl_col.download_button(
            "⬇️ Export course JSON",
            data=CR.export_course_json(cfg.course),
            file_name="course_template.json",
            mime="application/json",
            key="btn_export_course",
            width="stretch",
        )

    # Course GPS Mapper
    with st.container(border=True):
        st.markdown("**🗺️ Course GPS Mapper (Walk-and-Tap + Satellite Click)**")
        mc1, mc2 = st.columns([1.4, 1.6])
        mirror_9 = mc1.checkbox("9-Hole Course (auto-mirror H1–9 ↔ H10–18)", value=True, key="map_mirror_9")
        mapped_n, total_n = MP.mapping_progress(cfg.course, nine_hole=mirror_9)
        mc2.progress(mapped_n / max(1, total_n), text=f"{mapped_n}/{total_n} greens mapped")

        hole_opts = list(range(1, 10)) if mirror_9 else list(range(1, N_HOLES + 1))
        map_h = st.selectbox(
            "Hole to map",
            hole_opts,
            format_func=lambda n: (
                f"Hole {n} (Par {cfg.course.hole(n).par}, {cfg.course.hole(n).effective_distance_m}m) "
                + ("✅ Mapped" if cfg.course.hole(n).has_green_gps else "⬜ Unmapped")
            ),
            key="map_hole_sel",
        )
        mhole = cfg.course.hole(map_h)

        mtab_walk, mtab_sat = st.tabs(["🚶 Walk-and-Tap (On Course)", "🛰️ Satellite Click-Map (At Desk)"])
        with mtab_walk:
            walk_res = GPS.gps_locator_widget(
                show_mapper_buttons=True,
                hole_label=f"Hole {map_h}",
                key="mapper_walk_gps",
            )
            ingest_gps_fix(walk_res)
            msg = apply_mapped_pin(getattr(walk_res, "pin", None), map_h, mirror_9, "_last_walk_pin_ts")
            if msg:
                st.success(msg)

        with mtab_sat:
            active_pin = st.pills(
                "1. Pick pin to place, then 2. Click directly on the satellite image:",
                list(MP.PIN_TYPES),
                default="middle",
                format_func=lambda p: {"tee": "🔵 Tee", "front": "🟠 Front", "middle": "🟢 Middle", "back": "🔴 Back"}[p],
                selection_mode="single",
                key="sat_active_pin",
            ) or "middle"
            sat_lat = float(mhole.green_lat or mhole.tee_lat or cfg.latitude or -33.2911)
            sat_lon = float(mhole.green_lon or mhole.tee_lon or cfg.longitude or 151.2378)
            sat_res = GPS.satellite_mapper_widget(
                center_lat=sat_lat,
                center_lon=sat_lon,
                zoom=17,
                active_pin=active_pin,
                markers=MP.hole_markers(mhole, ss.get("live_gps_fix")),
                key="mapper_sat_widget",
            )
            msg_sat = apply_mapped_pin(getattr(sat_res, "clicked", None), map_h, mirror_9, "_last_sat_pin_ts")
            if msg_sat:
                st.success(msg_sat)
                st.rerun()

        status_bits = [
            f"Tee: {'✅' if mhole.tee_lat is not None else '—'}",
            f"Front: {'✅' if mhole.front_lat is not None else '—'}",
            f"Middle: {'✅' if mhole.green_lat is not None else '—'}",
            f"Back: {'✅' if mhole.back_lat is not None else '—'}",
        ]
        if mhole.bearing_deg is not None:
            status_bits.append(f"Bearing: {mhole.bearing_deg:.0f}°")
        st.caption(" · ".join(status_bits))

        ac1, ac2 = st.columns(2)
        if ac1.button(f"🗑️ Clear H{map_h} Pins", key="btn_clear_map_hole", width="stretch"):
            MP.clear_hole_pins(cfg.course, map_h, mirror_9_to_18=mirror_9)
            MP.clear_hole_pins(rnd.course, map_h, mirror_9_to_18=mirror_9)
            save_settings()
            save_round()
            st.rerun()
        ac2.download_button(
            "⬇️ Download Mapped Course JSON",
            data=CR.export_course_json(cfg.course),
            file_name="mangrove_mountain_mapped.json",
            mime="application/json",
            key="btn_dl_mapped_json",
            width="stretch",
        )

    # Games & Novelty Holes Setup
    with st.expander("🎮 Comp Formats & Novelty Holes (Stableford, Ambrose, Skins, LD, NTP)", expanded=False):
        hc1, hc2 = st.columns(2)
        ld_sel = hc1.multiselect("Longest Drive Holes", list(range(1, N_HOLES + 1)), default=sp.get("ld_holes", []), key="cfg_ld_holes")
        ntp_sel = hc2.multiselect("Nearest the Pin (NTP) Holes", list(range(1, N_HOLES + 1)), default=sp.get("ntp_holes", []), key="cfg_ntp_holes")
        if ld_sel != sp.get("ld_holes") or ntp_sel != sp.get("ntp_holes"):
            sp["ld_holes"] = sorted(ld_sel)
            sp["ntp_holes"] = sorted(ntp_sel)
            save_round()

        names = rnd.player_names
        enabled = st.multiselect(
            "Formats", list(G.GAME_TITLES), default=list(rnd.games), format_func=lambda k: G.GAME_TITLES[k], key="games_enabled"
        )
        new_games: dict[str, dict] = {}
        for key in enabled:
            old = copy.deepcopy(rnd.games.get(key, {}))
            with st.expander(G.GAME_TITLES[key], expanded=key not in rnd.games):
                if key == "stableford":
                    old["stake"] = st.number_input("Stake per player ($)", 0.0, 500.0, float(old.get("stake", 5.0)), 1.0, key="g_sf_stake")
                    old["allowance"] = st.number_input("Handicap allowance", 0.5, 1.0, float(old.get("allowance", 1.0)), 0.05, key="g_sf_allow")
                elif key == "skins":
                    old["value"] = st.number_input("Value per skin, per opponent ($)", 0.0, 100.0, float(old.get("value", 1.0)), 0.5, key="g_sk_val")
                    old["use_net"] = st.checkbox("Net skins (handicap strokes)", bool(old.get("use_net", True)), key="g_sk_net")
                    old["carryover"] = st.checkbox("Carry over ties", bool(old.get("carryover", True)), key="g_sk_carry")
                elif key in ("ambrose", "best_ball"):
                    teams = old.get("teams") or []
                    n_teams = st.number_input("Number of teams", 1 if key == "ambrose" else 2, 8, max(len(teams), 2), key=f"g_{key}_n")
                    new_teams = []
                    for t in range(int(n_teams)):
                        prev = teams[t] if t < len(teams) else {"name": f"Team {t + 1}", "players": []}
                        tc1, tc2 = st.columns([1, 3])
                        tname = tc1.text_input("Name", prev["name"], key=f"g_{key}_tn{t}")
                        tplayers = tc2.multiselect(
                            "Players",
                            names,
                            [p for p in prev["players"] if p in names],
                            max_selections=None if key == "ambrose" else 2,
                            key=f"g_{key}_tp{t}",
                        )
                        new_teams.append({"name": tname.strip() or f"Team {t + 1}", "players": tplayers})
                    old["teams"] = new_teams
                    old["stake"] = st.number_input("Stake per player ($)", 0.0, 500.0, float(old.get("stake", 5.0)), 1.0, key=f"g_{key}_stake")
                    if key == "best_ball":
                        old["mode"] = st.radio(
                            "Scoring",
                            ["stableford", "stroke"],
                            index=0 if old.get("mode", "stableford") == "stableford" else 1,
                            horizontal=True,
                            key="g_bb_mode",
                        )
                        old["allowance"] = st.number_input("Handicap allowance (WHS four-ball: 85%)", 0.5, 1.0, float(old.get("allowance", 0.85)), 0.05, key="g_bb_allow")
                    else:
                        old["divisor"] = st.number_input("Divisor (0 = auto)", 0.0, 20.0, float(old.get("divisor") or 0), 1.0, key="g_am_div") or None
                elif key == "wolf":
                    old["order"] = st.multiselect("Tee order (exactly 4)", names, [p for p in (old.get("order") or names[:4]) if p in names], max_selections=4, key="g_wolf_order")
                    old["value"] = st.number_input("$ per point", 0.0, 100.0, float(old.get("value", 1.0)), 0.5, key="g_wolf_val")
                    old["lone_multiplier"] = st.number_input("Lone Wolf multiplier", 1, 5, int(old.get("lone_multiplier", 2)), key="g_wolf_mult")
                elif key == "nassau":
                    sides = old.get("sides") or [names[:1], names[1:2]]
                    s1, s2 = st.columns(2)
                    a = s1.multiselect("Side A", names, [p for p in sides[0] if p in names], max_selections=2, key="g_na_a")
                    b = s2.multiselect("Side B", [n for n in names if n not in a], [p for p in sides[1] if p in names and p not in a], max_selections=2, key="g_na_b")
                    old["sides"] = [a, b]
                    old["stake"] = st.number_input("$ per bet (front / back / overall / presses)", 0.0, 500.0, float(old.get("stake", 5.0)), 1.0, key="g_na_stake")
                    old["auto_press"] = st.checkbox("Auto-press when 2 down", bool(old.get("auto_press", True)), key="g_na_press")
            new_games[key] = old
        problems = G.validate_games(new_games)
        for p in problems:
            st.error(p)
        if not problems and new_games != rnd.games:
            rnd.games = new_games
            save_round()

    # Players, Course, Clubs & Fines Form
    with st.form("setup_form"):
        st.markdown("**🎯 Pre-Shot Routine / Swing Cue**")
        swing_cue_val = st.text_input(
            "Swing cue shown in Pro & Weather",
            value=normalise_swing_cue(cfg.swing_cue),
            key="setup_swing_cue",
            placeholder=DEFAULT_SWING_CUE,
        )
        st.markdown("**Players** (defaults for new rounds)")
        players_df = st.data_editor(
            [{"name": p.name, "handicap": p.handicap} for p in cfg.players],
            num_rows="dynamic",
            key="ed_players",
            width="stretch",
        )
        st.markdown("**Course**")
        cc1, cc2 = st.columns([2, 1])
        course_name = cc1.text_input("Course name", cfg.course.name)
        course_tee = cc2.text_input("Tee", cfg.course.tee, placeholder="e.g. White")
        holes_df = st.data_editor(
            [
                {
                    "hole": hh.number,
                    "par": hh.par,
                    "stroke_index": hh.stroke_index,
                    "distance_m": hh.distance_m or hh.effective_distance_m,
                }
                for hh in cfg.course.holes
            ],
            disabled=["hole"],
            key="ed_holes",
            width="stretch",
        )
        st.markdown("**Club distances (carry, m)**")
        clubs_df = st.data_editor([{"club": c[0], "carry_m": c[1]} for c in cfg.clubs], num_rows="dynamic", key="ed_clubs")
        miss = st.selectbox("Typical miss", C.MISSES, index=C.MISSES.index(cfg.typical_miss) if cfg.typical_miss in C.MISSES else 0)
        st.markdown("**Fines & Shouts catalog**")
        fines_df = st.data_editor(
            F.normalise_catalog(cfg.fines_catalog),
            num_rows="dynamic",
            key="ed_fines",
            column_config={"key": None},
            width="stretch",
        )
        fines_mode = st.radio(
            "Fine money goes to",
            ["kitty", "split"],
            index=0 if cfg.fines_mode == "kitty" else 1,
            format_func=lambda m: "🍺 Kitty (bar tab)" if m == "kitty" else "Split among the other players",
            horizontal=True,
        )
        st.markdown("**Safety & weather**")
        phone = st.text_input("Pro Shop phone", cfg.pro_shop_phone or cfg.course.pro_shop_phone, placeholder="e.g. 02 9555 1234")
        sc1, sc2, sc3 = st.columns(3)
        loc_name = sc1.text_input("Location label", cfg.location_name)
        lat = sc2.number_input("Latitude", -90.0, 90.0, float(cfg.latitude) if cfg.latitude is not None else 0.0, format="%.4f")
        lon = sc3.number_input("Longitude", -180.0, 180.0, float(cfg.longitude) if cfg.longitude is not None else 0.0, format="%.4f")
        bc1, bc2 = st.columns(2)
        states = list(W.BOM_FEEDS)
        bom_state = bc1.selectbox(
            "BOM warnings state",
            states,
            index=states.index(cfg.bom_state) if cfg.bom_state in states else 0,
            format_func=lambda s: W.BOM_FEEDS[s][1],
        )
        district = bc2.text_input("BOM district keyword (optional)", cfg.bom_district, placeholder="e.g. Metropolitan, Hunter")
        apply_now = st.checkbox("Also apply players & course to the current round", value=not (rnd.scores or rnd.team_scores))
        submitted = st.form_submit_button("💾 Save setup", type="primary", width="stretch")

    if submitted:
        def rows(df):
            return df.to_dict("records") if hasattr(df, "to_dict") else list(df)

        existing_holes = {hh.number: hh for hh in cfg.course.holes}
        new_players = [
            Player(str(r["name"]).strip(), float(r.get("handicap") or 0))
            for r in rows(players_df)
            if str(r.get("name") or "").strip()
        ]
        built_holes = []
        for r in rows(holes_df):
            num = int(r["hole"])
            prev_h = existing_holes.get(num)
            built_holes.append(
                Hole(
                    num,
                    int(r["par"]),
                    int(r["stroke_index"]),
                    int(round(float(r.get("distance_m") or 0))),
                    prev_h.bearing_deg if prev_h else None,
                    tee_lat=prev_h.tee_lat if prev_h else None,
                    tee_lon=prev_h.tee_lon if prev_h else None,
                    tee_elev_m=prev_h.tee_elev_m if prev_h else None,
                    front_lat=prev_h.front_lat if prev_h else None,
                    front_lon=prev_h.front_lon if prev_h else None,
                    green_lat=prev_h.green_lat if prev_h else None,
                    green_lon=prev_h.green_lon if prev_h else None,
                    green_elev_m=prev_h.green_elev_m if prev_h else None,
                    back_lat=prev_h.back_lat if prev_h else None,
                    back_lon=prev_h.back_lon if prev_h else None,
                )
            )
        new_course = Course(
            name=course_name.strip() or "My Club",
            holes=built_holes,
            tee=course_tee.strip(),
            pro_shop_name=cfg.course.pro_shop_name,
            pro_shop_phone=phone.strip(),
            pro_shop_notes=cfg.course.pro_shop_notes,
            location_name=loc_name.strip(),
            latitude=lat if (lat or lon) else None,
            longitude=lon if (lat or lon) else None,
            bom_state=bom_state,
            bom_district=district.strip(),
        )
        errs = new_course.validate()
        if len({p.name for p in new_players}) != len(new_players):
            errs.append("Player names must be unique.")
        if errs:
            for e in errs:
                st.error(e)
        else:
            cue_clean = normalise_swing_cue(swing_cue_val)
            cfg.swing_cue = cue_clean
            rnd.swing_cue = cue_clean
            cfg.players = new_players or cfg.players
            cfg.course = new_course
            cfg.clubs = [[str(r["club"]), int(r["carry_m"])] for r in rows(clubs_df) if r.get("club") and r.get("carry_m")]
            cfg.typical_miss = miss
            cfg.fines_catalog = F.normalise_catalog(rows(fines_df))
            cfg.fines_mode = fines_mode
            cfg.pro_shop_phone = phone.strip()
            cfg.location_name = loc_name.strip()
            cfg.latitude = lat if (lat or lon) else None
            cfg.longitude = lon if (lat or lon) else None
            cfg.bom_state = bom_state
            cfg.bom_district = district.strip()
            save_settings()
            if apply_now:
                rnd.players = copy.deepcopy(cfg.players)
                rnd.course = copy.deepcopy(cfg.course)
            save_round()
            st.success("Saved.")
            st.rerun()

    with st.expander("📍 Find course location"):
        q = st.text_input("Suburb or town", key="geo_q", placeholder="e.g. Mangrove Mountain")
        if q and st.button("Search", key="btn_geo"):
            try:
                ss.geo_results = W.geocode(q)
            except Exception as e:
                st.error(f"Search failed: {e}")
        for j, r in enumerate(ss.get("geo_results", [])):
            if st.button(f"Use {r['label']} ({r['latitude']:.3f}, {r['longitude']:.3f})", key=f"geo_use_{j}"):
                cfg.latitude, cfg.longitude, cfg.location_name = r["latitude"], r["longitude"], r["label"]
                save_settings()
                st.rerun()


# ==============================================================================
# MODE 3: PRO & WEATHER MODE (Personal Caddy, Stats & Weather/Thunder)
# ==============================================================================
with mode_pro:
    st.subheader("🌤️ Live Weather & Thunder Safety")
    render_weather_banner(weather_alerts, weather_conditions)

    st.divider()
    active_cue = normalise_swing_cue(rnd.swing_cue or cfg.swing_cue)
    st.markdown(
        f"""
        <div class="swing-cue-card">
          <div class="swing-cue-label">🎯 Pre-Shot Routine · Swing Cue</div>
          <div class="swing-cue-text">{html.escape(active_cue)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.expander("✏️ Edit swing cue"):
        ec1, ec2 = st.columns([3, 1.2])
        ec1.text_input(
            "Pre-Shot Routine / Swing Cue",
            value=active_cue,
            key="caddy_swing_cue_input",
            label_visibility="collapsed",
            placeholder=DEFAULT_SWING_CUE,
        )
        ec2.button(
            "💾 Save cue",
            key="btn_save_cue_inline",
            type="primary",
            on_click=cb_save_cue_inline,
            args=("caddy_swing_cue_input",),
            width="stretch",
        )

    MC.render_mental_coach_panel(active_cue, rnd.current_hole)

    # Detailed Hole Stats (FIR / GIR / Putts / Penalties) + Round Stats
    pro_h = rnd.current_hole
    pro_hole = rnd.course.hole(pro_h)
    stats_player: str | None = None
    if not rnd.is_team_scoring and rnd.players:
        if len(rnd.players) == 1:
            stats_player = rnd.players[0].name
        else:
            stats_player = st.selectbox("Track hole stats for", rnd.player_names, key="stats_player_sel")
        hst = rnd.get_hole_stats(stats_player, pro_h)
        with st.container(border=True):
            st.markdown(f"**🎯 Hole {pro_h} Stats — {stats_player}**")
            st1, st2 = st.columns(2)
            with st1:
                if pro_hole.par >= 4:
                    f1, f2 = st.columns(2)
                    f1.button(
                        "✅ FW Hit" if hst["fir"] is True else "FW Hit",
                        key="btn_fir_hit",
                        type="primary" if hst["fir"] is True else "secondary",
                        on_click=cb_toggle_fir,
                        args=(stats_player, True),
                        width="stretch",
                    )
                    f2.button(
                        "❌ FW Miss" if hst["fir"] is False else "FW Miss",
                        key="btn_fir_miss",
                        type="primary" if hst["fir"] is False else "secondary",
                        on_click=cb_toggle_fir,
                        args=(stats_player, False),
                        width="stretch",
                    )
                else:
                    st.info("Par 3 — Fairway N/A")
            with st2:
                g1, g2 = st.columns(2)
                g1.button(
                    "✅ GIR" if hst["gir"] is True else "GIR",
                    key="btn_gir_hit",
                    type="primary" if hst["gir"] is True else "secondary",
                    on_click=cb_toggle_gir,
                    args=(stats_player, True),
                    width="stretch",
                )
                g2.button(
                    "❌ GIR Miss" if hst["gir"] is False else "GIR Miss",
                    key="btn_gir_miss",
                    type="primary" if hst["gir"] is False else "secondary",
                    on_click=cb_toggle_gir,
                    args=(stats_player, False),
                    width="stretch",
                )

            p1, p2 = st.columns(2)
            with p1:
                pm, pv, pp = st.columns([1, 1.2, 1])
                pm.button("−", key="btn_putts_minus", on_click=cb_adjust_putts, args=(stats_player, -1), width="stretch")
                putts_disp = "—" if hst["putts"] is None else str(hst["putts"])
                pv.markdown(
                    f"<div class='score-box'><div class='score-num'>{putts_disp}</div>"
                    f"<div class='score-sub'>PUTTS</div></div>",
                    unsafe_allow_html=True,
                )
                pp.button("+", key="btn_putts_plus", on_click=cb_adjust_putts, args=(stats_player, 1), width="stretch")
            with p2:
                xm, xv, xp = st.columns([1, 1.2, 1])
                xm.button("−", key="btn_pen_minus", on_click=cb_adjust_penalties, args=(stats_player, -1), width="stretch")
                xv.markdown(
                    f"<div class='score-box'><div class='score-num'>{hst['penalties']}</div>"
                    f"<div class='score-sub'>PENALTIES</div></div>",
                    unsafe_allow_html=True,
                )
                xp.button("+", key="btn_pen_plus", on_click=cb_adjust_penalties, args=(stats_player, 1), width="stretch")
        render_round_stats_card(rnd, stats_player)

    st.divider()
    default_dist = pro_hole.effective_distance_m
    default_compass = C.nearest_compass_point(pro_hole.bearing_deg)
    hole_sig = (rnd.round_id, rnd.course.name, pro_h, default_dist, pro_hole.bearing_deg)
    if ss.get("_cad_hole_sig") != hole_sig:
        ss._cad_hole_sig = hole_sig
        ss.cad_dist = default_dist
        ss.cad_shot_bearing = default_compass
    elif "cad_dist" not in ss:
        ss.cad_dist = default_dist
    if "cad_shot_bearing" not in ss:
        ss.cad_shot_bearing = default_compass

    bearing_badge = f" · Bearing {default_compass}" if pro_hole.bearing_deg is not None else ""
    st.subheader(f"🧠 Pro Caddy · Hole {pro_h} · Par {pro_hole.par} · {default_dist} m · SI {pro_hole.stroke_index}{bearing_badge}")

    use_live_wind = False
    shot_bearing_deg: float | None = None
    wind_dir_deg: float | None = None
    gust_kmh: float | None = None
    wind_dir_manual = "None"

    if live_wind:
        gust_txt = f" · Gusts {live_wind['gust_kmh']:.0f} km/h" if live_wind["gust_kmh"] is not None else ""
        st.markdown(
            f"<div class='wind-pill'>💨 Live Open-Meteo Wind: "
            f"{live_wind['wind_kmh']:.0f} km/h from {live_wind['compass']} ({live_wind['wind_dir_deg']:.0f}°)"
            f"{gust_txt}</div>",
            unsafe_allow_html=True,
        )
        wind_mode = st.radio("Wind plays-like source", ["Live Open-Meteo wind", "Manual wind"], horizontal=True, key="cad_wind_mode")
        use_live_wind = wind_mode == "Live Open-Meteo wind"

    a1, a2, a3 = st.columns(3)
    distance = a1.number_input("Distance to pin (m)", min_value=10, max_value=650, step=5, key="cad_dist")
    if use_live_wind and live_wind:
        shot_dir_label = a2.selectbox("Shot direction (towards pin)", list(C.COMPASS_BEARINGS), key="cad_shot_bearing")
        shot_bearing_deg = C.COMPASS_BEARINGS[shot_dir_label]
        wind_kmh = live_wind["wind_kmh"]
        wind_dir_deg = live_wind["wind_dir_deg"]
        gust_kmh = live_wind["gust_kmh"]
        a3.metric("Live wind", f"{wind_kmh:.0f} km/h", f"from {live_wind['compass']}", delta_color="off")
    else:
        default_wind = int(round(live_wind["wind_kmh"])) if live_wind else 10
        wind_kmh = float(a2.slider("Wind (km/h)", 0, 60, min(60, default_wind), key="cad_wind"))
        wind_dir_manual = a3.selectbox("Wind relative to shot", C.WIND_DIRECTIONS, key="cad_wdir")

    b1, b2, b3 = st.columns(3)
    elevation = b1.number_input("Elevation change (m, uphill +)", -40, 40, 0, key="cad_elev")
    pressure = b2.slider("Mental pressure (1-10)", 1, 10, 5, key="cad_press")
    miss_idx = C.MISSES.index(cfg.typical_miss) if cfg.typical_miss in C.MISSES else 0
    miss = b3.selectbox("Typical miss", C.MISSES, index=miss_idx, key="cad_miss")

    c1, c2 = st.columns([1.2, 1.8])
    lie = c1.selectbox("Lie / Turf", list(RF.LIE_CONDITIONS), key="cad_lie")
    bag_mode = c2.radio("Bag mode", ["Full Bag", "🏆 3-Club Challenge (3W / 7I / 60°)"], horizontal=True, key="cad_bag_mode")
    lie_delta_m, lie_tip = RF.LIE_CONDITIONS.get(lie, (0.0, ""))

    with st.expander("📍 GPS Rangefinder & Shot Tracker", expanded=pro_hole.has_green_gps):
        caddy_gps_res = GPS.gps_locator_widget(show_mapper_buttons=False, hole_label=f"Hole {pro_h}", key="caddy_gps")
        live_fix = ingest_gps_fix(caddy_gps_res)
        mapped_targets = MP.hole_green_targets(pro_hole)
        base_lat = float(cfg.latitude) if cfg.latitude is not None else -33.2911
        base_lon = float(cfg.longitude) if cfg.longitude is not None else 151.2378
        default_plat = live_fix.lat if live_fix is not None else base_lat - 0.0012
        default_plon = live_fix.lon if live_fix is not None else base_lon
        default_glat = mapped_targets.middle_lat if mapped_targets is not None else base_lat
        default_glon = mapped_targets.middle_lon if mapped_targets is not None else base_lon

        with st.expander("Manual Lat/Lon Override", expanded=False):
            g1, g2, g3, g4 = st.columns(4)
            p_lat = g1.number_input("Player Lat", value=default_plat, format="%.6f", step=0.0001, key="rf_plat")
            p_lon = g2.number_input("Player Lon", value=default_plon, format="%.6f", step=0.0001, key="rf_plon")
            g_lat = g3.number_input("Green Mid Lat", value=default_glat, format="%.6f", step=0.0001, key="rf_glat")
            g_lon = g4.number_input("Green Mid Lon", value=default_glon, format="%.6f", step=0.0001, key="rf_glon")

        player_fix = live_fix or RF.GPSFix(lat=p_lat, lon=p_lon, accuracy_m=5.0)
        targets_use = mapped_targets or RF.GreenTargets(middle_lat=g_lat, middle_lon=g_lon)
        rf_reading = RF.compute_rangefinder_reading(
            player_fix,
            targets_use,
            wind_kmh=wind_kmh,
            wind_dir=wind_dir_manual,
            wind_dir_deg=wind_dir_deg if use_live_wind else None,
            elevation_override_m=float(elevation) if elevation != 0 or player_fix.elevation_m is None or targets_use.green_elevation_m is None else None,
            lie=lie,
        )
        r1, r2, r3, r4 = st.columns(4)
        r1.metric("Front", f"{rf_reading.front_m} m", f"plays {rf_reading.plays_like_front_m} m", delta_color="off")
        r2.metric("Middle", f"{rf_reading.middle_m} m", f"plays {rf_reading.plays_like_middle_m} m", delta_color="off")
        r3.metric("Back", f"{rf_reading.back_m} m", f"plays {rf_reading.plays_like_back_m} m", delta_color="off")
        r4.metric("Bearing", f"{rf_reading.compass} ({rf_reading.bearing_deg:.0f}°)", rf_reading.accuracy_badge, delta_color="off")

        sb1, sb2, sb3 = st.columns(3)
        if sb1.button("📌 Use GPS Middle Distance", key="rf_use_mid", width="stretch"):
            ss.cad_dist = max(10, min(650, rf_reading.middle_m))
            ss.cad_shot_bearing = rf_reading.compass
            if rf_reading.elevation_delta_m:
                ss.cad_elev = int(round(max(-40.0, min(40.0, rf_reading.elevation_delta_m))))
            st.rerun()
        if sb2.button("⛳ Mark Ball (Start Shot)", key="rf_mark_start", width="stretch"):
            ss.rf_shot_start = player_fix
        if sb3.button("📏 Measure Shot", key="rf_measure_shot", width="stretch") and ss.get("rf_shot_start"):
            shot_m = RF.measure_shot_m(ss.rf_shot_start, player_fix)
            st.success(f"Measured shot distance: **{shot_m} m**")

    if bag_mode.startswith("🏆"):
        tc1, tc2, tc3 = st.columns(3)
        w3_c = tc1.number_input("3 Wood carry (m)", 120, 260, 190, 5, key="tc_3w")
        i7_c = tc2.number_input("7 Iron carry (m)", 80, 190, 135, 5, key="tc_7i")
        w60_c = tc3.number_input("60° Wedge carry (m)", 30, 110, 65, 5, key="tc_60")
        three_bag = [["3 Wood", int(w3_c)], ["7 Iron", int(i7_c)], ["60° Wedge", int(w60_c)]]
        if use_live_wind and live_wind and wind_dir_deg is not None and shot_bearing_deg is not None:
            pl_total = C.wind_plays_like(distance, wind_kmh, wind_dir_deg, shot_bearing_deg, elevation, gust_kmh).plays_like_m + lie_delta_m
        else:
            pl_total = C.plays_like(distance, wind_kmh, wind_dir_manual, elevation) + lie_delta_m
        tc_shot = RF.recommend_three_club_shot(pl_total, three_clubs=three_bag, lie=lie, wind_kmh=wind_kmh, pressure=pressure)
        m1, m2 = st.columns(2)
        with m1:
            st.metric("3-Club Play", tc_shot.club, f"{tc_shot.shot_type} · plays like {tc_shot.plays_like_m} m", delta_color="off")
            st.info(f"**Feel:** {tc_shot.swing_feel}  \n{tc_shot.strategy}" + (f"  \n🧭 {tc_shot.lie_tip}" if tc_shot.lie_tip else ""))
            st.caption(tc_shot.next_shot)
        with m2:
            st.warning(C.mental_state(pressure))
    else:
        adv = C.get_caddy_advice(
            cfg.clubs,
            pro_hole.par,
            distance,
            wind_kmh=wind_kmh,
            wind_dir=wind_dir_manual,
            pressure=pressure,
            miss=miss,
            elevation_m=elevation + lie_delta_m,
            wind_dir_deg=wind_dir_deg,
            shot_bearing_deg=shot_bearing_deg,
            gust_kmh=gust_kmh,
        )
        m1, m2 = st.columns(2)
        with m1:
            st.metric("Recommended club", adv.club, f"plays like {adv.plays_like_m} m (carry {adv.carry_m} m)", delta_color="off")
            if adv.wind_adjustment:
                wa = adv.wind_adjustment
                sign = "+" if wa.wind_effect_m >= 0 else ""
                gust_part = f" · in gusts: **{round(wa.gust_plays_like_m)} m**" if wa.gust_plays_like_m is not None else ""
                st.markdown(f"💨 **{wa.relative_label}** ({sign}{round(wa.wind_effect_m)} m wind effect{gust_part})")
            st.info(adv.strategy + (f"  \n{adv.aim_tip}" if adv.aim_tip else "") + (f"  \n🧭 {lie_tip}" if lie_tip else ""))
            st.caption(adv.next_shot)
        with m2:
            st.warning(C.mental_state(pressure))


# ==============================================================================
# MODE 4: SWING BIOMETRICS & "THE MAN IN BLACK" VISUAL MOTION LAB
# ==============================================================================
with mode_bio:
    SB.render_swing_biometrics_lab()

