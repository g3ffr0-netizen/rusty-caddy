"""Streamlit Tour Mental Coach UI: Think Box / Play Box, 10-Second Flush & Routine Commitment Tracker."""
from __future__ import annotations

import html
import json
import streamlit as st

from caddy import mental as M


def _mental_reset_html(active_cue: str) -> str:
    """Self-contained interactive HTML5/SVG Tour Mental Coach studio (zero external URLs)."""
    think_js = json.dumps(M.THINK_BOX_STEPS)
    play_js = json.dumps(M.PLAY_BOX_STEPS)
    prompts_js = json.dumps(M.FLUSH_PROMPTS)
    safe_cue = html.escape(active_cue or "Turn · Drop · Post")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }}
  body {{ background: #0B1410; color: #F1F5F9; padding: 8px; }}
  .grid {{
    display: grid;
    grid-template-columns: 1.25fr 1fr;
    gap: 12px;
  }}
  @media (max-width: 720px) {{ .grid {{ grid-template-columns: 1fr; }} }}
  .card {{
    background: linear-gradient(160deg, #0E1914 0%, #12211A 100%);
    border: 1px solid #253D32;
    border-radius: 14px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 8px;
  }}
  .kicker {{
    font-size: 10.5px;
    font-weight: 800;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #34D399;
  }}
  .title {{
    font-size: 16px;
    font-weight: 900;
    color: #FFFFFF;
  }}
  .two-box {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
  }}
  @media (max-width: 520px) {{ .two-box {{ grid-template-columns: 1fr; }} }}
  .sub-box {{
    background: #0A120E;
    border: 1px solid #243B31;
    border-radius: 10px;
    padding: 8px 9px;
  }}
  .sub-hdr {{
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    color: #7DD3FC;
    margin-bottom: 6px;
  }}
  .sub-hdr.play {{ color: #FDE68A; }}
  .chk-row {{
    display: flex;
    align-items: flex-start;
    gap: 7px;
    margin-bottom: 6px;
    font-size: 12px;
    line-height: 1.32;
    color: #CBD5E1;
    cursor: pointer;
    user-select: none;
  }}
  .chk-row input {{
    margin-top: 2px;
    accent-color: #10B981;
    width: 15px;
    height: 15px;
    flex-shrink: 0;
    cursor: pointer;
  }}
  .chk-row.done {{ color: #6EE7B7; font-weight: 700; }}
  .cue-strip {{
    background: #064E3B;
    border: 1px solid #34D399;
    border-radius: 8px;
    padding: 6px 10px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }}
  .cue-val {{ font-size: 13px; font-weight: 900; color: #FFFFFF; }}
  .status-pill {{
    text-align: center;
    font-size: 12px;
    font-weight: 800;
    padding: 7px 10px;
    border-radius: 8px;
    background: #13201A;
    border: 1px solid #2D473C;
    color: #94A3B8;
  }}
  .status-pill.locked {{
    background: #059669;
    border-color: #6EE7B7;
    color: #FFFFFF;
  }}
  .flush-stage {{
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 6px;
  }}
  .prompt-box {{
    background: #0A120E;
    border: 1px solid #2D473C;
    border-left: 3px solid #F59E0B;
    border-radius: 8px;
    padding: 8px 10px;
    font-size: 12.5px;
    font-weight: 700;
    color: #FDE68A;
    min-height: 44px;
    display: flex;
    align-items: center;
    justify-content: center;
    width: 100%;
  }}
  button {{
    cursor: pointer;
    background: #172720;
    color: #E2E8F0;
    border: 1px solid #2D473C;
    border-radius: 8px;
    padding: 7px 12px;
    font-size: 12.5px;
    font-weight: 800;
    transition: all 0.14s ease;
  }}
  button.primary {{
    background: #059669;
    border-color: #34D399;
    color: #FFFFFF;
    width: 100%;
    padding: 10px 14px;
    font-size: 13.5px;
  }}
  button:hover {{ border-color: #34D399; color: #FFFFFF; }}
</style>
</head>
<body>
<div class="grid">
  <div class="card">
    <div>
      <div class="kicker">Tour Mental Routine</div>
      <div class="title">Think Box &rarr; Play Box</div>
    </div>

    <div class="two-box">
      <div class="sub-box">
        <div class="sub-hdr">1. Think Box (Behind Ball)</div>
        <div id="thinkList"></div>
      </div>
      <div class="sub-box">
        <div class="sub-hdr play">2. Play Box (Zero Doubt)</div>
        <div id="playList"></div>
      </div>
    </div>

    <div class="cue-strip">
      <span style="font-size:11px;font-weight:800;color:#A7F3D0;">ACTIVE FEEL:</span>
      <span class="cue-val">{safe_cue}</span>
      <button onclick="resetRoutine()" style="padding:4px 8px;font-size:11px;">Reset</button>
    </div>

    <div id="routineStatus" class="status-pill">Tick off steps 1–6 so you never skip under pressure.</div>
  </div>

  <div class="card">
    <div>
      <div class="kicker">Reset After Any Blow-Up</div>
      <div class="title">10-Second Bad Shot Flush</div>
    </div>

    <div class="flush-stage">
      <svg viewBox="0 0 150 150" width="140" height="140">
        <circle cx="75" cy="75" r="56" fill="#09110D" stroke="#253D32" stroke-width="6" />
        <circle id="flushRing" cx="75" cy="75" r="56" fill="none" stroke="#34D399" stroke-width="6"
                stroke-linecap="round" stroke-dasharray="351.86" stroke-dashoffset="351.86"
                transform="rotate(-90 75 75)" />
        <circle id="breathOrb" cx="75" cy="75" r="24" fill="rgba(52,211,153,0.22)" stroke="#38BDF8" stroke-width="2" />
        <text id="flushTimer" x="75" y="72" text-anchor="middle" font-size="22" font-weight="900" fill="#FFFFFF">10.0s</text>
        <text id="flushPhase" x="75" y="91" text-anchor="middle" font-size="10.5" font-weight="800" fill="#7DD3FC">READY</text>
      </svg>

      <div id="flushPrompt" class="prompt-box">Tap below right after a bad shot or double bogey.</div>
    </div>

    <button id="flushBtn" class="primary" onclick="startFlush()">💨 10-Second Bad Shot Flush</button>
  </div>
</div>

<script>
const THINK_STEPS = {think_js};
const PLAY_STEPS = {play_js};
const FLUSH_PROMPTS = {prompts_js};

let promptIdx = 0;
let flushTimerId = null;

function buildList(elId, steps, prefix) {{
  const wrap = document.getElementById(elId);
  wrap.innerHTML = "";
  steps.forEach((txt, i) => {{
    const lbl = document.createElement("label");
    lbl.className = "chk-row";
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.id = prefix + "_" + i;
    cb.onchange = () => {{
      lbl.className = cb.checked ? "chk-row done" : "chk-row";
      updateRoutineStatus();
    }};
    const span = document.createElement("span");
    span.textContent = txt;
    lbl.appendChild(cb);
    lbl.appendChild(span);
    wrap.appendChild(lbl);
  }});
}}

function updateRoutineStatus() {{
  const all = Array.from(document.querySelectorAll('#thinkList input, #playList input'));
  const ticked = all.filter(c => c.checked).length;
  const st = document.getElementById("routineStatus");
  if (ticked === all.length && all.length > 0) {{
    st.textContent = "✅ LOCKED IN — PULL THE TRIGGER!";
    st.className = "status-pill locked";
  }} else {{
    st.textContent = `${{ticked}} / ${{all.length}} locked — finish Think Box before stepping in.`;
    st.className = "status-pill";
  }}
}}

function resetRoutine() {{
  document.querySelectorAll('#thinkList input, #playList input').forEach(c => {{
    c.checked = false;
    c.parentElement.className = "chk-row";
  }});
  updateRoutineStatus();
}}

function startFlush() {{
  if (flushTimerId) cancelAnimationFrame(flushTimerId);
  const promptEl = document.getElementById("flushPrompt");
  promptEl.textContent = FLUSH_PROMPTS[promptIdx % FLUSH_PROMPTS.length];
  promptIdx += 1;

  const btn = document.getElementById("flushBtn");
  btn.textContent = "Restart 10-Sec Flush";

  const ring = document.getElementById("flushRing");
  const orb = document.getElementById("breathOrb");
  const timerTxt = document.getElementById("flushTimer");
  const phaseTxt = document.getElementById("flushPhase");
  const circ = 2 * Math.PI * 56;
  const start = performance.now();
  const durMs = 10000;

  function step(now) {{
    const elapsedMs = now - start;
    const elapsedSec = Math.min(elapsedMs / 1000.0, 10.0);
    const rem = Math.max(0.0, 10.0 - elapsedSec);
    const frac = elapsedSec / 10.0;
    ring.setAttribute("stroke-dashoffset", (circ * (1 - frac)).toFixed(2));
    timerTxt.textContent = rem.toFixed(1) + "s";

    if (elapsedSec < 3.0) {{
      const r = 20 + (elapsedSec / 3.0) * 18;
      orb.setAttribute("r", r.toFixed(1));
      orb.setAttribute("stroke", "#38BDF8");
      phaseTxt.textContent = "INHALE NOSE";
      phaseTxt.setAttribute("fill", "#7DD3FC");
    }} else if (elapsedSec < 4.5) {{
      const r = 38 + ((elapsedSec - 3.0) / 1.5) * 6;
      orb.setAttribute("r", r.toFixed(1));
      orb.setAttribute("stroke", "#F59E0B");
      phaseTxt.textContent = "TOP-UP SIP";
      phaseTxt.setAttribute("fill", "#FDE68A");
    }} else if (elapsedSec < 10.0) {{
      const r = 44 - ((elapsedSec - 4.5) / 5.5) * 24;
      orb.setAttribute("r", r.toFixed(1));
      orb.setAttribute("stroke", "#34D399");
      phaseTxt.textContent = "SLOW EXHALE";
      phaseTxt.setAttribute("fill", "#6EE7B7");
    }} else {{
      ring.setAttribute("stroke-dashoffset", "0");
      orb.setAttribute("r", "24");
      timerTxt.textContent = "DONE";
      phaseTxt.textContent = "FLUSHED";
      phaseTxt.setAttribute("fill", "#34D399");
      promptEl.textContent = "✅ FLUSHED — FRESH HOLE! Stick to your Think Box.";
      btn.textContent = "💨 10-Second Bad Shot Flush";
      flushTimerId = null;
      return;
    }}
    flushTimerId = requestAnimationFrame(step);
  }}
  flushTimerId = requestAnimationFrame(step);
}}

buildList("thinkList", THINK_STEPS, "tk");
buildList("playList", PLAY_STEPS, "pl");
updateRoutineStatus();
</script>
</body>
</html>"""


def render_mental_coach_panel(active_cue: str, hole_num: int) -> None:
    """Render Tour Mental Coach interactive routine/flush studio + per-hole commitment tracker."""
    st.markdown("### 🧠 Tour Mental Coach — Routine & 10-Second Flush")
    st.iframe(_mental_reset_html(active_cue), height=430)

    if "routine_commitment" not in st.session_state:
        st.session_state["routine_commitment"] = {}
    records: dict[int, bool] = st.session_state["routine_commitment"]

    with st.container(border=True):
        st.markdown(f"**🎯 Hole {hole_num} Routine Commitment** *(Pros hit 90%+ to wipe out doubles)*")
        b1, b2, b3 = st.columns([1.2, 1.2, 0.8])
        if b1.button("✅ Stuck to Routine", key=f"btn_routine_yes_{hole_num}", type="primary", width="stretch"):
            records[int(hole_num)] = True
            st.rerun()
        if b2.button("❌ Skipped Routine", key=f"btn_routine_no_{hole_num}", type="secondary", width="stretch"):
            records[int(hole_num)] = False
            st.rerun()
        if b3.button("🧹 Clear", key=f"btn_routine_clr_{hole_num}", type="secondary", width="stretch"):
            records.pop(int(hole_num), None)
            st.rerun()

        summary = M.summarize_commitment(records)
        c1, c2, c3 = st.columns(3)
        c1.metric("Commitment %", f"{summary.pct:.0f}%", f"{summary.committed_holes}/{summary.tracked_holes} holes", delta_color="off")
        c2.metric("Active Streak", f"{summary.current_streak} holes", delta_color="off")
        c3.metric("Mental Grade", summary.grade, delta_color="off")
