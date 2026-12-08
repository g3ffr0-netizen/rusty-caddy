"""Streamlit Custom Components v2 widgets for Live Phone GPS & Satellite Click-to-Map."""
from __future__ import annotations

from typing import Any

import streamlit as st

_GPS_LOCATOR_HTML = """
<div class="rc-gps-wrap">
  <div class="rc-gps-row">
    <button id="btn-once" type="button" class="rc-btn rc-btn-primary">📍 Get My Live GPS</button>
    <button id="btn-watch" type="button" class="rc-btn rc-btn-secondary">📡 Live Track: OFF</button>
  </div>
  <div id="mapper-row" class="rc-mapper-row" style="display:none;">
    <button type="button" class="rc-btn rc-btn-tee" data-pin="tee">📍 Save Tee</button>
    <button type="button" class="rc-btn rc-btn-front" data-pin="front">📍 Save Front</button>
    <button type="button" class="rc-btn rc-btn-mid" data-pin="middle">📍 Save Middle</button>
    <button type="button" class="rc-btn rc-btn-back" data-pin="back">📍 Save Back</button>
  </div>
  <div id="gps-status" class="rc-gps-status">Tap Get My Live GPS outdoors for ±2–5 m distance.</div>
</div>
"""

_GPS_LOCATOR_CSS = """
.rc-gps-wrap {
  font-family: system-ui, -apple-system, sans-serif;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.rc-gps-row, .rc-mapper-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
  gap: 8px;
}
.rc-btn {
  min-height: 46px;
  padding: 8px 12px;
  border-radius: 10px;
  border: 2px solid #0B1410;
  font-weight: 800;
  font-size: 0.95rem;
  cursor: pointer;
  touch-action: manipulation;
}
.rc-btn-primary { background: #0B6636; color: #FFFFFF; border-color: #063D20; }
.rc-btn-secondary { background: #F4F7F4; color: #0B1410; }
.rc-btn-watching { background: #0369A1; color: #FFFFFF; border-color: #075985; }
.rc-btn-tee { background: #DBEAFE; color: #1E3A8A; border-color: #1D4ED8; }
.rc-btn-front { background: #FEF3C7; color: #92400E; border-color: #D97706; }
.rc-btn-mid { background: #DCFCE7; color: #14532D; border-color: #15803D; }
.rc-btn-back { background: #FEE2E2; color: #7F1D1D; border-color: #DC2626; }
.rc-gps-status {
  font-size: 0.85rem;
  font-weight: 700;
  color: #1F2937;
  background: #F4F7F4;
  border: 1.5px solid #CBD5E1;
  border-radius: 8px;
  padding: 6px 10px;
}
"""

_GPS_LOCATOR_JS = """
export default function (component) {
  const { data, parentElement, setTriggerValue } = component;
  const btnOnce = parentElement.querySelector("#btn-once");
  const btnWatch = parentElement.querySelector("#btn-watch");
  const mapperRow = parentElement.querySelector("#mapper-row");
  const statusEl = parentElement.querySelector("#gps-status");
  if (!btnOnce || !btnWatch || !mapperRow || !statusEl) return;

  const showMapper = Boolean(data && data.show_mapper_buttons);
  mapperRow.style.display = showMapper ? "grid" : "none";
  const holeLabel = (data && data.hole_label) || "";

  let watchId = null;

  function setStatus(msg) {
    statusEl.textContent = msg;
  }

  function emitPosition(triggerKey, pos, extra = {}) {
    const c = pos.coords;
    const acc = typeof c.accuracy === "number" ? c.accuracy : 99;
    const payload = {
      lat: Number(c.latitude.toFixed(6)),
      lon: Number(c.longitude.toFixed(6)),
      accuracy_m: Number(acc.toFixed(1)),
      altitude_m: typeof c.altitude === "number" ? Number(c.altitude.toFixed(1)) : null,
      ts: Date.now(),
      ...extra,
    };
    setStatus(
      `${extra.pin_type ? "Saved " + extra.pin_type.toUpperCase() + " on " + holeLabel + ": " : "GPS Fix: "}` +
      `${payload.lat.toFixed(5)}, ${payload.lon.toFixed(5)} (±${payload.accuracy_m} m)`
    );
    setTriggerValue(triggerKey, payload);
  }

  function getSingleFix(onSuccess) {
    if (!navigator.geolocation) {
      setStatus("Geolocation is not supported on this browser.");
      return;
    }
    setStatus("Acquiring high-accuracy GPS...");
    navigator.geolocation.getCurrentPosition(
      onSuccess,
      (err) => setStatus("GPS error: " + (err.message || err.code)),
      { enableHighAccuracy: true, timeout: 12000, maximumAge: 0 }
    );
  }

  btnOnce.onclick = () => {
    getSingleFix((pos) => emitPosition("fix", pos));
  };

  btnWatch.onclick = () => {
    if (!navigator.geolocation) {
      setStatus("Geolocation is not supported on this browser.");
      return;
    }
    if (watchId !== null) {
      navigator.geolocation.clearWatch(watchId);
      watchId = null;
      btnWatch.textContent = "📡 Live Track: OFF";
      btnWatch.className = "rc-btn rc-btn-secondary";
      setStatus("Live GPS tracking paused.");
      return;
    }
    btnWatch.textContent = "📡 Live Track: ON";
    btnWatch.className = "rc-btn rc-btn-watching";
    setStatus("Starting live GPS tracking...");
    watchId = navigator.geolocation.watchPosition(
      (pos) => {
        const acc = typeof pos.coords.accuracy === "number" ? pos.coords.accuracy : 99;
        if (acc <= 30) {
          emitPosition("fix", pos);
        } else {
          setStatus(`Waiting for sharper GPS lock (±${acc.toFixed(0)} m)...`);
        }
      },
      (err) => setStatus("GPS track error: " + (err.message || err.code)),
      { enableHighAccuracy: true, timeout: 15000, maximumAge: 2000 }
    );
  };

  mapperRow.querySelectorAll("button[data-pin]").forEach((btn) => {
    btn.onclick = () => {
      const pinType = btn.getAttribute("data-pin");
      getSingleFix((pos) => emitPosition("pin", pos, { pin_type: pinType }));
    };
  });

  return () => {
    if (watchId !== null && navigator.geolocation) {
      navigator.geolocation.clearWatch(watchId);
      watchId = null;
    }
  };
}
"""

_GPS_LOCATOR = st.components.v2.component(
    "rusty_caddy_gps_locator",
    html=_GPS_LOCATOR_HTML,
    css=_GPS_LOCATOR_CSS,
    js=_GPS_LOCATOR_JS,
)


def gps_locator_widget(
    *,
    show_mapper_buttons: bool = False,
    hole_label: str = "",
    key: str = "gps_loc",
) -> Any:
    """Mount the live phone GPS locator (and optional Walk-and-Tap mapper buttons)."""
    return _GPS_LOCATOR(
        data={"show_mapper_buttons": show_mapper_buttons, "hole_label": hole_label},
        key=key,
        on_fix_change=lambda: None,
        on_pin_change=lambda: None,
    )


_SAT_MAPPER_HTML = """
<div class="rc-sat-wrap">
  <div id="sat-hint" class="rc-sat-hint">Loading satellite imagery...</div>
  <div id="sat-map" class="rc-sat-map"></div>
</div>
"""

_SAT_MAPPER_CSS = """
.rc-sat-wrap { font-family: system-ui, -apple-system, sans-serif; }
.rc-sat-hint {
  font-size: 0.85rem;
  font-weight: 700;
  color: #0B1410;
  background: #E0F2FE;
  border: 1.5px solid #0369A1;
  border-radius: 8px;
  padding: 6px 10px;
  margin-bottom: 8px;
}
.rc-sat-map {
  width: 100%;
  height: 410px;
  border-radius: 12px;
  border: 2px solid #0B1410;
  background: #0F172A;
}
"""

_SAT_MAPPER_JS = """
function ensureLeaflet() {
  if (window.L) return Promise.resolve(window.L);
  if (window._rcLeafletPromise) return window._rcLeafletPromise;
  window._rcLeafletPromise = new Promise((resolve, reject) => {
    if (!document.getElementById("rc-leaflet-css")) {
      const link = document.createElement("link");
      link.id = "rc-leaflet-css";
      link.rel = "stylesheet";
      link.href = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css";
      document.head.appendChild(link);
    }
    const script = document.createElement("script");
    script.src = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.js";
    script.onload = () => resolve(window.L);
    script.onerror = (e) => reject(e);
    document.head.appendChild(script);
  });
  return window._rcLeafletPromise;
}

export default function (component) {
  const { data, parentElement, setTriggerValue } = component;
  const mapEl = parentElement.querySelector("#sat-map");
  const hintEl = parentElement.querySelector("#sat-hint");
  if (!mapEl || !hintEl) return;

  const centerLat = (data && typeof data.center_lat === "number") ? data.center_lat : -33.2911;
  const centerLon = (data && typeof data.center_lon === "number") ? data.center_lon : 151.2378;
  const zoom = (data && typeof data.zoom === "number") ? data.zoom : 17;
  const activePin = (data && data.active_pin) || "middle";
  const markers = (data && Array.isArray(data.markers)) ? data.markers : [];

  hintEl.textContent = `Active pin: ${activePin.toUpperCase()} — Click directly on the satellite image to place it.`;
  mapEl._rcActivePin = activePin;
  mapEl._rcSetTrigger = setTriggerValue;

  ensureLeaflet()
    .then((L) => {
      if (!mapEl._rcMap) {
        const map = L.map(mapEl, { zoomControl: true }).setView([centerLat, centerLon], zoom);
        L.tileLayer(
          "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
          { maxZoom: 19, attribution: "Esri World Imagery" }
        ).addTo(map);
        const layerGroup = L.layerGroup().addTo(map);
        map.on("click", (ev) => {
          const pin = mapEl._rcActivePin || "middle";
          const emit = mapEl._rcSetTrigger;
          if (emit) {
            emit("clicked", {
              pin_type: pin,
              lat: Number(ev.latlng.lat.toFixed(6)),
              lon: Number(ev.latlng.lng.toFixed(6)),
              ts: Date.now(),
            });
          }
        });
        mapEl._rcMap = map;
        mapEl._rcLayer = layerGroup;
        mapEl._rcLastCenter = `${centerLat.toFixed(5)},${centerLon.toFixed(5)}`;
        setTimeout(() => map.invalidateSize(), 120);
      } else {
        const nextCenter = `${centerLat.toFixed(5)},${centerLon.toFixed(5)}`;
        if (mapEl._rcLastCenter !== nextCenter) {
          mapEl._rcMap.setView([centerLat, centerLon], zoom);
          mapEl._rcLastCenter = nextCenter;
        }
      }

      const layer = mapEl._rcLayer;
      layer.clearLayers();
      markers.forEach((m) => {
        L.circleMarker([m.lat, m.lon], {
          radius: m.kind === "player" ? 7 : 8,
          color: "#FFFFFF",
          weight: 2,
          fillColor: m.color || "#16A34A",
          fillOpacity: 0.92,
        })
          .bindTooltip(String(m.label || ""), { permanent: true, direction: "top", offset: [0, -6] })
          .addTo(layer);
      });
    })
    .catch(() => {
      hintEl.textContent = "Satellite map failed to load (offline or blocked). Use Walk-and-Tap GPS instead.";
    });
}
"""

_SAT_MAPPER = st.components.v2.component(
    "rusty_caddy_sat_mapper",
    html=_SAT_MAPPER_HTML,
    css=_SAT_MAPPER_CSS,
    js=_SAT_MAPPER_JS,
    isolate_styles=False,
)


def satellite_mapper_widget(
    *,
    center_lat: float,
    center_lon: float,
    zoom: int = 17,
    active_pin: str = "middle",
    markers: list[dict[str, Any]] | None = None,
    key: str = "sat_map",
) -> Any:
    """Mount interactive Esri satellite click-to-map widget."""
    return _SAT_MAPPER(
        data={
            "center_lat": float(center_lat),
            "center_lon": float(center_lon),
            "zoom": int(zoom),
            "active_pin": active_pin,
            "markers": markers or [],
        },
        key=key,
        on_clicked_change=lambda: None,
    )
