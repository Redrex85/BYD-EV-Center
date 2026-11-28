# -*- coding: utf-8 -*-
"""Check rapido partenze apprese / shadow mode per BYD EV Center.

    py -3 -B tools/check_status.py
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CC = ROOT / "custom_components" / "byd_ev_center"
problemi: list[str] = []


def ok(msg: str) -> None:
    print("OK  ", msg)


def bad(msg: str) -> None:
    problemi.append(msg)
    print("BAD ", msg)


# ---------------------------------------------------------------- [70] partenze apprese
print("\n[70] Partenze apprese (uso tipico + notifica auto pronta)")
try:
    dep = CC / "departures.py"
    assert dep.exists(), "manca departures.py"
    dsrc = dep.read_text(encoding="utf-8")
    for name in ("MIN_SAMPLES", "DayStat", "Need", "weekday_stats", "need_for",
                 "next_departure", "summary"):
        assert name in dsrc, f"manca {name} in departures.py"
    src = (CC / "coordinator.py").read_text(encoding="utf-8")
    for name in ("_refresh_departures", "dep_need", "_check_departure_ready",
                 '_switch_on("notify_ready")'):
        assert name in src, f"manca {name} nel coordinator"
    assert "last_ready" in src and "last_ready_now" in src, "manca dedupe notifica pronta"
    sens = (CC / "sensor.py").read_text(encoding="utf-8")
    assert "UsoTipico" in sens and "uso_tipico" in sens, "manca sensore uso_tipico"
    sw = (CC / "switch.py").read_text(encoding="utf-8")
    assert '"notify_ready"' in sw, "manca switch notify_ready"
    cf = (CC / "config_flow.py").read_text(encoding="utf-8")
    assert "CONF_RESERVE_KM" in cf and "DEFAULT_RESERVE_KM" in cf, "manca opzione reserve_km"
    assert "CONF_NOTIFY_READY_TIME" in cf, "manca opzione notify_ready_time"
    const = (CC / "const.py").read_text(encoding="utf-8")
    assert 'CONF_RESERVE_KM = "reserve_km"' in const, "manca costante reserve_km"
    assert 'CONF_NOTIFY_READY_TIME = "notify_ready_time"' in const, "manca costante notify_ready_time"
    panel = (CC / "www" / "byd-ev-center-panel.js").read_text(encoding="utf-8")
    assert "sw_ready" in panel and "nt_ready" in panel, "manca toggle nel pannello"
    assert "notifica_auto_pronta" in panel, "manca mapping campo sw_ready"
    for lang in ("strings.json", "translations/it.json", "translations/en.json",
                 "translations/fr.json", "translations/es.json", "translations/de.json"):
        txt = (CC / lang).read_text(encoding="utf-8")
        assert '"notify_ready"' in txt, f"notify_ready mancante in {lang}"
        assert '"reserve_km"' in txt, f"reserve_km mancante in {lang}"
        assert '"notify_ready_time"' in txt, f"notify_ready_time mancante in {lang}"
    ok("modulo partenze, sensore uso_tipico, switch, opzioni e i18n presenti")
except Exception as err:
    bad(f"partenze apprese: {err}")

# ---------------------------------------------------------------- [71] shadow mode
print("\n[71] Shadow mode (validazione, nessun controllo)")
try:
    sh = CC / "shadow.py"
    assert sh.exists(), "manca shadow.py"
    ssrc = sh.read_text(encoding="utf-8")
    for name in ("decide", "ShadowLog", "QUARTER", "MAX_GAP", "KEEP_DAYS"):
        assert name in ssrc, f"manca {name} in shadow.py"
    assert all(x in ssrc for x in ("def summary", "def update", "def to_dict")), "ShadowLog incompleto"
    src = (CC / "coordinator.py").read_text(encoding="utf-8")
    assert "_shadow_tick" in src and "ShadowLog" in src, "shadow non collegato nel coordinator"
    sto = (CC / "store.py").read_text(encoding="utf-8")
    assert '"shadow"' in sto, "shadow non persistito nello store"
    sens = (CC / "sensor.py").read_text(encoding="utf-8")
    assert "ShadowAccordo" in sens and "shadow_accordo" in sens, "manca sensore shadow_accordo"
    ok("shadow mode: modulo puro, log quarti, sensore accordo, persistenza store")
except Exception as err:
    bad(f"shadow mode: {err}")

print(f"\nPROBLEMI: {len(problemi)}")
if problemi:
    raise SystemExit(1)
