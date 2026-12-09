#!/usr/bin/env python3
"""
Part III Curriculum Data (ROADMAP v2.0) — Modules 9–11 (12 Full Exercises)
Hierarchy/Parameterization/Generate, Packages/Typedefs/Packed Structs/2D Arrays, Interfaces/Preprocessor/Mixed SV-VHDL.
"""

from __future__ import annotations

from typing import Any, Dict, List

# =============================================================================
# MODULE 9 EXERCISES (M9.1 – M9.4) — Hierarchy, Parameterization & generate
# =============================================================================

M9_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M9.1",
        "moduleId": 9,
        "code": "M9.1",
        "kind": "drill",
        "badge": "Component Drill",
        "difficulty": "Foundational",
        "title": "Parameterized `N`-Bit Ripple-Carry Adder (`genvar` + `generate for`)",
        "topModule": "param_rca_gen",
        "editTarget": "dut",
        "waveformSignals": ["a_i", "b_i", "cin_i", "sum_o", "cout_o"],
        "compareSignals": ["sum_o", "cout_o"],
        "statement": (
            "Scale Module 4's structural 4-bit adder to ANY bit-width `parameter int WIDTH = 8` using `genvar` and `generate for`:\n"
            "1. Keep the 1-bit `fa_cell` submodule.\n"
            "2. Inside `param_rca_gen`, declare `logic [WIDTH:0] carry; assign carry[0] = cin_i;`.\n"
            "3. Use `for (genvar i = 0; i < WIDTH; i++) begin : gen_fa` to instantiate `WIDTH` copies of `fa_cell`, chaining `carry[i]` → `carry[i+1]`, and assign `cout_o = carry[WIDTH]`."
        ),
        "intuition": (
            "A `generate for` loop executes at **elaboration time** (before simulation or synthesis), stamping out `WIDTH` identical physical hardware submodules automatically — zero runtime cost!"
        ),
        "vhdlBridge": (
            "In *Free Range VHDL*, this was `generic (WIDTH : integer := 8)` + `gen_fa: for i in 0 to WIDTH-1 generate`. In SystemVerilog, `#(parameter int WIDTH = 8)` + `for (genvar i = 0; i < WIDTH; i++) begin : gen_fa` achieves the exact same structural replication."
        ),
        "hints": [
            "Declare `genvar i; generate for (i = 0; i < WIDTH; i = i + 1) begin : gen_fa ... end endgenerate`.",
            "Wire `.a_i(a_i[i]), .b_i(b_i[i]), .cin_i(carry[i]), .sum_o(sum_o[i]), .cout_o(carry[i+1])`."
        ],
        "triageNotes": [
            "Stage 5 (Synthesis): Check Yosys instantiates 8 full-adder logic slices cleanly with 0 latches."
        ],
        "starterDut": """module fa_cell (
    input  logic a_i, b_i, cin_i,
    output logic sum_o, cout_o
);
    assign sum_o  = a_i ^ b_i ^ cin_i;
    assign cout_o = (a_i & b_i) | (b_i & cin_i) | (a_i & cin_i);
endmodule

module param_rca_gen #(
    parameter int WIDTH = 8
) (
    input  logic [WIDTH-1:0] a_i,
    input  logic [WIDTH-1:0] b_i,
    input  logic             cin_i,
    output logic [WIDTH-1:0] sum_o,
    output logic             cout_o
);
    // TODO: Chain WIDTH copies of fa_cell using generate for (genvar i)
    assign sum_o  = '0;
    assign cout_o = 1'b0;
endmodule
""",
        "solutionDut": """module fa_cell (
    input  logic a_i, b_i, cin_i,
    output logic sum_o, cout_o
);
    assign sum_o  = a_i ^ b_i ^ cin_i;
    assign cout_o = (a_i & b_i) | (b_i & cin_i) | (a_i & cin_i);
endmodule

module param_rca_gen #(
    parameter int WIDTH = 8
) (
    input  logic [WIDTH-1:0] a_i,
    input  logic [WIDTH-1:0] b_i,
    input  logic             cin_i,
    output logic [WIDTH-1:0] sum_o,
    output logic             cout_o
);
    logic [WIDTH:0] carry;
    assign carry[0] = cin_i;

    genvar i;
    generate
        for (i = 0; i < WIDTH; i = i + 1) begin : gen_fa
            fa_cell u_fa (
                .a_i   (a_i[i]),
                .b_i   (b_i[i]),
                .cin_i (carry[i]),
                .sum_o (sum_o[i]),
                .cout_o(carry[i+1])
            );
        end
    endgenerate

    assign cout_o = carry[WIDTH];
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [7:0] a_i, b_i, sum_o;
    logic       cin_i, cout_o;
    int fails = 0;

    param_rca_gen #(.WIDTH(8)) dut (.a_i(a_i), .b_i(b_i), .cin_i(cin_i), .sum_o(sum_o), .cout_o(cout_o));

    task automatic check(input logic [7:0] a, input logic [7:0] b, input logic ci, input logic [7:0] es, input logic ec);
        a_i = a; b_i = b; cin_i = ci; #10;
        if (sum_o !== es || cout_o !== ec) begin
            $display("FAIL t=%0t: %0d+%0d+%0d -> %0d c=%b (exp %0d c=%b)", $time, a, b, ci, sum_o, cout_o, es, ec);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(8'd10,  8'd20,  1'b0, 8'd30,  1'b0);
        check(8'd200, 8'd100, 1'b0, 8'd44,  1'b1);
        check(8'd255, 8'd0,   1'b1, 8'd0,   1'b1);
        check(8'hA5,  8'h5A,  1'b0, 8'hFF,  1'b0);
        if (fails == 0) $display("ALL_TESTS_PASSED: Parameterized generate-for RCA verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"\bgenvar\b", "message": "Declare genvar loop index"},
                {"pattern": r"for\s*\([^)]*WIDTH", "message": "Loop from 0 to WIDTH-1"},
                {"pattern": r"fa_cell\s+\w+", "message": "Instantiate fa_cell inside generate loop"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+sum_o\s*=\s*'0\s*;", "message": "sum_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M9.2",
        "moduleId": 9,
        "code": "M9.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Fix the `$clog2(1) == 0` Underflow & Width-Cast Bug",
        "topModule": "clog2_gen_bug",
        "editTarget": "dut",
        "waveformSignals": ["req_i", "id_o", "any_o"],
        "compareSignals": ["id_o", "any_o"],
        "statement": (
            "A classic parameterized RTL trap: `$clog2(1)` returns **`0`**, so `logic [$clog2(N)-1:0]` becomes `logic [-1:0]` when `N = 1`! "
            "Starter `clog2_gen_bug` has **two bugs**:\n"
            "1. `localparam int ID_W = $clog2(N);` breaks for `N = 1` (must guard `(N > 1) ? $clog2(N) : 1`).\n"
            "2. Inside the `for` loop, assigning 32-bit `int i` directly into `ID_W`-bit `id_o` triggers Verilator `WIDTHTRUNC` (must cast `ID_W'(i)` or `i[ID_W-1:0]`)."
        ),
        "intuition": (
            "Notice how `RS5/rtl/plic.sv` handles `parameter i_cnt = 1` cleanly using `typedef logic [$clog2(i_cnt):0] intr_t;` AND `intr_t'(i)` casting! Knowing `$clog2(1) == 0` saves hours on parameterized SoC IP."
        ),
        "hints": [
            "Guard `localparam int ID_W = (N > 1) ? $clog2(N) : 1;`.",
            "Slice/cast `id_o = i[ID_W-1:0];` so Verilator emits 0 `WIDTHTRUNC` warnings."
        ],
        "triageNotes": [
            "Stage 1 (Lint): Verify 0 `WIDTHTRUNC` warnings for both default `N=4` and edge-case `N=1`."
        ],
        "starterDut": """module clog2_gen_bug #(
    parameter int N = 4,
    parameter int ID_W = (N > 1) ? $clog2(N) : 1
) (
    input  logic [N-1:0]    req_i,
    output logic [ID_W-1:0] id_o,
    output logic            any_o
);
    // BUG 1: Uncast 32-bit `int i` assigned to narrow `id_o` -> Verilator WIDTHTRUNC!
    // BUG 2: Missing `break;` returns the HIGHEST index instead of lowest-index priority (0 > 1 > 2 > 3)!
    always_comb begin
        id_o = '0;
        for (int i = 0; i < N; i++) begin
            if (req_i[i]) id_o = i;
        end
    end
    assign any_o = |req_i;
endmodule
""",
        "solutionDut": """module clog2_gen_bug #(
    parameter int N = 4,
    parameter int ID_W = (N > 1) ? $clog2(N) : 1
) (
    input  logic [N-1:0]    req_i,
    output logic [ID_W-1:0] id_o,
    output logic            any_o
);
    always_comb begin
        id_o = '0;
        for (int i = 0; i < N; i++) begin
            if (req_i[i]) begin
                id_o = i[ID_W-1:0];
                break;
            end
        end
    end
    assign any_o = |req_i;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [3:0] req_i;
    logic [1:0] id_o;
    logic       any_o;
    logic [0:0] req1;
    logic [0:0] id1;
    logic       any1;
    int fails = 0;

    clog2_gen_bug #(.N(4)) dut  (.req_i(req_i), .id_o(id_o), .any_o(any_o));
    clog2_gen_bug #(.N(1)) dut1 (.req_i(req1),  .id_o(id1),  .any_o(any1));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        req1 = 1'b1;
        req_i = 4'b0000; #10;
        if (id_o !== 2'd0 || any_o !== 1'b0) begin $display("FAIL t=%0t: 0000", $time); fails++; end
        req_i = 4'b1010; #10; // Lowest set bit is index 1!
        if (id_o !== 2'd1 || any_o !== 1'b1) begin $display("FAIL t=%0t: 1010 -> id=%0d (exp 1)", $time, id_o); fails++; end
        req_i = 4'b1100; #10; // Lowest set bit is index 2!
        if (id_o !== 2'd2 || any_o !== 1'b1) begin $display("FAIL t=%0t: 1100 -> id=%0d (exp 2)", $time, id_o); fails++; end
        if (id1 !== 1'b0 || any1 !== 1'b1) begin $display("FAIL t=%0t: N=1 instance failed", $time); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Parameterized priority encoder (N=4 & N=1) verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"\bbreak\s*;", "message": "Break on first (lowest-index) matching bit"},
                {"pattern": r"i\s*\[\s*ID_W\s*-\s*1\s*:\s*0\s*\]|ID_W'\s*\(\s*i\s*\)", "message": "Slice or cast loop index i to ID_W bits"},
            ],
            "forbidden": [
                {"pattern": r"if\s*\(\s*req_i\s*\[\s*i\s*\]\s*\)\s*id_o\s*=\s*i\s*;", "message": "Remove uncast `id_o = i;` without break"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M9.3",
        "moduleId": 9,
        "code": "M9.3",
        "kind": "design",
        "badge": "Component Drill",
        "difficulty": "Intermediate",
        "title": "Conditional Hardware Generation (`parameter bit ENABLE_EXT`)",
        "topModule": "cond_ext_wrap",
        "editTarget": "dut",
        "waveformSignals": ["a_i", "b_i", "res_o", "ext_present_o"],
        "compareSignals": ["res_o", "ext_present_o"],
        "statement": (
            "Just like `RS5.sv` conditionally instantiates MMU, Multiplier, or Vector units based on parameters (`XOSVMEnable`, `MULEXT`, `VEnable`), build `cond_ext_wrap #(parameter bit ENABLE_MUL = 1'b1)`:\n"
            "* Use `generate if (ENABLE_MUL) begin : gen_mul_on` to compute `res_o = a_i * b_i` and `ext_present_o = 1'b1`.\n"
            "* Use `end else begin : gen_mul_off` to tie `res_o = '0` and `ext_present_o = 1'b0` (synthesizing **zero** multiplier gates when disabled!)."
        ),
        "intuition": (
            "Conditional `generate if` prunes entire hardware units at elaboration time so small IoT configurations of RS5 pay **zero** silicon area for unused extensions!"
        ),
        "hints": [
            "Wrap both branches in labeled `begin : gen_mul_on ... end else begin : gen_mul_off ... end`."
        ],
        "triageNotes": [
            "Stage 5 (Synthesis): With default `ENABLE_MUL = 1`, Yosys synthesizes `$mul`; if `0`, zero multiplier gates exist!"
        ],
        "starterDut": """module cond_ext_wrap #(
    parameter bit ENABLE_MUL = 1'b1
) (
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [7:0] a_i,
    input  logic [7:0] b_i,
    /* verilator lint_on UNUSEDSIGNAL */
    output logic [7:0] res_o,
    output logic       ext_present_o
);
    // TODO: Use generate if (ENABLE_MUL) to compute a_i * b_i vs. tying off to '0
    assign res_o         = '0;
    assign ext_present_o = 1'b0;
endmodule
""",
        "solutionDut": """module cond_ext_wrap #(
    parameter bit ENABLE_MUL = 1'b1
) (
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [7:0] a_i,
    input  logic [7:0] b_i,
    /* verilator lint_on UNUSEDSIGNAL */
    output logic [7:0] res_o,
    output logic       ext_present_o
);
    generate
        if (ENABLE_MUL) begin : gen_mul_on
            assign res_o         = a_i * b_i;
            assign ext_present_o = 1'b1;
        end else begin : gen_mul_off
            assign res_o         = '0;
            assign ext_present_o = 1'b0;
        end
    endgenerate
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [7:0] a_i, b_i, res_o, res_off;
    logic       ext_present_o, ext_off;
    int fails = 0;

    cond_ext_wrap #(.ENABLE_MUL(1'b1)) dut     (.a_i(a_i), .b_i(b_i), .res_o(res_o),   .ext_present_o(ext_present_o));
    cond_ext_wrap #(.ENABLE_MUL(1'b0)) dut_off (.a_i(a_i), .b_i(b_i), .res_o(res_off), .ext_present_o(ext_off));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        a_i = 8'd12; b_i = 8'd9; #10;
        if (res_o !== 8'd108 || ext_present_o !== 1'b1) begin $display("FAIL t=%0t: ON=%0d", $time, res_o); fails++; end
        if (res_off !== 8'd0 || ext_off !== 1'b0) begin $display("FAIL t=%0t: OFF=%0d", $time, res_off); fails++; end
        a_i = 8'd7; b_i = 8'd6; #10;
        if (res_o !== 8'd42 || res_off !== 8'd0) begin $display("FAIL t=%0t: 7*6", $time); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Conditional generate ON & OFF instances verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"if\s*\(\s*ENABLE_MUL\s*\)\s*begin\s*:", "message": "Labeled generate-if block on ENABLE_MUL"},
                {"pattern": r"a_i\s*\*\s*b_i", "message": "Compute a_i * b_i when enabled"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M9.4",
        "moduleId": 9,
        "code": "M9.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "RS5 PLIC Parameterized Interrupt Arbiter (`rtl/plic.sv`)",
        "topModule": "rs5_plic_enc",
        "editTarget": "dut",
        "waveformSignals": ["irq_i", "ie_i", "id_o", "irq_o"],
        "compareSignals": ["id_o", "irq_o"],
        "statement": (
            "Implement the exact parameterized interrupt priority encoder from **`RS5/rtl/plic.sv` lines 42–78**:\n"
            "* Parameters: `parameter int I_CNT = 4`, `localparam int ID_W = $clog2(I_CNT) + 1` (ID `0` means NO IRQ; sources are `1..I_CNT`!).\n"
            "* Mask pending interrupts: `assign interrupt = irq_i & ie_i;` (1-indexed vector `[I_CNT:1]`).\n"
            "* Priority scan (`always_comb`): default `id_o = '0;`, loop `for (int i = 1; i <= I_CNT; i++)` — on the first set bit `interrupt[i]`, assign `id_o = i[ID_W-1:0]; break;`.\n"
            "* Output `assign irq_o = |interrupt;`."
        ),
        "intuition": (
            "Look how `rtl/plic.sv` handles `1..i_cnt` 1-based interrupt IDs cleanly: `0` is reserved for *no pending interrupt*, so `ID_W = $clog2(I_CNT) + 1` works for EVERY `I_CNT >= 1` (even `I_CNT = 1` where `$clog2(1) + 1 == 1`!)."
        ),
        "hints": [
            "Compute `logic [I_CNT:1] interrupt; assign interrupt = irq_i & ie_i;`.",
            "Inside `always_comb`, loop `i = 1 .. I_CNT`, set `id_o = i[ID_W-1:0]; break;` on `interrupt[i]`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): When sources 2 and 4 are both pending & enabled, ID `2` (lower number = higher PLIC priority) wins!"
        ],
        "starterDut": """module rs5_plic_enc #(
    parameter int I_CNT = 4,
    parameter int ID_W  = $clog2(I_CNT) + 1
) (
    input  logic [I_CNT:1]  irq_i,
    input  logic [I_CNT:1]  ie_i,
    output logic [ID_W-1:0] id_o,
    output logic            irq_o
);
    // TODO: Mask irq_i & ie_i, priority-scan 1..I_CNT with break, and assert irq_o = |interrupt
    assign id_o  = '0;
    assign irq_o = 1'b0;
endmodule
""",
        "solutionDut": """module rs5_plic_enc #(
    parameter int I_CNT = 4,
    parameter int ID_W  = $clog2(I_CNT) + 1
) (
    input  logic [I_CNT:1]  irq_i,
    input  logic [I_CNT:1]  ie_i,
    output logic [ID_W-1:0] id_o,
    output logic            irq_o
);
    logic [I_CNT:1] interrupt;
    assign interrupt = irq_i & ie_i;

    always_comb begin
        id_o = '0;
        for (int i = 1; i <= I_CNT; i++) begin
            if (interrupt[i]) begin
                id_o = i[ID_W-1:0];
                break;
            end
        end
    end

    assign irq_o = |interrupt;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [4:1] irq_i, ie_i;
    logic [2:0] id_o;
    logic       irq_o;
    int fails = 0;

    rs5_plic_enc #(.I_CNT(4)) dut (.irq_i(irq_i), .ie_i(ie_i), .id_o(id_o), .irq_o(irq_o));

    task automatic check(input logic [4:1] iq, input logic [4:1] ie, input logic [2:0] eid, input logic eir);
        irq_i = iq; ie_i = ie; #10;
        if (id_o !== eid || irq_o !== eir) begin
            $display("FAIL t=%0t: iq=%4b ie=%4b -> id=%0d irq=%b (exp %0d %b)", $time, iq, ie, id_o, irq_o, eid, eir);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(4'b1111, 4'b0000, 3'd0, 1'b0); // All masked
        check(4'b1010, 4'b1111, 3'd2, 1'b1); // Sources 2 & 4 -> 2 wins!
        check(4'b1000, 4'b1111, 3'd4, 1'b1); // Source 4
        check(4'b0111, 4'b0101, 3'd1, 1'b1); // Source 1 beats 3
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 PLIC parameterized encoder verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"irq_i\s*&\s*ie_i", "message": "Mask pending IRQs with ie_i"},
                {"pattern": r"\bbreak\s*;", "message": "Break on first enabled IRQ"},
                {"pattern": r"irq_o\s*=\s*\|\s*interrupt", "message": "Drive irq_o = |interrupt"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+irq_o\s*=\s*1'b0\s*;", "message": "irq_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# MODULE 10 EXERCISES (M10.1 – M10.4) — Packages, Typedefs, Packed Structs & 2D Arrays
# =============================================================================

M10_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M10.1",
        "moduleId": 10,
        "code": "M10.1",
        "kind": "drill",
        "badge": "Sutherland Drill",
        "difficulty": "Foundational",
        "title": "Shared Package, Packed Control Struct & `function automatic`",
        "topModule": "pkg_ctrl_alu",
        "editTarget": "dut",
        "waveformSignals": ["a_i", "b_i", "res_o", "is_arith_o"],
        "compareSignals": ["res_o", "is_arith_o"],
        "statement": (
            "Practice Stuart Sutherland's modern SystemVerilog packaging idioms (and see **Yosys + `read_slang`** synthesize them cleanly!):\n"
            "1. Inside `package mini_cpu_pkg`, complete `function automatic logic is_arith(input op_e op)` returning `1'b1` for `OP_ADD` or `OP_SUB`, else `1'b0`.\n"
            "2. Inside `pkg_ctrl_alu` (`import mini_cpu_pkg::*;`), unpack `ctrl_i.we` and `ctrl_i.op` (`OP_ADD`, `OP_SUB`, `OP_AND`, `OP_XOR`) to compute `res_o` (`'0` when `!ctrl_i.we`) and `is_arith_o = is_arith(ctrl_i.op)`!"
        ),
        "intuition": (
            "Bundling related control signals into a `typedef struct packed` lets you pass 30+ decoded control flags between pipeline stages via a single clean port `input exec_ctrl_t ctrl_i` — zero positional-wiring bugs!"
        ),
        "vhdlBridge": (
            "In *Free Range VHDL*, shared records lived in a `package` imported with `use work.my_pkg.all;`. SystemVerilog's `package` + `import pkg::*;` + `typedef struct packed` is its exact synthesizable twin."
        ),
        "hints": [
            "`function automatic logic is_arith(input op_e op); return (op == OP_ADD) || (op == OP_SUB); endfunction`.",
            "In `always_comb`, check `if (ctrl_i.we) unique case (ctrl_i.op) ...`."
        ],
        "triageNotes": [
            "Stage 5 (Synthesis): Notice Yosys automatically invokes `read_slang` to synthesize the `package` + `typedef struct packed`!"
        ],
        "starterDut": """package mini_cpu_pkg;
    typedef enum logic [1:0] {
        OP_ADD = 2'd0,
        OP_SUB = 2'd1,
        OP_AND = 2'd2,
        OP_XOR = 2'd3
    } op_e;

    typedef struct packed {
        logic we;
        op_e  op;
    } exec_ctrl_t;

    // TODO 1: Return 1'b1 for OP_ADD or OP_SUB
    function automatic logic is_arith(input op_e op);
        return (op == OP_ADD) && 1'b0;
    endfunction
endpackage

module pkg_ctrl_alu
    import mini_cpu_pkg::*;
(
    input  exec_ctrl_t  ctrl_i,
    input  logic [15:0] a_i,
    input  logic [15:0] b_i,
    output logic [15:0] res_o,
    output logic        is_arith_o
);
    // TODO 2: Drive res_o based on ctrl_i.we & ctrl_i.op, and is_arith_o = is_arith(ctrl_i.op)
    assign res_o      = '0;
    assign is_arith_o = 1'b0;
endmodule
""",
        "solutionDut": """package mini_cpu_pkg;
    typedef enum logic [1:0] {
        OP_ADD = 2'd0,
        OP_SUB = 2'd1,
        OP_AND = 2'd2,
        OP_XOR = 2'd3
    } op_e;

    typedef struct packed {
        logic we;
        op_e  op;
    } exec_ctrl_t;

    function automatic logic is_arith(input op_e op);
        return (op == OP_ADD) || (op == OP_SUB);
    endfunction
endpackage

module pkg_ctrl_alu
    import mini_cpu_pkg::*;
(
    input  exec_ctrl_t  ctrl_i,
    input  logic [15:0] a_i,
    input  logic [15:0] b_i,
    output logic [15:0] res_o,
    output logic        is_arith_o
);
    always_comb begin
        res_o = '0;
        if (ctrl_i.we) begin
            unique case (ctrl_i.op)
                OP_ADD:  res_o = a_i + b_i;
                OP_SUB:  res_o = a_i - b_i;
                OP_AND:  res_o = a_i & b_i;
                OP_XOR:  res_o = a_i ^ b_i;
                default: res_o = '0;
            endcase
        end
    end

    assign is_arith_o = is_arith(ctrl_i.op);
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    import mini_cpu_pkg::*;
    exec_ctrl_t  ctrl_i;
    logic [15:0] a_i, b_i, res_o;
    logic        is_arith_o;
    int fails = 0;

    pkg_ctrl_alu dut (.ctrl_i(ctrl_i), .a_i(a_i), .b_i(b_i), .res_o(res_o), .is_arith_o(is_arith_o));

    task automatic check(input logic we, input op_e op, input logic [15:0] a, input logic [15:0] b, input logic [15:0] er, input logic ea);
        ctrl_i = '{we: we, op: op}; a_i = a; b_i = b; #10;
        if (res_o !== er || is_arith_o !== ea) begin
            $display("FAIL t=%0t: we=%b op=%0d -> res=%4h ar=%b (exp %4h %b)", $time, we, op, res_o, is_arith_o, er, ea);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(1'b1, OP_ADD, 16'h0010, 16'h0005, 16'h0015, 1'b1);
        check(1'b1, OP_SUB, 16'h0010, 16'h0005, 16'h000B, 1'b1);
        check(1'b1, OP_AND, 16'hF0F0, 16'h0FF0, 16'h00F0, 1'b0);
        check(1'b1, OP_XOR, 16'hAAAA, 16'h0F0F, 16'hA5A5, 1'b0);
        check(1'b0, OP_ADD, 16'h1234, 16'h5678, 16'h0000, 1'b1);
        if (fails == 0) $display("ALL_TESTS_PASSED: Package, packed struct & function verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"\(\s*op\s*==\s*OP_ADD\s*\)\s*\|\|\s*\(\s*op\s*==\s*OP_SUB\s*\)", "message": "Implement is_arith(op) for OP_ADD or OP_SUB"},
                {"pattern": r"ctrl_i\.we", "message": "Check ctrl_i.we field"},
                {"pattern": r"ctrl_i\.op", "message": "Decode ctrl_i.op enum"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+res_o\s*=\s*'0\s*;", "message": "res_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M10.2",
        "moduleId": 10,
        "code": "M10.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Fix Packed Struct Bit-Order & Saturating Helper Function Bugs",
        "topModule": "struct_func_bug",
        "editTarget": "dut",
        "waveformSignals": ["raw_pkt_i", "valid_o", "sat_sum_o"],
        "compareSignals": ["valid_o", "sat_sum_o"],
        "statement": (
            "A 17-bit raw packet `raw_pkt_i` carries `{valid (bit 16), a (bits 15:8), b (bits 7:0)}`. "
            "Starter `struct_func_bug` has **two subtle bugs**:\n"
            "1. The `typedef struct packed` fields were declared in reversed order (`b`, `a`, `valid`), scrambling bit positions when assigned from `raw_pkt_i`!\n"
            "2. The `sat_add8` helper adds `x + y` in 8 bits (dropping carry!) instead of 9 bits `{1'b0, x} + {1'b0, y}`."
        ),
        "intuition": (
            "In a `typedef struct packed`, the **first** declared field occupies the **MSBs** and the **last** declared field occupies the **LSBs**!"
        ),
        "hints": [
            "Order `pkt_t` fields MSB-first: `logic valid; logic [7:0] a; logic [7:0] b;`.",
            "Inside `sat_add8`, compute `logic [8:0] s; s = {1'b0, x} + {1'b0, y}; return s[8] ? 8'hFF : s[7:0];`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Check `17'h1_FF_10` (`valid=1, a=0xFF, b=0x10`) produces `valid_o=1, sat_sum_o=8'hFF`!"
        ],
        "starterDut": """module struct_func_bug (
    input  logic [16:0] raw_pkt_i,
    output logic        valid_o,
    output logic [ 7:0] sat_sum_o
);
    // BUG 1: Packed struct field order is backwards (first field is MSB, last is LSB)!
    typedef struct packed {
        logic [7:0] b;
        logic [7:0] a;
        logic       valid;
    } pkt_t;

    // BUG 2: 8-bit sum drops carry bit so saturation never triggers!
    function automatic logic [7:0] sat_add8(input logic [7:0] x, input logic [7:0] y);
        return x + y;
    endfunction

    pkt_t pkt;
    assign pkt       = pkt_t'(raw_pkt_i);
    assign valid_o   = pkt.valid;
    assign sat_sum_o = pkt.valid ? sat_add8(pkt.a, pkt.b) : 8'h00;
endmodule
""",
        "solutionDut": """module struct_func_bug (
    input  logic [16:0] raw_pkt_i,
    output logic        valid_o,
    output logic [ 7:0] sat_sum_o
);
    typedef struct packed {
        logic       valid;
        logic [7:0] a;
        logic [7:0] b;
    } pkt_t;

    function automatic logic [7:0] sat_add8(input logic [7:0] x, input logic [7:0] y);
        logic [8:0] s;
        s = {1'b0, x} + {1'b0, y};
        return s[8] ? 8'hFF : s[7:0];
    endfunction

    pkt_t pkt;
    assign pkt       = pkt_t'(raw_pkt_i);
    assign valid_o   = pkt.valid;
    assign sat_sum_o = pkt.valid ? sat_add8(pkt.a, pkt.b) : 8'h00;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [16:0] raw_pkt_i;
    logic        valid_o;
    logic [ 7:0] sat_sum_o;
    int fails = 0;

    struct_func_bug dut (.raw_pkt_i(raw_pkt_i), .valid_o(valid_o), .sat_sum_o(sat_sum_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        raw_pkt_i = {1'b1, 8'h20, 8'h15}; #10;
        if (valid_o !== 1'b1 || sat_sum_o !== 8'h35) begin $display("FAIL t=%0t: v=%b s=%2h", $time, valid_o, sat_sum_o); fails++; end
        raw_pkt_i = {1'b1, 8'hFF, 8'h10}; #10;
        if (valid_o !== 1'b1 || sat_sum_o !== 8'hFF) begin $display("FAIL t=%0t: sat v=%b s=%2h (exp 1 FF)", $time, valid_o, sat_sum_o); fails++; end
        raw_pkt_i = {1'b0, 8'hFF, 8'h10}; #10;
        if (valid_o !== 1'b0 || sat_sum_o !== 8'h00) begin $display("FAIL t=%0t: inv v=%b s=%2h", $time, valid_o, sat_sum_o); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Packed struct bit order & sat_add8 verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"struct\s+packed\s*\{\s*logic\s+valid\s*;\s*logic\s*\[\s*7\s*:\s*0\s*\]\s*a", "message": "Place valid at MSB, followed by a and b"},
                {"pattern": r"8'h[fF]{2}", "message": "Clamp overflow to 8'hFF inside sat_add8"},
            ],
            "forbidden": [
                {"pattern": r"return\s+x\s*\+\s*y\s*;", "message": "Remove unsaturated `return x + y;`"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M10.3",
        "moduleId": 10,
        "code": "M10.3",
        "kind": "design",
        "badge": "SV Idiom Drill",
        "difficulty": "Intermediate",
        "title": "2D Packed SIMD Lanes (`logic [3:0][7:0]`): Clean Loop `ADD8S`",
        "topModule": "simd_2d_add8s",
        "editTarget": "dut",
        "waveformSignals": ["a_i", "b_i", "res_o"],
        "compareSignals": ["res_o"],
        "statement": (
            "Rewrite `RS5_2.pdf`'s 4-lane saturating byte adder (`ADD8S`) using SystemVerilog's **2D packed array** (`logic [3:0][7:0]` — the exact idiom used in `RS5/rtl/vector/vectorALU.sv`!) and a combinational `for` loop:\n"
            "* Loop `for (int lane = 0; lane < 4; lane++)` inside `always_comb`.\n"
            "* Compute `logic [8:0] s; s = {1'b0, a_i[lane]} + {1'b0, b_i[lane]};` and assign `res_o[lane] = s[8] ? 8'hFF : s[7:0];`!\n"
            "* Compare how dramatically cleaner this is than manual `[31:24]`, `[23:16]`, `[15:8]`, `[7:0]` slicing — while synthesizing to identical Yosys gates!"
        ),
        "intuition": (
            "Because `[3:0][7:0]` is a **packed** 2D array (32 contiguous bits!), it passes seamlessly across 32-bit buses AND indexes cleanly by byte lane `a_i[lane]`!"
        ),
        "hints": [
            "Declare a local `logic [8:0] lane_sum;` inside `always_comb` (or inside the `for` loop) and update `res_o[lane]` on each iteration."
        ],
        "triageNotes": [
            "Stage 5 (Synthesis): Compare Yosys cell count against your manual M4.4 ADD8S!"
        ],
        "starterDut": """module simd_2d_add8s (
    input  logic [3:0][7:0] a_i,
    input  logic [3:0][7:0] b_i,
    output logic [3:0][7:0] res_o
);
    // TODO: Loop over lane = 0..3 using packed 2D indexing a_i[lane] and b_i[lane]
    always_comb begin
        res_o = '0;
    end
endmodule
""",
        "solutionDut": """module simd_2d_add8s (
    input  logic [3:0][7:0] a_i,
    input  logic [3:0][7:0] b_i,
    output logic [3:0][7:0] res_o
);
    always_comb begin
        for (int lane = 0; lane < 4; lane++) begin
            logic [8:0] s;
            s = {1'b0, a_i[lane]} + {1'b0, b_i[lane]};
            res_o[lane] = s[8] ? 8'hFF : s[7:0];
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [3:0][7:0] a_i, b_i, res_o;
    int fails = 0;

    simd_2d_add8s dut (.a_i(a_i), .b_i(b_i), .res_o(res_o));

    task automatic check(input logic [31:0] a, input logic [31:0] b, input logic [31:0] exp);
        a_i = a; b_i = b; #10;
        if (res_o !== exp) begin
            $display("FAIL t=%0t: a=%8h b=%8h -> res=%8h (exp %8h)", $time, a, b, res_o, exp);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(32'h1234_5678, 32'h8765_4321, 32'h9999_9999);
        check(32'hFF80_01F0, 32'h0590_0220, 32'hFFFF_03FF);
        check(32'h0000_0000, 32'hFFFF_FFFF, 32'hFFFF_FFFF);
        if (fails == 0) $display("ALL_TESTS_PASSED: 2D packed SIMD ADD8S verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"for\s*\(\s*int\s+\w+\s*=\s*0", "message": "Loop over all 4 packed byte lanes"},
                {"pattern": r"8'h[fF]{2}", "message": "Saturate overflowing lanes to 8'hFF"},
            ],
            "forbidden": [
                {"pattern": r"always_comb\s+begin\s+res_o\s*=\s*'0\s*;\s*end", "message": "res_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M10.4",
        "moduleId": 10,
        "code": "M10.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "Bridging `RS5_2.pdf` `iType_e` to RS5 `master`'s `exec_ctrl_t`",
        "topModule": "rs5_pkg_bridge",
        "editTarget": "dut",
        "waveformSignals": ["funct7_i", "funct3_i", "rd_we_o", "is_nor_o", "is_add8s_o"],
        "compareSignals": ["rd_we_o", "is_nor_o", "is_add8s_o"],
        "statement": (
            "**Critical Real-World RS5 Evolution:** Tutorial 2 (`RS5_2.pdf`) passed an `iType_e` enum from `decode.sv` to `execute.sv`, "
            "whereas current `gaph-pucrs/RS5` `master` pre-decodes `iType_e` into a packed struct `exec_ctrl_t` (one-hot control flags like `is_add`, `is_or`, `rd_we` in `rtl/RS5_pkg.sv` lines 273–362) to shorten `execute.sv`'s critical timing path!\n\n"
            "Complete `rs5_pkg_bridge` using `rs5_mini_pkg`: decode `{funct7_i, funct3_i}` into `iType_e op`, then populate `exec_ctrl_t ctrl` (`is_add`, `is_or`, `is_nor`, `is_add8s`, `rd_we = (op != INVALID)`)."
        ),
        "intuition": (
            "When you open `gaph-pucrs/RS5` today after reading `RS5_2.pdf`, you will immediately recognize `exec_ctrl_t` and know how to add custom instructions cleanly in the modern codebase!"
        ),
        "hints": [
            "Decode `10'b0000000_000: op = ADD;`, `10'b0000000_110: op = OR;`, `10'b0100000_110: op = NOR;`, `10'b0001000_000: op = ADD8S;`, `default: op = INVALID;`.",
            "Populate `ctrl = '0; ctrl.is_add = (op == ADD); ... ctrl.rd_we = (op != INVALID);`."
        ],
        "triageNotes": [
            "Stage 5 (Synthesis): Confirm Yosys + `read_slang` synthesizes the package + packed struct cleanly with 0 latches."
        ],
        "starterDut": """package rs5_mini_pkg;
    typedef enum logic [2:0] {
        INVALID = 3'd0, ADD = 3'd1, OR = 3'd2, NOR = 3'd3, ADD8S = 3'd4
    } iType_e;

    typedef struct packed {
        logic rd_we;
        logic is_add;
        logic is_or;
        logic is_nor;
        logic is_add8s;
    } exec_ctrl_t;
endpackage

module rs5_pkg_bridge
    import rs5_mini_pkg::*;
(
    input  logic [6:0] funct7_i,
    input  logic [2:0] funct3_i,
    output logic       rd_we_o,
    output logic       is_nor_o,
    output logic       is_add8s_o
);
    iType_e     op;
    exec_ctrl_t ctrl;

    // TODO: Decode {funct7_i, funct3_i} -> op, then map op -> packed exec_ctrl_t ctrl
    always_comb begin
        op   = INVALID;
        ctrl = '0;
    end

    assign rd_we_o    = ctrl.rd_we;
    assign is_nor_o   = ctrl.is_nor;
    assign is_add8s_o = ctrl.is_add8s;
endmodule
""",
        "solutionDut": """package rs5_mini_pkg;
    typedef enum logic [2:0] {
        INVALID = 3'd0, ADD = 3'd1, OR = 3'd2, NOR = 3'd3, ADD8S = 3'd4
    } iType_e;

    typedef struct packed {
        logic rd_we;
        logic is_add;
        logic is_or;
        logic is_nor;
        logic is_add8s;
    } exec_ctrl_t;
endpackage

module rs5_pkg_bridge
    import rs5_mini_pkg::*;
(
    input  logic [6:0] funct7_i,
    input  logic [2:0] funct3_i,
    output logic       rd_we_o,
    output logic       is_nor_o,
    output logic       is_add8s_o
);
    iType_e     op;
    /* verilator lint_off UNUSEDSIGNAL */
    exec_ctrl_t ctrl;
    /* verilator lint_on UNUSEDSIGNAL */

    always_comb begin
        unique case ({funct7_i, funct3_i})
            10'b0000000_000: op = ADD;
            10'b0000000_110: op = OR;
            10'b0100000_110: op = NOR;
            10'b0001000_000: op = ADD8S;
            default:         op = INVALID;
        endcase

        ctrl          = '0;
        ctrl.is_add   = (op == ADD);
        ctrl.is_or    = (op == OR);
        ctrl.is_nor   = (op == NOR);
        ctrl.is_add8s = (op == ADD8S);
        ctrl.rd_we    = (op != INVALID);
    end

    assign rd_we_o    = ctrl.rd_we;
    assign is_nor_o   = ctrl.is_nor;
    assign is_add8s_o = ctrl.is_add8s;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [6:0] funct7_i;
    logic [2:0] funct3_i;
    logic       rd_we_o, is_nor_o, is_add8s_o;
    int fails = 0;

    rs5_pkg_bridge dut (.funct7_i(funct7_i), .funct3_i(funct3_i), .rd_we_o(rd_we_o), .is_nor_o(is_nor_o), .is_add8s_o(is_add8s_o));

    task automatic check(input logic [6:0] f7, input logic [2:0] f3, input logic [2:0] exp);
        funct7_i = f7; funct3_i = f3; #10;
        if ({rd_we_o, is_nor_o, is_add8s_o} !== exp) begin
            $display("FAIL t=%0t: f7=%7b f3=%3b -> %3b (exp %3b)", $time, f7, f3, {rd_we_o, is_nor_o, is_add8s_o}, exp);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(7'b0000000, 3'b000, 3'b100); // ADD
        check(7'b0100000, 3'b110, 3'b110); // NOR
        check(7'b0001000, 3'b000, 3'b101); // ADD8S
        check(7'b1111111, 3'b111, 3'b000); // INVALID
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 iType_e -> exec_ctrl_t bridge verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"10'b0100000_?110", "message": "Decode NOR into iType_e"},
                {"pattern": r"10'b0001000_?000", "message": "Decode ADD8S into iType_e"},
                {"pattern": r"ctrl\.rd_we\s*=", "message": "Populate ctrl.rd_we in exec_ctrl_t"},
            ],
            "forbidden": [
                {"pattern": r"always_comb\s+begin\s+op\s*=\s*INVALID\s*;\s*ctrl\s*=\s*'0\s*;\s*end", "message": "Bridge still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# MODULE 11 EXERCISES (M11.1 – M11.4) — Interfaces, Preprocessor & Mixed SV/VHDL
# =============================================================================

M11_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M11.1",
        "moduleId": 11,
        "code": "M11.1",
        "kind": "drill",
        "badge": "SV Interface Drill",
        "difficulty": "Foundational",
        "title": "Encapsulate a Bus With `interface` & `modport`",
        "topModule": "bus_if_demo",
        "editTarget": "dut",
        "waveformSignals": ["en_i", "addr_i", "wdata_i", "rdata_o"],
        "compareSignals": ["rdata_o"],
        "statement": (
            "SystemVerilog `interface` + `modport` bundles related bus wires into a single directional port:\n"
            "1. Complete `interface simple_bus_if` with `en`, `addr[7:0]`, `wdata[7:0]`, `rdata[7:0]` and directional `modport master` / `modport slave`.\n"
            "2. Inside `bus_slave (simple_bus_if.slave bus)`, drive `bus.rdata = bus.en ? (bus.wdata ^ bus.addr) : 8'h00;`.\n"
            "3. Instantiate `simple_bus_if` and `bus_slave` inside `bus_if_demo`!"
        ),
        "intuition": (
            "Interfaces cut port-list boilerplate dramatically in pure-SV SoCs — while knowing their trade-off (harder to cross SV↔VHDL boundaries, which is why RS5 uses explicit ports + packed structs at the top!)."
        ),
        "hints": [
            "`modport slave (input en, addr, wdata, output rdata);`.",
            "In `bus_if_demo`: `simple_bus_if u_bus(); assign u_bus.en = en_i; ... bus_slave u_slv(.bus(u_bus)); assign rdata_o = u_bus.rdata;`."
        ],
        "triageNotes": [
            "Stage 5 (Synthesis): Confirm Verilator + Icarus + Yosys (`read_slang`) all elaborate `interface` + `modport` cleanly!"
        ],
        "starterDut": """interface simple_bus_if;
    logic       en;
    logic [7:0] addr;
    logic [7:0] wdata;
    logic [7:0] rdata;

    modport slave  (input en, addr, wdata, output rdata);
    modport master (output en, addr, wdata, input rdata);
endinterface

module bus_slave (simple_bus_if.slave bus);
    // TODO 1: Drive bus.rdata = bus.en ? (bus.wdata ^ bus.addr) : 8'h00;
    assign bus.rdata = 8'h00;
endmodule

module bus_if_demo (
    input  logic       en_i,
    input  logic [7:0] addr_i,
    input  logic [7:0] wdata_i,
    output logic [7:0] rdata_o
);
    // TODO 2: Instantiate simple_bus_if, connect ports, and instantiate bus_slave
    assign rdata_o = 8'h00;
endmodule
""",
        "solutionDut": """interface simple_bus_if;
    logic       en;
    logic [7:0] addr;
    logic [7:0] wdata;
    logic [7:0] rdata;

    modport slave  (input en, addr, wdata, output rdata);
    modport master (output en, addr, wdata, input rdata);
endinterface

module bus_slave (simple_bus_if.slave bus);
    assign bus.rdata = bus.en ? (bus.wdata ^ bus.addr) : 8'h00;
endmodule

module bus_if_demo (
    input  logic       en_i,
    input  logic [7:0] addr_i,
    input  logic [7:0] wdata_i,
    output logic [7:0] rdata_o
);
    simple_bus_if u_bus();

    assign u_bus.en    = en_i;
    assign u_bus.addr  = addr_i;
    assign u_bus.wdata = wdata_i;

    bus_slave u_slv (.bus(u_bus));

    assign rdata_o = u_bus.rdata;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       en_i;
    logic [7:0] addr_i, wdata_i, rdata_o;
    int fails = 0;

    bus_if_demo dut (.en_i(en_i), .addr_i(addr_i), .wdata_i(wdata_i), .rdata_o(rdata_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        en_i = 1'b1; addr_i = 8'hAA; wdata_i = 8'h55; #10;
        if (rdata_o !== 8'hFF) begin $display("FAIL t=%0t: %2h", $time, rdata_o); fails++; end
        en_i = 1'b0; addr_i = 8'hAA; wdata_i = 8'h55; #10;
        if (rdata_o !== 8'h00) begin $display("FAIL t=%0t: disabled %2h", $time, rdata_o); fails++; end
        en_i = 1'b1; addr_i = 8'h12; wdata_i = 8'h34; #10;
        if (rdata_o !== 8'h26) begin $display("FAIL t=%0t: 12^34=%2h", $time, rdata_o); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: SystemVerilog interface + modport verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"bus\.wdata\s*\^\s*bus\.addr", "message": "Compute bus.wdata ^ bus.addr inside bus_slave"},
                {"pattern": r"simple_bus_if\s+\w+", "message": "Instantiate simple_bus_if inside bus_if_demo"},
                {"pattern": r"bus_slave\s+\w+", "message": "Instantiate bus_slave"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+rdata_o\s*=\s*8'h00\s*;", "message": "rdata_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M11.2",
        "moduleId": 11,
        "code": "M11.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Fix Preprocessor `` `define `` Precedence Trap",
        "topModule": "macro_if_bug",
        "editTarget": "dut",
        "waveformSignals": ["a_i", "b_i", "dbl_sum_o", "word_off_o"],
        "compareSignals": ["dbl_sum_o", "word_off_o"],
        "statement": (
            "Preprocessor `` `define `` performs blind text substitution (just like C `#define`!). "
            "Starter `macro_if_bug` defines `` `define SUM(x, y) x + y `` without parentheses, so `` 8'd2 * `SUM(a_i, b_i) `` expands to `2 * a_i + b_i` instead of `2 * (a_i + b_i)`! "
            "AND `` `define WORD_ADDR(idx) idx << 2 `` has lower precedence than `+`, breaking `` 8'h10 + `WORD_ADDR(a_i) ``!\n\n"
            "Parenthesize both macros properly (or replace them with clean `function automatic` / `localparam`!)."
        ),
        "intuition": (
            "Rule of thumb from Sutherland: prefer `localparam` and `function automatic` over `` `define `` whenever possible — and if you must use a macro, parenthesize **every argument AND the entire expansion**: `` ((x) + (y)) ``!"
        ),
        "hints": [
            "Change `` `define SUM(x, y) ((x) + (y)) `` and `` `define WORD_ADDR(idx) ((idx) << 2) ``."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Check `a_i=3, b_i=4`: `dbl_sum_o` must be `2*(3+4)=14` (NOT `2*3+4=10`!), and `word_off_o` must be `0x10 + (3<<2) = 0x1C` (NOT `(0x10+3)<<2 = 0x4C`!)."
        ],
        "starterDut": """`define SUM(x, y)       x + y
`define WORD_ADDR(idx)  idx << 2

module macro_if_bug (
    input  logic [7:0] a_i,
    input  logic [7:0] b_i,
    output logic [7:0] dbl_sum_o,
    output logic [7:0] word_off_o
);
    // BUG: Unparenthesized macros break operator precedence!
    assign dbl_sum_o  = 8'd2 * `SUM(a_i, b_i);
    assign word_off_o = 8'h10 + `WORD_ADDR(a_i);
endmodule
""",
        "solutionDut": """`define SUM(x, y)       ((x) + (y))
`define WORD_ADDR(idx)  ((idx) << 2)

module macro_if_bug (
    input  logic [7:0] a_i,
    input  logic [7:0] b_i,
    output logic [7:0] dbl_sum_o,
    output logic [7:0] word_off_o
);
    assign dbl_sum_o  = 8'd2 * `SUM(a_i, b_i);
    assign word_off_o = 8'h10 + `WORD_ADDR(a_i);
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [7:0] a_i, b_i, dbl_sum_o, word_off_o;
    int fails = 0;

    macro_if_bug dut (.a_i(a_i), .b_i(b_i), .dbl_sum_o(dbl_sum_o), .word_off_o(word_off_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        a_i = 8'd3; b_i = 8'd4; #10;
        if (dbl_sum_o !== 8'd14 || word_off_o !== 8'h1C) begin
            $display("FAIL t=%0t: dbl=%0d off=%2h (exp 14 1C)", $time, dbl_sum_o, word_off_o);
            fails++;
        end
        a_i = 8'd5; b_i = 8'd2; #10;
        if (dbl_sum_o !== 8'd14 || word_off_o !== 8'h24) begin
            $display("FAIL t=%0t: dbl=%0d off=%2h (exp 14 24)", $time, dbl_sum_o, word_off_o);
            fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: Macro precedence traps defeated.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"`define\s+SUM\s*\(\s*x\s*,\s*y\s*\)\s*\(", "message": "Parenthesize SUM macro"},
                {"pattern": r"`define\s+WORD_ADDR\s*\(\s*idx\s*\)\s*\(", "message": "Parenthesize WORD_ADDR macro"},
            ],
            "forbidden": [
                {"pattern": r"`define\s+SUM\s*\(\s*x\s*,\s*y\s*\)\s+x\s*\+\s*y\b", "message": "Remove unparenthesized SUM macro"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M11.3",
        "moduleId": 11,
        "code": "M11.3",
        "kind": "design",
        "badge": "Architecture Drill",
        "difficulty": "Intermediate",
        "title": "ASIC vs. FPGA `Environment` Parameter Gating (`RS5.sv` Pattern)",
        "topModule": "env_target_gate",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "we_i", "addr_i", "wdata_i", "rdata_o"],
        "compareSignals": ["rdata_o"],
        "statement": (
            "RS5 supports BOTH `ASIC` and `FPGA` targets via `parameter environment_e Environment` (`RS5.sv` line 28) — **not** messy global `` `ifdef ``s! "
            "Why? Because `parameter` lets two instances in the same simulation target different environments simultaneously!\n\n"
            "Implement `env_target_gate #(parameter bit IS_FPGA = 1'b0)` holding 4×8-bit registers:\n"
            "* `IS_FPGA == 1'b0` (ASIC): resettable `always_ff @(posedge clk or negedge reset_n)` + combinational read `rdata_o = mem[addr_i]`.\n"
            "* `IS_FPGA == 1'b1` (FPGA): non-reset `always_ff @(posedge clk)` + synchronous registered read `rdata_o <= mem[addr_i]`."
        ),
        "intuition": (
            "Using `parameter` + `generate if` instead of `` `ifdef `` keeps both branches syntax-checked and allows side-by-side ASIC vs. FPGA regression in a single testbench!"
        ),
        "hints": [
            "Use `generate if (!IS_FPGA) begin : gen_asic ... end else begin : gen_fpga ... end endgenerate`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Notice the testbench instantiates BOTH `IS_FPGA=0` (0-cycle comb read) and `IS_FPGA=1` (1-cycle sync read) side-by-side!"
        ],
        "starterDut": """module env_target_gate #(
    parameter bit IS_FPGA = 1'b0
) (
    input  logic       clk,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic       reset_n,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic       we_i,
    input  logic [1:0] addr_i,
    input  logic [7:0] wdata_i,
    output logic [7:0] rdata_o
);
    // TODO: Generate ASIC (async reset + comb read) vs. FPGA (sync read, no async reset)
    assign rdata_o = 8'h00;
endmodule
""",
        "solutionDut": """module env_target_gate #(
    parameter bit IS_FPGA = 1'b0
) (
    input  logic       clk,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic       reset_n,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic       we_i,
    input  logic [1:0] addr_i,
    input  logic [7:0] wdata_i,
    output logic [7:0] rdata_o
);
    generate
        if (!IS_FPGA) begin : gen_asic
            logic [7:0] mem [0:3];
            always_ff @(posedge clk or negedge reset_n) begin
                if (!reset_n) for (int i = 0; i < 4; i++) mem[i] <= '0;
                else if (we_i) mem[addr_i] <= wdata_i;
            end
            assign rdata_o = mem[addr_i];
        end else begin : gen_fpga
            logic [7:0] mem [0:3];
            always_ff @(posedge clk) begin
                if (we_i) mem[addr_i] <= wdata_i;
                rdata_o <= mem[addr_i];
            end
        end
    endgenerate
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 0, reset_n = 0, we_i = 0;
    logic [1:0] addr_i = 0;
    logic [7:0] wdata_i = 0, rdata_o, rdata_fpga;
    int fails = 0;

    always #5 clk = ~clk;
    env_target_gate #(.IS_FPGA(1'b0)) dut      (.clk(clk), .reset_n(reset_n), .we_i(we_i), .addr_i(addr_i), .wdata_i(wdata_i), .rdata_o(rdata_o));
    env_target_gate #(.IS_FPGA(1'b1)) dut_fpga (.clk(clk), .reset_n(reset_n), .we_i(we_i), .addr_i(addr_i), .wdata_i(wdata_i), .rdata_o(rdata_fpga));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        // Write 0xAB to addr 1
        we_i = 1; addr_i = 2'd1; wdata_i = 8'hAB;
        @(posedge clk); #1;
        if (rdata_o !== 8'hAB) begin $display("FAIL t=%0t: ASIC comb read=%2h", $time, rdata_o); fails++; end
        // Read on next edge for FPGA sync read
        @(negedge clk); we_i = 0; addr_i = 2'd1;
        @(posedge clk); #1;
        if (rdata_fpga !== 8'hAB) begin $display("FAIL t=%0t: FPGA sync read=%2h", $time, rdata_fpga); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Dual ASIC/FPGA Environment generation verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"if\s*\(\s*!\s*IS_FPGA\s*\)|if\s*\(\s*IS_FPGA", "message": "Generate conditional ASIC vs FPGA branches"},
                {"pattern": r"rdata_o\s*<=\s*mem", "message": "Synchronous registered read for FPGA branch"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+rdata_o\s*=\s*8'h00\s*;", "message": "rdata_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M11.4",
        "moduleId": 11,
        "code": "M11.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "RS5 Mixed SV/VHDL Peripheral IRQ Wrapper (`proto/common/rtl/Peripherals.sv`)",
        "topModule": "rs5_mixed_periph",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "btn_debounced_i", "uart_rx_irq_i", "iack_i", "irq_req_o"],
        "compareSignals": ["irq_req_o"],
        "statement": (
            "In `RS5/proto/common/rtl/Peripherals.sv`, SystemVerilog instantiates VHDL modules (`Debouncer.vhd` and `UART_TX_CTRL.vhd`) via plain `logic` ports (`std_logic` ↔ `logic`!) and latches button interrupts cleanly until acknowledged by the PLIC:\n"
            "* Detect rising edge on `btn_debounced_i` (`btn_det = btn_debounced_i && !btn_r`).\n"
            "* Latch `button_irq` on `posedge clk` (async `!reset_n` → `0`): set to `1'b1` when `btn_det`, clear to `1'b0` when `iack_i[1]`.\n"
            "* Route `irq_req_o[1] = button_irq` and `irq_req_o[2] = uart_rx_irq_i` (1-indexed `[2:1]` matching RS5's PLIC!)."
        ),
        "intuition": (
            "When integrating VHDL IP (`Debouncer.vhd`, `UART_TX_CTRL.vhd`) inside SystemVerilog, keep the boundary strictly `logic` / `logic [N-1:0]` (no SV interfaces or structs across the language boundary) — that is why `Peripherals.sv` looks the way it does!"
        ),
        "hints": [
            "Register `btn_r <= btn_debounced_i;` and compute `btn_det = btn_debounced_i && !btn_r;`.",
            "In `always_ff`, `if (!reset_n) button_irq <= 1'b0; else if (btn_det) button_irq <= 1'b1; else if (iack_i[1]) button_irq <= 1'b0;`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Confirm `irq_req_o[1]` latches high on button rise and clears when `iack_i[1]` pulses."
        ],
        "starterDut": """module rs5_mixed_periph (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       btn_debounced_i,  // From Debouncer.vhd (std_logic -> logic)
    input  logic       uart_rx_irq_i,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [2:1] iack_i,
    /* verilator lint_on UNUSEDSIGNAL */
    output logic [2:1] irq_req_o
);
    // TODO: Detect rising edge of btn_debounced_i, latch button_irq until iack_i[1], route irq_req_o[2:1]
    assign irq_req_o = 2'b00;
endmodule
""",
        "solutionDut": """module rs5_mixed_periph (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       btn_debounced_i,  // From Debouncer.vhd (std_logic -> logic)
    input  logic       uart_rx_irq_i,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [2:1] iack_i,
    /* verilator lint_on UNUSEDSIGNAL */
    output logic [2:1] irq_req_o
);
    logic btn_r, btn_det, button_irq;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) btn_r <= 1'b0;
        else          btn_r <= btn_debounced_i;
    end

    assign btn_det = btn_debounced_i && !btn_r;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n)        button_irq <= 1'b0;
        else if (btn_det)    button_irq <= 1'b1;
        else if (iack_i[1])  button_irq <= 1'b0;
    end

    assign irq_req_o[1] = button_irq;
    assign irq_req_o[2] = uart_rx_irq_i;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 0, reset_n = 0, btn_debounced_i = 0, uart_rx_irq_i = 0;
    logic [2:1] iack_i = 2'b00, irq_req_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_mixed_periph dut (.clk(clk), .reset_n(reset_n), .btn_debounced_i(btn_debounced_i), .uart_rx_irq_i(uart_rx_irq_i), .iack_i(iack_i), .irq_req_o(irq_req_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        btn_debounced_i = 1; uart_rx_irq_i = 0;
        @(posedge clk); #1;
        if (irq_req_o !== 2'b01) begin $display("FAIL t=%0t: btn irq=%2b", $time, irq_req_o); fails++; end
        // Acknowledge IRQ 1 while button still held
        @(negedge clk); iack_i = 2'b01; uart_rx_irq_i = 1;
        @(posedge clk); #1;
        if (irq_req_o !== 2'b10) begin $display("FAIL t=%0t: after iack=%2b (exp 10)", $time, irq_req_o); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 Peripherals.sv IRQ wrapper verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"btn_debounced_i\s*(&&|&)\s*[!~]\w+", "message": "Rising-edge button detect"},
                {"pattern": r"iack_i\s*\[\s*1\s*\]", "message": "Clear button_irq on iack_i[1]"},
                {"pattern": r"irq_req_o\s*\[\s*2\s*\]\s*=\s*uart_rx_irq_i", "message": "Route uart_rx_irq_i to irq_req_o[2]"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+irq_req_o\s*=\s*2'b00\s*;", "message": "irq_req_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# PART III MODULES (M9 – M11)
# =============================================================================

PART3_MODULES: List[Dict[str, Any]] = [
    {
        "id": 9,
        "part": 3,
        "code": "PART III · M9",
        "pillar": "Language + Components",
        "status": "ready",
        "title": "Hierarchy, Parameterization, `generate` & Generic Fabrics",
        "subtitle": "Scaling components to arbitrary widths (`parameter`, `localparam`, `$clog2`, `genvar`, `generate for`/`if`) — mapped to `RS5.sv` & `rtl/plic.sv`.",
        "sources": "Sutherland Ch. 4 & 10 · Harris & Harris Ch. 4.7 · RS5.sv & rtl/plic.sv",
        "visualizerId": None,
        "exercises": [e["id"] for e in M9_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch4 - Part 8: Parameterized Modules",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "wF1I1Wl5Owk",
                "url": "https://www.youtube.com/watch?v=wF1I1Wl5Owk",
                "whyWatch": "Clear walkthrough of `parameter` defaults, `#(...)` overrides, and structural parameterization in SystemVerilog.",
            },
            {
                "title": "What is a FIFO in an FPGA",
                "author": "Nandland",
                "duration": "Architecture",
                "youtubeId": "Nr8q5VW-mXI",
                "url": "https://www.youtube.com/watch?v=Nr8q5VW-mXI",
                "whyWatch": "Shows why parameterized depth/width IP blocks (like RS5's RingBuffer & UART FIFO) rely on `$clog2` pointer sizing.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "9.1 · Sutherland Ch. 10",
                "title": "`parameter`, `localparam`, `$clog2()` Edge Cases & `generate`",
                "body": (
                    "• **`parameter` vs. `localparam`:** `parameter` is the public customization knob overridden at instantiation (`#(.WIDTH(8))`); `localparam` is an internal derived constant.\n"
                    "• **The `$clog2(1) == 0` Trap:** Never write `logic [$clog2(N)-1:0]` blindly — when `N = 1`, that evaluates to `[-1:0]`! Guard with `(N > 1) ? $clog2(N) : 1` (or `[$clog2(N):0]` when `0` is reserved, like `plic.sv`).\n"
                    "• **Structural `generate for` / `generate if`:** Always label every `generate` block (`begin : gen_label`) so waveforms and synthesis hierarchies stay clean and deterministic."
                ),
                "rs5Twin": {
                    "file": "RS5/rtl/RS5.sv:28–58 & RS5/rtl/plic.sv:42–69",
                    "title": "In Real RS5 → 20+ Design Parameters & Parameterized PLIC Arbiter",
                    "code": (
                        "// rtl/RS5.sv — conditional hardware pruning:\n"
                        "if (XOSVMEnable == 1'b1) begin : gen_xosvm_i_mmu_on\n"
                        "    mmu i_mmu (...);\n"
                        "end\n\n"
                        "// rtl/plic.sv — parameterized 1..i_cnt priority scan:\n"
                        "typedef logic [$clog2(i_cnt):0] intr_t;\n"
                        "for (int i = 1; i <= i_cnt; i++) if (interrupt[i]) begin\n"
                        "    id_int = intr_t'(i); break;\n"
                        "end"
                    ),
                    "note": "Exact patterns you build in M9.3 and M9.4!",
                },
            },
        ],
    },
    {
        "id": 10,
        "part": 3,
        "code": "PART III · M10",
        "pillar": "Language Pillar",
        "status": "ready",
        "title": "Packages, Typedefs, Packed Structs, Functions & 2D Packed Arrays",
        "subtitle": "Engineering maintainable multi-file SV architectures (`package`/`import`, `typedef struct packed`, `function automatic`, `logic [3:0][7:0]`) mapped to `rtl/RS5_pkg.sv`.",
        "sources": "Sutherland Ch. 3 & 11 · RS5/rtl/RS5_pkg.sv & rtl/vector/",
        "visualizerId": None,
        "exercises": [e["id"] for e in M10_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch4 - Part 1: SystemVerilog Introduction",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "sVy31HJj4lA",
                "url": "https://www.youtube.com/watch?v=sVy31HJj4lA",
                "whyWatch": "Reinforces modern SystemVerilog type hygiene and modular hardware organization.",
            },
            {
                "title": "DDCA Ch4 - Part 8: Parameterized Modules",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "wF1I1Wl5Owk",
                "url": "https://www.youtube.com/watch?v=wF1I1Wl5Owk",
                "whyWatch": "Connects parameterized modules with shared type packages and scalable vector widths.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "10.1 · Sutherland Ch. 3 & 11",
                "title": "`package`, `typedef struct packed`, `function automatic` & 2D Packed Lanes",
                "body": (
                    "• **`package` + `import pkg::*;`:** Centralizes every shared `enum`, `struct`, constant, and pure combinational `function automatic` in one guarded header (`RS5_pkg.sv`).\n"
                    "• **`typedef struct packed`:** Packs fields MSB-first into one flat vector! Lets you pass 40+ pipeline control flags across a single port (`input exec_ctrl_t ctrl_i`).\n"
                    "• **2D Packed Arrays (`logic [3:0][7:0]`):** Still a single 32-bit contiguous vector, yet indexable per byte lane `v[lane]` — ideal for SIMD (`ADD8S`) and vector lanes (`rtl/vector/vectorALU.sv`)!"
                ),
                "rs5Twin": {
                    "file": "RS5/rtl/RS5_pkg.sv:264–388",
                    "title": "In Real RS5 → `exec_ctrl_t`, `decode_ctrl_t` & `is_mask_result()`",
                    "code": (
                        "package RS5_pkg;\n"
                        "    typedef struct packed {\n"
                        "        logic rd_we; logic is_load; logic is_store; ...\n"
                        "    } exec_ctrl_t;\n"
                        "    function automatic logic is_mask_result(iTypeVector_e op);\n"
                        "        return op inside {VMSEQ, VMSNE, VMSLTU, ...};\n"
                        "    endfunction\n"
                        "endpackage"
                    ),
                    "note": "Real `RS5_pkg.sv` uses every single construct from Module 10 across 33 of its 46 `.sv` files!",
                },
            },
        ],
    },
    {
        "id": 11,
        "part": 3,
        "code": "PART III · M11",
        "pillar": "Language + Integration",
        "status": "ready",
        "title": "Interfaces, Modports, Preprocessor (`ifdef`) & Mixed SV↔VHDL",
        "subtitle": "Understanding `interface`/`modport` trade-offs, defeating `` `define `` macro traps, `parameter` vs. `` `ifdef `` gating & integrating VHDL IP inside SV (`Peripherals.sv`).",
        "sources": "Sutherland Ch. 4 & 12 · Pong P. Chu · RS5 proto/common/rtl/Peripherals.sv",
        "visualizerId": None,
        "exercises": [e["id"] for e in M11_EXERCISES],
        "videos": [
            {
                "title": "SPI Master in FPGA, Verilog Testbench",
                "author": "Nandland",
                "duration": "Practical Demo",
                "youtubeId": "aRvbvjyDmag",
                "url": "https://www.youtube.com/watch?v=aRvbvjyDmag",
                "whyWatch": "Demonstrates clean multi-signal bus handshaking and wrapper integration between top-level modules and peripherals.",
            },
            {
                "title": "DDCA Ch9 - Part 1: Embedded Systems Introduction",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "EZID65YxdVI",
                "url": "https://www.youtube.com/watch?v=EZID65YxdVI",
                "whyWatch": "Contextualizes SoC peripheral interfaces connecting a RISC-V processor to buttons, UARTs, and external hardware.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "11.1 · Real-World SoC Integration Trade-Offs",
                "title": "`interface`/`modport`, Macro Hygiene & SV↔VHDL Boundaries",
                "body": (
                    "• **`interface` & `modport`:** Great for bundling complex AXI/Wishbone buses inside pure-SV projects — while projects that instantiate VHDL IP or target wide tool compatibility (like RS5) often stick to explicit `logic` ports + packed structs.\n"
                    "• **Preprocessor `` `define `` vs. `parameter`:** Prefer `parameter` + `generate if` (both branches stay lint-checked and per-instance configurable!). When using macros, ALWAYS parenthesize arguments and expansion: `` ((x) + (y)) ``.\n"
                    "• **Mixed SV↔VHDL Instantiation:** Map VHDL `std_logic` / `std_logic_vector` directly to SV `logic` / `logic [N-1:0]` using named port mapping."
                ),
                "rs5Twin": {
                    "file": "RS5/proto/common/rtl/Peripherals.sv + Debouncer.vhd + UART_TX_CTRL.vhd",
                    "title": "In Real RS5 → Mixed-Language FPGA Peripheral Integration",
                    "code": (
                        "// proto/common/rtl/Peripherals.sv instantiates VHDL modules cleanly:\n"
                        "Debouncer u_debouncer (.clk(clk), .btn_i(BTND), .btn_o(BTND_debounced));\n"
                        "UART_TX_CTRL u_uart_tx (.CLK(clk), .SEND(UART_TX_send), .DATA(UART_TX_data), ...);"
                    ),
                    "note": "Your VHDL background pays off directly here: you can read and integrate both `.vhd` and `.sv` files in RS5's FPGA platform!",
                },
            },
        ],
    },
]

ALL_PART3_EXERCISES: List[Dict[str, Any]] = M9_EXERCISES + M10_EXERCISES + M11_EXERCISES


def _hydrate_baked_vcds() -> None:
    import json
    import os
    vcd_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "part3_vcds.json")
    if not os.path.isfile(vcd_path):
        return
    try:
        with open(vcd_path, "r", encoding="utf-8") as f:
            baked = json.load(f)
        for ex in ALL_PART3_EXERCISES:
            entry = baked.get(ex["id"])
            if entry:
                if entry.get("goldenVcd"):
                    ex["goldenVcd"] = entry["goldenVcd"]
                if entry.get("starterVcd"):
                    ex["starterVcd"] = entry["starterVcd"]
    except Exception:
        pass


_hydrate_baked_vcds()
