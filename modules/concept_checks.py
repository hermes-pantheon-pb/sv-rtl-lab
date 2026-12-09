#!/usr/bin/env python3
"""
Concept Check & Analytical Warm-Up Exercises (M1.0–M16.0) for sv-rtl-lab.
One structured 3-question diagnostic per module (16 exercises · 48 questions total),
inspired by Stuart Sutherland, Cliff Cummings (SNUG), Harris & Harris (DDCA RISC-V),
HDLBits, IEEE 1800-2017, and gaph-pucrs/RS5 tutorials (RS5_1 / RS5_2 / RS5_3).
"""

from __future__ import annotations

import re
from typing import Any, Dict, List


def _norm_text(val: Any) -> str:
    s = str(val or "").strip().lower()
    s = re.sub(r"[\s_]+", "", s)
    return s


def grade_concept_check(exercise: Dict[str, Any], submitted: Dict[str, Any]) -> Dict[str, Any]:
    """Grade a concept check exercise and return per-question feedback."""
    questions: List[Dict[str, Any]] = exercise.get("questions", [])
    results: List[Dict[str, Any]] = []
    correct_count = 0

    for q in questions:
        qid = q["id"]
        qtype = q["type"]
        raw_ans = submitted.get(qid, "")
        is_correct = False

        if qtype == "mcq":
            try:
                is_correct = int(raw_ans) == int(q["answerIndex"])
            except (TypeError, ValueError):
                is_correct = False
            expected_display = q["options"][q["answerIndex"]]
        else:
            norm_in = _norm_text(raw_ans)
            accepted = [_norm_text(a) for a in q.get("acceptedAnswers", [q.get("answer", "")])]
            is_correct = bool(norm_in) and (norm_in in accepted)
            expected_display = q.get("answerDisplay") or (q.get("acceptedAnswers", [""])[0])

        if is_correct:
            correct_count += 1

        results.append({
            "id": qid,
            "correct": is_correct,
            "expected": expected_display,
            "explanation": q["explanation"],
        })

    total = len(questions)
    passed = total > 0 and correct_count == total
    return {
        "exerciseId": exercise["id"],
        "passed": passed,
        "correctCount": correct_count,
        "totalCount": total,
        "summary": (
            f"CONCEPT CHECK PASSED ({correct_count}/{total}) — Ready for {exercise['id'].split('.')[0]}.1 HDL Lab!"
            if passed
            else f"{correct_count}/{total} correct — review the red explanations below and retry."
        ),
        "results": results,
    }


CONCEPT_CHECKS: List[Dict[str, Any]] = [
    # ------------------------------------------------------------------
    # PART I — M1.0 to M4.0
    # ------------------------------------------------------------------
    {
        "id": "M1.0",
        "moduleId": 1,
        "code": "M1.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "4-State Semantics, Fill Literals & Concatenation (Sutherland Ch. 3)",
        "sources": "Sutherland Ch. 3 · IEEE 1800-2017 Clause 5.7 & 11.4 · Free Range VHDL Bridge",
        "statement": "Before writing your first SystemVerilog module in `M1.1`, verify your intuition on 4-state `X`-propagation, SV fill literals, and the classic VHDL `&` vs. SystemVerilog `{}` trap.",
        "intuition": "Most early SV bugs come from treating `logic` like a 2-state C integer or applying VHDL's `&` concatenation operator (which is bitwise/reduction AND in SV!).",
        "hints": [
            "In 4-state Boolean algebra, a controlling input (`0` for AND, `1` for OR) overrides an unknown `X`.",
            "SystemVerilog's unsized fill literal `'1` auto-expands to all 1s of the LHS width; `1'b1` zero-extends!",
            "In SystemVerilog, `{a, b}` concatenates vectors while `a & b` computes bitwise AND."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "mcq",
                "source": "IEEE 1800-2017 Table 11-9 (4-State Logic)",
                "prompt": "In 4-state SystemVerilog simulation, what do `(1'bx & 1'b0)` and `(1'bx | 1'b0)` evaluate to, respectively?",
                "options": [
                    "1'b0 and 1'bx",
                    "1'bx and 1'bx",
                    "1'b0 and 1'b0",
                    "1'bx and 1'b0"
                ],
                "answerIndex": 0,
                "explanation": "For AND, `0` is a controlling value: `X & 0` is deterministically `0` regardless of whether `X` is `0` or `1`. For OR, `0` is NOT controlling: `X | 0` remains `X` (whereas `X | 1` is `1`)."
            },
            {
                "id": "q2",
                "type": "text",
                "source": "Sutherland Ch. 3 — Unsized Fill vs. Sized Literals",
                "prompt": "Given `logic [7:0] mask_a, mask_b;` with `assign mask_a = '1;` and `assign mask_b = 1'b1;`, what is `mask_a ^ mask_b` in 2-digit hex (e.g., `0xAB`)?",
                "code": "logic [7:0] mask_a, mask_b;\nassign mask_a = '1;\nassign mask_b = 1'b1;\n// What is (mask_a ^ mask_b) in hex?",
                "placeholder": "e.g. 0xFE",
                "answerDisplay": "0xFE (8'hFE)",
                "acceptedAnswers": ["0xfe", "fe", "8'hfe", "'hfe"],
                "explanation": "`'1` fills all 8 bits (`8'hFF`), whereas `1'b1` zero-extends to `8'h01`. Therefore `8'hFF ^ 8'h01 = 8'hFE`."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "Free Range VHDL -> SystemVerilog Pitfall",
                "prompt": "A VHDL engineer wants to sign-extend an 8-bit `imm8` into 32 bits and writes `assign out = imm8[7] & imm8;`. What does SystemVerilog actually synthesize?",
                "options": [
                    "A 32-bit sign-extended vector",
                    "Bitwise AND of zero-extended `imm8[7]` with `imm8` (silently zeroing bits [31:1]!)",
                    "A compile-time syntax error because `&` requires identical widths",
                    "A 9-bit concatenation `{imm8[7], imm8}`"
                ],
                "answerIndex": 1,
                "explanation": "In SV, `&` is bitwise AND (not VHDL concatenation!). `imm8[7]` zero-extends to 8 bits (`0000_000s`), ANDs with `imm8`, and zero-extends to 32 bits! Always use replication + concatenation: `{{24{imm8[7]}}, imm8}`."
            }
        ]
    },
    {
        "id": "M2.0",
        "moduleId": 2,
        "code": "M2.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "5-Stage Debug Triage Loop & 4-State Testbench Checks",
        "sources": "Industry RTL Debug Playbook · IEEE 1800 Clause 11.4.6 (`==` vs `===`)",
        "statement": "Before writing your first mutation-tested testbench in `M2.1`, lock in the 5-Stage Hardware Debug Triage order and the difference between 2-state `==` and 4-state `===`.",
        "intuition": "A testbench that uses `if (out != exp)` will silently PASS when `out` is `4'bxxxx`, because `(4'bxxxx != 4'b0101)` evaluates to `1'bx`, which `if (...)` treats as FALSE!",
        "hints": [
            "Always run static lint BEFORE opening waveforms — lint catches width/latch bugs in milliseconds.",
            "In SV, `===` and `!==` are 4-state case-equality operators that match `X` and `Z` bit-for-bit.",
            "Cone-of-Influence debugging always starts at the failing output at `t_fail` and traces BACKWARD."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "mcq",
                "source": "5-Stage Hardware Debug Triage Loop",
                "prompt": "Your simulation fails at `t = 45 ns`. Following the 5-Stage Hardware Debug Triage Loop, what should you check FIRST before scrolling through a VCD waveform?",
                "options": [
                    "Stage 1: Run `verilator --lint-only -Wall` to catch static width, undriven, latch, or `=`/`<=` bugs",
                    "Stage 5: Run Yosys synthesis to count total logic gates",
                    "Randomly add `#5` delays inside the DUT to see if timing changes",
                    "Replace `logic` with `bit` so all `X` values disappear"
                ],
                "answerIndex": 0,
                "explanation": "Stage 1 (Static Lint) catches the majority of RTL typos (width truncation, undriven wires, inferred latches, blocking in `always_ff`) instantaneously with exact line numbers before you ever inspect waveforms."
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "Sutherland Ch. 11 — Classic Testbench X-Optimism Bug",
                "prompt": "Consider `if (dut_out != 4'hA) fails++;` when a broken DUT drives `dut_out = 4'bxxxx`. What happens?",
                "options": [
                    "`fails` increments by 1 because `xxxx` is not equal to `4'hA`",
                    "`fails` does NOT increment! `(4'bxxxx != 4'hA)` yields `1'bx`, and `if (1'bx)` skips the body!",
                    "Icarus Verilog aborts with a fatal runtime error",
                    "The simulator forces `dut_out` to `4'h0` before comparing"
                ],
                "answerIndex": 1,
                "explanation": "In SystemVerilog, `!=` returns `1'bx` if any bit is `X`, and `if (1'bx)` takes the FALSE branch — masking broken RTL! Always use 4-state `!==` (or `assert (dut_out === exp)`) in testbenches."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "Stage 3 — Waveform Cone-of-Influence Backtracing",
                "prompt": "In Stage 3 (VCD Waveform Backtracing), once you jump to the crimson Golden Diff marker at `t_fail`, in which direction do you trace signals?",
                "options": [
                    "Forward from `t_fail` to the end of simulation to see all downstream errors",
                    "Alphabetically through every wire in the module",
                    "Backward through the logic cone (`output <- comb <- register <- enable/reset`) to find the first cycle of root divergence",
                    "Only inspect the clock and reset signals"
                ],
                "answerIndex": 2,
                "explanation": "Downstream mismatches are usually cascading symptoms. Tracing backward from the failing output at `t_fail` isolates the exact first wire/cycle where actual hardware diverged from intent."
            }
        ]
    },
    {
        "id": "M3.0",
        "moduleId": 3,
        "code": "M3.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "always_comb, Latch Prevention & RS5 MMIO Decode (Cummings / Harris & Harris)",
        "sources": "Cummings SNUG 2000 · Harris & Harris Ch. 4 · RS5_3.pdf Slide 24",
        "statement": "Before building muxes, decoders, priority encoders, and the RS5 SoC combinational decoder in `M3.1`–`M3.4`, test your ability to spot latches and predict priority vs. parallel hardware.",
        "intuition": "Every combinational output assigned inside `always_comb` MUST receive a value on EVERY possible control path — otherwise synthesis inserts a level-sensitive `$dlatch` to hold the old value!",
        "hints": [
            "Assigning `y = '0;` at the very top of `always_comb` guarantees zero latches even if an `if` has no `else`.",
            "`priority case` / `if-else-if` synthesizes a cascaded priority chain; `unique case` communicates mutually exclusive parallel selection.",
            "RS5 decodes its top-level SoC slaves via the upper address nibble `addr[31:28]`."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "mcq",
                "source": "Cummings SNUG 2000 — Inferred Latches",
                "prompt": "Which of the following `always_comb` blocks is GUARANTEED to synthesize with ZERO `$dlatch` cells?",
                "code": "// (A) always_comb begin if (en) y = a; end\n// (B) always_comb begin y = '0; if (en) y = a; end\n// (C) always_comb begin case (sel) 2'b00: y = a; 2'b01: y = b; endcase end\n// (D) always_comb begin if (sel) y = a; else z = b; end",
                "options": [
                    "(A) only",
                    "(B) only — top-of-block default covers the `!en` path",
                    "(B) and (C)",
                    "(D) only — it has an `else` branch"
                ],
                "answerIndex": 1,
                "explanation": "In (A), `y` is unassigned when `!en`. In (C), `2'b10`/`2'b11` are missing (no `default:`). In (D), `y` latches when `!sel` and `z` latches when `sel`! Only (B) assigns `y` on every path."
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "Harris & Harris Ch. 4 — Priority Encoder vs. Parallel Mux",
                "prompt": "You need a 4-input priority encoder where `req_i[3]` beats `req_i[2]`, which beats `req_i[1]`, which beats `req_i[0]`. Why is `unique case (1'b1)` WRONG if multiple bits of `req_i` can be `1` simultaneously?",
                "options": [
                    "`unique case` triggers a simulation/assertion violation (and lets synthesis assume mutual exclusion) when >1 case item matches!",
                    "`unique case` only works on 1-bit selectors",
                    "`unique case` always infers a flip-flop",
                    "`unique case` reverses bit order from LSB to MSB"
                ],
                "answerIndex": 0,
                "explanation": "`unique` asserts that at most ONE item matches (parallel mux). When multiple request bits can be asserted at once, use `if / else if` or `priority casez` so priority order is explicitly preserved."
            },
            {
                "id": "q3",
                "type": "text",
                "source": "RS5_3.pdf Slide 24 — SoC Upper-Nibble Bus Decode",
                "prompt": "In `RS5`, MMIO regions are selected by `addr[31:28]`: `4'h0..1` = RAM, `4'h2` = RTC, `4'h4` = PLIC, `4'h8` = TB, `4'h9..F` = Periph. Which target (`RAM`, `RTC`, `PLIC`, `TB`, or `PERIPH`) is selected by `addr = 32'h4000_0004`?",
                "placeholder": "RAM / RTC / PLIC / TB / PERIPH",
                "answerDisplay": "PLIC",
                "acceptedAnswers": ["plic"],
                "explanation": "`addr[31:28] = 4'h4` maps directly to the Platform-Level Interrupt Controller (`rtl/plic.sv`, where `0x4000_0004` is the CLAIM/COMPLETE register)."
            }
        ]
    },
    {
        "id": "M4.0",
        "moduleId": 4,
        "code": "M4.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "IEEE 1800 Bit-Width, Signedness & Carry Traps (Table 11-21)",
        "sources": "IEEE 1800-2017 Table 11-21 · Sutherland Ch. 5 · V2 Visualizer",
        "statement": "Before designing adders, comparators, barrel shifters, and the RV32I ALU in `M4.1`–`M4.4`, verify you can predict SystemVerilog's silent sizing and signedness coercion rules (try the V2 Visualizer on the Theory tab if unsure!).",
        "intuition": "In SystemVerilog, mixing ONE unsigned operand with a signed operand forces the ENTIRE expression to unsigned — and `>>>` on an unsigned signal silently degrades to logical right shift `>>`!",
        "hints": [
            "If ANY operand in a binary comparison or arithmetic expression is unsigned, SV evaluates the whole expression as UNSIGNED.",
            "In `assign {cout, sum} = a + b;`, the LHS width is 9 bits (for 8-bit `a, b`), which widens the addition context to 9 bits!",
            "`logic [7:0] x = 8'h80;` is unsigned by default, so `x >>> 2` shifts in `0`s unless wrapped in `$signed(x)`."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "text",
                "source": "Sutherland Ch. 5 — The Famous Mixed-Sign Trap",
                "prompt": "What single bit (`0` or `1`) is assigned to `lt` below?",
                "code": "logic signed [7:0] a = -8'sd5;  // 8'hFB\nlogic        [7:0] b =  8'd0;   // unsigned!\nlogic lt;\nassign lt = (a < b);",
                "placeholder": "0 or 1",
                "answerDisplay": "0 (unsigned 251 < 0 is FALSE!)",
                "acceptedAnswers": ["0", "1'b0", "false"],
                "explanation": "Because `b` is unsigned, SystemVerilog converts BOTH operands to unsigned! `a` (`8'hFB`) becomes unsigned `251`, and `251 < 0` is `0` (FALSE)! Fix: `($signed(a) < $signed(b))`."
            },
            {
                "id": "q2",
                "type": "text",
                "source": "IEEE 1800 Clause 11.4.10 — Arithmetic Shift `>>>` Trap",
                "prompt": "Given unsigned `logic [7:0] x = 8'h80;`, what 2-digit hex value does `(x >>> 2)` produce (WITHOUT `$signed`)?",
                "code": "logic [7:0] x = 8'h80; // unsigned 1000_0000\nlogic [7:0] y;\nassign y = x >>> 2;",
                "placeholder": "e.g. 0x20",
                "answerDisplay": "0x20 (8'h20 — NOT 0xE0!)",
                "acceptedAnswers": ["0x20", "20", "8'h20", "'h20"],
                "explanation": "Without `signed` or `$signed(x)`, `>>>` behaves identically to logical `>>` and shifts in zeros: `1000_0000 >>> 2 = 0010_0000 = 8'h20`! With `$signed(x) >>> 2`, sign extension gives `8'hE0`."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "IEEE 1800 Table 11-21 — Context-Determined Addition Width",
                "prompt": "Given `logic [7:0] a = 8'd200, b = 8'd100;`, why does `logic [8:0] sum9 = a + b;` produce `9'd300` while `logic [7:0] sum8 = a + b;` produces `8'd44`?",
                "options": [
                    "Addition is context-determined: its evaluation width is `max(width(LHS), width(a), width(b))`, so a 9-bit LHS promotes `a` and `b` to 9 bits before adding!",
                    "`+` always evaluates in 32 bits and truncates randomly",
                    "Only `sum8` uses two's complement arithmetic",
                    "Because `200` is negative in 8-bit unsigned arithmetic"
                ],
                "answerIndex": 0,
                "explanation": "By IEEE 1800 Table 11-21, `+` is context-determined: the LHS width propagates into the operands. A 9-bit LHS (`sum9` or `{cout, sum}`) widens operands to 9 bits so the carry-out (`300 = 9'h12C`) is preserved."
            }
        ]
    },

    # ------------------------------------------------------------------
    # PART II — M5.0 to M8.0
    # ------------------------------------------------------------------
    {
        "id": "M5.0",
        "moduleId": 5,
        "code": "M5.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "Stratified Event Scheduler & Cummings' Rules (SNUG 2000)",
        "sources": "Cummings SNUG 2000 · IEEE 1800 Clause 4.4 · V1 Stepper · RS5_3.pdf Slide 27",
        "statement": "Before fixing blocking/nonblocking race conditions and the RS5 registered chip-enable bug in `M5.1`–`M5.4`, predict exactly what happens in the Active and NBA event queues.",
        "intuition": "Blocking `=` evaluates AND updates immediately in the Active region; nonblocking `<=` evaluates RHS in Active and defers ALL LHS commits to the NBA region — matching real edge-triggered flip-flops.",
        "hints": [
            "Try the V1 Event-Scheduler Stepper on the Theory tab to watch Active and NBA queues live.",
            "With `q1 = d; q2 = q1;` in one `always_ff`, `q2` reads the ALREADY-updated `q1` on the same clock edge.",
            "Synchronous memories/peripherals return read data 1 cycle AFTER the address phase."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "text",
                "source": "Cummings SNUG 2000 — Shift Register Collapse",
                "prompt": "Before `posedge clk`, `d = 8'hA5`, `q1 = 8'h11`, `q2 = 8'h00`. After ONE rising clock edge of the buggy blocking code below, what is `q2` in hex?",
                "code": "always_ff @(posedge clk) begin\n  q1 = d;\n  q2 = q1;\nend",
                "placeholder": "e.g. 0xA5",
                "answerDisplay": "0xA5 (8'hA5 — pipeline stage collapsed!)",
                "acceptedAnswers": ["0xa5", "a5", "8'ha5", "'ha5"],
                "explanation": "Blocking `q1 = d` overwrites `q1` immediately to `0xA5` in the Active region, so `q2 = q1` reads `0xA5` instead of `0x11` — collapsing two flip-flops into one!"
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "Cummings' 8 Nonblocking Coding Guidelines",
                "prompt": "Which statement accurately reflects Cummings' Guidelines #1, #3, and #5?",
                "options": [
                    "Use `<=` in `always_ff`, `=` in `always_comb`, and NEVER mix `=` and `<=` in the same `always` block",
                    "Use `=` in `always_ff` for faster simulation and `<=` in `always_comb` to avoid glitches",
                    "Mix `=` for temporary variables and `<=` for outputs freely inside every `always_ff`",
                    "Nonblocking `<=` only works for 1-bit signals"
                ],
                "answerIndex": 0,
                "explanation": "Cummings' golden rules: sequential `always_ff` -> `<=`; combinational `always_comb` -> `=`; never mix blocking and nonblocking in the same `always` block."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "RS5_3.pdf Slide 27 — Registered Chip-Enable Alignment",
                "prompt": "In `RS5` (`sim/testbench.sv`), why does the read-data multiplexer select `periph_data_out` using registered `enable_periph_r` instead of combinational `enable_periph`?",
                "options": [
                    "Because synchronous peripherals latch read data on the clock edge and drive `data_o` on Cycle N+1, when combinational `enable_periph` has already moved to the next address!",
                    "Because `always_comb` cannot read `enable_periph` directly",
                    "Because Verilator forbids combinational muxes on 32-bit buses",
                    "To double the peripheral's clock frequency"
                ],
                "answerIndex": 0,
                "explanation": "Registering `enable_periph_r <= enable_periph` delays the mux select by exactly 1 clock cycle so it aligns with the synchronous read data returning on Cycle N+1."
            }
        ]
    },
    {
        "id": "M6.0",
        "moduleId": 6,
        "code": "M6.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "Flip-Flops, Async Resets, Edge Detectors & CDC (Sutherland Ch. 7)",
        "sources": "Sutherland Ch. 7 · Harris & Harris Ch. 3 · RS5 `Peripherals.sv`",
        "statement": "Before building flip-flops, shift registers, edge detectors, and clocked testbenches in `M6.1`–`M6.4`, confirm your grasp of async active-low resets and 1-cycle pulse detection.",
        "intuition": "Every sequential block in `RS5` follows `always_ff @(posedge clk or negedge reset_n) if (!reset_n) ...` — getting the reset polarity or edge sensitivity wrong creates instant silicon bugs.",
        "hints": [
            "For an active-LOW asynchronous reset `reset_n`, the sensitivity list must trigger on `negedge reset_n` and check `if (!reset_n)`.",
            "A rising-edge detector fires for 1 cycle when the current sampled bit is `1` and the previous cycle's bit was `0`.",
            "2-FF synchronizers mitigate metastability on asynchronous external inputs (like pushbuttons)."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "mcq",
                "source": "RS5 Reset Convention (`reset_n`)",
                "prompt": "What is the idiomatic `RS5` header for a flip-flop with an active-LOW asynchronous reset `reset_n`?",
                "options": [
                    "`always_ff @(posedge clk or posedge reset_n) if (!reset_n)`",
                    "`always_ff @(posedge clk or negedge reset_n) if (!reset_n)`",
                    "`always_ff @(posedge clk) if (!reset_n)` (synchronous)",
                    "`always_comb if (!reset_n)`"
                ],
                "answerIndex": 1,
                "explanation": "An active-low asynchronous reset asserts when `reset_n` transitions `1 -> 0` (`negedge reset_n`), and inside the block the reset condition is `if (!reset_n)`."
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "Canonical Building Block — Rising-Edge Detector",
                "prompt": "Given a synchronized signal `sig` and its 1-cycle delayed flip-flop `sig_d` (`sig_d <= sig;`), which combinational expression generates a 1-clock-cycle pulse ONLY on a `0 -> 1` rising edge of `sig`?",
                "options": [
                    "`sig & ~sig_d`",
                    "`~sig & sig_d`",
                    "`sig ^ sig_d`",
                    "`sig | sig_d`"
                ],
                "answerIndex": 0,
                "explanation": "`sig & ~sig_d` is `1` exclusively on the single cycle where `sig` just became `1` while `sig_d` still holds `0`. (`~sig & sig_d` detects falling edges; `sig ^ sig_d` detects both edges.)"
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "CDC Fundamentals — 2-FF Synchronizer",
                "prompt": "Why do FPGA/ASIC designs pass an external asynchronous button input through a 2-stage flip-flop synchronizer before feeding an FSM?",
                "options": [
                    "To speed up the clock frequency of the button",
                    "To give a potentially metastable 1st flip-flop one full clock period to resolve to a clean `0` or `1` before the 2nd flip-flop samples it",
                    "Because SystemVerilog forbids connecting input ports directly to `always_comb`",
                    "To automatically invert active-low buttons into active-high signals"
                ],
                "answerIndex": 1,
                "explanation": "If an asynchronous input violates setup/hold time on FF1, FF1 may go metastable. Allowing one full clock period before FF2 samples FF1 exponentially reduces the probability of metastability propagating into downstream logic."
            }
        ]
    },
    {
        "id": "M7.0",
        "moduleId": 7,
        "code": "M7.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "Counters, Register Files (`x0 == 0`) & Synchronous RAMs",
        "sources": "Harris & Harris Ch. 5 · RS5 `rtl/regbank.sv` · `rtl/rtc.sv` · `sim/RAM_mem.sv`",
        "statement": "Before coding modulo counters, the RS5 timer, the 32×32 RISC-V register file, and a byte-write synchronous RAM in `M7.1`–`M7.4`, check your architectural sizing and invariants.",
        "intuition": "Memory blocks are the backbone of every CPU: knowing exact `$clog2` counter widths, RISC-V's hardwired `x0 == 0` invariant, and synchronous BRAM inference rules prevents subtle off-by-one bugs.",
        "hints": [
            "A modulo-10 counter counts `0..9` (10 distinct states), needing `ceil(log2(10)) = 4` bits.",
            "In RISC-V, writing to `x0` MUST be ignored (or reads of `x0` always return `32'd0`).",
            "Resetting a 4096-entry RAM array in `if (!reset_n)` destroys FPGA Block-RAM inference!"
        ],
        "questions": [
            {
                "id": "q1",
                "type": "text",
                "source": "IEEE 1800 System Function `$clog2`",
                "prompt": "What integer value does `$clog2(1000)` return (the minimum bit-width for a counter counting `0` to `999`)?",
                "placeholder": "integer",
                "answerDisplay": "10 (since 2^9 = 512 < 1000 <= 1024 = 2^10)",
                "acceptedAnswers": ["10"],
                "explanation": "`$clog2(N)` computes `ceil(log2(N))`. Since `2^9 = 512 < 1000 <= 1024 = 2^10`, `$clog2(1000) == 10` bits (`logic [9:0]`)."
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "RS5 `rtl/regbank.sv` — RISC-V Register File Invariant",
                "prompt": "In a RISC-V `regbank.sv`, software executes `ADDI x0, x0, 42` (`we = 1, rd = 5'd0, wdata = 32'd42`), and the next instruction reads `rs1 = 5'd0`. What MUST `rs1_data` return?",
                "options": [
                    "`32'd42` until the next reset",
                    "`32'd0` — RISC-V `x0` is architecturally hardwired to zero; writes to `rd == 0` never change `x0`",
                    "`32'hXXXX_XXXX` because writing to `x0` is undefined",
                    "`32'd1` (exception flag)"
                ],
                "answerIndex": 1,
                "explanation": "In RISC-V (and `rtl/regbank.sv`), `x0` is permanently `0`: guard writes with `if (we && rd != 5'd0)` and/or force reads `rs1 == 0 ? 32'd0 : regs[rs1]`."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "FPGA/ASIC Memory Synthesis (`sim/RAM_mem.sv`)",
                "prompt": "Why should you NOT add a `for (int i = 0; i < DEPTH; i++) mem[i] <= '0;` async reset loop to a large synchronous RAM (`mem [0:1023]`)?",
                "options": [
                    "FPGA Block RAMs (BRAMs) have no global async-clear pin, so resetting every word forces synthesis to build thousands of discrete flip-flops instead of BRAM!",
                    "SystemVerilog forbids `for` loops inside `always_ff`",
                    "Asynchronous resets only work on 1-bit arrays",
                    "Icarus Verilog cannot simulate loops over 256 iterations"
                ],
                "answerIndex": 0,
                "explanation": "Hardware SRAM/BRAM macros cannot clear all words in one async reset cycle. Adding an array-wide reset loop prevents BRAM inference and explodes area into tens of thousands of registers."
            }
        ]
    },
    {
        "id": "M8.0",
        "moduleId": 8,
        "code": "M8.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "Moore vs. Mealy FSMs & FSMD Design (Cummings SNUG 2003)",
        "sources": "Cummings SNUG 2003 · Harris & Harris Ch. 3 · RS5 `rtl/mul.sv` & `RS5_3.pdf` `periph.sv`",
        "statement": "Before building typed-`enum` FSMs, debugging an FSM latch, and implementing `mul.sv` & `periph.sv` FSMDs in `M8.1`–`M8.4`, check your FSM fundamentals.",
        "intuition": "Clean FSMs separate **state memory** (`always_ff`, `<=`) from **next-state logic** (`always_comb`, `=`, with `next_state = state;` default) — and Moore outputs depend strictly on `state` (zero input-to-output combinational glitch paths).",
        "hints": [
            "Moore outputs depend ONLY on the current state; Mealy outputs depend on BOTH current state and current inputs.",
            "Putting `next_state = state;` at the top of `always_comb` prevents both inferred latches and accidental state drops.",
            "In `RS5_3.pdf`, `periph.sv` uses a 3-state FSMD (`IDLE -> SUM/BUSY -> INT/DONE`) to coordinate datapath execution and PLIC interrupts."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "mcq",
                "source": "Harris & Harris Ch. 3 — Moore vs. Mealy Machines",
                "prompt": "What distinguishes a **Moore** FSM output from a **Mealy** FSM output?",
                "options": [
                    "Moore outputs depend ONLY on the current state; Mealy outputs depend on BOTH the current state and current inputs",
                    "Moore FSMs cannot use `enum` types; Mealy FSMs must use `enum`",
                    "Mealy FSMs always require twice as many flip-flops as Moore FSMs",
                    "Moore FSMs have no clock input"
                ],
                "answerIndex": 0,
                "explanation": "A Moore output is a pure function of `state` (cleaner timing, no combinational input-to-output glitches, 1-cycle latency). A Mealy output depends on `(state, inputs)` (can react within the same cycle, but propagates input glitches)."
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "Cummings SNUG 2003 — Safe 2-Always FSM Pattern",
                "prompt": "In a 2-always FSM, why is placing `next_state = state;` at line 1 of the combinational `always_comb` block considered industry best practice?",
                "options": [
                    "It guarantees `next_state` is assigned on EVERY branch (0 latches) and makes 'stay in current state' the clean default when no transition condition holds",
                    "It forces Yosys to use one-hot encoding",
                    "It converts the FSM from synchronous to asynchronous",
                    "It eliminates the need for a reset in `always_ff`"
                ],
                "answerIndex": 0,
                "explanation": "Defaulting `next_state = state;` at the top of `always_comb` eliminates inferred latches by construction and removes repetitive `else next_state = S_IDLE;` boilerplate."
            },
            {
                "id": "q3",
                "type": "text",
                "source": "FSM State Encoding Width",
                "prompt": "How many flip-flops does a **binary-encoded** 6-state FSM require versus a **one-hot** 6-state FSM? Answer as `binary/onehot` (e.g., `2/4`).",
                "placeholder": "e.g. 3/6",
                "answerDisplay": "3/6 (3 FFs binary, 6 FFs one-hot)",
                "acceptedAnswers": ["3/6", "3,6", "3and6"],
                "explanation": "Binary encoding needs `$clog2(6) = 3` flip-flops (`2^3 = 8 >= 6`), whereas one-hot assigns 1 dedicated flip-flop per state (`6` flip-flops, trading extra FFs for simpler next-state decoding on LUT-rich FPGAs)."
            }
        ]
    },

    # ------------------------------------------------------------------
    # PART III — M9.0 to M11.0
    # ------------------------------------------------------------------
    {
        "id": "M9.0",
        "moduleId": 9,
        "code": "M9.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "Parameterization, `localparam` & `generate` Fabrics (Sutherland Ch. 9)",
        "sources": "Sutherland Ch. 9 · RS5 `rtl/RS5.sv` & `rtl/plic.sv`",
        "statement": "Before writing parameterized adders, `generate`-replicated fabrics, and the RS5 PLIC priority tree in `M9.1`–`M9.4`, verify compile-time elaboration vs. runtime loops.",
        "intuition": "`generate for (genvar i = ...)` stamps out physical hardware instances at **elaboration time** (before simulation starts), whereas a regular `for` loop inside `always_comb` unrolls procedural statements within one block.",
        "hints": [
            "`parameter` can be overridden on instantiation `#(.WIDTH(16))`; `localparam` is derived internally and cannot be overridden.",
            "Only `generate for` (with a `genvar`) can instantiate submodules (`full_adder u_fa (...)`) in a loop.",
            "`RS5.sv` uses `generate if (ENABLE_M)` to physically omit the multiplier/divider when RV32I-only is configured."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "mcq",
                "source": "Sutherland Ch. 9 — `parameter` vs `localparam`",
                "prompt": "A module declares `parameter int N = 8;` and derives `localparam int IDX_W = $clog2(N);`. What happens if a parent instantiates it with `#(.N(16), .IDX_W(3))`?",
                "options": [
                    "Elaboration error — `localparam` cannot be overridden from outside the module",
                    "`IDX_W` silently overrides to `3`",
                    "`N` automatically shrinks to `8` to match `IDX_W`",
                    "Only Yosys rejects it; Verilator allows overriding `localparam`"
                ],
                "answerIndex": 0,
                "explanation": "By IEEE 1800, `localparam` is explicitly protected against external override — protecting derived constants like `$clog2(N)` from getting out of sync with `N`."
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "Elaboration-Time Hardware Replication",
                "prompt": "You want to instantiate `N` copies of submodule `full_adder` to build a parameterized N-bit ripple-carry adder. Which construct MUST you use?",
                "options": [
                    "`for (genvar i = 0; i < N; i++) begin : gen_fa full_adder u_fa (...); end`",
                    "`always_comb for (int i = 0; i < N; i++) full_adder u_fa (...);`",
                    "`initial for (int i = 0; i < N; i++) full_adder u_fa (...);`",
                    "`assign full_adder[N-1:0] = ...;`"
                ],
                "answerIndex": 0,
                "explanation": "Submodule instantiations are structural elaboration items — they cannot appear inside `always_comb` or `initial`. You must use a `generate` loop indexed by a `genvar` (and naming the block `: gen_fa` gives clean hierarchical waveform names!)."
            },
            {
                "id": "q3",
                "type": "text",
                "source": "RS5 `rtl/plic.sv` — Parameterized Interrupt Width",
                "prompt": "If `RS5`'s `plic` is instantiated with `parameter int i_cnt = 16` (16 interrupt sources numbered `1..16`, plus `0` = no interrupt), what is `$clog2(i_cnt + 1)` (the bit-width of the Claim ID register)?",
                "placeholder": "integer",
                "answerDisplay": "5 (IDs 0..16 = 17 values -> 5 bits)",
                "acceptedAnswers": ["5"],
                "explanation": "Because `0` means 'no pending interrupt' and valid IDs run `1..16`, there are 17 distinct IDs: `$clog2(17) = 5` bits!"
            }
        ]
    },
    {
        "id": "M10.0",
        "moduleId": 10,
        "code": "M10.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "Packages, Packed Structs, Functions & 2D Packed Arrays (`RS5_pkg.sv`)",
        "sources": "Sutherland Ch. 4 · IEEE 1800 Clause 7.2 & 26 · RS5 `rtl/RS5_pkg.sv`",
        "statement": "Before authoring shared packages, packed control structs, pure functions, and 2D packed SIMD vectors in `M10.1`–`M10.4`, verify how SystemVerilog lays out packed types in hardware bits.",
        "intuition": "A `typedef struct packed` is not a C heap object — it is a contiguous bit vector with zero padding, meaning it can be assigned `'0`, sliced, wired through module ports, and synthesized identically to flat vectors!",
        "hints": [
            "In `typedef struct packed { logic [3:0] a; logic [1:0] b; logic c; } s_t;`, total width is `4 + 2 + 1 = 7` bits (first field is MSB!).",
            "In `logic [3:0][7:0] lanes;`, `lanes[2]` selects byte 2 (bits `[23:16]`).",
            "Pure helper functions inside `always_comb` should be declared `function automatic`."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "text",
                "source": "IEEE 1800 Clause 7.2.1 — Packed Struct Bit Layout",
                "prompt": "What is the exact total bit-width of `exec_ctrl_t` below?",
                "code": "typedef enum logic [2:0] { OP_ADD, OP_SUB, OP_NOR } op_e;\ntypedef struct packed {\n  op_e        op;\n  logic       rd_we;\n  logic       is_branch;\n  logic [4:0] rd_addr;\n} exec_ctrl_t;",
                "placeholder": "integer bits",
                "answerDisplay": "10 (3 + 1 + 1 + 5 = 10 bits)",
                "acceptedAnswers": ["10", "10bits"],
                "explanation": "Packed structs concatenate fields contiguously from MSB to LSB with zero padding: `3 (op) + 1 (rd_we) + 1 (is_branch) + 5 (rd_addr) = 10` bits."
            },
            {
                "id": "q2",
                "type": "text",
                "source": "RS5 `ADD8S` — 2D Packed Array Indexing",
                "prompt": "Given `logic [3:0][7:0] word = 32'hDE_AD_BE_EF;`, what 2-digit hex byte is `word[2]`?",
                "placeholder": "e.g. 0xAD",
                "answerDisplay": "0xAD (8'hAD)",
                "acceptedAnswers": ["0xad", "ad", "8'had", "'had"],
                "explanation": "In `logic [3:0][7:0]`, index `3` is the MSB byte (`0xDE`), index `2` is `0xAD`, index `1` is `0xBE`, and index `0` is the LSB byte (`0xEF`)."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "Sutherland Ch. 4 — Package Imports & `RS5_pkg.sv`",
                "prompt": "Where should `import RS5_pkg::*;` be placed if a module uses `RS5_pkg::iType_e` directly inside its ANSI port list?",
                "options": [
                    "In the module header right after the module name: `module decode import RS5_pkg::*; (...);`",
                    "Only at the bottom of the module right before `endmodule`",
                    "Inside an `always_comb` block",
                    "SystemVerilog forbids package types on module ports"
                ],
                "answerIndex": 0,
                "explanation": "Placing `import RS5_pkg::*;` in the module header (before `#(...)` and `(...)`) keeps the import scoped cleanly to that module while making its types visible in the port list — avoiding global `$unit` pollution."
            }
        ]
    },
    {
        "id": "M11.0",
        "moduleId": 11,
        "code": "M11.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "Interfaces, Modports, `` `ifdef `` & Mixed SV↔VHDL",
        "sources": "Sutherland Ch. 10 · RS5 `proto/common/rtl/Peripherals.sv` (`Debouncer.vhd`)",
        "statement": "Before bundling bus wires into SV interfaces, comparing `` `ifdef `` vs. `generate if`, and wrapping a VHDL component in `M11.1`–`M11.4`, verify these integration rules.",
        "intuition": "Interfaces cut port-list boilerplate across large SoCs, `generate if` beats `` `ifdef `` for lintability, and SV↔VHDL mixed-language boundaries require matching simple bit-vector types (`logic [N-1:0]` ↔ `std_logic_vector`).",
        "hints": [
            "A `modport` enforces signal directions (`input`/`output`) differently for the master vs. slave side of the same interface.",
            "Code inside an inactive `` `ifdef `` is erased by the preprocessor and NEVER syntax-checked; `generate if` still parses/lints cleanly.",
            "At a mixed SV↔VHDL boundary, stick to `logic` / `logic [N-1:0]` (`std_logic` / `std_logic_vector`) and simple integer/string parameters."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "mcq",
                "source": "Sutherland Ch. 10 — Interface `modport` Purpose",
                "prompt": "What key safety guarantee does specifying `bus_if.slave bus` (instead of bare `bus_if bus`) on a peripheral module's port provide?",
                "options": [
                    "Compile-time port direction checking: the peripheral cannot accidentally drive master-only signals like `addr` or `we`!",
                    "Automatic clock-domain crossing synchronization",
                    "Automatic conversion of 4-state signals to 2-state signals",
                    "It halves the wire count on the FPGA routing fabric"
                ],
                "answerIndex": 0,
                "explanation": "Without a `modport`, every signal inside an `interface` is effectively bidirectional (`inout`/ref), risking accidental multi-driver contention. `modport` restores strict `input`/`output` direction checks."
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "Defensive RTL — `` `ifdef `` vs `generate if`",
                "prompt": "Why do modern SV teams (and `RS5` for `ENABLE_M` / `BRANCHPRED`) prefer `parameter` + `generate if` over preprocessor `` `ifdef `` whenever possible?",
                "options": [
                    "Multiple instances in the same SoC can have DIFFERENT parameter values, and tools still syntax-check both branches!",
                    "`` `ifdef `` is not supported in IEEE 1800-2017",
                    "`generate if` runs dynamically at simulation runtime",
                    "`` `ifdef `` cannot wrap `always_ff` blocks"
                ],
                "answerIndex": 0,
                "explanation": "`` `ifdef `` is global across the compilation unit (you can't instantiate one core with M-ext and one without!) and silently hides syntax rot inside disabled branches. `parameter` + `generate if` solves both."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "RS5 Mixed SV↔VHDL Integration (`Debouncer.vhd`)",
                "prompt": "When instantiating a legacy VHDL entity (like `RS5`'s `Debouncer.vhd`) inside a SystemVerilog parent (`Peripherals.sv`), which port types cross the mixed-language boundary most reliably across EDA tools?",
                "options": [
                    "`logic` / `logic [N-1:0]` mapped to VHDL `std_logic` / `std_logic_vector`",
                    "SystemVerilog `interface` modports mapped to VHDL records",
                    "Unpacked 3D structs with SV `enum` members",
                    "SystemVerilog `class` handles"
                ],
                "answerIndex": 0,
                "explanation": "Simulators and synthesizers universally map SV `logic` / `logic [N-1:0]` to VHDL `std_logic` / `std_logic_vector` (and `int` parameters to VHDL `integer` generics), whereas SV interfaces/enums/classes do not port cleanly across VHDL boundaries."
            }
        ]
    },

    # ------------------------------------------------------------------
    # PART IV — M12.0 to M13.0
    # ------------------------------------------------------------------
    {
        "id": "M12.0",
        "moduleId": 12,
        "code": "M12.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "Bus-Task Testbenches, `$readmemh` & SVA Basics",
        "sources": "IEEE 1800 Clause 13 & 16 · RS5 `sim/testbench.sv` & `sim/RAM_mem.sv`",
        "statement": "Before writing reusable `bus_write`/`bus_read` tasks, scoreboards, `$readmemh` loaders, and protocol checkers in `M12.1`–`M12.4`, test your verification craft fundamentals.",
        "intuition": "Professional testbenches separate **stimulus drivers** (`bus_write`/`bus_read` tasks), **golden reference models** (scoreboards), and **protocol invariants** (SVA / assertions) — turning opaque timing traces into self-checking regression suites.",
        "hints": [
            "Tasks inside a `module` default to `static` storage in Verilog/SV unless explicitly marked `task automatic`!",
            "`$readmemh(\"prog.hex\", mem)` parses whitespace-separated hexadecimal words into `mem[0], mem[1], ...`.",
            "In SVA, `a |-> b` checks `b` in the SAME clock cycle as `a`; `a |=> b` checks `b` on the NEXT clock cycle."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "mcq",
                "source": "IEEE 1800 Clause 13.3.1 — `task automatic`",
                "prompt": "Why should reusable testbench tasks (`bus_write`, `check_vector`) be declared `task automatic` inside a `module tb;`?",
                "options": [
                    "Module tasks default to `static` storage — concurrent/re-entrant calls overwrite each other's arguments and local variables unless `automatic` is specified!",
                    "`automatic` makes the task synthesizable into FPGA gates",
                    "Without `automatic`, `#delay` statements are ignored",
                    "`automatic` automatically generates a VCD waveform file"
                ],
                "answerIndex": 0,
                "explanation": "By legacy Verilog rules, tasks/functions inside a `module` are `static` by default. Declaring `task automatic` allocates fresh per-call stack storage for arguments and locals."
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "IEEE 1800 Clause 16 — SVA Implication `|->` vs `|=>`",
                "prompt": "A synchronous peripheral must assert `ack_o` exactly **1 clock cycle AFTER** `req_i` is high. Which concurrent SVA property expresses this?",
                "options": [
                    "`@(posedge clk) req_i |-> ack_o`",
                    "`@(posedge clk) req_i |=> ack_o`",
                    "`@(posedge clk) req_i && ack_o`",
                    "`@(posedge clk) ack_o |=> req_i`"
                ],
                "answerIndex": 1,
                "explanation": "Overlapping implication (`|->`) checks the consequent on the SAME cycle; non-overlapping implication (`|=>`, equivalent to `|-> ##1`) checks `ack_o` on the NEXT rising clock edge."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "Verification Architecture — Scoreboards",
                "prompt": "What is the primary advantage of a **scoreboard / golden reference model** over hardcoding 5 expected outputs by hand?",
                "options": [
                    "You can drive hundreds of randomized or corner-case transactions and automatically check every cycle's output against a concise behavioral reference!",
                    "Scoreboards replace the need for a clock signal",
                    "Scoreboards synthesize directly into the final ASIC",
                    "Scoreboards eliminate the need for 4-state `===` checks"
                ],
                "answerIndex": 0,
                "explanation": "A golden reference scoreboard decouples stimulus generation from expected-value calculation, enabling thorough corner-case and constrained-random verification without hand-calculating every vector."
            }
        ]
    },
    {
        "id": "M13.0",
        "moduleId": 13,
        "code": "M13.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "Sim–Synth Mismatches, `X`-Optimism & Verilator Linting (Cummings & Mills)",
        "sources": "Cummings & Mills SNUG 1999/2003 · Verilator `-Wall` · RS5 Lint Audits",
        "statement": "Before tackling the 4-exercise Defensive RTL Gauntlet (`M13.1`–`M13.4`), verify why designs can pass simulation yet fail catastrophically on real silicon.",
        "intuition": "A simulation–synthesis mismatch happens whenever the simulator behaves one way (e.g., running an `initial` block, honoring `#5`, or taking the `else` branch on `1'bx`) while synthesized silicon behaves completely differently!",
        "hints": [
            "In SV, `if (sel)` treats `sel === 1'bx` as FALSE and silently executes the `else` branch — hiding uninitialized `X`!",
            "Deprecated `// synopsys full_case parallel_case` directives are ignored by simulators (comments!) but change synthesized logic.",
            "If a Verilator warning is genuinely intentional, suppress it tightly around ONLY those lines and immediately `lint_on`."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "mcq",
                "source": "Mills & Cummings SNUG 1999 — Classic `X`-Optimism Trap",
                "prompt": "In `always_comb if (sel) y = a; else y = b;`, suppose `sel = 1'bx`, `a = 8'hAA`, `b = 8'hBB`. What does 4-state simulation assign to `y`?",
                "options": [
                    "`8'hXX` (propagating the unknown `sel`)",
                    "`8'hBB` — `if (1'bx)` silently falls into `else`, masking the bug even though silicon could pick `a` OR `b`!",
                    "`8'hAA`",
                    "`8'h00`"
                ],
                "answerIndex": 1,
                "explanation": "This is SystemVerilog's notorious `if`-statement `X`-optimism: `if (1'bx)` evaluates false and executes `else`, hiding uninitialized control signals! By contrast, `assign y = sel ? a : b;` merges conflicting bits into `X` (`8'hXX`)."
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "Cummings SNUG 1999 — `full_case parallel_case` Evil Twins",
                "prompt": "Why are `// synopsys full_case parallel_case` pragmas banned in modern SystemVerilog in favor of `unique case` + explicit `default:`?",
                "options": [
                    "Simulators ignore comments, so the simulator and synthesizer interpret the exact same `case` statement differently — creating silent sim–synth mismatches!",
                    "Synthesizers refuse to parse `//` comments in SystemVerilog",
                    "`unique case` turns every case statement into a synchronous register",
                    "They only work in VHDL"
                ],
                "answerIndex": 0,
                "explanation": "Synthesis pragmas hidden in comments are invisible to simulators. `unique case` + `default:` communicates intent to BOTH simulators (checking overlap/completeness) and synthesizers cleanly."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "RS5 Verilator Lint Hygiene",
                "prompt": "Verilator flags `%Warning-WIDTHTRUNC` on a 32-bit shift expression. What is the RIGHT engineering response?",
                "options": [
                    "Add `/* verilator lint_off WIDTHTRUNC */` at line 1 of the file and never re-enable it",
                    "Fix the root cause with explicit slicing (`[31:0]`) or width-matched literals; only use tightly scoped `lint_off` + `lint_on` when an intentional idiom cannot be expressed cleanly",
                    "Disable `-Wall` globally across the whole project",
                    "Switch to `reg` instead of `logic`"
                ],
                "answerIndex": 1,
                "explanation": "Always fix width mismatches explicitly (`expr[31:0]`, sized literals) first. Blanket file-wide `lint_off` disables real bug detection for the rest of the module."
            }
        ]
    },

    # ------------------------------------------------------------------
    # PART V — M14.0 to M16.0 (RS5 Architecture & Capstones)
    # ------------------------------------------------------------------
    {
        "id": "M14.0",
        "moduleId": 14,
        "code": "M14.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "RS5 4-Stage Pipeline Hazards & 6-Event Interrupts (V3 Explorer)",
        "sources": "gaph-pucrs/RS5 (`RS5_1.pdf`, `RS5_3.pdf` Slides 29–35) · Harris & Harris Ch. 7",
        "statement": "Before building RS5's fetch PC unit, load-use hazard/forwarding controller, and PLIC handshake in `M14.1`–`M14.4`, verify your mastery of the 4-stage pipeline and 6-event interrupt flow (explore **V3** on the Theory tab!).",
        "intuition": "In RS5's 4-stage pipeline (`IF -> ID -> XU -> WB`), ALU-to-ALU hazards resolve via forwarding with 0 stalls, load-use hazards require 1 stall bubble, and taken branches resolved in `XU` flush the speculatively fetched instruction.",
        "hints": [
            "Check Mode A of the V3 Visualizer (M14 Theory tab) to see Cycle 3 (Load-Use Stall) and Cycle 7 (Taken Branch Flush).",
            "In `RS5_3.pdf`, the PLIC raises `irq_o` when `(IP & IE) != 0`, and clears `IP` + pulses `iack_o` on `COMPLETE`.",
            "Remember the ISR must read the peripheral result BEFORE or cleanly synchronized with `COMPLETE` / `MRET`."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "text",
                "source": "RS5 4-Stage Pipeline (`IF -> ID -> XU -> WB`)",
                "prompt": "In RS5, `LW x5, 0(x10)` is followed immediately by `ADD x6, x5, x2`. Because RAM load data only returns in `WB`, how many stall bubble cycles must the hazard unit insert?",
                "placeholder": "integer cycles",
                "answerDisplay": "1 cycle",
                "acceptedAnswers": ["1", "1cycle", "one"],
                "explanation": "A back-to-back load-use dependency (`LW` in `XU`, consumer `ADD` in `ID`) cannot be forwarded until `LW` reaches `WB` on the next cycle — requiring exactly **1 stall bubble**."
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "RS5 Control Hazards (`fetch.sv` & `execute.sv`)",
                "prompt": "When `BEQ` evaluates as **TAKEN** inside `execute.sv` (`XU`), what must the pipeline do to the instruction that was speculatively fetched right after `BEQ`?",
                "options": [
                    "Flush it into a `NOP` bubble (clearing `rd_we` / write enables) and redirect `fetch.sv` PC to the branch target",
                    "Let it finish `WB` so no work is wasted",
                    "Halt the processor permanently",
                    "Assert `iack_o` to the PLIC"
                ],
                "answerIndex": 0,
                "explanation": "Speculatively fetched instructions along the not-taken path must never modify architectural registers or memory — `jump_o` redirects `PC` and flushes the wrong-path instruction into a harmless `NOP`."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "RS5_3.pdf Slides 29–35 — 6-Event Interrupt Sequence",
                "prompt": "In `RS5_3.pdf`'s 6-Event Interrupt Sequence, which hardware signal tells `periph.sv` to drop `periph_irq_o` and transition from `INT/DONE` back to `IDLE`?",
                "options": [
                    "`iack_o` pulsed by `plic.sv` when the ISR writes PLIC `COMPLETE` (`0x4000_0004`)",
                    "`reset_n` toggled by software",
                    "`enable_ram` going high",
                    "The CPU writing `0` to `x0`"
                ],
                "answerIndex": 0,
                "explanation": "Event 6: When the ISR writes the claimed ID to PLIC `COMPLETE`, `plic.sv` clears `IP` and pulses `iack_o` back to `periph.sv`, returning the peripheral FSM cleanly to `IDLE`."
            }
        ]
    },
    {
        "id": "M15.0",
        "moduleId": 15,
        "code": "M15.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "Capstone I Pre-Flight: `RS5_2.pdf` Custom `NOR` & `ADD8S` ISA",
        "sources": "gaph-pucrs/RS5 `RS5_2.pdf` (Adding Custom Instructions to RS5)",
        "statement": "Before implementing `NOR`, `ADD8S`, and `SUB8S` across `RS5_pkg`, `decode`, and `execute` in `M15.1`–`M15.4`, verify the 3-file pipeline flow and hand-compute a 4-lane saturating `ADD8S` word!",
        "intuition": "Adding any new R-type instruction to `RS5` touches exactly three RTL touchpoints in lockstep: (1) enum opcode in `RS5_pkg.sv`, (2) `funct7`/`funct3` recognition in `decode.sv`, and (3) datapath logic in `execute.sv`.",
        "hints": [
            "`ADD8S` splits a 32-bit word into four independent unsigned 8-bit lanes and clamps each sum `> 255` (`0xFF`) to `0xFF`!",
            "Compute each byte lane separately: `0xFF + 0x05`, `0x80 + 0x80`, `0x01 + 0x02`, `0xF0 + 0x20`.",
            "In R-type RISC-V instructions, `opcode = instr[6:0]`, `funct3 = instr[14:12]`, and `funct7 = instr[31:25]`."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "text",
                "source": "RS5_2.pdf — 4×8-bit Unsigned Saturating SIMD Add (`ADD8S`)",
                "prompt": "Hand-compute the 32-bit hex result of `ADD8S(32'hFF_80_01_F0, 32'h05_80_02_20)` (each unsigned byte lane clamps at `0xFF`).",
                "code": "A = 32'hFF_80_01_F0  // lanes: 255, 128,   1, 240\nB = 32'h05_80_02_20  // lanes:   5, 128,   2,  32\n// Compute 8-hex-digit saturating result:",
                "placeholder": "e.g. 0xFFFF03FF",
                "answerDisplay": "0xFFFF_03FF (32'hFFFF_03FF)",
                "acceptedAnswers": ["0xffff03ff", "ffff03ff", "32'hffff03ff", "'hffff03ff"],
                "explanation": "Lane 3: `255+5=260 -> 0xFF`. Lane 2: `128+128=256 -> 0xFF` (note: wraps to `0x00` if you forget the 9-bit sum!). Lane 1: `1+2=3 -> 0x03`. Lane 0: `240+32=272 -> 0xFF`. Result: `32'hFFFF_03FF`!"
            },
            {
                "id": "q2",
                "type": "mcq",
                "source": "RS5_2.pdf — Exact 3-File RTL Extension Path",
                "prompt": "Which three `RS5` RTL files form the canonical pipeline path when adding a new R-type ALU instruction (`NOR` or `ADD8S`)?",
                "options": [
                    "`rtl/RS5_pkg.sv` (instruction enum) -> `rtl/decode.sv` (`funct7`/`funct3` decode) -> `rtl/execute.sv` (ALU datapath)",
                    "`rtl/plic.sv` -> `rtl/rtc.sv` -> `sim/RAM_mem.sv`",
                    "`rtl/fetch.sv` -> `rtl/regbank.sv` -> `proto/Debouncer.vhd`",
                    "Only `sim/testbench.sv`"
                ],
                "answerIndex": 0,
                "explanation": "`RS5_pkg.sv` defines the `iType_e` enum value, `decode.sv` matches `{funct7, funct3, opcode}` to emit that enum, and `execute.sv` switches on the enum to compute the result."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "IEEE 1800 Width Safety in `ADD8S`",
                "prompt": "Why does `logic [8:0] sum = {1'b0, a_lane} + {1'b0, b_lane};` correctly detect unsigned 8-bit saturation via `sum[8]`?",
                "options": [
                    "Zero-extending both 8-bit operands to 9 bits guarantees `sum[8]` is the exact carry-out (`sum >= 256`), whereas an 8-bit sum silently drops the carry bit!",
                    "`sum[8]` is the sign bit of an 8-bit number",
                    "SystemVerilog automatically saturates 9-bit integers",
                    "Because `a_lane + b_lane` always returns a 16-bit result"
                ],
                "answerIndex": 0,
                "explanation": "If you compute `a_lane + b_lane` in 8 bits, `128 + 128` wraps to `0` and you lose the overflow! Promoting to 9 bits preserves `sum[8] == 1` whenever the true sum is `>= 256`."
            }
        ]
    },
    {
        "id": "M16.0",
        "moduleId": 16,
        "code": "M16.0",
        "kind": "concept",
        "badge": "Concept Check",
        "difficulty": "Warm-Up",
        "title": "Capstone II Pre-Flight: `RS5_3.pdf` MMIO & 3D Signed Dot-Product",
        "sources": "gaph-pucrs/RS5 `RS5_3.pdf` Slides 24–42 (`periph.sv` & `periph2.sv`)",
        "statement": "Before building the final SoC MMIO decoder, `periph.sv`, the signed 3D dot-product accelerator (`periph2.sv`), and the full-SoC interrupt loop in `M16.1`–`M16.4`, verify the exact `RS5_3.pdf` Slide 41 math and MMIO register map!",
        "intuition": "Hardware accelerators fail at the **interface boundary** more often than the math core: verify the address map (`0x9000_0000`–`0x9000_0300`), signed `$signed()` casting, and PLIC `irq_o`/`iack_i` handshake before writing RTL.",
        "hints": [
            "Vector #6 of `RS5_3.pdf` Slide 41 is `u = (-150, 75, 200)` and `v = (100, -50, -75)`.",
            "Compute `(-150*100) + (75*-50) + (200*-75)` carefully!",
            "`0x9000_0200` has upper nibble `4'h9` (peripheral select) and lower 12-bit offset `12'h200` (result register)."
        ],
        "questions": [
            {
                "id": "q1",
                "type": "text",
                "source": "RS5_3.pdf Slide 41 — Official Dot-Product Vector #6",
                "prompt": "Compute the exact signed 3D dot product `u · v` for Vector #6 from `RS5_3.pdf` Slide 41: `u = (-150, 75, 200)`, `v = (100, -50, -75)`.",
                "placeholder": "signed integer",
                "answerDisplay": "-33750",
                "acceptedAnswers": ["-33750"],
                "explanation": "`(-150 * 100) + (75 * -50) + (200 * -75) = -15000 + (-3750) + (-15000) = -33750`. Your `M16.2` `rs5_periph2_dot` RTL must match all 6 Slide 41 vectors including this negative one!"
            },
            {
                "id": "q2",
                "type": "text",
                "source": "RS5_3.pdf — `periph2.sv` MMIO Register Map",
                "prompt": "When RS5 executes `LW x5, 0x200(x10)` with `x10 = 32'h9000_0000`, what 12-bit hex offset `addr_i` arrives at `rs5_periph2_dot` (e.g., `0x200`)?",
                "placeholder": "e.g. 0x200",
                "answerDisplay": "0x200 (12'h200 — Result Register)",
                "acceptedAnswers": ["0x200", "200", "12'h200", "'h200"],
                "explanation": "Upper nibble `4'h9` asserts `enable_periph`, while the low 12 bits `addr[11:0] = 12'h200` select `periph2.sv`'s computed dot-product `result` register."
            },
            {
                "id": "q3",
                "type": "mcq",
                "source": "RS5_3.pdf — Signed Operand Storage in `periph2.sv`",
                "prompt": "If `opA` and `opB` are declared `logic signed [31:0]`, why must MMIO writes cast `opA[0] <= $signed(data_i);` (where `data_i` is unsigned `logic [31:0]`) and multiply as `signed`?",
                "options": [
                    "So two's-complement negative numbers like `-150` (`32'hFFFF_FF6A`) multiply with signed arithmetic (`-150 * 100 = -15000`) instead of treating `opA[0]` as unsigned `4,294,967,146`!",
                    "Because `$signed()` doubles the bit-width to 64 bits",
                    "Because Verilator rejects assigning unsigned wires to `logic signed` without a runtime trap",
                    "So `result` is always clamped to `>= 0`"
                ],
                "answerIndex": 0,
                "explanation": "In SystemVerilog, storing and multiplying operands as `logic signed [31:0]` ensures two's-complement signed products (`-150 * 100 = -15000`, `75 * -50 = -3750`) match the C software reference."
            }
        ]
    },
]

CONCEPT_CHECKS_BY_MODULE: Dict[int, Dict[str, Any]] = {c["moduleId"]: c for c in CONCEPT_CHECKS}
