#!/usr/bin/env python3
"""
Master Curriculum Aggregator & Quick Reference Drawer Data (sv-rtl-lab — ROADMAP v2.0).
Complete 5 Parts · 16 Modules · 80 Exercises (16 Concept Checks M1.0–M16.0 + 64 HDL Labs M1.1–M16.4):
  - Part I   (M1–M4,  20 Exercises): SV Core Language, Early Debug & Combinational Building Blocks
  - Part II  (M5–M8,  20 Exercises): Event Scheduling, Sequential Building Blocks & FSMs
  - Part III (M9–M11, 15 Exercises): Scalable Architecture & Parameterized Hardware
  - Part IV  (M12–M13, 10 Exercises): Verification Craft & Defensive RTL
  - Part V   (M14–M16, 15 Exercises): Full RS5 Processor & SoC Hardware Integration Capstones
"""

from __future__ import annotations

from typing import Any, Dict, List

from modules.concept_checks import CONCEPT_CHECKS, CONCEPT_CHECKS_BY_MODULE, grade_concept_check
from modules.part1_data import ALL_PART1_EXERCISES, PART1_MODULES
from modules.part2_data import ALL_PART2_EXERCISES, PART2_MODULES
from modules.part3_data import ALL_PART3_EXERCISES, PART3_MODULES
from modules.part4_data import ALL_PART4_EXERCISES, PART4_MODULES
from modules.part5_data import ALL_PART5_EXERCISES, PART5_MODULES

PARTS: List[Dict[str, Any]] = [
    {
        "id": 1,
        "code": "PART I",
        "title": "SV Core Language, Early Debug & Combinational Building Blocks",
        "status": "ready",
        "moduleIds": [1, 2, 3, 4],
    },
    {
        "id": 2,
        "code": "PART II",
        "title": "Event Scheduling, Sequential Building Blocks & FSMs",
        "status": "ready",
        "moduleIds": [5, 6, 7, 8],
    },
    {
        "id": 3,
        "code": "PART III",
        "title": "Scalable Architecture & Parameterized Hardware",
        "status": "ready",
        "moduleIds": [9, 10, 11],
    },
    {
        "id": 4,
        "code": "PART IV",
        "title": "Verification Craft & Defensive RTL",
        "status": "ready",
        "moduleIds": [12, 13],
    },
    {
        "id": 5,
        "code": "PART V",
        "title": "Full RS5 Processor & SoC Hardware Integration Capstones",
        "status": "ready",
        "moduleIds": [14, 15, 16],
    },
]

_RAW_MODULES: List[Dict[str, Any]] = (
    PART1_MODULES + PART2_MODULES + PART3_MODULES + PART4_MODULES + PART5_MODULES
)
_HDL_EXERCISES_BY_ID: Dict[str, Dict[str, Any]] = {
    ex["id"]: ex
    for ex in (
        ALL_PART1_EXERCISES
        + ALL_PART2_EXERCISES
        + ALL_PART3_EXERCISES
        + ALL_PART4_EXERCISES
        + ALL_PART5_EXERCISES
    )
}

# Realistic 7-Day Part-Time Study Pacing (~2.75–3.25 hrs/day, 21h 30m total across 16 Modules)
MODULE_PACING: Dict[int, Dict[str, Any]] = {
    1:  {"estimatedMinutes": 75,  "recommendedDay": 1, "timeBreakdown": "Theory & Videos ~25m · M1.0 ~10m · 4 HDL Labs ~40m"},
    2:  {"estimatedMinutes": 90,  "recommendedDay": 1, "timeBreakdown": "5-Stage Playbook & Videos ~30m · M2.0 ~10m · 4 TB/Debug Labs ~50m"},
    3:  {"estimatedMinutes": 85,  "recommendedDay": 2, "timeBreakdown": "Theory & RS5 Twins ~25m · M3.0 ~10m · 4 Mux/Latch Labs ~50m"},
    4:  {"estimatedMinutes": 95,  "recommendedDay": 2, "timeBreakdown": "Theory & V2 Visualizer ~30m · M4.0 ~10m · 4 ALU/Arith Labs ~55m"},
    5:  {"estimatedMinutes": 75,  "recommendedDay": 3, "timeBreakdown": "Theory & V1 Stepper ~25m · M5.0 ~10m · 4 Race/Timing Labs ~40m"},
    6:  {"estimatedMinutes": 90,  "recommendedDay": 3, "timeBreakdown": "Theory & Videos ~25m · M6.0 ~10m · 4 FF/Shift/Edge Labs ~55m"},
    7:  {"estimatedMinutes": 95,  "recommendedDay": 4, "timeBreakdown": "Theory & RS5 Twins ~30m · M7.0 ~10m · 4 Counter/RegFile/RAM Labs ~55m"},
    8:  {"estimatedMinutes": 100, "recommendedDay": 4, "timeBreakdown": "FSM/FSMD Theory ~30m · M8.0 ~10m · 4 FSM/mul/periph Labs ~60m"},
    9:  {"estimatedMinutes": 75,  "recommendedDay": 5, "timeBreakdown": "Param/Generate Theory ~20m · M9.0 ~10m · 4 Generic Fabric Labs ~45m"},
    10: {"estimatedMinutes": 65,  "recommendedDay": 5, "timeBreakdown": "Packages/Structs Theory ~20m · M10.0 ~10m · 4 RS5_pkg/SIMD Labs ~35m"},
    11: {"estimatedMinutes": 55,  "recommendedDay": 5, "timeBreakdown": "Interfaces/VHDL Theory ~15m · M11.0 ~10m · 4 Integration Labs ~30m"},
    12: {"estimatedMinutes": 75,  "recommendedDay": 6, "timeBreakdown": "TB Tasks/SVA Theory ~20m · M12.0 ~10m · 4 Verification Labs ~45m"},
    13: {"estimatedMinutes": 65,  "recommendedDay": 6, "timeBreakdown": "Sim-Synth/X-Opt Theory ~20m · M13.0 ~10m · 4 Lint Gauntlet Labs ~35m"},
    14: {"estimatedMinutes": 55,  "recommendedDay": 6, "timeBreakdown": "RS5 Arch & V3 Explorer ~20m · M14.0 ~10m · 4 Pipeline/PLIC Labs ~25m"},
    15: {"estimatedMinutes": 90,  "recommendedDay": 7, "timeBreakdown": "RS5_2 ISA Briefing ~20m · M15.0 ~10m · 4 Custom NOR/ADD8S Labs ~60m"},
    16: {"estimatedMinutes": 105, "recommendedDay": 7, "timeBreakdown": "RS5_3 SoC Briefing ~25m · M16.0 ~10m · 4 MMIO/Dot-Product Labs ~70m"},
}

SEVEN_DAY_PLAN: List[Dict[str, Any]] = [
    {"day": 1, "label": "Day 1", "theme": "SV Core & Debug Discipline",      "moduleIds": [1, 2],      "totalMinutes": 165, "tip": "Lock in 4-state `logic` and the 5-Stage Debug Triage Loop early — it speeds up every remaining day."},
    {"day": 2, "label": "Day 2", "theme": "Combinational Blocks & RV32I ALU", "moduleIds": [3, 4],      "totalMinutes": 180, "tip": "Spend 10 mins in the V2 Bit-Width Visualizer (M4) to immunize yourself against silent unsigned coercion."},
    {"day": 3, "label": "Day 3", "theme": "Event Scheduler & Sequential Core", "moduleIds": [5, 6],     "totalMinutes": 165, "tip": "Step through all 3 scenarios in V1 (M5) — blocking `=` vs `<=` clicks permanently once you see the NBA queue."},
    {"day": 4, "label": "Day 4", "theme": "Memory, RegFile & FSMDs",          "moduleIds": [7, 8],      "totalMinutes": 195, "tip": "Heaviest sequential day (3h 15m): split into two 90m blocks with a break between RegFile/RAM (M7) and FSMs (M8)."},
    {"day": 5, "label": "Day 5", "theme": "Scalable SV Architecture",         "moduleIds": [9, 10, 11], "totalMinutes": 195, "tip": "Three focused language/architecture modules (~1h each) that directly mirror `RS5_pkg.sv`, `plic.sv`, and `Peripherals.sv`."},
    {"day": 6, "label": "Day 6", "theme": "Verification, Lint & RS5 Pipeline", "moduleIds": [12, 13, 14], "totalMinutes": 195, "tip": "Finish with the V3 Pipeline & 6-Event Interrupt Explorer (M14) so Day 7's capstones feel crystal clear."},
    {"day": 7, "label": "Day 7", "theme": "RS5 Capstones I & II (ISA + SoC)", "moduleIds": [15, 16],    "totalMinutes": 195, "tip": "Capstone day! Build custom `NOR`/`ADD8S` in the morning (M15) and the signed `periph2.sv` dot-product SoC in the afternoon (M16)."},
]

# Prepend each module's Concept Check (M*.0) before its 4 HDL Labs (M*.1–M*.4)
MODULES: List[Dict[str, Any]] = []
EXERCISES: List[Dict[str, Any]] = []
for _m in _RAW_MODULES:
    _m_copy = dict(_m)
    _pace = MODULE_PACING.get(_m["id"], {"estimatedMinutes": 75, "recommendedDay": 1, "timeBreakdown": ""})
    _m_copy.update(_pace)
    _hdl_ids = list(_m.get("exercises", []))
    _cc = CONCEPT_CHECKS_BY_MODULE.get(_m["id"])
    if _cc:
        _m_copy["exercises"] = [_cc["id"]] + [eid for eid in _hdl_ids if eid != _cc["id"]]
        EXERCISES.append(_cc)
    else:
        _m_copy["exercises"] = _hdl_ids
    for _eid in _hdl_ids:
        if _eid in _HDL_EXERCISES_BY_ID:
            EXERCISES.append(_HDL_EXERCISES_BY_ID[_eid])
    MODULES.append(_m_copy)

EXERCISES_BY_ID: Dict[str, Dict[str, Any]] = {ex["id"]: ex for ex in EXERCISES}


# =============================================================================
# QUICK REFERENCE DRAWER DATA
# =============================================================================

REFERENCE_DATA: Dict[str, Any] = {
    "debugPlaybook": [
        {
            "stage": 1,
            "title": "Static Lint & Elaboration First",
            "tool": "verilator --lint-only -Wall",
            "goal": "Catch width mismatches, implicit wires, undriven signals, inferred latches & wrong `=`/`<=` before opening any waveform.",
            "signals": "WIDTHEXPAND, WIDTHTRUNC, LATCH, UNDRIVEN, UNUSEDSIGNAL, BLKSEQ, COMBDLY",
        },
        {
            "stage": 2,
            "title": "Directed Test & Failure Timestamp (t_fail)",
            "tool": "iverilog -g2012 + vvp",
            "goal": "Reproduce with minimal directed stimulus; log exact `t_fail`, inputs, `expected`, and `actual` using 4-state `===` checks.",
            "signals": "Console FAIL / assert lines -> pin exact timestamp t_fail",
        },
        {
            "stage": 3,
            "title": "Waveform Cone-of-Influence Backtracing",
            "tool": "Interactive VCD Viewer + Golden Diff",
            "goal": "Start at the crimson Golden Diff at t_fail and trace BACKWARD (output ← comb ← reg ← enable/reset) to isolate the first cycle of root-cause divergence.",
            "signals": "Crimson Golden Diff bands, cursor readout, hex/bin/signed radices",
        },
        {
            "stage": 4,
            "title": "4-State (X/Z), Reset & Event-Region Audit",
            "tool": "4-state Icarus VCD + Event Scheduler",
            "goal": "Distinguish uninitialized `X`, multi-driver contention, inverted `!reset_n`, `=`/`<=` race conditions, and off-by-one registered enable alignment.",
            "signals": "Red `X` / Blue `Z` waveform traces, clock-edge alignment",
        },
        {
            "stage": 5,
            "title": "Synthesis & Corner-Case Sign-Off",
            "tool": "yosys (read_verilog -sv; proc; opt; stat)",
            "goal": "Verify 0 unintended `$dlatch` cells, sensible FF/mux counts, no `#delay`/`initial` in RTL, and full corner-case regression (`0`, `MAX`, signed `-1`, stalls).",
            "signals": "Yosys cell table (`$dlatch == 0`, `$dff`, `$mux`)",
        },
    ],
    "cummingsRules": [
        {"num": 1, "rule": "Sequential logic (`always_ff`): ALWAYS use nonblocking assignments (`<=`)."},
        {"num": 2, "rule": "Latches (`always_latch`, if ever intentional): use nonblocking assignments (`<=`)."},
        {"num": 3, "rule": "Combinational logic (`always_comb`): ALWAYS use blocking assignments (`=`)."},
        {"num": 4, "rule": "Mixed comb + seq in one block (avoid if possible): use nonblocking (`<=`)."},
        {"num": 5, "rule": "NEVER mix blocking (`=`) and nonblocking (`<=`) in the same `always` block."},
        {"num": 6, "rule": "NEVER drive the same `logic` variable from more than one `always` block."},
        {"num": 7, "rule": "Prevent latches in `always_comb`: assign defaults at top of block + include `default:` in every `case`."},
        {"num": 8, "rule": "Use `unique case` / `priority case` instead of deprecated `// synopsys full_case parallel_case` pragmas."},
    ],
    "vhdlBridgeTable": [
        {"vhdl": "`entity` + `architecture`", "sv": "`module name (...); ... endmodule`", "note": "Single design unit with ANSI port list."},
        {"vhdl": "`std_logic` / `std_logic_vector(31 downto 0)`", "sv": "`logic` / `logic [31:0]`", "note": "4-state (`0, 1, X, Z`); single-driver checked."},
        {"vhdl": "`(others => '0')` / `(others => '1')`", "sv": "`'0` / `'1`", "note": "SV fill literals auto-match target width."},
        {"vhdl": "`a & b` (concatenation)", "sv": "`{a, b}` (concat), `{N{x}}` (replicate)", "note": "TRAP: `&` in SV is bitwise / reduction AND!"},
        {"vhdl": "`process(all)` (combinational)", "sv": "`always_comb begin ... end`", "note": "Use blocking `=`; assign defaults at top."},
        {"vhdl": "`if rising_edge(clk)`", "sv": "`always_ff @(posedge clk or negedge reset_n)`", "note": "Use nonblocking `<=`; RS5 uses active-low `reset_n`."},
        {"vhdl": "`signed(a) < signed(b)`", "sv": "`$signed(a) < $signed(b)`", "note": "TRAP: Mixing signed + unsigned forces UNSIGNED!"},
        {"vhdl": "`wait for 10 ns; assert ...`", "sv": "`#10; assert (x === exp) else $display(...);`", "note": "Use `===` in TBs so `X` never silently passes."},
    ],
    "rs5MemoryMap": [
        {"nibble": "`4'h0`–`4'h1`", "range": "`0x0000_0000`–`0x1FFF_FFFF`", "signal": "`enable_ram`", "target": "Instruction & Data RAM (512 MB)"},
        {"nibble": "`4'h2`", "range": "`0x2000_0000`–`0x2FFF_FFFF`", "signal": "`enable_rtc`", "target": "Real-Time Clock (`rtc.sv`: `mtime`/`mtimecmp`)"},
        {"nibble": "`4'h4`", "range": "`0x4000_0000`–`0x4FFF_FFFF`", "signal": "`enable_plic`", "target": "PLIC (`plic.sv`: IP/IE/Claim-Complete)"},
        {"nibble": "`4'h8`", "range": "`0x8000_0000`–`0x8FFF_FFFF`", "signal": "`enable_tb`", "target": "Testbench Console (`0x8000_4000`) & Halt (`0x8000_0000`)"},
        {"nibble": "`4'h9`–`4'hF`", "range": "`0x9000_0000`–`0xFFFF_FFFF`", "signal": "`enable_periph`", "target": "Custom Peripherals (`periph.sv` / `periph2.sv` in `RS5_3.pdf`)"},
    ],
    "v2Presets": [
        {"label": "TRAP: Signed + Unsigned Mix", "aWidth": 8, "aSigned": True, "aVal": "-5", "bWidth": 8, "bSigned": False, "bVal": "0", "op": "<", "lhsWidth": 1},
        {"label": "TRAP: Unsigned >>> Shift", "aWidth": 8, "aSigned": False, "aVal": "0x80", "bWidth": 4, "bSigned": False, "bVal": "2", "op": ">>>", "lhsWidth": 8},
        {"label": "FIX: Signed >>> Shift", "aWidth": 8, "aSigned": True, "aVal": "0x80", "bWidth": 4, "bSigned": False, "bVal": "2", "op": ">>>", "lhsWidth": 8},
        {"label": "TRAP: 8-bit Carry Dropped", "aWidth": 8, "aSigned": False, "aVal": "200", "bWidth": 8, "bSigned": False, "bVal": "100", "op": "+", "lhsWidth": 8},
        {"label": "RS5 ADD8S: 9-bit Lane Sum", "aWidth": 8, "aSigned": False, "aVal": "200", "bWidth": 8, "bSigned": False, "bVal": "100", "op": "+", "lhsWidth": 9},
    ],
}


def get_public_curriculum() -> Dict[str, Any]:
    """Return full v2.0 curriculum payload for the frontend."""
    return {
        "title": "SystemVerilog RTL Engineering Lab",
        "subtitle": "IEEE 1800-2017 · 5 Parts · 16 Modules · Verilator + Icarus + Yosys · RS5 Track",
        "parts": PARTS,
        "modules": MODULES,
        "exercises": EXERCISES,
        "studyPlan": {
            "days": SEVEN_DAY_PLAN,
            "totalMinutes": sum(d["totalMinutes"] for d in SEVEN_DAY_PLAN),
            "targetDays": 7,
            "dailyRangeLabel": "~2h 45m – 3h 15m / day (part-time 1-week pace)",
        },
        "reference": REFERENCE_DATA,
    }
