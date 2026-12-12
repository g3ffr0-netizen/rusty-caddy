"""Streamlit Swing Biometrics Tab: Hand/Eye Dominance, 'Man in Black' Motion Coach & Phone Video Lab."""
from __future__ import annotations

import json
import streamlit as st

from caddy import biometrics as B


def _man_in_black_html(swing_side: str, dominant_eye: str, dominant_hand: str) -> str:
    """Self-contained interactive HTML5/SVG Man-in-Black visual motion studio (zero external URLs)."""
    lessons_json = json.dumps(B.lesson_dict_list())
    side_js = json.dumps(swing_side)
    eye_js = json.dumps(dominant_eye)
    hand_js = json.dumps(dominant_hand)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }}
  body {{ background: #0B1410; color: #F1F5F9; padding: 10px; }}
  .studio {{
    background: linear-gradient(160deg, #0E1914 0%, #111F19 100%);
    border: 1px solid #243B31;
    border-radius: 14px;
    padding: 12px;
  }}
  .lvl-bar {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; align-items: center; }}
  .tab-bar {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }}
  button {{
    cursor: pointer;
    background: #172720;
    color: #CBD5E1;
    border: 1px solid #2D473C;
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 12px;
    font-weight: 700;
    transition: all 0.14s ease;
  }}
  button:hover {{ border-color: #34D399; color: #FFFFFF; }}
  button.active {{ background: #059669; border-color: #34D399; color: #FFFFFF; }}
  button.lvl-active {{ background: #0EA5E9; border-color: #7DD3FC; color: #0B1410; }}
  button.fulcrum-on {{ background: #92400E; border-color: #F59E0B; color: #FEF3C7; }}
  .stage {{
    display: grid;
    grid-template-columns: 1.55fr 1fr;
    gap: 12px;
    align-items: stretch;
  }}
  @media (max-width: 720px) {{ .stage {{ grid-template-columns: 1fr; }} }}
  .canvas-card {{
    background: radial-gradient(circle at 50% 30%, #1C2E26 0%, #09110D 85%);
    border: 1px solid #253D32;
    border-radius: 12px;
    padding: 10px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .feel-pill {{
    text-align: center;
    font-size: 18px;
    font-weight: 900;
    letter-spacing: 0.04em;
    color: #34D399;
    margin-bottom: 4px;
  }}
  .phase-sub {{
    text-align: center;
    font-size: 12px;
    color: #94A3B8;
    min-height: 18px;
  }}
  .side-col {{
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .panel {{
    background: #13201A;
    border: 1px solid #253D32;
    border-radius: 12px;
    padding: 10px;
  }}
  .panel-title {{
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #94A3B8;
    margin-bottom: 6px;
  }}
  .controls {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
    margin-top: 10px;
    background: #13201A;
    border: 1px solid #253D32;
    border-radius: 10px;
    padding: 8px 10px;
  }}
  input[type="range"] {{ flex: 1; accent-color: #34D399; min-width: 120px; cursor: pointer; }}
</style>
</head>
<body>
<div class="studio">
  <div class="lvl-bar">
    <span style="font-size:11px;font-weight:800;color:#94A3B8;text-transform:uppercase;">Progression:</span>
    <button id="lvl-0" onclick="setMaxLevel(0)">Level 0 · First-Timer</button>
    <button id="lvl-1" onclick="setMaxLevel(1)">Level 1 · Foundations</button>
    <button id="lvl-2" class="lvl-active" onclick="setMaxLevel(2)">Level 2 · X-Force &amp; Whip</button>
    <button id="lvl-3" onclick="setMaxLevel(3)">Level 3 · Tour Post-Up</button>
    <button id="fulcrumBtn" class="fulcrum-on" style="margin-left:auto;" onclick="toggleFulcrums()">🔥 Fulcrum Points: ON</button>
  </div>

  <div id="lessonTabs" class="tab-bar"></div>

  <div class="stage">
    <div class="canvas-card">
      <div id="feelOverlay" class="feel-pill">SET ONCE. ZERO FLIP.</div>
      <div id="motionCaption" class="phase-sub">Set grip at address. Turn chest back. Pull straight back through.</div>
      <svg id="mibSvg" viewBox="0 0 380 280" width="100%" style="max-height:290px;">
        <!-- Ground line -->
        <line x1="25" y1="248" x2="355" y2="248" stroke="#2D473C" stroke-width="2" />
        <ellipse cx="190" cy="250" rx="85" ry="6" fill="rgba(52,211,153,0.08)" />
        <!-- Ball & target line -->
        <circle id="ballDot" cx="198" cy="244" r="4.5" fill="#F8FAFC" />
        <!-- Swing plane ghost guide -->
        <line id="planeLine" x1="115" y1="78" x2="225" y2="246" stroke="rgba(56,189,248,0.22)" stroke-width="2" stroke-dasharray="5,4" />
        <!-- Man in Black group (mirrors via scaleX if Left swing) -->
        <g id="golferRig">
          <!-- X-Pattern / Ground Force cue arrows -->
          <line id="grfArrow" x1="168" y1="246" x2="168" y2="195" stroke="#34D399" stroke-width="3" stroke-dasharray="4,3" opacity="0" />
          <!-- Back leg (trail) -->
          <polyline id="trailLeg" points="212,155 216,200 218,246" fill="none" stroke="#050806" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" />
          <polyline id="trailLegTrim" points="212,155 216,200 218,246" fill="none" stroke="#334155" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
          <!-- Front leg (lead) -->
          <polyline id="leadLeg" points="172,155 170,200 166,246" fill="none" stroke="#050806" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" />
          <polyline id="leadLegTrim" points="172,155 170,200 166,246" fill="none" stroke="#34D399" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
          <!-- Fulcrum 0: Little Rock (Posted Lead Leg anchor + brace highlight) -->
          <g id="fulcrumLittleRock">
            <polyline id="rockBrace" points="166,246 170,200 174,156" fill="none" stroke="#34D399" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity="0.35" />
            <circle id="rockOuter" cx="170" cy="200" r="14" fill="rgba(52,211,153,0.16)" stroke="#34D399" stroke-width="2" />
            <circle id="rockInner" cx="170" cy="200" r="5" fill="#34D399" />
          </g>
          <!-- Torso (Man in Black) -->
          <polygon id="torsoPoly" points="168,94 216,94 212,158 172,158" fill="#050806" stroke="#475569" stroke-width="1.6" />
          <!-- Fulcrum shoulder glow -->
          <circle id="hubGlow" cx="172" cy="96" r="8" fill="none" stroke="#38BDF8" stroke-width="2.5" opacity="0" />
          <!-- Fulcrum #1: Lead Shoulder Hub -->
          <g id="fulcrumHub">
            <circle id="hubOuter" cx="172" cy="96" r="13" fill="rgba(56,189,248,0.18)" stroke="#38BDF8" stroke-width="2" />
            <circle id="hubInner" cx="172" cy="96" r="4.5" fill="#38BDF8" />
          </g>
          <!-- Head + Hat brim -->
          <circle id="headCircle" cx="192" cy="68" r="15" fill="#050806" stroke="#64748B" stroke-width="1.6" />
          <line id="chinIndicator" x1="184" y1="73" x2="196" y2="73" stroke="#38BDF8" stroke-width="2.5" opacity="0.9" />
          <!-- Trail Arm -->
          <polyline id="trailArm" points="212,98 206,128 190,145" fill="none" stroke="#111827" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" />
          <!-- Lead Arm (dominant fulcrum lever) -->
          <polyline id="leadArm" points="172,98 180,126 190,145" fill="none" stroke="#050806" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" />
          <polyline id="leadArmTrim" points="172,98 180,126 190,145" fill="none" stroke="#38BDF8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
          <!-- Fulcrum #2: Crowbar Wrist Whip + Golden Lever Trace -->
          <g id="fulcrumCrowbar">
            <polyline id="crowbarLever" points="172,96 190,145 198,242" fill="none" stroke="#F59E0B" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.22" />
            <circle id="crowbarOuter" cx="190" cy="145" r="13" fill="rgba(245,158,11,0.18)" stroke="#F59E0B" stroke-width="2" />
            <circle id="crowbarInner" cx="190" cy="145" r="4.5" fill="#F59E0B" />
          </g>
          <!-- Hands & Club -->
          <circle id="handsDot" cx="190" cy="145" r="6" fill="#0F172A" stroke="#F59E0B" stroke-width="2" />
          <line id="clubShaft" x1="190" y1="145" x2="198" y2="242" stroke="#E2E8F0" stroke-width="3" stroke-linecap="round" />
          <ellipse id="clubHead" cx="198" cy="242" rx="7" ry="4" fill="#34D399" />
        </g>
        <!-- Unmirrored Crisp Fulcrum Tags (so Left swingers never see backwards text) -->
        <g id="fulcrumTags" font-family="system-ui, -apple-system, sans-serif" font-weight="800" font-size="8.5">
          <g id="tagRock">
            <rect x="82" y="191" width="70" height="16" rx="4" fill="rgba(6,11,8,0.88)" stroke="#34D399" stroke-width="1" />
            <text x="117" y="202" fill="#6EE7B7" text-anchor="middle">LITTLE ROCK</text>
          </g>
          <g id="tagHub">
            <rect x="92" y="84" width="54" height="16" rx="4" fill="rgba(6,11,8,0.88)" stroke="#38BDF8" stroke-width="1" />
            <text x="119" y="95" fill="#7DD3FC" text-anchor="middle">HUB #1</text>
          </g>
          <g id="tagCrowbar">
            <rect x="208" y="137" width="76" height="16" rx="4" fill="rgba(6,11,8,0.88)" stroke="#F59E0B" stroke-width="1" />
            <text x="246" y="148" fill="#FDE68A" text-anchor="middle">CROWBAR #2</text>
          </g>
        </g>
      </svg>
    </div>

    <div class="side-col">
      <div class="panel">
        <div class="panel-title">Live Overhead "X-Pattern" Foot Pressure</div>
        <svg viewBox="0 0 240 138" width="100%">
          <!-- Left Shoe (Lead for Right-hander) -->
          <rect x="26" y="18" width="52" height="102" rx="22" fill="#0B1410" stroke="#475569" stroke-width="2" />
          <text x="52" y="12" font-size="10" font-weight="700" fill="#94A3B8" text-anchor="middle" id="lblLeadFoot">LEAD FOOT</text>
          <circle id="padFrontLead" cx="52" cy="44" r="15" fill="#38BDF8" opacity="0.45" />
          <circle id="padBackLead"  cx="52" cy="96" r="15" fill="#34D399" opacity="0.2" />
          <!-- Right Shoe (Trail for Right-hander) -->
          <rect x="162" y="18" width="52" height="102" rx="22" fill="#0B1410" stroke="#475569" stroke-width="2" />
          <text x="188" y="12" font-size="10" font-weight="700" fill="#94A3B8" text-anchor="middle" id="lblTrailFoot">TRAIL FOOT</text>
          <circle id="padFrontTrail" cx="188" cy="44" r="15" fill="#F59E0B" opacity="0.2" />
          <circle id="padBackTrail"  cx="188" cy="96" r="15" fill="#34D399" opacity="0.45" />
          <!-- Diagonal X torque guides -->
          <line id="xBackLine" x1="52" y1="44" x2="188" y2="96" stroke="#38BDF8" stroke-width="2.5" stroke-dasharray="4,3" opacity="0.3" />
          <line id="xDownLine" x1="188" y1="44" x2="52" y2="96" stroke="#34D399" stroke-width="3" opacity="0.3" />
        </svg>
        <div id="xStatus" style="text-align:center;font-size:12px;font-weight:700;color:#E2E8F0;margin-top:2px;">Address: 50 / 50 Thin-Ice Balance</div>
      </div>

      <div class="panel">
        <div class="panel-title">Your Wiring &amp; Fulcrum Match ({swing_side} Swing)</div>
        <div style="font-size:12px;color:#CBD5E1;line-height:1.45;">
          <div><strong>Hand:</strong> {dominant_hand} · <strong>Eye:</strong> {dominant_eye}</div>
          <div id="phaseBadge" style="margin-top:5px;font-weight:800;color:#F59E0B;">Phase: P1 Address</div>
          <div id="legState" style="margin-top:2px;font-size:11.5px;color:#34D399;">Lead Leg: Soft Athletic Flex</div>
          <div id="fulcrumReadout" style="margin-top:5px;padding:5px 7px;border-radius:7px;background:#0D1712;border:1px solid #253D32;font-size:11.5px;font-weight:700;color:#FDE68A;">
            Coil -> Drop Crowbar #2 -> Post Little Rock &amp; Whip!
          </div>
          <div style="margin-top:5px;font-size:10.5px;color:#94A3B8;">
            <span style="color:#6EE7B7;">● Little Rock (Leg)</span> · <span style="color:#7DD3FC;">● Hub #1 (Shoulder)</span> · <span style="color:#FDE68A;">● Crowbar #2 (Hands)</span>
          </div>
        </div>
      </div>
    </div>
  </div>

  <div class="controls">
    <button id="playBtn" onclick="togglePlay()" class="active">Pause</button>
    <button id="spd-025" onclick="setSpeed(0.25)">0.25x</button>
    <button id="spd-05" onclick="setSpeed(0.5)" class="active">0.5x</button>
    <button id="spd-10" onclick="setSpeed(1.0)">1.0x</button>
    <span style="font-size:11px;color:#94A3B8;margin-left:4px;">Phase:</span>
    <input id="phaseSlider" type="range" min="0" max="100" value="0" oninput="scrubPhase(this.value)">
  </div>
</div>

<script>
const LESSONS = {lessons_json};
const SWING_SIDE = {side_js};
const DOM_EYE = {eye_js};
const DOM_HAND = {hand_js};

let maxLevel = 2;
let showFulcrums = true;
let activeId = LESSONS[0].id;
let playing = true;
let speed = 0.5;
let phase = 0.0; // 0..1 cycle
let lastTs = null;

// Keyframes across 0..1:
// 0.00 P1 Address, 0.25 P3 Backswing, 0.42 P4 Top, 0.56 P5/6 Slot, 0.68 P7 Impact, 0.80 P8 Extension, 0.94 P9 Finish
const KEYFRAMES = [
  {{ t: 0.00, label: "P1 Address",       shL:[172,96], shR:[212,96], hipL:[174,156], hipR:[210,156], lKnee:[170,200], rKnee:[216,200], lFoot:[166,246], rFoot:[218,246], hands:[190,145], clubEnd:[198,242], chinX:188, fl:0.55, bl:0.35, ft:0.35, bt:0.55, straight:false }},
  {{ t: 0.24, label: "P3 Half Back",     shL:[182,95], shR:[216,92], hipL:[182,155], hipR:[214,154], lKnee:[178,200], rKnee:[218,198], lFoot:[166,246], rFoot:[218,246], hands:[230,126], clubEnd:[298,88],  chinX:196, fl:0.85, bl:0.15, ft:0.20, bt:0.90, straight:false }},
  {{ t: 0.42, label: "P4 Top of Coil",   shL:[196,96], shR:[218,90], hipL:[188,155], hipR:[216,154], lKnee:[182,200], rKnee:[218,197], lFoot:[166,246], rFoot:[218,246], hands:[222,74],  clubEnd:[156,50],  chinX:200, fl:0.90, bl:0.15, ft:0.15, bt:0.95, straight:false }},
  {{ t: 0.56, label: "P6 Delivery Slot", shL:[176,97], shR:[212,96], hipL:[172,155], hipR:[206,156], lKnee:[168,198], rKnee:[208,200], lFoot:[166,246], rFoot:[218,246], hands:[206,130], clubEnd:[278,108], chinX:192, fl:0.20, bl:0.95, ft:0.85, bt:0.15, straight:false }},
  {{ t: 0.68, label: "P7 Impact",        shL:[166,94], shR:[208,100],hipL:[164,152], hipR:[202,156], lKnee:[164,196], rKnee:[200,202], lFoot:[166,246], rFoot:[214,244], hands:[178,142], clubEnd:[196,242], chinX:190, fl:0.15, bl:1.00, ft:0.85, bt:0.10, straight:true  }},
  {{ t: 0.80, label: "P8 Extension",     shL:[164,92], shR:[204,96], hipL:[164,150], hipR:[198,155], lKnee:[165,195], rKnee:[192,204], lFoot:[166,246], rFoot:[210,238], hands:[150,126], clubEnd:[86,86],   chinX:184, fl:0.15, bl:0.98, ft:0.70, bt:0.10, straight:true  }},
  {{ t: 0.94, label: "P9 Balanced Finish",shL:[168,92], shR:[198,95], hipL:[166,151], hipR:[194,154], lKnee:[166,196], rKnee:[188,204], lFoot:[166,246], rFoot:[208,236], hands:[188,68],  clubEnd:[258,86],  chinX:178, fl:0.15, bl:0.95, ft:0.35, bt:0.08, straight:true  }},
  {{ t: 1.00, label: "P1 Reset",         shL:[172,96], shR:[212,96], hipL:[174,156], hipR:[210,156], lKnee:[170,200], rKnee:[216,200], lFoot:[166,246], rFoot:[218,246], hands:[190,145], clubEnd:[198,242], chinX:188, fl:0.55, bl:0.35, ft:0.35, bt:0.55, straight:false }}
];

function lerp(a, b, f) {{ return a + (b - a) * f; }}
function lerpPt(p1, p2, f) {{ return [lerp(p1[0], p2[0], f), lerp(p1[1], p2[1], f)]; }}

function sampleFrame(t) {{
  for (let i = 0; i < KEYFRAMES.length - 1; i++) {{
    const a = KEYFRAMES[i], b = KEYFRAMES[i+1];
    if (t >= a.t && t <= b.t) {{
      const f = (t - a.t) / Math.max(b.t - a.t, 1e-6);
      return {{
        label: f < 0.5 ? a.label : b.label,
        shL: lerpPt(a.shL, b.shL, f),
        shR: lerpPt(a.shR, b.shR, f),
        hipL: lerpPt(a.hipL, b.hipL, f),
        hipR: lerpPt(a.hipR, b.hipR, f),
        lKnee: lerpPt(a.lKnee, b.lKnee, f),
        rKnee: lerpPt(a.rKnee, b.rKnee, f),
        lFoot: lerpPt(a.lFoot, b.lFoot, f),
        rFoot: lerpPt(a.rFoot, b.rFoot, f),
        hands: lerpPt(a.hands, b.hands, f),
        clubEnd: lerpPt(a.clubEnd, b.clubEnd, f),
        chinX: lerp(a.chinX, b.chinX, f),
        fl: lerp(a.fl, b.fl, f),
        bl: lerp(a.bl, b.bl, f),
        ft: lerp(a.ft, b.ft, f),
        bt: lerp(a.bt, b.bt, f),
        straight: f < 0.5 ? a.straight : b.straight
      }};
    }}
  }}
  return KEYFRAMES[0];
}}

function renderRig(t) {{
  const s = sampleFrame(t);
  const rig = document.getElementById("golferRig");
  rig.setAttribute("transform", SWING_SIDE === "Left" ? "translate(380,0) scale(-1,1)" : "");

  document.getElementById("torsoPoly").setAttribute("points",
    `${{s.shL[0]}},${{s.shL[1]}} ${{s.shR[0]}},${{s.shR[1]}} ${{s.hipR[0]}},${{s.hipR[1]}} ${{s.hipL[0]}},${{s.hipL[1]}}`);

  const leadPts = `${{s.hipL[0]}},${{s.hipL[1]}} ${{s.lKnee[0]}},${{s.lKnee[1]}} ${{s.lFoot[0]}},${{s.lFoot[1]}}`;
  const trailPts = `${{s.hipR[0]}},${{s.hipR[1]}} ${{s.rKnee[0]}},${{s.rKnee[1]}} ${{s.rFoot[0]}},${{s.rFoot[1]}}`;
  document.getElementById("leadLeg").setAttribute("points", leadPts);
  document.getElementById("leadLegTrim").setAttribute("points", leadPts);
  document.getElementById("trailLeg").setAttribute("points", trailPts);
  document.getElementById("trailLegTrim").setAttribute("points", trailPts);

  const lMid = lerpPt(s.shL, s.hands, 0.5);
  const rMid = lerpPt(s.shR, s.hands, 0.5);
  const lArmPts = `${{s.shL[0]}},${{s.shL[1]}} ${{lMid[0]}},${{lMid[1]}} ${{s.hands[0]}},${{s.hands[1]}}`;
  document.getElementById("leadArm").setAttribute("points", lArmPts);
  document.getElementById("leadArmTrim").setAttribute("points", lArmPts);
  document.getElementById("trailArm").setAttribute("points",
    `${{s.shR[0]}},${{s.shR[1]}} ${{rMid[0]+8}},${{rMid[1]+4}} ${{s.hands[0]}},${{s.hands[1]}}`);

  document.getElementById("handsDot").setAttribute("cx", s.hands[0]);
  document.getElementById("handsDot").setAttribute("cy", s.hands[1]);
  const shaft = document.getElementById("clubShaft");
  shaft.setAttribute("x1", s.hands[0]); shaft.setAttribute("y1", s.hands[1]);
  shaft.setAttribute("x2", s.clubEnd[0]); shaft.setAttribute("y2", s.clubEnd[1]);
  document.getElementById("clubHead").setAttribute("cx", s.clubEnd[0]);
  document.getElementById("clubHead").setAttribute("cy", s.clubEnd[1]);

  // Chin indicator for eye dominance lesson
  const chin = document.getElementById("chinIndicator");
  chin.setAttribute("x1", s.chinX - 5); chin.setAttribute("x2", s.chinX + 5);
  chin.setAttribute("opacity", activeId === "chin_swivel" ? "1" : "0.45");

  // Motion-specific glow highlights
  const hub = document.getElementById("hubGlow");
  hub.setAttribute("cx", s.shL[0]); hub.setAttribute("cy", s.shL[1]);
  hub.setAttribute("opacity", activeId === "fulcrum_whip" ? "0.95" : "0");

  const grf = document.getElementById("grfArrow");
  grf.setAttribute("opacity", (activeId === "lead_leg_brake" && s.straight) ? "0.95" : "0");

  // Fulcrum Points (Little Rock + Hub #1 + Crowbar #2)
  const fVis = showFulcrums ? "1" : "0";
  document.getElementById("fulcrumLittleRock").setAttribute("opacity", fVis);
  document.getElementById("fulcrumHub").setAttribute("opacity", fVis);
  document.getElementById("fulcrumCrowbar").setAttribute("opacity", fVis);
  document.getElementById("fulcrumTags").setAttribute("opacity", fVis);

  const rockPts = `${{s.lFoot[0]}},${{s.lFoot[1]}} ${{s.lKnee[0]}},${{s.lKnee[1]}} ${{s.hipL[0]}},${{s.hipL[1]}}`;
  document.getElementById("rockBrace").setAttribute("points", rockPts);
  document.getElementById("rockBrace").setAttribute("stroke", s.straight ? "#FDE047" : "#34D399");
  document.getElementById("rockBrace").setAttribute("opacity", s.straight ? "0.85" : "0.28");
  document.getElementById("rockOuter").setAttribute("cx", s.lKnee[0]);
  document.getElementById("rockOuter").setAttribute("cy", s.lKnee[1]);
  document.getElementById("rockOuter").setAttribute("r", s.straight ? "17" : "12");
  document.getElementById("rockInner").setAttribute("cx", s.lKnee[0]);
  document.getElementById("rockInner").setAttribute("cy", s.lKnee[1]);

  document.getElementById("hubOuter").setAttribute("cx", s.shL[0]);
  document.getElementById("hubOuter").setAttribute("cy", s.shL[1]);
  document.getElementById("hubInner").setAttribute("cx", s.shL[0]);
  document.getElementById("hubInner").setAttribute("cy", s.shL[1]);

  const whipActive = (t >= 0.48 && t <= 0.80);
  const leverPts = `${{s.shL[0]}},${{s.shL[1]}} ${{s.hands[0]}},${{s.hands[1]}} ${{s.clubEnd[0]}},${{s.clubEnd[1]}}`;
  document.getElementById("crowbarLever").setAttribute("points", leverPts);
  document.getElementById("crowbarLever").setAttribute("opacity", whipActive ? "0.85" : "0.20");
  document.getElementById("crowbarOuter").setAttribute("cx", s.hands[0]);
  document.getElementById("crowbarOuter").setAttribute("cy", s.hands[1]);
  document.getElementById("crowbarOuter").setAttribute("r", whipActive ? "16" : "12");
  document.getElementById("crowbarInner").setAttribute("cx", s.hands[0]);
  document.getElementById("crowbarInner").setAttribute("cy", s.hands[1]);

  // Position unmirrored text labels cleanly next to each fulcrum
  const tx = (x) => (SWING_SIDE === "Left" ? 380 - x : x);
  const placeTag = (gId, rectX, rectY, w, textOffset) => {{
    const g = document.getElementById(gId);
    const rect = g.querySelector("rect");
    const txt = g.querySelector("text");
    rect.setAttribute("x", rectX);
    rect.setAttribute("y", rectY);
    txt.setAttribute("x", rectX + textOffset);
    txt.setAttribute("y", rectY + 11);
  }};
  const rkX = tx(s.lKnee[0]);
  const hbX = tx(s.shL[0]);
  const cbX = tx(s.hands[0]);
  placeTag("tagRock", SWING_SIDE === "Left" ? rkX + 16 : rkX - 84, s.lKnee[1] - 9, 70, 35);
  placeTag("tagHub", SWING_SIDE === "Left" ? hbX + 14 : hbX - 70, s.shL[1] - 12, 54, 27);
  placeTag("tagCrowbar", SWING_SIDE === "Left" ? cbX - 92 : cbX + 16, s.hands[1] - 8, 76, 38);

  const fReadout = document.getElementById("fulcrumReadout");
  if (t <= 0.06 || t >= 0.94) {{
    fReadout.textContent = "Address: Crowbar & Little Rock balanced — Turn, Drop, Post!";
  }} else if (t <= 0.45) {{
    fReadout.textContent = "Backswing Coil: Hub #1 coils smoothly back on the 45° rail.";
  }} else if (t < 0.62) {{
    fReadout.textContent = "Vertical Drop: Drop straight down — Crowbar #2 stays loaded!";
  }} else if (t <= 0.82) {{
    fReadout.textContent = "BOOM! Post Little Rock (Lead Leg) -> Crowbar #2 whips square!";
  }} else {{
    fReadout.textContent = "Balanced Finish: Energy transferred clean to target.";
  }}

  // X-Pattern Pressure Pads
  document.getElementById("padFrontLead").setAttribute("opacity", s.fl.toFixed(2));
  document.getElementById("padBackLead").setAttribute("opacity", s.bl.toFixed(2));
  document.getElementById("padFrontTrail").setAttribute("opacity", s.ft.toFixed(2));
  document.getElementById("padBackTrail").setAttribute("opacity", s.bt.toFixed(2));
  document.getElementById("xBackLine").setAttribute("opacity", t <= 0.45 && t > 0.05 ? "0.95" : "0.18");
  document.getElementById("xDownLine").setAttribute("opacity", (t > 0.45 && t < 0.90) ? "0.95" : "0.18");

  const xStat = document.getElementById("xStatus");
  if (t <= 0.06 || t >= 0.95) xStat.textContent = "Address: 50 / 50 Thin-Ice Balance";
  else if (t <= 0.45) xStat.textContent = "Backswing: Front-Lead + Back-Trail Load (X)";
  else xStat.textContent = "Downswing: Fire Back-Lead Heel + Post Up!";

  document.getElementById("phaseBadge").textContent = "Phase: " + s.label;
  const legEl = document.getElementById("legState");
  if (s.straight) {{
    legEl.textContent = "Lead Leg: POSTED STRAIGHT (GRF Brake Active)";
    legEl.style.color = "#34D399";
  }} else {{
    legEl.textContent = "Lead Leg: Coiled / Athletic Flex";
    legEl.style.color = "#38BDF8";
  }}
}}

function renderLessonButtons() {{
  const bar = document.getElementById("lessonTabs");
  bar.innerHTML = "";
  const unlocked = LESSONS.filter(l => l.level <= maxLevel);
  if (!unlocked.some(l => l.id === activeId)) activeId = unlocked[0].id;
  unlocked.forEach(l => {{
    const b = document.createElement("button");
    b.textContent = l.title;
    if (l.id === activeId) b.className = "active";
    b.onclick = () => {{ activeId = l.id; updateLessonText(); renderLessonButtons(); }};
    bar.appendChild(b);
  }});
}}

function updateLessonText() {{
  const cur = LESSONS.find(l => l.id === activeId) || LESSONS[0];
  document.getElementById("feelOverlay").textContent = cur.feel;
  document.getElementById("motionCaption").textContent = cur.motion;
}}

function setMaxLevel(lvl) {{
  maxLevel = lvl;
  [0, 1, 2, 3].forEach(i => {{
    document.getElementById("lvl-" + i).className = (i === lvl) ? "lvl-active" : "";
  }});
  renderLessonButtons();
  updateLessonText();
}}

function toggleFulcrums() {{
  showFulcrums = !showFulcrums;
  const btn = document.getElementById("fulcrumBtn");
  btn.textContent = showFulcrums ? "🔥 Fulcrum Points: ON" : "Fulcrum Points: OFF";
  btn.className = showFulcrums ? "fulcrum-on" : "";
  renderRig(phase);
}}

function togglePlay() {{
  playing = !playing;
  const btn = document.getElementById("playBtn");
  btn.textContent = playing ? "Pause" : "Play";
  btn.className = playing ? "active" : "";
}}

function setSpeed(sp) {{
  speed = sp;
  document.getElementById("spd-025").className = (sp === 0.25) ? "active" : "";
  document.getElementById("spd-05").className  = (sp === 0.5)  ? "active" : "";
  document.getElementById("spd-10").className  = (sp === 1.0)  ? "active" : "";
}}

function scrubPhase(val) {{
  playing = false;
  document.getElementById("playBtn").textContent = "Play";
  document.getElementById("playBtn").className = "";
  phase = parseInt(val, 10) / 100.0;
  renderRig(phase);
}}

function tick(ts) {{
  if (lastTs !== null && playing) {{
    const dt = (ts - lastTs) / 1000.0;
    phase = (phase + dt * 0.34 * speed) % 1.0;
    document.getElementById("phaseSlider").value = Math.round(phase * 100);
    renderRig(phase);
  }}
  lastTs = ts;
  requestAnimationFrame(tick);
}}

renderLessonButtons();
updateLessonText();
renderRig(0);
requestAnimationFrame(tick);
</script>
</body>
</html>"""


def _video_biometrics_html() -> str:
    """Self-contained client-side HTML5 slow-mo swing video scrubber + telestrator overlay canvas."""
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
  body { background: #0B1410; color: #F1F5F9; padding: 10px; }
  .lab {
    background: #111F19;
    border: 1px solid #253D32;
    border-radius: 14px;
    padding: 12px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .top-row {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }
  input[type="file"] { font-size: 12px; color: #CBD5E1; max-width: 260px; }
  .toolbar { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
  button {
    cursor: pointer;
    background: #172720;
    color: #E2E8F0;
    border: 1px solid #2D473C;
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 12px;
    font-weight: 700;
  }
  button:hover { border-color: #34D399; }
  button.active { background: #059669; border-color: #34D399; color: #FFFFFF; }
  button.warn { background: #78350F; border-color: #F59E0B; color: #FDE68A; }
  .stage-wrap {
    position: relative;
    width: 100%;
    max-width: 680px;
    margin: 0 auto;
    background: #060B08;
    border: 1px solid #2D473C;
    border-radius: 10px;
    overflow: hidden;
    min-height: 330px;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  video {
    width: 100%;
    max-height: 410px;
    display: block;
  }
  canvas {
    position: absolute;
    left: 0;
    top: 0;
    width: 100%;
    height: 100%;
    touch-action: none;
    cursor: crosshair;
  }
  .placeholder {
    color: #94A3B8;
    font-size: 13px;
    text-align: center;
    padding: 24px;
    pointer-events: none;
  }
</style>
</head>
<body>
<div class="lab">
  <div class="top-row">
    <div>
      <div style="font-size:14px;font-weight:800;color:#34D399;">Private Phone Video Biometrics Lab (Zero Upload Wait)</div>
      <div style="font-size:11.5px;color:#94A3B8;">Pick any phone MP4/MOV clip. Step frame-by-frame, draw plane/head/leg lines, and export snapshot PNGs.</div>
    </div>
    <input id="vidInput" type="file" accept="video/*" onchange="loadVideoFile(this)">
  </div>

  <div class="toolbar">
    <button id="vPlayBtn" onclick="toggleVidPlay()">Play / Pause</button>
    <button onclick="stepFrame(-1)">◀ -1f</button>
    <button onclick="stepFrame(1)">+1f ▶</button>
    <button id="vs01" onclick="setVidSpeed(0.1)">0.1x</button>
    <button id="vs025" onclick="setVidSpeed(0.25)" class="active">0.25x</button>
    <button id="vs05" onclick="setVidSpeed(0.5)">0.5x</button>
    <button id="vs10" onclick="setVidSpeed(1.0)">1.0x</button>
    <span id="timeReadout" style="font-size:11.5px;color:#38BDF8;font-weight:700;margin-left:auto;">0.00 s</span>
  </div>

  <div class="stage-wrap" id="stageWrap">
    <div id="vidPlaceholder" class="placeholder">Tap <strong>Choose File</strong> above to load a backyard DTL or Face-On clip right from your phone.</div>
    <video id="swingVid" playsinline muted style="display:none;"></video>
    <canvas id="drawCanvas"></canvas>
  </div>

  <div class="toolbar">
    <span style="font-size:11px;font-weight:800;color:#94A3B8;">Draw Overlay:</span>
    <button id="tool-plane" class="active" onclick="setTool('plane')">Swing Plane (Line)</button>
    <button id="tool-head" onclick="setTool('head')">Head Box (Rect)</button>
    <button id="tool-post" onclick="setTool('post')">Lead-Leg Post (Line)</button>
    <button onclick="undoStroke()">Undo</button>
    <button onclick="clearStrokes()">Clear</button>
    <button class="warn" onclick="exportSnapshot()" style="margin-left:auto;">Save Frame PNG</button>
  </div>

  <div class="toolbar">
    <span style="font-size:11px;font-weight:800;color:#94A3B8;">Tag Key Moments:</span>
    <button id="bm-addr" onclick="bookmark('addr','Address')">Mark Address</button>
    <button id="bm-top"  onclick="bookmark('top','Top')">Mark Top</button>
    <button id="bm-imp"  onclick="bookmark('imp','Impact')">Mark Impact</button>
    <button id="bm-ext"  onclick="bookmark('ext','Ext')">Mark Ext</button>
  </div>
</div>

<script>
const vid = document.getElementById("swingVid");
const cvs = document.getElementById("drawCanvas");
const ctx = cvs.getContext("2d");

let strokes = [];
let tool = "plane";
let drawing = false;
let startPt = null;
let curPt = null;
let marks = {{}};

function syncCanvasSize() {{
  const rect = cvs.getBoundingClientRect();
  if (rect.width > 0 && rect.height > 0) {{
    cvs.width = rect.width;
    cvs.height = rect.height;
    redraw();
  }}
}}

window.addEventListener("resize", syncCanvasSize);

function loadVideoFile(input) {{
  if (!input.files || !input.files.length) return;
  const file = input.files[0];
  vid.src = URL.createObjectURL(file);
  vid.style.display = "block";
  document.getElementById("vidPlaceholder").style.display = "none";
  vid.playbackRate = 0.25;
  vid.onloadedmetadata = () => {{ syncCanvasSize(); updateReadout(); }};
  vid.ontimeupdate = updateReadout;
}}

function toggleVidPlay() {{
  if (!vid.src) return;
  if (vid.paused) vid.play();
  else vid.pause();
}}

function stepFrame(dir) {{
  if (!vid.src) return;
  vid.pause();
  vid.currentTime = Math.max(0, Math.min(vid.duration || 60, vid.currentTime + dir * (1 / 30)));
  updateReadout();
}}

function setVidSpeed(sp) {{
  vid.playbackRate = sp;
  ["vs01","vs025","vs05","vs10"].forEach(id => document.getElementById(id).className = "");
  if (sp === 0.1) document.getElementById("vs01").className = "active";
  else if (sp === 0.25) document.getElementById("vs025").className = "active";
  else if (sp === 0.5) document.getElementById("vs05").className = "active";
  else document.getElementById("vs10").className = "active";
}}

function updateReadout() {{
  document.getElementById("timeReadout").textContent = (vid.currentTime || 0).toFixed(2) + " s";
}}

function setTool(t) {{
  tool = t;
  ["plane","head","post"].forEach(k => document.getElementById("tool-" + k).className = (k === t ? "active" : ""));
}}

function ptFromEvt(e) {{
  const r = cvs.getBoundingClientRect();
  return [((e.clientX - r.left) / r.width) * cvs.width, ((e.clientY - r.top) / r.height) * cvs.height];
}}

cvs.addEventListener("pointerdown", e => {{
  syncCanvasSize();
  drawing = true;
  startPt = ptFromEvt(e);
  curPt = startPt;
}});

cvs.addEventListener("pointermove", e => {{
  if (!drawing) return;
  curPt = ptFromEvt(e);
  redraw();
}});

cvs.addEventListener("pointerup", () => {{
  if (!drawing) return;
  drawing = false;
  if (startPt && curPt) strokes.push({{ tool, a: startPt, b: curPt }});
  startPt = null; curPt = null;
  redraw();
}});

function drawShape(targetCtx, s) {{
  targetCtx.save();
  targetCtx.lineWidth = 3;
  targetCtx.lineCap = "round";
  if (s.tool === "plane") {{
    targetCtx.strokeStyle = "#38BDF8";
    targetCtx.beginPath(); targetCtx.moveTo(s.a[0], s.a[1]); targetCtx.lineTo(s.b[0], s.b[1]); targetCtx.stroke();
  }} else if (s.tool === "post") {{
    targetCtx.strokeStyle = "#34D399";
    targetCtx.beginPath(); targetCtx.moveTo(s.a[0], s.a[1]); targetCtx.lineTo(s.b[0], s.b[1]); targetCtx.stroke();
  }} else {{
    targetCtx.strokeStyle = "#F59E0B";
    targetCtx.strokeRect(s.a[0], s.a[1], s.b[0] - s.a[0], s.b[1] - s.a[1]);
  }}
  targetCtx.restore();
}}

function redraw() {{
  ctx.clearRect(0, 0, cvs.width, cvs.height);
  strokes.forEach(s => drawShape(ctx, s));
  if (drawing && startPt && curPt) drawShape(ctx, {{ tool, a: startPt, b: curPt }});
}}

function undoStroke() {{ strokes.pop(); redraw(); }}
function clearStrokes() {{ strokes = []; redraw(); }}

function bookmark(key, label) {{
  if (!vid.src) return;
  const btn = document.getElementById("bm-" + key);
  if (marks[key] === undefined) {{
    marks[key] = vid.currentTime;
    btn.textContent = label + " (" + vid.currentTime.toFixed(2) + "s)";
    btn.className = "active";
  }} else {{
    vid.pause();
    vid.currentTime = marks[key];
    updateReadout();
  }}
}}

function exportSnapshot() {{
  if (!vid.src) return;
  const out = document.createElement("canvas");
  out.width = vid.videoWidth || cvs.width;
  out.height = vid.videoHeight || cvs.height;
  const octx = out.getContext("2d");
  octx.drawImage(vid, 0, 0, out.width, out.height);
  const sx = out.width / Math.max(cvs.width, 1);
  const sy = out.height / Math.max(cvs.height, 1);
  strokes.forEach(s => {{
    drawShape(octx, {{
      tool: s.tool,
      a: [s.a[0] * sx, s.a[1] * sy],
      b: [s.b[0] * sx, s.b[1] * sy]
    }});
  }});
  const a = document.createElement("a");
  a.download = "swing_biometrics_" + (vid.currentTime || 0).toFixed(2) + "s.png";
  a.href = out.toDataURL("image/png");
  a.click();
}}
</script>
</body>
</html>"""


def render_swing_biometrics_lab() -> None:
    """Render the full 4-part Swing Biometrics & Man-in-Black Lab tab inside Rusty's Mental Caddy."""
    st.subheader("🕶️ Swing Biometrics & Visual Motion Lab")
    st.caption(
        "Built for cross-dominant golfers & remote club-pro lessons: "
        "shows exact feels & motions visually before cluttering your head with technical talk."
    )

    # 1. 15-Second Dominance & Natural Wiring Screener
    with st.container(border=True):
        st.markdown("### 1. 15-Second Hand & Eye Dominance Screen")
        c1, c2, c3 = st.columns(3)
        swing_side = c1.radio("Swing Side", ["Right", "Left"], horizontal=True, key="bio_swing")
        dom_hand = c2.radio("Dominant Hand", ["Left", "Right", "Ambidextrous"], horizontal=True, key="bio_hand")
        dom_eye = c3.radio("Dominant Eye", ["Left", "Right"], horizontal=True, key="bio_eye")

        with st.expander("👁️ 10-Second Thumb Eye-Dominance Test"):
            st.markdown(
                "1. Hold your thumb up over a distant sign/doorframe with **both eyes open**.\n"
                "2. Close one eye at a time.\n"
                "3. Whichever eye keeps your thumb **dead still on the target** is your **Dominant Eye** "
                "(Jack Nicklaus & Tiger Woods are both Left-Eye dominant swinging Right-handed!)."
            )

        prof = B.classify_dominance(swing_side, dom_hand, dom_eye)
        st.success(f"**Wiring Match:** {prof.archetype} — *{prof.pro_summary}*")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Grip Setup", "Strong/Weak" if prof.archetype.startswith("Cross") else "Matched", prof.grip_cue, delta_color="off")
        m2.metric("Head & Eye", f"{prof.dominant_eye} Eye", prof.eye_head_cue, delta_color="off")
        m3.metric("Ground Torque", "X-Pattern", prof.footwork_cue, delta_color="off")
        m4.metric("Putting Line", f"{prof.dominant_eye} Eye Over", prof.putting_cue, delta_color="off")

    # 2. The Man in Black Animated Motion Studio
    st.markdown("### 2. \"The Man in Black\" — Visual Motion Studio")
    st.caption("Watch the motion, glowing Fulcrum Points & X-pattern ground force. Unlock Level 0 → Level 3 at your own pace.")
    st.iframe(_man_in_black_html(swing_side, dom_eye, dom_hand), height=625)

    # 3. Private Phone Video Lab + Telestrator
    st.markdown("### 3. Phone Video Biometrics Lab")
    st.iframe(_video_biometrics_html(), height=640)

    # 4. Club Pro Remote Lesson Builder
    with st.container(border=True):
        st.markdown("### 4. Pro Remote Coaching Card (Worldwide Lessons)")
        p1, p2, p3 = st.columns(3)
        student_name = p1.text_input("Student Name", value="Geoff", key="bio_student")
        pro_name = p2.text_input("Club Pro / Coach", value="Mangrove Pro", key="bio_pro")
        club_used = p3.text_input("Club Reviewed", value="Driver / 7 Iron", key="bio_club")

        lvl_unlock = st.select_slider(
            "Student Progression Level",
            options=[0, 1, 2, 3],
            value=2,
            format_func=lambda v: {
                0: "Level 0 · First-Timer",
                1: "Level 1 · Foundations",
                2: "Level 2 · X-Force & Whip",
                3: "Level 3 · Tour Post-Up",
            }[v],
            key="bio_lvl_slider",
        )
        avail = B.get_lessons_by_level(int(lvl_unlock))
        chosen_titles = st.multiselect(
            "Assign Man-in-Black Motions (Pick 1–2 Max)",
            options=[l.title for l in avail],
            default=[avail[0].title] if avail else [],
            key="bio_chosen_motions",
        )
        chosen_objs = [l for l in avail if l.title in chosen_titles]
        coach_notes = st.text_area(
            "Simple Feel Note (No Muscle Talk)",
            value="Keep the Strong Lead + Weak Trail grip locked from address. Feel Front-Lead/Back-Trail backswing, then fire Back-Lead Heel and post straight!",
            height=80,
            key="bio_notes",
        )
        card_text = B.format_remote_lesson_card(student_name, pro_name, prof, chosen_objs, club_used, coach_notes)
        with st.expander("Preview & Download Student Lesson Card"):
            st.code(card_text, language="text")
            st.download_button(
                "⬇️ Download Remote Lesson Card (.txt)",
                data=card_text.encode("utf-8"),
                file_name=f"{student_name.strip().lower().replace(' ', '_') or 'player'}_swing_card.txt",
                mime="text/plain",
                width="stretch",
            )
