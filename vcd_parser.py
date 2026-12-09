#!/usr/bin/env python3
"""
Pure-Python IEEE 1364 VCD (Value Change Dump) Parser & Golden Diff Engine.
Zero external dependencies — powers the interactive VCD Waveform Viewer in both
Real EDA Mode (Verilator / Icarus Verilog .vcd) and Standalone Mode.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple


def _normalize_bits(val: str, width: int) -> str:
    """Normalize a VCD value string to an exact width-bit lowercase string."""
    v = val.strip().lower()
    if width <= 1:
        return v[-1] if v else "x"
    if len(v) < width:
        # IEEE 1364 VCD left-extension rules: '0' -> '0', '1' -> '0', 'x' -> 'x', 'z' -> 'z'
        pad = v[0] if v and v[0] in ("x", "z") else "0"
        v = (pad * (width - len(v))) + v
    elif len(v) > width:
        v = v[-width:]
    return v


def parse_vcd(vcd_text: str, preferred_signals: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Parse a VCD text payload into a compact JSON-friendly waveform structure:
    {
      "timescale": "1ns",
      "endTime": 60,
      "signals": [
        {
          "name": "a",
          "fullName": "tb.dut.a",
          "width": 32,
          "changes": [[0, "0000..."], [10, "1111..."]],
          "hasX": False,
          "hasZ": False
        }
      ],
      "xSignals": [...],
      "zSignals": [...]
    }
    """
    lines = vcd_text.splitlines()
    timescale = "1ns"
    scope_stack: List[str] = []
    # id_code -> list of (full_name, short_name, width)
    id_to_meta: Dict[str, List[Tuple[str, str, int]]] = {}
    ordered_ids: List[str] = []
    changes_by_id: Dict[str, List[List[Any]]] = {}

    in_defs = True
    i = 0
    n = len(lines)
    current_time = 0
    max_time = 0

    while i < n:
        line = lines[i].strip()
        i += 1
        if not line:
            continue

        if in_defs:
            if line.startswith("$timescale"):
                buf = line
                while "$end" not in buf and i < n:
                    buf += " " + lines[i].strip()
                    i += 1
                m = re.search(r"\$timescale\s+(.*?)\s+\$end", buf)
                if m:
                    timescale = re.sub(r"\s+", "", m.group(1))
            elif line.startswith("$scope"):
                parts = line.split()
                if len(parts) >= 3:
                    scope_stack.append(parts[2])
            elif line.startswith("$upscope"):
                if scope_stack:
                    scope_stack.pop()
            elif line.startswith("$var"):
                # $var wire 32 ! data_i [31:0] $end
                parts = line.split()
                if len(parts) >= 5:
                    try:
                        width = int(parts[2])
                    except ValueError:
                        width = 1
                    code = parts[3]
                    ref = parts[4]
                    # Strip any bracket suffix attached to ref
                    short_name = re.sub(r"\[.*\]$", "", ref)
                    full_name = ".".join(scope_stack + [short_name]) if scope_stack else short_name
                    if code not in id_to_meta:
                        id_to_meta[code] = []
                        ordered_ids.append(code)
                        changes_by_id[code] = []
                    id_to_meta[code].append((full_name, short_name, width))
            elif line.startswith("$enddefinitions"):
                in_defs = False
            continue

        # Value change section
        if line.startswith("$"):
            # Skip $dumpvars / $end / $comment ...
            continue
        if line.startswith("#"):
            try:
                current_time = int(line[1:].strip())
                if current_time > max_time:
                    max_time = current_time
            except ValueError:
                pass
            continue

        first = line[0]
        if first in ("0", "1", "x", "X", "z", "Z"):
            val = first.lower()
            code = line[1:].strip()
            if code in changes_by_id:
                ch = changes_by_id[code]
                if ch and ch[-1][0] == current_time:
                    ch[-1][1] = val
                elif not ch or ch[-1][1] != val:
                    ch.append([current_time, val])
        elif first in ("b", "B"):
            parts = line[1:].split()
            if len(parts) == 2:
                raw_val, code = parts
                if code in changes_by_id:
                    width = id_to_meta[code][0][2]
                    norm = _normalize_bits(raw_val, width)
                    ch = changes_by_id[code]
                    if ch and ch[-1][0] == current_time:
                        ch[-1][1] = norm
                    elif not ch or ch[-1][1] != norm:
                        ch.append([current_time, norm])
        elif first in ("r", "R"):
            # Real values (ignore or store raw)
            pass

    # Pick the cleanest representation for each unique signal code.
    # Prefer signals in `tb` or `dut` scope without duplicating aliases.
    signals: List[Dict[str, Any]] = []
    seen_short: Dict[str, int] = {}

    for code in ordered_ids:
        metas = id_to_meta[code]
        # Prefer top-level tb signals over deeper duplicates when code is shared
        metas_sorted = sorted(metas, key=lambda m: (m[0].count("."), m[0]))
        full_name, short_name, width = metas_sorted[0]
        # Skip internal loop variables like unnamed/i if cluttering
        if short_name.startswith("_") or short_name in ("i", "j", "k", "errors", "pass_cnt", "fail_cnt"):
            continue
        ch = changes_by_id[code]
        if not ch:
            continue
        display_name = short_name
        if display_name in seen_short:
            # Disambiguate using parent scope
            parent = full_name.split(".")[-2] if "." in full_name else "sig"
            display_name = f"{parent}.{short_name}"
        seen_short[short_name] = seen_short.get(short_name, 0) + 1

        has_x = any("x" in v for _, v in ch)
        has_z = any("z" in v for _, v in ch)
        signals.append({
            "name": display_name,
            "shortName": short_name,
            "fullName": full_name,
            "width": width,
            "changes": ch,
            "hasX": has_x,
            "hasZ": has_z,
        })

    if preferred_signals:
        order_map = {name: idx for idx, name in enumerate(preferred_signals)}
        signals.sort(key=lambda s: (
            0 if s["shortName"] in order_map else (1 if s["name"] in order_map else 2),
            order_map.get(s["shortName"], order_map.get(s["name"], 999)),
            s["fullName"].count("."),
            s["name"],
        ))

    return {
        "timescale": timescale,
        "endTime": max(max_time, 10),
        "signals": signals,
        "xSignals": [s["name"] for s in signals if s["hasX"]],
        "zSignals": [s["name"] for s in signals if s["hasZ"]],
    }


def value_at_time(changes: List[List[Any]], t: int) -> str:
    """Return signal value active at timestamp t (step function)."""
    val = "x"
    for ts, v in changes:
        if ts <= t:
            val = v
        else:
            break
    return val


def compute_golden_diff(
    actual_wave: Dict[str, Any],
    golden_wave: Optional[Dict[str, Any]],
    compare_signals: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Compare actual_wave against golden_wave across all transition timestamps.
    Returns per-signal mismatch intervals so the Waveform Viewer can paint crimson
    Golden-vs-Actual diff bands and pinpoint exact t_fail.
    """
    if not golden_wave or not actual_wave:
        return {"hasDiff": False, "firstFailTime": None, "mismatches": {}, "summary": []}

    act_map: Dict[str, Dict[str, Any]] = {}
    for s in actual_wave.get("signals", []):
        act_map[s["shortName"]] = s
        act_map[s["name"]] = s

    gold_map: Dict[str, Dict[str, Any]] = {}
    for s in golden_wave.get("signals", []):
        gold_map[s["shortName"]] = s
        gold_map[s["name"]] = s

    target_names = compare_signals or [s["shortName"] for s in golden_wave.get("signals", [])]
    end_time = max(actual_wave.get("endTime", 0), golden_wave.get("endTime", 0))

    mismatches: Dict[str, List[Dict[str, Any]]] = {}
    summary: List[Dict[str, Any]] = []
    first_fail_time: Optional[int] = None

    for name in target_names:
        g_sig = gold_map.get(name)
        a_sig = act_map.get(name)
        if not g_sig or not a_sig:
            continue
        # Collect all unique timestamps from both traces
        times = sorted({ts for ts, _ in g_sig["changes"]} | {ts for ts, _ in a_sig["changes"]})
        if not times:
            continue
        sig_diffs: List[Dict[str, Any]] = []
        for idx, t0 in enumerate(times):
            t1 = times[idx + 1] if idx + 1 < len(times) else end_time
            if t1 <= t0:
                t1 = t0 + 1
            gv = value_at_time(g_sig["changes"], t0)
            av = value_at_time(a_sig["changes"], t0)
            if gv != av:
                # Merge adjacent mismatch intervals if identical values
                if sig_diffs and sig_diffs[-1]["end"] == t0 and sig_diffs[-1]["expected"] == gv and sig_diffs[-1]["actual"] == av:
                    sig_diffs[-1]["end"] = t1
                else:
                    sig_diffs.append({
                        "start": t0,
                        "end": t1,
                        "expected": gv,
                        "actual": av,
                    })
                if first_fail_time is None or t0 < first_fail_time:
                    first_fail_time = t0
        if sig_diffs:
            mismatches[a_sig["name"]] = sig_diffs
            mismatches[name] = sig_diffs
            first = sig_diffs[0]
            summary.append({
                "signal": a_sig["name"],
                "firstFailTime": first["start"],
                "expected": first["expected"],
                "actual": first["actual"],
                "mismatchCount": len(sig_diffs),
            })

    summary.sort(key=lambda item: (item["firstFailTime"], item["signal"]))
    return {
        "hasDiff": len(summary) > 0,
        "firstFailTime": first_fail_time,
        "mismatches": mismatches,
        "summary": summary,
    }
