#!/usr/bin/env python3
"""
Part II Curriculum Data (ROADMAP v2.0) — Modules 5–8 (16 Full Exercises)
Event Scheduling (= vs <=), Flip-Flops/Registers/Shift Regs, Counters/Timers/RAMs/RegFiles, FSMs & FSMDs.
"""

from __future__ import annotations

from typing import Any, Dict, List

# =============================================================================
# MODULE 5 EXERCISES (M5.1 – M5.4) — Stratified Event Scheduler (= vs <=)
# =============================================================================

M5_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M5.1",
        "moduleId": 5,
        "code": "M5.1",
        "kind": "drill",
        "badge": "Cummings Drill",
        "difficulty": "Foundational",
        "title": "3-Stage Shift Register: Nonblocking (`<=`) vs. Blocking (`=`)",
        "topModule": "shift3_nba",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "din_i", "q1_o", "q2_o", "q3_o"],
        "compareSignals": ["q1_o", "q2_o", "q3_o"],
        "statement": (
            "The starter `shift3_nba` uses **blocking assignments (`=`)** inside `always_ff` — violating Cliff Cummings' Rule #1! "
            "Run **1. Lint** and **5. Synthesize (Yosys)** on the starter right now:\n"
            "* Verilator screams `%Warning-BLKSEQ`.\n"
            "* In simulation, `din_i` teleports straight to `q1_o`, `q2_o`, AND `q3_o` in a **single clock cycle** (collapsing 3 flip-flops into 1!).\n\n"
            "Fix `shift3_nba` to use nonblocking assignments (`<=`) so `din_i` shifts cleanly `q1_o → q2_o → q3_o` over 3 clock edges."
        ),
        "intuition": (
            "With blocking `=`, `q1 = din` executes immediately in the Active region, so `q2 = q1` reads the *brand-new* `din`! "
            "With nonblocking `<=`, all RHS expressions sample the *pre-clock* values in the Active region, then all LHS registers update simultaneously in the NBA region."
        ),
        "vhdlBridge": (
            "In *Free Range VHDL*, signals inside `if rising_edge(clk)` always updated at the end of the process (NBA semantics), while variables (`:=`) updated immediately. "
            "In SystemVerilog, the operator (`<=` vs `=`) — not the declaration — controls scheduling!"
        ),
        "hints": [
            "Replace every `=` inside `always_ff @(posedge clk or negedge reset_n)` with nonblocking `<=`.",
            "Reset all three registers (`q1_o`, `q2_o`, `q3_o`) to `'0` when `!reset_n`."
        ],
        "triageNotes": [
            "Stage 1 (Lint): Eliminates `%Warning-BLKSEQ`.",
            "Stage 5 (Synthesis): Compare starter Yosys FF count vs. fixed FF count (3 full 8-bit registers = 24 bits of `$adff`!)."
        ],
        "starterDut": """module shift3_nba (
    input  logic       clk,
    input  logic       reset_n,
    input  logic [7:0] din_i,
    output logic [7:0] q1_o,
    output logic [7:0] q2_o,
    output logic [7:0] q3_o
);
    // BUG: Blocking assignments (=) inside always_ff collapse 3 stages into 1!
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            q1_o = '0;
            q2_o = '0;
            q3_o = '0;
        end else begin
            q1_o = din_i;
            q2_o = q1_o;
            q3_o = q2_o;
        end
    end
endmodule
""",
        "solutionDut": """module shift3_nba (
    input  logic       clk,
    input  logic       reset_n,
    input  logic [7:0] din_i,
    output logic [7:0] q1_o,
    output logic [7:0] q2_o,
    output logic [7:0] q3_o
);
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            q1_o <= '0;
            q2_o <= '0;
            q3_o <= '0;
        end else begin
            q1_o <= din_i;
            q2_o <= q1_o;
            q3_o <= q2_o;
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 1'b0, reset_n = 1'b0;
    logic [7:0] din_i = 8'h00, q1_o, q2_o, q3_o;
    int fails = 0;

    always #5 clk = ~clk;
    shift3_nba dut (.clk(clk), .reset_n(reset_n), .din_i(din_i), .q1_o(q1_o), .q2_o(q2_o), .q3_o(q3_o));

    task automatic step_check(input logic [7:0] d, input logic [7:0] e1, input logic [7:0] e2, input logic [7:0] e3);
        @(negedge clk);
        din_i = d;
        @(posedge clk); #1;
        if (q1_o !== e1 || q2_o !== e2 || q3_o !== e3) begin
            $display("FAIL t=%0t: din=%2h -> q1=%2h q2=%2h q3=%2h (exp %2h %2h %2h)", $time, d, q1_o, q2_o, q3_o, e1, e2, e3);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1'b1;
        step_check(8'hA1, 8'hA1, 8'h00, 8'h00);
        step_check(8'hB2, 8'hB2, 8'hA1, 8'h00);
        step_check(8'hC3, 8'hC3, 8'hB2, 8'hA1);
        step_check(8'hD4, 8'hD4, 8'hC3, 8'hB2);
        if (fails == 0) $display("ALL_TESTS_PASSED: 3-stage shift pipeline verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"q1_o\s*<=\s*din_i", "message": "Use nonblocking <= for q1_o"},
                {"pattern": r"q2_o\s*<=\s*q1_o", "message": "Use nonblocking <= for q2_o"},
                {"pattern": r"q3_o\s*<=\s*q2_o", "message": "Use nonblocking <= for q3_o"},
            ],
            "forbidden": [
                {"pattern": r"q1_o\s*=\s*din_i", "message": "Remove blocking = in always_ff"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M5.2",
        "moduleId": 5,
        "code": "M5.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Fix Mixed `BLKSEQ` & `COMBDLY` Pipeline Races",
        "topModule": "pipe3_race_fix",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "a_i", "b_i", "res_o"],
        "compareSignals": ["res_o"],
        "statement": (
            "Starter `pipe3_race_fix` implements a 2-cycle registered pipeline computing `res_o = (a_i + b_i) ^ 8'h5A`: "
            "Cycle 1 registers `sum_r <= a_i + b_i`, and Cycle 2 registers `res_o <= xored` (where `xored = sum_r ^ 8'h5A`).\n\n"
            "It violates **both** Cummings Rule #1 (`=` in `always_ff`) AND Rule #3 (`<=` in `always_comb`)! Diagnose via Lint & VCD and fix cleanly."
        ),
        "intuition": (
            "Using `<=` in `always_comb` (`COMBDLY`) delays combinational updates into the NBA region, while `=` in `always_ff` (`BLKSEQ`) causes `res_o` to bypass the first register stage."
        ),
        "hints": [
            "Inside `always_comb`, change `xored <= ...` to blocking `xored = ...`.",
            "Inside `always_ff`, change all `=` assignments to nonblocking `<=`."
        ],
        "triageNotes": [
            "Stage 1 (Lint): Watch Verilator flag both `COMBDLY` and `BLKSEQ`."
        ],
        "starterDut": """module pipe3_race_fix (
    input  logic       clk,
    input  logic       reset_n,
    input  logic [7:0] a_i,
    input  logic [7:0] b_i,
    output logic [7:0] res_o
);
    logic [7:0] sum_r, xored;

    // BUG 1: Nonblocking <= inside always_comb (Cummings Rule #3 / COMBDLY)!
    always_comb begin
        xored <= sum_r ^ 8'h5A;
    end

    // BUG 2: Blocking = inside always_ff (Cummings Rule #1 / BLKSEQ)!
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            sum_r = '0;
            res_o = '0;
        end else begin
            sum_r = a_i + b_i;
            res_o = xored;
        end
    end
endmodule
""",
        "solutionDut": """module pipe3_race_fix (
    input  logic       clk,
    input  logic       reset_n,
    input  logic [7:0] a_i,
    input  logic [7:0] b_i,
    output logic [7:0] res_o
);
    logic [7:0] sum_r, xored;

    always_comb begin
        xored = sum_r ^ 8'h5A;
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            sum_r <= '0;
            res_o <= '0;
        end else begin
            sum_r <= a_i + b_i;
            res_o <= xored;
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 1'b0, reset_n = 1'b0;
    logic [7:0] a_i = 8'h00, b_i = 8'h00, res_o;
    int fails = 0;

    always #5 clk = ~clk;
    pipe3_race_fix dut (.clk(clk), .reset_n(reset_n), .a_i(a_i), .b_i(b_i), .res_o(res_o));

    task automatic step_check(input logic [7:0] a, input logic [7:0] b, input logic [7:0] exp);
        @(negedge clk);
        a_i = a; b_i = b;
        @(posedge clk); #1;
        if (res_o !== exp) begin
            $display("FAIL t=%0t: a=%2h b=%2h -> res=%2h (exp %2h)", $time, a, b, res_o, exp);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1'b1;
        step_check(8'h10, 8'h05, 8'h5A); // Cycle 1: res_o gets old sum_r(0)^5A = 5A; sum_r<=15
        step_check(8'h20, 8'h04, 8'h4F); // Cycle 2: res_o gets 15^5A = 4F; sum_r<=24
        step_check(8'h00, 8'h00, 8'h7E); // Cycle 3: res_o gets 24^5A = 7E; sum_r<=00
        if (fails == 0) $display("ALL_TESTS_PASSED: 2-stage pipeline timing verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"xored\s*=\s*sum_r\s*\^\s*8'h5[aA]", "message": "Use blocking = in always_comb"},
                {"pattern": r"sum_r\s*<=\s*a_i\s*\+\s*b_i", "message": "Use nonblocking <= for sum_r"},
                {"pattern": r"res_o\s*<=\s*xored", "message": "Use nonblocking <= for res_o"},
            ],
            "forbidden": [
                {"pattern": r"xored\s*<=", "message": "Remove <= inside always_comb"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M5.3",
        "moduleId": 5,
        "code": "M5.3",
        "kind": "design",
        "badge": "Timing Design",
        "difficulty": "Intermediate",
        "title": "1-Cycle Delayed Synchronous Response Mux",
        "topModule": "sync_delay_mux",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "sel_i", "sel_r", "d0_i", "d1_i", "rdata_o"],
        "compareSignals": ["rdata_o"],
        "statement": (
            "Synchronous memories and peripherals return read data **one clock cycle after** the CPU drives the address/select! "
            "Implement `sync_delay_mux`:\n"
            "1. Register `sel_i[1:0]` into `sel_r[1:0]` on `posedge clk` (async active-low `reset_n` → `2'd0`).\n"
            "2. Use `always_comb` + `unique case (sel_r)` (NOT combinational `sel_i`!) to select `rdata_o` from `d0_i` (`2'd0`), `d1_i` (`2'd1`), `d2_i` (`2'd2`), or `'0` (`default`)."
        ),
        "intuition": (
            "If you muxed on combinational `sel_i`, changing the address for cycle `T+1` would immediately switch the read mux *before* cycle `T`'s synchronous data arrived — corrupting every back-to-back read!"
        ),
        "hints": [
            "`always_ff @(posedge clk or negedge reset_n) if (!reset_n) sel_r <= 2'd0; else sel_r <= sel_i;`",
            "Mux `rdata_o` in `always_comb` using `sel_r`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Notice `rdata_o` switches to `d1_i` one clock edge AFTER `sel_i` becomes `1`."
        ],
        "starterDut": """module sync_delay_mux (
    input  logic        clk,
    input  logic        reset_n,
    input  logic [ 1:0] sel_i,
    input  logic [31:0] d0_i,
    input  logic [31:0] d1_i,
    input  logic [31:0] d2_i,
    output logic [31:0] rdata_o
);
    // TODO: Register sel_i -> sel_r in always_ff, then mux rdata_o on sel_r in always_comb
    assign rdata_o = d0_i;
endmodule
""",
        "solutionDut": """module sync_delay_mux (
    input  logic        clk,
    input  logic        reset_n,
    input  logic [ 1:0] sel_i,
    input  logic [31:0] d0_i,
    input  logic [31:0] d1_i,
    input  logic [31:0] d2_i,
    output logic [31:0] rdata_o
);
    logic [1:0] sel_r;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) sel_r <= 2'd0;
        else          sel_r <= sel_i;
    end

    always_comb begin
        unique case (sel_r)
            2'd0:    rdata_o = d0_i;
            2'd1:    rdata_o = d1_i;
            2'd2:    rdata_o = d2_i;
            default: rdata_o = '0;
        endcase
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 1'b0, reset_n = 1'b0;
    logic [ 1:0] sel_i = 2'd0;
    logic [31:0] d0_i = 32'hAAAA_0000, d1_i = 32'hBBBB_1111, d2_i = 32'hCCCC_2222, rdata_o;
    int fails = 0;

    always #5 clk = ~clk;
    sync_delay_mux dut (.clk(clk), .reset_n(reset_n), .sel_i(sel_i), .d0_i(d0_i), .d1_i(d1_i), .d2_i(d2_i), .rdata_o(rdata_o));

    task automatic step_check(input logic [1:0] s, input logic [31:0] exp_before_edge, input logic [31:0] exp_after_edge);
        @(negedge clk);
        sel_i = s; #1;
        if (rdata_o !== exp_before_edge) begin
            $display("FAIL t=%0t (pre-edge): sel_i=%0d -> rdata=%8h (exp %8h)", $time, s, rdata_o, exp_before_edge);
            fails++;
        end
        @(posedge clk); #1;
        if (rdata_o !== exp_after_edge) begin
            $display("FAIL t=%0t (post-edge): sel_i=%0d -> rdata=%8h (exp %8h)", $time, s, rdata_o, exp_after_edge);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1'b1;
        step_check(2'd1, 32'hAAAA_0000, 32'hBBBB_1111);
        step_check(2'd2, 32'hBBBB_1111, 32'hCCCC_2222);
        step_check(2'd3, 32'hCCCC_2222, 32'h0000_0000);
        if (fails == 0) $display("ALL_TESTS_PASSED: 1-cycle registered read mux verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"always_ff\s*@\s*\(\s*posedge\s+clk", "message": "Register select in always_ff"},
                {"pattern": r"sel_r\s*<=\s*sel_i", "message": "Nonblocking registration sel_r <= sel_i"},
                {"pattern": r"unique\s+case\s*\(\s*sel_r\s*\)", "message": "Mux on registered sel_r in always_comb"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+rdata_o\s*=\s*d0_i\s*;", "message": "rdata_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M5.4",
        "moduleId": 5,
        "code": "M5.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "RS5 Registered Chip-Enable & Read-Data Alignment (`RS5_3.pdf` Slide 8)",
        "topModule": "rs5_reg_read_align",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "en_tb_i", "en_plic_i", "en_rtc_i", "en_periph_i", "mem_data_read_o"],
        "compareSignals": ["mem_data_read_o"],
        "statement": (
            "Implement the exact synchronous bus read alignment from **`RS5_3.pdf` Slide 8** (`sim/testbench.sv` lines 135–148):\n"
            "1. Register `en_tb_i`, `en_plic_i`, `en_rtc_i`, `en_periph_i` into `en_*_r` on `posedge clk` (async active-low `reset_n` → `'0`).\n"
            "2. In `always_comb`, route `mem_data_read_o` using the **registered** enables: `en_tb_r` → `data_tb_i`, `en_plic_r` → `data_plic_i`, `en_rtc_r` → `data_rtc_i`, `en_periph_r` → `data_periph_i`, `default` → `data_ram_i`."
        ),
        "intuition": (
            "This is verbatim the code you add to `RS5/sim/testbench.sv` when integrating a new peripheral! Because RAM, PLIC, RTC, and `periph.sv` all register `data_o` on `posedge clk`, the CPU's read mux MUST switch on the registered `enable_*_r` signals."
        ),
        "hints": [
            "Use nonblocking `<=` inside `always_ff` for all four `en_*_r` registers.",
            "Use blocking `=` inside `always_comb` (`if / else if` or `unique case`) selecting `data_ram_i` as the default."
        ],
        "triageNotes": [
            "Stage 1 & 5: Verify 0 Verilator warnings (`BLKSEQ`/`COMBDLY`/`LATCH`) and 4 flip-flops in Yosys."
        ],
        "starterDut": """module rs5_reg_read_align (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_tb_i,
    input  logic        en_plic_i,
    input  logic        en_rtc_i,
    input  logic        en_periph_i,
    input  logic [31:0] data_ram_i,
    input  logic [31:0] data_rtc_i,
    input  logic [31:0] data_plic_i,
    input  logic [31:0] data_tb_i,
    input  logic [31:0] data_periph_i,
    output logic [31:0] mem_data_read_o
);
    // TODO: Register the 4 enables with <= in always_ff, then mux mem_data_read_o in always_comb
    assign mem_data_read_o = data_ram_i;
endmodule
""",
        "solutionDut": """module rs5_reg_read_align (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_tb_i,
    input  logic        en_plic_i,
    input  logic        en_rtc_i,
    input  logic        en_periph_i,
    input  logic [31:0] data_ram_i,
    input  logic [31:0] data_rtc_i,
    input  logic [31:0] data_plic_i,
    input  logic [31:0] data_tb_i,
    input  logic [31:0] data_periph_i,
    output logic [31:0] mem_data_read_o
);
    logic en_tb_r, en_plic_r, en_rtc_r, en_periph_r;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            en_tb_r     <= 1'b0;
            en_plic_r   <= 1'b0;
            en_rtc_r    <= 1'b0;
            en_periph_r <= 1'b0;
        end else begin
            en_tb_r     <= en_tb_i;
            en_plic_r   <= en_plic_i;
            en_rtc_r    <= en_rtc_i;
            en_periph_r <= en_periph_i;
        end
    end

    always_comb begin
        if      (en_tb_r)     mem_data_read_o = data_tb_i;
        else if (en_plic_r)   mem_data_read_o = data_plic_i;
        else if (en_rtc_r)    mem_data_read_o = data_rtc_i;
        else if (en_periph_r) mem_data_read_o = data_periph_i;
        else                  mem_data_read_o = data_ram_i;
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 1'b0, reset_n = 1'b0;
    logic        en_tb_i = 0, en_plic_i = 0, en_rtc_i = 0, en_periph_i = 0;
    logic [31:0] data_ram_i = 32'h1111_1111, data_rtc_i = 32'h2222_2222, data_plic_i = 32'h4444_4444;
    logic [31:0] data_tb_i = 32'h8888_8888, data_periph_i = 32'h9999_9999, mem_data_read_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_reg_read_align dut (
        .clk(clk), .reset_n(reset_n),
        .en_tb_i(en_tb_i), .en_plic_i(en_plic_i), .en_rtc_i(en_rtc_i), .en_periph_i(en_periph_i),
        .data_ram_i(data_ram_i), .data_rtc_i(data_rtc_i), .data_plic_i(data_plic_i),
        .data_tb_i(data_tb_i), .data_periph_i(data_periph_i), .mem_data_read_o(mem_data_read_o)
    );

    task automatic step(input logic [3:0] en, input logic [31:0] exp_pre, input logic [31:0] exp_post);
        @(negedge clk);
        {en_tb_i, en_plic_i, en_rtc_i, en_periph_i} = en; #1;
        if (mem_data_read_o !== exp_pre) begin
            $display("FAIL t=%0t (pre): en=%4b -> rd=%8h (exp %8h)", $time, en, mem_data_read_o, exp_pre);
            fails++;
        end
        @(posedge clk); #1;
        if (mem_data_read_o !== exp_post) begin
            $display("FAIL t=%0t (post): en=%4b -> rd=%8h (exp %8h)", $time, en, mem_data_read_o, exp_post);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1'b1;
        step(4'b0001, 32'h1111_1111, 32'h9999_9999);
        step(4'b0100, 32'h9999_9999, 32'h4444_4444);
        step(4'b0010, 32'h4444_4444, 32'h2222_2222);
        step(4'b1000, 32'h2222_2222, 32'h8888_8888);
        step(4'b0000, 32'h8888_8888, 32'h1111_1111);
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 registered read-mux alignment verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"en_periph_r\s*<=\s*en_periph_i", "message": "Register en_periph_i with <="},
                {"pattern": r"data_periph_i", "message": "Mux data_periph_i on registered enable"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+mem_data_read_o\s*=\s*data_ram_i\s*;", "message": "Still stubbed to data_ram_i"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# MODULE 6 EXERCISES (M6.1 – M6.4) — Flip-Flops, Registers, Shift Regs & Edge Detectors
# =============================================================================

M6_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M6.1",
        "moduleId": 6,
        "code": "M6.1",
        "kind": "drill",
        "badge": "Component Drill",
        "difficulty": "Foundational",
        "title": "Resettable Enable Register & 4-Bit Shift/Load Register",
        "topModule": "dff_sipo4",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "clear_i", "en_i", "load_i", "sin_i", "pin_i", "reg_o", "shift_o"],
        "compareSignals": ["reg_o", "shift_o"],
        "statement": (
            "Build two classic sequential building blocks inside `dff_sipo4`:\n"
            "1. **`reg_o[7:0]` (Register with Async Reset, Sync Clear & Clock Enable):** On `!reset_n` → `'0`; else on `posedge clk`: if `clear_i` → `'0`, else if `en_i` → `pin_i` (otherwise hold).\n"
            "2. **`shift_o[3:0]` (4-Bit Parallel-Load / Shift-Left Register):** On `!reset_n` → `'0`; else on `posedge clk`: if `load_i` → `pin_i[3:0]`, else if `en_i` → `{shift_o[2:0], sin_i}` (shift left, shifting `sin_i` into LSB)."
        ),
        "intuition": (
            "Notice the priority hierarchy: async `reset_n` beats everything; synchronous `clear_i`/`load_i` beats normal enable `en_i`; and when disabled, an `always_ff` register naturally holds its state without inferring a latch!"
        ),
        "vhdlBridge": (
            "In *Free Range VHDL*, async active-low reset was `if reset_n = '0' then ... elsif rising_edge(clk) then ...`. In SV, `always_ff @(posedge clk or negedge reset_n) if (!reset_n) ... else ...` synthesizes the exact same `$adff`!"
        ),
        "hints": [
            "For shift-left with serial-in LSB: `shift_o <= {shift_o[2:0], sin_i};`.",
            "Remember nonblocking `<=` everywhere inside `always_ff`."
        ],
        "triageNotes": [
            "Stage 5 (Synthesis): Yosys should report `$adff` flip-flops and `0` latches."
        ],
        "starterDut": """module dff_sipo4 (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       clear_i,
    input  logic       en_i,
    input  logic       load_i,
    input  logic       sin_i,
    input  logic [7:0] pin_i,
    output logic [7:0] reg_o,
    output logic [3:0] shift_o
);
    // TODO 1: Async active-low reset_n, sync clear_i, clock-enable en_i register
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) reg_o <= '0;
        else          reg_o <= reg_o;
    end

    // TODO 2: 4-bit parallel-load / shift-left register
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) shift_o <= '0;
        else          shift_o <= shift_o;
    end
endmodule
""",
        "solutionDut": """module dff_sipo4 (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       clear_i,
    input  logic       en_i,
    input  logic       load_i,
    input  logic       sin_i,
    input  logic [7:0] pin_i,
    output logic [7:0] reg_o,
    output logic [3:0] shift_o
);
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n)      reg_o <= '0;
        else if (clear_i)  reg_o <= '0;
        else if (en_i)     reg_o <= pin_i;
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n)      shift_o <= '0;
        else if (load_i)   shift_o <= pin_i[3:0];
        else if (en_i)     shift_o <= {shift_o[2:0], sin_i};
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 0, reset_n = 0, clear_i = 0, en_i = 0, load_i = 0, sin_i = 0;
    logic [7:0] pin_i = 8'h00, reg_o;
    logic [3:0] shift_o;
    int fails = 0;

    always #5 clk = ~clk;
    dff_sipo4 dut (.clk(clk), .reset_n(reset_n), .clear_i(clear_i), .en_i(en_i), .load_i(load_i), .sin_i(sin_i), .pin_i(pin_i), .reg_o(reg_o), .shift_o(shift_o));

    task automatic tick(input logic clr, input logic en, input logic ld, input logic si, input logic [7:0] pi, input logic [7:0] er, input logic [3:0] es);
        @(negedge clk);
        clear_i = clr; en_i = en; load_i = ld; sin_i = si; pin_i = pi;
        @(posedge clk); #1;
        if (reg_o !== er || shift_o !== es) begin
            $display("FAIL t=%0t: reg=%2h sh=%4b (exp %2h %4b)", $time, reg_o, shift_o, er, es);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1;
        tick(0, 1, 0, 1, 8'hA5, 8'hA5, 4'b0001);
        tick(0, 0, 0, 0, 8'hFF, 8'hA5, 4'b0001); // Hold when en=0
        tick(0, 1, 0, 0, 8'h3C, 8'h3C, 4'b0010);
        tick(0, 1, 1, 1, 8'h3C, 8'h3C, 4'b1100); // Parallel load 0xC
        tick(1, 1, 0, 1, 8'h99, 8'h00, 4'b1001); // Sync clear beats en
        if (fails == 0) $display("ALL_TESTS_PASSED: 5/5 register & shift cycles verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"else\s+if\s*\(\s*clear_i\s*\)", "message": "Handle synchronous clear_i priority"},
                {"pattern": r"\{\s*shift_o\s*\[\s*2\s*:\s*0\s*\]\s*,\s*sin_i\s*\}", "message": "Shift left shift_o with sin_i into LSB"},
            ],
            "forbidden": [
                {"pattern": r"else\s+reg_o\s*<=\s*reg_o\s*;", "message": "reg_o still stuck holding"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M6.2",
        "moduleId": 6,
        "code": "M6.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Hunt the 4-State Unreset `X` & Inverted Reset Polarity Bug",
        "topModule": "reset_polarity_bug",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "en_i", "din_i", "q_o", "valid_o"],
        "compareSignals": ["q_o", "valid_o"],
        "statement": (
            "In 4-state `iverilog`, starter `reset_polarity_bug` outputs red **`X`** on `valid_o` AND resets backwards on `q_o`!\n"
            "Spec: Active-low async `reset_n` clears both `q_o <= 8'h00` and `valid_o <= 1'b0`. When `en_i == 1`, capture `q_o <= din_i` and set `valid_o <= 1'b1`."
        ),
        "intuition": (
            "Two classic reset bugs: (1) writing `if (reset_n)` instead of `if (!reset_n)` in an `always_ff @(posedge clk or negedge reset_n)` block inverts the reset logic! (2) Forgetting to reset `valid_o` leaves it `X` until the first write."
        ),
        "hints": [
            "Change `if (reset_n)` to `if (!reset_n)`.",
            "Reset BOTH `q_o <= '0;` AND `valid_o <= 1'b0;` inside `if (!reset_n)`."
        ],
        "triageNotes": [
            "Stage 4 (4-State X Audit): Watch `valid_o` start at red `X` before your fix, then turn cleanly to `0` after reset."
        ],
        "starterDut": """module reset_polarity_bug (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       en_i,
    input  logic [7:0] din_i,
    output logic [7:0] q_o,
    output logic       valid_o
);
    // BUG 1: Inverted reset polarity (if (reset_n) instead of if (!reset_n))!
    // BUG 2: valid_o is never reset -> stays X in 4-state simulation!
    always_ff @(posedge clk or negedge reset_n) begin
        if (reset_n) begin
            q_o <= '0;
        end else if (en_i) begin
            q_o     <= din_i;
            valid_o <= 1'b1;
        end
    end
endmodule
""",
        "solutionDut": """module reset_polarity_bug (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       en_i,
    input  logic [7:0] din_i,
    output logic [7:0] q_o,
    output logic       valid_o
);
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            q_o     <= '0;
            valid_o <= 1'b0;
        end else if (en_i) begin
            q_o     <= din_i;
            valid_o <= 1'b1;
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 0, reset_n = 0, en_i = 0, valid_o;
    logic [7:0] din_i = 8'h00, q_o;
    int fails = 0;

    always #5 clk = ~clk;
    reset_polarity_bug dut (.clk(clk), .reset_n(reset_n), .en_i(en_i), .din_i(din_i), .q_o(q_o), .valid_o(valid_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #7;
        if (q_o !== 8'h00 || valid_o !== 1'b0) begin
            $display("FAIL t=%0t (during reset): q=%2h valid=%b (exp 00 0)", $time, q_o, valid_o);
            fails++;
        end
        #5 reset_n = 1;
        @(negedge clk); en_i = 1'b0; din_i = 8'hAA;
        @(posedge clk); #1;
        if (q_o !== 8'h00 || valid_o !== 1'b0) begin
            $display("FAIL t=%0t (en=0): q=%2h valid=%b (exp 00 0)", $time, q_o, valid_o);
            fails++;
        end
        @(negedge clk); en_i = 1'b1; din_i = 8'h5E;
        @(posedge clk); #1;
        if (q_o !== 8'h5E || valid_o !== 1'b1) begin
            $display("FAIL t=%0t (en=1): q=%2h valid=%b (exp 5E 1)", $time, q_o, valid_o);
            fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: Clean active-low async reset verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"if\s*\(\s*!\s*reset_n\s*\)", "message": "Fix active-low reset check `if (!reset_n)`"},
                {"pattern": r"valid_o\s*<=\s*1'b0", "message": "Reset valid_o <= 1'b0 during reset"},
            ],
            "forbidden": [
                {"pattern": r"if\s*\(\s*reset_n\s*\)", "message": "Remove inverted `if (reset_n)` check"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M6.3",
        "moduleId": 6,
        "code": "M6.3",
        "kind": "design",
        "badge": "Component Drill",
        "difficulty": "Intermediate",
        "title": "2-FF Synchronizer & Rising-Edge Pulse Detector (`Peripherals.sv` Twin)",
        "topModule": "sync_edge_det",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "async_btn_i", "sync_o", "rise_pulse_o"],
        "compareSignals": ["sync_o", "rise_pulse_o"],
        "statement": (
            "External FPGA pushbuttons (like `BTND` in `RS5/proto/common/rtl/Peripherals.sv`) are asynchronous and stay held high for millions of cycles! "
            "Build `sync_edge_det`:\n"
            "1. Pass `async_btn_i` through a 2-stage flip-flop synchronizer (`ff1 → ff2`, where `sync_o = ff2`).\n"
            "2. Register a 3rd delayed copy `prev_r <= ff2`.\n"
            "3. Output a **single-cycle** combinational rising-edge pulse `rise_pulse_o = ff2 && !prev_r`!"
        ),
        "intuition": (
            "This 3-FF circuit (`sync1 → sync2 → prev`, pulse = `sync2 & ~prev`) is one of the top 5 idioms in all of FPGA/ASIC design — preventing metastability AND turning a long button press into a crisp 1-clock trigger."
        ),
        "hints": [
            "Shift `ff1 <= async_btn_i; ff2 <= ff1; prev_r <= ff2;` in one `always_ff` with async active-low `reset_n`.",
            "`assign sync_o = ff2; assign rise_pulse_o = ff2 && !prev_r;`"
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Verify `rise_pulse_o` stays high for EXACTLY 1 clock period even while `async_btn_i` stays high for 3 cycles."
        ],
        "starterDut": """module sync_edge_det (
    input  logic clk,
    input  logic reset_n,
    input  logic async_btn_i,
    output logic sync_o,
    output logic rise_pulse_o
);
    // TODO: 2-FF synchronizer (ff1, ff2) + 1-cycle delay (prev_r) + rising-edge pulse
    assign sync_o       = 1'b0;
    assign rise_pulse_o = 1'b0;
endmodule
""",
        "solutionDut": """module sync_edge_det (
    input  logic clk,
    input  logic reset_n,
    input  logic async_btn_i,
    output logic sync_o,
    output logic rise_pulse_o
);
    logic ff1, ff2, prev_r;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            ff1    <= 1'b0;
            ff2    <= 1'b0;
            prev_r <= 1'b0;
        end else begin
            ff1    <= async_btn_i;
            ff2    <= ff1;
            prev_r <= ff2;
        end
    end

    assign sync_o       = ff2;
    assign rise_pulse_o = ff2 && !prev_r;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic clk = 0, reset_n = 0, async_btn_i = 0, sync_o, rise_pulse_o;
    int fails = 0;

    always #5 clk = ~clk;
    sync_edge_det dut (.clk(clk), .reset_n(reset_n), .async_btn_i(async_btn_i), .sync_o(sync_o), .rise_pulse_o(rise_pulse_o));

    task automatic cyc(input logic btn, input logic es, input logic ep);
        @(negedge clk); async_btn_i = btn;
        @(posedge clk); #1;
        if (sync_o !== es || rise_pulse_o !== ep) begin
            $display("FAIL t=%0t: btn=%b -> sync=%b pulse=%b (exp %b %b)", $time, btn, sync_o, rise_pulse_o, es, ep);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1;
        cyc(0, 0, 0);
        cyc(1, 0, 0); // Captured in ff1
        cyc(1, 1, 1); // Appears at ff2 -> 1-cycle rising pulse!
        cyc(1, 1, 0); // Still held high -> pulse MUST drop to 0!
        cyc(0, 1, 0); // Falling edge -> ff1=0, ff2=1
        cyc(0, 0, 0); // ff2=0 -> no pulse on falling edge
        if (fails == 0) $display("ALL_TESTS_PASSED: 2-FF sync & 1-cycle edge pulse verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"always_ff", "message": "Use always_ff for synchronizer flip-flops"},
                {"pattern": r"rise_pulse_o\s*=\s*\w+\s*(&&|&)\s*[!~]\w+", "message": "Detect rising edge via `curr && !prev`"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+rise_pulse_o\s*=\s*1'b0\s*;", "message": "rise_pulse_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M6.4",
        "moduleId": 6,
        "code": "M6.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "RS5 `IF → ID` Pipeline Stage Register (Stall Hold & Flush Bubble)",
        "topModule": "rs5_if_id_reg",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "enable_i", "flush_i", "pc_i", "instr_i", "pc_o", "instr_o", "valid_o"],
        "compareSignals": ["pc_o", "instr_o", "valid_o"],
        "statement": (
            "Build the pipeline boundary register between RS5's **Fetch (`IF`)** and **Decode (`ID`)** stages (`RS5_1.pdf` Slides 19–21):\n"
            "* On `!reset_n`: `pc_o <= '0`, `instr_o <= 32'h0000_0013` (RV32I `NOP` = `addi x0, x0, 0`), `valid_o <= 1'b0`.\n"
            "* On `posedge clk`: if `flush_i` (branch mispredict / jump!) → inject a bubble (`instr_o <= 32'h0000_0013`, `valid_o <= 1'b0`, keep `pc_o`); "
            "else if `enable_i` → advance (`pc_o <= pc_i`, `instr_o <= instr_i`, `valid_o <= 1'b1`); else (stalled!) → hold all outputs unchanged!"
        ),
        "intuition": (
            "Every pipelined RISC-V core separates stages with this exact 3-mode register: **Reset**, **Flush (inject NOP bubble)**, **Enable (advance)**, or **Stall (hold)**."
        ),
        "hints": [
            "Priority: `if (!reset_n)` > `else if (flush_i)` > `else if (enable_i)` > implicit hold."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Confirm `flush_i=1` injects `32'h0000_0013` and drops `valid_o=0`, while `enable_i=0` freezes `pc_o`/`instr_o`."
        ],
        "starterDut": """module rs5_if_id_reg (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        enable_i,
    input  logic        flush_i,
    input  logic [31:0] pc_i,
    input  logic [31:0] instr_i,
    output logic [31:0] pc_o,
    output logic [31:0] instr_o,
    output logic        valid_o
);
    localparam logic [31:0] RV_NOP = 32'h0000_0013;

    // TODO: Implement Reset, Flush (bubble), Advance (enable_i), and Stall (hold)
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            pc_o    <= '0;
            instr_o <= RV_NOP;
            valid_o <= 1'b0;
        end else begin
            pc_o    <= pc_i;
            instr_o <= instr_i;
            valid_o <= 1'b1;
        end
    end
endmodule
""",
        "solutionDut": """module rs5_if_id_reg (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        enable_i,
    input  logic        flush_i,
    input  logic [31:0] pc_i,
    input  logic [31:0] instr_i,
    output logic [31:0] pc_o,
    output logic [31:0] instr_o,
    output logic        valid_o
);
    localparam logic [31:0] RV_NOP = 32'h0000_0013;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            pc_o    <= '0;
            instr_o <= RV_NOP;
            valid_o <= 1'b0;
        end else if (flush_i) begin
            instr_o <= RV_NOP;
            valid_o <= 1'b0;
        end else if (enable_i) begin
            pc_o    <= pc_i;
            instr_o <= instr_i;
            valid_o <= 1'b1;
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, enable_i = 0, flush_i = 0, valid_o;
    logic [31:0] pc_i = 0, instr_i = 0, pc_o, instr_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_if_id_reg dut (
        .clk(clk), .reset_n(reset_n), .enable_i(enable_i), .flush_i(flush_i),
        .pc_i(pc_i), .instr_i(instr_i), .pc_o(pc_o), .instr_o(instr_o), .valid_o(valid_o)
    );

    task automatic cyc(input logic en, input logic fl, input logic [31:0] p, input logic [31:0] ins,
                       input logic [31:0] ep, input logic [31:0] ei, input logic ev);
        @(negedge clk); enable_i = en; flush_i = fl; pc_i = p; instr_i = ins;
        @(posedge clk); #1;
        if (pc_o !== ep || instr_o !== ei || valid_o !== ev) begin
            $display("FAIL t=%0t: en=%b fl=%b -> pc=%8h ins=%8h v=%b (exp %8h %8h %b)", $time, en, fl, pc_o, instr_o, valid_o, ep, ei, ev);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1;
        cyc(1, 0, 32'h0000_0004, 32'h0020_81B3, 32'h0000_0004, 32'h0020_81B3, 1'b1); // Advance
        cyc(0, 0, 32'h0000_0008, 32'hDEAD_BEEF, 32'h0000_0004, 32'h0020_81B3, 1'b1); // Stall holds!
        cyc(1, 1, 32'h0000_000C, 32'hCAFE_BABE, 32'h0000_0004, 32'h0000_0013, 1'b0); // Flush injects NOP!
        cyc(1, 0, 32'h0000_0040, 32'h0010_0093, 32'h0000_0040, 32'h0010_0093, 1'b1); // Resume at jump target
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 IF/ID stage register verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"else\s+if\s*\(\s*flush_i\s*\)", "message": "Handle flush_i NOP bubble injection"},
                {"pattern": r"else\s+if\s*\(\s*enable_i\s*\)", "message": "Gate pipeline advance with enable_i"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# MODULE 7 EXERCISES (M7.1 – M7.4) — Counters, Timers, Register Files & Sync RAMs
# =============================================================================

M7_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M7.1",
        "moduleId": 7,
        "code": "M7.1",
        "kind": "drill",
        "badge": "Component Drill",
        "difficulty": "Foundational",
        "title": "Modulo-10 Up/Down Counter & Compare-Match Timer (`rtc.sv` Twin)",
        "topModule": "mod_cnt_timer",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "en_i", "up_i", "cnt_o", "tc_o", "mtime_o", "tip_o"],
        "compareSignals": ["cnt_o", "tc_o", "mtime_o", "tip_o"],
        "statement": (
            "Build two fundamental sequential counter architectures inside `mod_cnt_timer`:\n"
            "1. **Modulo-10 Up/Down Counter (`cnt_o[3:0]`):** When `en_i`: if `up_i` count `0..9 → 0`; else count `9..0 → 9`. Output combinational terminal-count `tc_o = en_i && (up_i ? (cnt_o == 4'd9) : (cnt_o == 4'd0))`.\n"
            "2. **16-Bit Free-Running RISC-V Timer (`mtime_o[15:0]`, `rtl/rtc.sv` twin):** Increments every clock cycle (`mtime_o <= mtime_o + 16'd1`) after reset, asserting combinational Timer Interrupt Pending `tip_o = (mtime_o >= mtimecmp_i)`!"
        ),
        "intuition": (
            "RS5's Real-Time Clock (`rtl/rtc.sv`) is literally a 64-bit free-running counter (`mtime`) compared continuously against `mtimecmp` to drive `tip_i`!"
        ),
        "hints": [
            "Wrap cleanly: `cnt_o <= (cnt_o == 4'd9) ? 4'd0 : (cnt_o + 4'd1);` for up, and `(cnt_o == 4'd0) ? 4'd9 : (cnt_o - 4'd1);` for down.",
            "Always use sized `16'd1` and `4'd1` so Verilator produces 0 `WIDTHEXPAND` warnings!"
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Watch `cnt_o` wrap `9 → 0` and `0 → 9`, and `tip_o` rise the exact cycle `mtime_o` reaches `mtimecmp_i`."
        ],
        "starterDut": """module mod_cnt_timer (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_i,
    input  logic        up_i,
    input  logic [15:0] mtimecmp_i,
    output logic [ 3:0] cnt_o,
    output logic        tc_o,
    output logic [15:0] mtime_o,
    output logic        tip_o
);
    // TODO 1: Modulo-10 up/down counter + tc_o
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) cnt_o <= 4'd0;
        else          cnt_o <= cnt_o;
    end
    assign tc_o = 1'b0;

    // TODO 2: Free-running 16-bit mtime_o counter + compare-match tip_o
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) mtime_o <= 16'd0;
        else          mtime_o <= mtime_o;
    end
    assign tip_o = 1'b0;
endmodule
""",
        "solutionDut": """module mod_cnt_timer (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_i,
    input  logic        up_i,
    input  logic [15:0] mtimecmp_i,
    output logic [ 3:0] cnt_o,
    output logic        tc_o,
    output logic [15:0] mtime_o,
    output logic        tip_o
);
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            cnt_o <= 4'd0;
        end else if (en_i) begin
            if (up_i) cnt_o <= (cnt_o == 4'd9) ? 4'd0 : (cnt_o + 4'd1);
            else      cnt_o <= (cnt_o == 4'd0) ? 4'd9 : (cnt_o - 4'd1);
        end
    end
    assign tc_o = en_i && (up_i ? (cnt_o == 4'd9) : (cnt_o == 4'd0));

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) mtime_o <= 16'd0;
        else          mtime_o <= mtime_o + 16'd1;
    end
    assign tip_o = (mtime_o >= mtimecmp_i);
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, en_i = 0, up_i = 1, tc_o, tip_o;
    logic [ 3:0] cnt_o;
    logic [15:0] mtimecmp_i = 16'd4, mtime_o;
    int fails = 0;

    always #5 clk = ~clk;
    mod_cnt_timer dut (.clk(clk), .reset_n(reset_n), .en_i(en_i), .up_i(up_i), .mtimecmp_i(mtimecmp_i), .cnt_o(cnt_o), .tc_o(tc_o), .mtime_o(mtime_o), .tip_o(tip_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        // Count down from 0 -> 9 (while mtime goes 0 -> 1)
        en_i = 1; up_i = 0; #1;
        if (tc_o !== 1'b1) begin $display("FAIL t=%0t: tc_o at 0 down=%b", $time, tc_o); fails++; end
        @(posedge clk); #1; // cnt=9, mtime=1
        if (cnt_o !== 4'd9 || mtime_o !== 16'd1 || tip_o !== 1'b0) begin $display("FAIL t=%0t: cnt=%0d mt=%0d tip=%b", $time, cnt_o, mtime_o, tip_o); fails++; end
        // Count up from 9 -> 0 -> 1 -> 2 (mtime: 2, 3, 4 -> tip_o=1)
        @(negedge clk); up_i = 1; #1;
        if (tc_o !== 1'b1) begin $display("FAIL t=%0t: tc_o at 9 up=%b", $time, tc_o); fails++; end
        @(posedge clk); #1; // cnt=0, mtime=2
        @(posedge clk); #1; // cnt=1, mtime=3
        @(posedge clk); #1; // cnt=2, mtime=4 -> tip_o rises!
        if (cnt_o !== 4'd2 || mtime_o !== 16'd4 || tip_o !== 1'b1) begin
            $display("FAIL t=%0t: cnt=%0d mt=%0d tip=%b (exp 2 4 1)", $time, cnt_o, mtime_o, tip_o);
            fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: Modulo counter & RTC timer verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"4'd9", "message": "Wrap modulo-10 counter cleanly at 4'd9"},
                {"pattern": r"mtime_o\s*<=\s*mtime_o\s*\+\s*16'd1", "message": "Increment mtime_o by sized 16'd1"},
                {"pattern": r"mtime_o\s*>=\s*mtimecmp_i", "message": "Compare mtime_o >= mtimecmp_i for tip_o"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+tip_o\s*=\s*1'b0\s*;", "message": "tip_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M7.2",
        "moduleId": 7,
        "code": "M7.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Fix Off-by-One Counter Wrap & Broken `x0` Register Guard",
        "topModule": "regfile_cnt_bug",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "we_i", "waddr_i", "wdata_i", "raddr_i", "rdata_o", "cnt_o"],
        "compareSignals": ["rdata_o", "cnt_o"],
        "statement": (
            "Starter `regfile_cnt_bug` has a classic **two-bug pair**:\n"
            "1. Its modulo-8 counter (`0..7 → 0`) checks `cnt_o == 4'd8` instead of `4'd7` (so it counts 0..8 = modulo-9!).\n"
            "2. Its 8×8 register file allows writes to address `0` (`waddr_i == 3'd0`) instead of keeping register `0` permanently hardwired to `0`!\n"
            "Triage via waveforms and fix both bugs cleanly."
        ),
        "intuition": (
            "Off-by-one counter bounds (`N` instead of `N-1`) and forgetting `rd != '0` on RISC-V `x0` are two of the most frequent bugs in real student processor submissions."
        ),
        "hints": [
            "Change `cnt_o == 4'd8` to `cnt_o == 4'd7`.",
            "Gate the write with `else if (we_i && waddr_i != 3'd0)`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Watch `rdata_o` return `0xFF` instead of `0x00` after a write to `waddr_i = 0`."
        ],
        "starterDut": """module regfile_cnt_bug (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       we_i,
    input  logic [2:0] waddr_i,
    input  logic [7:0] wdata_i,
    input  logic [2:0] raddr_i,
    output logic [7:0] rdata_o,
    output logic [3:0] cnt_o
);
    logic [7:0] regs [0:7];

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            cnt_o <= 4'd0;
            for (int i = 0; i < 8; i++) regs[i] <= 8'h00;
        end else begin
            // BUG 1: Off-by-one wrap (counts 0..8 instead of 0..7)!
            cnt_o <= (cnt_o == 4'd8) ? 4'd0 : (cnt_o + 4'd1);
            // BUG 2: Missing x0 guard (waddr_i != 3'd0)!
            if (we_i) regs[waddr_i] <= wdata_i;
        end
    end

    assign rdata_o = regs[raddr_i];
endmodule
""",
        "solutionDut": """module regfile_cnt_bug (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       we_i,
    input  logic [2:0] waddr_i,
    input  logic [7:0] wdata_i,
    input  logic [2:0] raddr_i,
    output logic [7:0] rdata_o,
    output logic [3:0] cnt_o
);
    logic [7:0] regs [0:7];

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            cnt_o <= 4'd0;
            for (int i = 0; i < 8; i++) regs[i] <= 8'h00;
        end else begin
            cnt_o <= (cnt_o == 4'd7) ? 4'd0 : (cnt_o + 4'd1);
            if (we_i && (waddr_i != 3'd0)) regs[waddr_i] <= wdata_i;
        end
    end

    assign rdata_o = regs[raddr_i];
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 0, reset_n = 0, we_i = 0;
    logic [2:0] waddr_i = 0, raddr_i = 0;
    logic [7:0] wdata_i = 0, rdata_o;
    logic [3:0] cnt_o;
    int fails = 0;

    always #5 clk = ~clk;
    regfile_cnt_bug dut (.clk(clk), .reset_n(reset_n), .we_i(we_i), .waddr_i(waddr_i), .wdata_i(wdata_i), .raddr_i(raddr_i), .rdata_o(rdata_o), .cnt_o(cnt_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        // Clock 1: Attempt illegal write to x0
        we_i = 1; waddr_i = 3'd0; wdata_i = 8'hFF; raddr_i = 3'd0;
        @(posedge clk); #1;
        if (rdata_o !== 8'h00) begin $display("FAIL t=%0t: x0 corrupted to %2h", $time, rdata_o); fails++; end
        // Clock 2: Valid write to x3
        @(negedge clk); we_i = 1; waddr_i = 3'd3; wdata_i = 8'hA5; raddr_i = 3'd3;
        @(posedge clk); #1;
        if (rdata_o !== 8'hA5) begin $display("FAIL t=%0t: x3=%2h (exp A5)", $time, rdata_o); fails++; end
        // Clocks 3..8: Advance 6 more clocks so total 8 clocks -> cnt_o wraps back to 0!
        @(negedge clk); we_i = 0;
        repeat (6) @(posedge clk);
        #1;
        if (cnt_o !== 4'd0) begin $display("FAIL t=%0t: cnt_o=%0d after 8 clocks (exp 0)", $time, cnt_o); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Modulo-8 wrap & x0 guard verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"cnt_o\s*==\s*4'd7", "message": "Wrap modulo-8 counter at 4'd7"},
                {"pattern": r"waddr_i\s*!=\s*(3'd0|'0|3'b000)", "message": "Guard writes against waddr_i != 0"},
            ],
            "forbidden": [
                {"pattern": r"cnt_o\s*==\s*4'd8", "message": "Fix off-by-one 4'd8 wrap"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M7.3",
        "moduleId": 7,
        "code": "M7.3",
        "kind": "design",
        "badge": "Component Drill",
        "difficulty": "Intermediate",
        "title": "16×32 Synchronous Byte-Enabled RAM (`sim/RAM_mem.sv` Twin)",
        "topModule": "sync_ram_be",
        "editTarget": "dut",
        "waveformSignals": ["clk", "en_i", "we_i", "addr_i", "wdata_i", "rdata_o"],
        "compareSignals": ["rdata_o"],
        "statement": (
            "FPGA Block RAMs (BRAM) require **synchronous registered reads** (1-cycle latency) and support per-byte write strobes! "
            "Implement `sync_ram_be` (`logic [31:0] mem [0:15];`):\n"
            "* On `posedge clk`, when `en_i == 1'b1`:\n"
            "  * For each byte `b = 0..3`, if `we_i[b]` is `1'b1`, write `mem[addr_i][8*b +: 8] <= wdata_i[8*b +: 8]`.\n"
            "  * If `we_i == 4'b0000`, read `rdata_o <= mem[addr_i]` (synchronous 1-cycle read!)."
        ),
        "intuition": (
            "Notice there is NO async reset clearing the whole RAM array — real FPGA BRAM hardware cannot async-reset kilobytes in 1 cycle! Writing `mem` with indexed part-select `[8*b +: 8]` matches RS5's `sim/RAM_mem.sv` directly."
        ),
        "hints": [
            "Use `for (int b = 0; b < 4; b++) if (we_i[b]) mem[addr_i][8*b +: 8] <= wdata_i[8*b +: 8];`.",
            "On read (`we_i == 4'b0000`), assign `rdata_o <= mem[addr_i];`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Confirm partial byte write `we_i = 4'b0010` modifies ONLY byte 1 of the stored word."
        ],
        "starterDut": """module sync_ram_be (
    input  logic        clk,
    input  logic        en_i,
    input  logic [ 3:0] we_i,
    input  logic [ 3:0] addr_i,
    input  logic [31:0] wdata_i,
    output logic [31:0] rdata_o
);
    logic [31:0] mem [0:15];

    // TODO: Implement synchronous byte-enabled write & synchronous read on posedge clk
    always_ff @(posedge clk) begin
        if (en_i) begin
            rdata_o <= '0;
        end
    end
endmodule
""",
        "solutionDut": """module sync_ram_be (
    input  logic        clk,
    input  logic        en_i,
    input  logic [ 3:0] we_i,
    input  logic [ 3:0] addr_i,
    input  logic [31:0] wdata_i,
    output logic [31:0] rdata_o
);
    logic [31:0] mem [0:15];

    always_ff @(posedge clk) begin
        if (en_i) begin
            if (we_i != 4'b0000) begin
                for (int b = 0; b < 4; b++) begin
                    if (we_i[b]) mem[addr_i][8*b +: 8] <= wdata_i[8*b +: 8];
                end
            end else begin
                rdata_o <= mem[addr_i];
            end
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, en_i = 0;
    logic [ 3:0] we_i = 0, addr_i = 0;
    logic [31:0] wdata_i = 0, rdata_o;
    int fails = 0;

    always #5 clk = ~clk;
    sync_ram_be dut (.clk(clk), .en_i(en_i), .we_i(we_i), .addr_i(addr_i), .wdata_i(wdata_i), .rdata_o(rdata_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        // Write full word to addr 2
        @(negedge clk); en_i = 1; we_i = 4'b1111; addr_i = 4'd2; wdata_i = 32'h1122_3344;
        @(posedge clk); #1;
        // Partial byte-1 write to addr 2
        @(negedge clk); en_i = 1; we_i = 4'b0010; addr_i = 4'd2; wdata_i = 32'hAAAA_BBAA;
        @(posedge clk); #1;
        // Synchronous read addr 2
        @(negedge clk); en_i = 1; we_i = 4'b0000; addr_i = 4'd2;
        @(posedge clk); #1;
        if (rdata_o !== 32'h1122_BB44) begin
            $display("FAIL t=%0t: rdata=%8h (exp 1122BB44)", $time, rdata_o);
            fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: Synchronous byte-enabled RAM verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"mem\s*\[\s*addr_i\s*\]", "message": "Index RAM array with addr_i"},
                {"pattern": r"rdata_o\s*<=\s*mem\s*\[\s*addr_i\s*\]", "message": "Synchronous read rdata_o <= mem[addr_i]"},
            ],
            "forbidden": [
                {"pattern": r"rdata_o\s*<=\s*'0\s*;", "message": "rdata_o still stubbed to '0"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M7.4",
        "moduleId": 7,
        "code": "M7.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "Build RS5's Exact 32×32 Register Bank (`rtl/regbank.sv`)",
        "topModule": "rs5_regbank",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "enable_i", "rd_i", "rs1_i", "rs2_i", "data_i", "data1_o", "data2_o"],
        "compareSignals": ["data1_o", "data2_o"],
        "statement": (
            "Implement RS5's complete 32×32 RV32I register bank (`RS5/rtl/regbank.sv`):\n"
            "* Declare unpacked array `logic [31:0] regfile [0:31];`.\n"
            "* Two combinational read ports: `assign data1_o = regfile[rs1_i];` and `assign data2_o = regfile[rs2_i];`.\n"
            "* Async active-low `reset_n`: clear all 32 entries to `'0` using `for (int i = 0; i < 32; i++)`.\n"
            "* On `posedge clk`: write `regfile[rd_i] <= data_i` ONLY when `enable_i && (rd_i != 5'd0)` (enforcing hardwired `x0 == 0`!)."
        ),
        "intuition": (
            "Compare your finished module line-by-line with `RS5/rtl/regbank.sv` — it is literally the real register bank inside the RS5 RISC-V processor!"
        ),
        "hints": [
            "Reset loop: `for (int i = 0; i < 32; i++) regfile[i] <= '0;`.",
            "Write guard: `else if (enable_i && (rd_i != 5'd0)) regfile[rd_i] <= data_i;`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Verify attempting to write `0xDEAD_BEEF` to `x0` leaves `data1_o == 32'h0`."
        ],
        "starterDut": """module rs5_regbank (
    input  logic        clk,
    input  logic        reset_n,
    input  logic [ 4:0] rs1_i,
    input  logic [ 4:0] rs2_i,
    input  logic [ 4:0] rd_i,
    input  logic        enable_i,
    input  logic [31:0] data_i,
    output logic [31:0] data1_o,
    output logic [31:0] data2_o
);
    // TODO: Declare 32x32 regfile, combinational dual reads, async reset loop, and x0-guarded write
    assign data1_o = '0;
    assign data2_o = '0;
endmodule
""",
        "solutionDut": """module rs5_regbank (
    input  logic        clk,
    input  logic        reset_n,
    input  logic [ 4:0] rs1_i,
    input  logic [ 4:0] rs2_i,
    input  logic [ 4:0] rd_i,
    input  logic        enable_i,
    input  logic [31:0] data_i,
    output logic [31:0] data1_o,
    output logic [31:0] data2_o
);
    logic [31:0] regfile [0:31];

    assign data1_o = regfile[rs1_i];
    assign data2_o = regfile[rs2_i];

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            for (int i = 0; i < 32; i++) regfile[i] <= '0;
        end else if (enable_i && (rd_i != 5'd0)) begin
            regfile[rd_i] <= data_i;
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, enable_i = 0;
    logic [ 4:0] rs1_i = 0, rs2_i = 0, rd_i = 0;
    logic [31:0] data_i = 0, data1_o, data2_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_regbank dut (.clk(clk), .reset_n(reset_n), .rs1_i(rs1_i), .rs2_i(rs2_i), .rd_i(rd_i), .enable_i(enable_i), .data_i(data_i), .data1_o(data1_o), .data2_o(data2_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1;
        // Write x0 (must be ignored)
        @(negedge clk); enable_i = 1; rd_i = 5'd0; data_i = 32'hDEAD_BEEF; rs1_i = 5'd0;
        @(posedge clk); #1;
        if (data1_o !== 32'h0) begin $display("FAIL t=%0t: x0=%8h", $time, data1_o); fails++; end
        // Write x1 = 0x1111_2222 and x31 = 0xCAFE_BABE
        @(negedge clk); enable_i = 1; rd_i = 5'd1; data_i = 32'h1111_2222;
        @(posedge clk); #1;
        @(negedge clk); enable_i = 1; rd_i = 5'd31; data_i = 32'hCAFE_BABE; rs1_i = 5'd1; rs2_i = 5'd31;
        @(posedge clk); #1;
        if (data1_o !== 32'h1111_2222 || data2_o !== 32'hCAFE_BABE) begin
            $display("FAIL t=%0t: x1=%8h x31=%8h", $time, data1_o, data2_o); fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 32x32 regbank verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"regfile\s*\[\s*rs1_i\s*\]", "message": "Combinational read port data1_o"},
                {"pattern": r"regfile\s*\[\s*rs2_i\s*\]", "message": "Combinational read port data2_o"},
                {"pattern": r"rd_i\s*!=\s*(5'd0|'0|5'b00000)", "message": "Guard x0 against writes"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+data1_o\s*=\s*'0\s*;", "message": "data1_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# MODULE 8 EXERCISES (M8.1 – M8.4) — Finite State Machines & FSMD Controllers
# =============================================================================

M8_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M8.1",
        "moduleId": 8,
        "code": "M8.1",
        "kind": "drill",
        "badge": "Component Drill",
        "difficulty": "Foundational",
        "title": "Overlapping `\"1011\"` Moore Sequence Detector (`typedef enum`)",
        "topModule": "seq_det_1011",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "bit_i", "hit_o"],
        "compareSignals": ["hit_o"],
        "statement": (
            "Build the classic **overlapping `\"1011\"` Moore Finite State Machine** using Cummings' clean 2-always style + `typedef enum logic [2:0]`:\n"
            "* States: `S0` (idle), `S1` (saw `1`), `S2` (saw `10`), `S3` (saw `101`), `S4` (saw `1011` → `hit_o = 1'b1`).\n"
            "* Overlapping transitions from `S4`: if `bit_i == 0` → `S2` (the trailing `1` + `0` starts a new `10`!), if `bit_i == 1` → `S1`.\n"
            "* Always include `default: next_state = S0;` so Yosys reports 0 latches!"
        ),
        "intuition": (
            "Separating the state register (`always_ff`) from the next-state/output logic (`always_comb` + `unique case`) is Cliff Cummings' gold standard — crystal clear in both code review and waveforms."
        ),
        "vhdlBridge": (
            "In *Free Range VHDL*, you declared `type state_t is (S0, S1, S2, S3, S4);`. SystemVerilog's `typedef enum logic [2:0] { S0 = 3'd0, ... } state_e;` adds explicit bit-width control and one-hot/binary encoding flexibility!"
        ),
        "hints": [
            "Transitions: `S0`: 1→S1, 0→S0; `S1`: 1→S1, 0→S2; `S2`: 1→S3, 0→S0; `S3`: 1→S4, 0→S2; `S4`: 1→S1, 0→S2.",
            "Moore output: `assign hit_o = (state == S4);`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Check overlapping stream `1-0-1-1-0-1-1` asserts `hit_o` TWICE!"
        ],
        "starterDut": """module seq_det_1011 (
    input  logic clk,
    input  logic reset_n,
    input  logic bit_i,
    output logic hit_o
);
    typedef enum logic [2:0] {
        S0 = 3'd0, S1 = 3'd1, S2 = 3'd2, S3 = 3'd3, S4 = 3'd4
    } state_e;

    state_e state, next_state;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) state <= S0;
        else          state <= next_state;
    end

    // TODO: Implement next-state logic for overlapping "1011"
    always_comb begin
        next_state = S0;
    end

    assign hit_o = (state == S4);
endmodule
""",
        "solutionDut": """module seq_det_1011 (
    input  logic clk,
    input  logic reset_n,
    input  logic bit_i,
    output logic hit_o
);
    typedef enum logic [2:0] {
        S0 = 3'd0, S1 = 3'd1, S2 = 3'd2, S3 = 3'd3, S4 = 3'd4
    } state_e;

    state_e state, next_state;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) state <= S0;
        else          state <= next_state;
    end

    always_comb begin
        unique case (state)
            S0:      if (bit_i) next_state = S1; else next_state = S0;
            S1:      if (bit_i) next_state = S1; else next_state = S2;
            S2:      if (bit_i) next_state = S3; else next_state = S0;
            S3:      if (bit_i) next_state = S4; else next_state = S2;
            S4:      if (bit_i) next_state = S1; else next_state = S2;
            default: next_state = S0;
        endcase
    end

    assign hit_o = (state == S4);
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic clk = 0, reset_n = 0, bit_i = 0, hit_o;
    int fails = 0;

    always #5 clk = ~clk;
    seq_det_1011 dut (.clk(clk), .reset_n(reset_n), .bit_i(bit_i), .hit_o(hit_o));

    task automatic send(input logic b, input logic exp);
        @(negedge clk); bit_i = b;
        @(posedge clk); #1;
        if (hit_o !== exp) begin
            $display("FAIL t=%0t: bit=%b -> hit=%b (exp %b)", $time, b, hit_o, exp);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1;
        // Stream: 1 0 1 1 0 1 1 (overlapping hits on cycles 4 and 7!)
        send(1, 0); send(0, 0); send(1, 0); send(1, 1);
        send(0, 0); send(1, 0); send(1, 1); send(0, 0);
        if (fails == 0) $display("ALL_TESTS_PASSED: Overlapping 1011 Moore FSM verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"unique\s+case\s*\(\s*state\s*\)", "message": "Use unique case (state)"},
                {"pattern": r"S3\s*:.*S4", "message": "Transition S3 -> S4 on bit_i=1"},
                {"pattern": r"S4\s*:.*S2", "message": "Overlapping transition from S4 -> S2 on 0"},
            ],
            "forbidden": [
                {"pattern": r"always_comb\s+begin\s+next_state\s*=\s*S0\s*;\s*end", "message": "Next-state logic still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M8.2",
        "moduleId": 8,
        "code": "M8.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Fix Stuck Multi-Cycle FSMD & Inferred `next_state` Latch",
        "topModule": "fsmd_stuck_bug",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "start_i", "done_o", "busy_o", "acc_o"],
        "compareSignals": ["done_o", "busy_o", "acc_o"],
        "statement": (
            "Starter `fsmd_stuck_bug` is a 2-cycle FSMD (`S_IDLE → S_RUN → S_DONE → S_IDLE`) that doubles `din_i` (`acc_o <= din_i + din_i` in `S_RUN`). "
            "It has **two fatal FSM bugs**:\n"
            "1. Missing `default:` / missing `else` on `next_state` in `always_comb` → Verilator `LATCH` & Yosys rejects the inferred `$dlatch`!\n"
            "2. In `S_DONE`, `next_state` loops back to `S_DONE` instead of `S_IDLE`, locking the controller forever!"
        ),
        "intuition": (
            "Putting `next_state = state;` at the top of `always_comb` guarantees 0 latches AND makes idle self-loops automatic — and double-checking terminal state return (`S_DONE → S_IDLE`) prevents FSM lockup."
        ),
        "hints": [
            "Add `next_state = state;` at the top of `always_comb` AND `default: next_state = S_IDLE;`.",
            "In `S_DONE`, transition `next_state = S_IDLE;`."
        ],
        "triageNotes": [
            "Stage 1 & 5: Verify Verilator `LATCH` and Yosys latch rejection vanish after your fix."
        ],
        "starterDut": """module fsmd_stuck_bug (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       start_i,
    input  logic [7:0] din_i,
    output logic       busy_o,
    output logic       done_o,
    output logic [7:0] acc_o
);
    typedef enum logic [1:0] { S_IDLE = 2'd0, S_RUN = 2'd1, S_DONE = 2'd2 } state_e;
    state_e state, next_state;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            state <= S_IDLE;
            acc_o <= '0;
        end else begin
            state <= next_state;
            if (state == S_RUN) acc_o <= din_i + din_i;
        end
    end

    // BUG 1: Missing default/else -> infers $dlatch on next_state!
    // BUG 2: S_DONE stays stuck in S_DONE forever!
    always_comb begin
        case (state)
            S_IDLE: if (start_i) next_state = S_RUN;
            S_RUN:  next_state = S_DONE;
            S_DONE: next_state = S_DONE;
        endcase
    end

    assign busy_o = (state == S_RUN);
    assign done_o = (state == S_DONE);
endmodule
""",
        "solutionDut": """module fsmd_stuck_bug (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       start_i,
    input  logic [7:0] din_i,
    output logic       busy_o,
    output logic       done_o,
    output logic [7:0] acc_o
);
    typedef enum logic [1:0] { S_IDLE = 2'd0, S_RUN = 2'd1, S_DONE = 2'd2 } state_e;
    state_e state, next_state;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            state <= S_IDLE;
            acc_o <= '0;
        end else begin
            state <= next_state;
            if (state == S_RUN) acc_o <= din_i + din_i;
        end
    end

    always_comb begin
        next_state = state;
        unique case (state)
            S_IDLE:  if (start_i) next_state = S_RUN;
            S_RUN:   next_state = S_DONE;
            S_DONE:  next_state = S_IDLE;
            default: next_state = S_IDLE;
        endcase
    end

    assign busy_o = (state == S_RUN);
    assign done_o = (state == S_DONE);
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 0, reset_n = 0, start_i = 0, busy_o, done_o;
    logic [7:0] din_i = 8'd21, acc_o;
    int fails = 0;

    always #5 clk = ~clk;
    fsmd_stuck_bug dut (.clk(clk), .reset_n(reset_n), .start_i(start_i), .din_i(din_i), .busy_o(busy_o), .done_o(done_o), .acc_o(acc_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1;
        @(negedge clk); start_i = 1; din_i = 8'd21;
        @(posedge clk); #1; // S_RUN
        if (!busy_o || done_o) begin $display("FAIL t=%0t: expected S_RUN", $time); fails++; end
        @(negedge clk); start_i = 0;
        @(posedge clk); #1; // S_DONE, acc=42
        if (busy_o || !done_o || acc_o !== 8'd42) begin $display("FAIL t=%0t: expected S_DONE acc=42 got %0d", $time, acc_o); fails++; end
        @(posedge clk); #1; // Back to S_IDLE!
        if (busy_o || done_o) begin $display("FAIL t=%0t: FSM stuck in S_DONE!", $time); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Clean latch-free FSMD verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"S_DONE\s*:\s*next_state\s*=\s*S_IDLE", "message": "Return S_DONE -> S_IDLE"},
                {"pattern": r"default\s*:\s*next_state\s*=\s*S_IDLE", "message": "Include default branch"},
            ],
            "forbidden": [
                {"pattern": r"S_DONE\s*:\s*next_state\s*=\s*S_DONE", "message": "Remove S_DONE lockup loop"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M8.3",
        "moduleId": 8,
        "code": "M8.3",
        "kind": "design",
        "badge": "Component Drill",
        "difficulty": "Intermediate",
        "title": "4-Cycle Shift-and-Add Multiplier FSMD (`rtl/mul.sv` Architecture)",
        "topModule": "mul4_fsmd",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "en_i", "a_i", "b_i", "hold_o", "prod_o"],
        "compareSignals": ["hold_o", "prod_o"],
        "statement": (
            "Just like RS5's multi-cycle multiplier (`rtl/mul.sv`), build a **4-cycle shift-and-add 4×4→8-bit unsigned multiplier FSMD** (`mul4_fsmd`):\n"
            "* States: `M_IDLE`, `M_CALC`.\n"
            "* When `en_i == 1'b1` in `M_IDLE`: latch `mcand <= {4'd0, a_i}`, `mplier <= b_i`, `acc <= 8'd0`, `cnt <= 2'd0`, enter `M_CALC`.\n"
            "* In `M_CALC` (4 cycles: `cnt = 0, 1, 2, 3`): if `mplier[0]` add `mcand` into `acc`, shift `mcand <= mcand << 1`, `mplier <= mplier >> 1`, increment `cnt`. On `cnt == 2'd3`, return to `M_IDLE`!\n"
            "* Pipeline handshake: assert `hold_o = (state == M_IDLE && en_i) || (state == M_CALC && cnt != 2'd3)` (keeps CPU stalled until the final cycle completes!), and output `prod_o = acc`."
        ),
        "intuition": (
            "This exact `hold_o` stall handshake (`enable_i && !last_cycle`) is how `RS5/rtl/mul.sv` and `rtl/div.sv` pause the 4-stage pipeline during multi-cycle arithmetic!"
        ),
        "hints": [
            "Compute next accumulator combinationally: `acc_next = mplier[0] ? (acc + mcand) : acc;` and register `acc <= acc_next;` on every `M_CALC` cycle.",
            "When `state == M_CALC && cnt == 2'd3`, `next_state = M_IDLE;` and `hold_o` drops to `0` so the CPU captures `prod_o` cleanly!"
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Watch `hold_o` stay high for 4 cycles on `13 * 11 = 143` (`8'h8F`), then drop on the cycle `prod_o` becomes valid!"
        ],
        "starterDut": """module mul4_fsmd (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       en_i,
    input  logic [3:0] a_i,
    input  logic [3:0] b_i,
    output logic       hold_o,
    output logic [7:0] prod_o
);
    typedef enum logic { M_IDLE = 1'b0, M_CALC = 1'b1 } state_e;
    state_e     state, next_state;
    logic [7:0] mcand, acc;
    logic [3:0] mplier;
    logic [1:0] cnt;

    // TODO: Complete 4-cycle shift-and-add FSMD + hold_o handshake
    always_comb begin
        next_state = M_IDLE;
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            state  <= M_IDLE;
            mcand  <= '0;
            mplier <= '0;
            acc    <= '0;
            cnt    <= '0;
        end else begin
            state <= next_state;
        end
    end

    assign hold_o = 1'b0;
    assign prod_o = acc;
endmodule
""",
        "solutionDut": """module mul4_fsmd (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       en_i,
    input  logic [3:0] a_i,
    input  logic [3:0] b_i,
    output logic       hold_o,
    output logic [7:0] prod_o
);
    typedef enum logic { M_IDLE = 1'b0, M_CALC = 1'b1 } state_e;
    state_e     state, next_state;
    logic [7:0] mcand, acc, acc_next;
    logic [3:0] mplier;
    logic [1:0] cnt;

    assign acc_next = mplier[0] ? (acc + mcand) : acc;

    always_comb begin
        next_state = state;
        unique case (state)
            M_IDLE: if (en_i)        next_state = M_CALC;
            M_CALC: if (cnt == 2'd3) next_state = M_IDLE;
            default:                 next_state = M_IDLE;
        endcase
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            state  <= M_IDLE;
            mcand  <= '0;
            mplier <= '0;
            acc    <= '0;
            cnt    <= '0;
        end else begin
            state <= next_state;
            if (state == M_IDLE && en_i) begin
                mcand  <= {4'd0, a_i};
                mplier <= b_i;
                acc    <= '0;
                cnt    <= 2'd0;
            end else if (state == M_CALC) begin
                acc    <= acc_next;
                mcand  <= {mcand[6:0], 1'b0};
                mplier <= {1'b0, mplier[3:1]};
                cnt    <= cnt + 2'd1;
            end
        end
    end

    assign hold_o = (state == M_IDLE && en_i) || (state == M_CALC);
    assign prod_o = acc;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 0, reset_n = 0, en_i = 0, hold_o;
    logic [3:0] a_i = 0, b_i = 0;
    logic [7:0] prod_o;
    int fails = 0;

    always #5 clk = ~clk;
    mul4_fsmd dut (.clk(clk), .reset_n(reset_n), .en_i(en_i), .a_i(a_i), .b_i(b_i), .hold_o(hold_o), .prod_o(prod_o));

    task automatic run_mul(input logic [3:0] a, input logic [3:0] b, input logic [7:0] exp);
        @(negedge clk); en_i = 1; a_i = a; b_i = b; #1;
        if (!hold_o) begin $display("FAIL t=%0t: hold_o should assert on start", $time); fails++; end
        @(posedge clk); #1; // Enter M_CALC
        @(negedge clk); en_i = 0;
        repeat (4) @(posedge clk);
        #1;
        if (hold_o !== 1'b0 || prod_o !== exp) begin
            $display("FAIL t=%0t: %0d*%0d -> prod=%0d hold=%b (exp %0d 0)", $time, a, b, prod_o, hold_o, exp);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1;
        run_mul(4'd13, 4'd11, 8'd143);
        run_mul(4'd15, 4'd15, 8'd225);
        run_mul(4'd7,  4'd0,  8'd0);
        if (fails == 0) $display("ALL_TESTS_PASSED: 4-cycle multiplier FSMD verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"M_CALC", "message": "Implement M_CALC state"},
                {"pattern": r"cnt\s*==\s*2'd3", "message": "Complete 4 iterations (cnt == 2'd3)"},
                {"pattern": r"hold_o\s*=\s*\(\s*state\s*==\s*M_IDLE", "message": "Assert hold_o while busy"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+hold_o\s*=\s*1'b0\s*;", "message": "hold_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M8.4",
        "moduleId": 8,
        "code": "M8.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "RS5 Tutorial 3 Peripheral 3-State FSM (`periph.sv`, `RS5_3.pdf`)",
        "topModule": "rs5_periph_fsm",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "start_i", "iack_i", "irq_o", "result_o"],
        "compareSignals": ["irq_o", "result_o"],
        "statement": (
            "Implement the exact 3-state peripheral FSMD from **`RS5_3.pdf` Slides 12 & 15 (`periph.sv`)**:\n"
            "* States: `S_IDLE`, `S_SUM`, `S_INT` (`typedef enum logic [1:0]`).\n"
            "* Transitions: `S_IDLE`: `start_i ? S_SUM : S_IDLE` → `S_SUM`: unconditionally `S_INT` → `S_INT`: `iack_i ? S_IDLE : S_INT`.\n"
            "* Datapath: On `posedge clk`, when `current_state == S_SUM`, compute `result_o <= op_a_i + op_b_i`.\n"
            "* Interrupt output (registered, Slide 12): `irq_o <= (current_state == S_INT);` (0 on `!reset_n`)."
        ),
        "intuition": (
            "Look how clean `RS5_3.pdf`'s peripheral handshake is: software writes operands and sets `start`, hardware enters `S_SUM` to compute, enters `S_INT` to raise `irq` to the PLIC, and waits in `S_INT` until the PLIC sends `iack`!"
        ),
        "hints": [
            "Use two `always_ff` blocks (or one cleanly organized `always_ff`) with async active-low `reset_n` for `current_state`, `result_o`, and `irq_o`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Verify `irq_o` stays high until `iack_i` arrives, then drops cleanly on the following clock edge."
        ],
        "starterDut": """module rs5_periph_fsm (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        start_i,
    input  logic        iack_i,
    input  logic [31:0] op_a_i,
    input  logic [31:0] op_b_i,
    output logic        irq_o,
    output logic [31:0] result_o
);
    typedef enum logic [1:0] { S_IDLE = 2'd0, S_SUM = 2'd1, S_INT = 2'd2 } state_e;
    state_e current_state, next_state;

    // TODO: Implement S_IDLE -> S_SUM -> S_INT -> S_IDLE FSM, result_o <= op_a_i + op_b_i, and registered irq_o
    always_comb begin
        next_state = S_IDLE;
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            current_state <= S_IDLE;
            result_o      <= '0;
            irq_o         <= 1'b0;
        end else begin
            current_state <= next_state;
        end
    end
endmodule
""",
        "solutionDut": """module rs5_periph_fsm (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        start_i,
    input  logic        iack_i,
    input  logic [31:0] op_a_i,
    input  logic [31:0] op_b_i,
    output logic        irq_o,
    output logic [31:0] result_o
);
    typedef enum logic [1:0] { S_IDLE = 2'd0, S_SUM = 2'd1, S_INT = 2'd2 } state_e;
    state_e current_state, next_state;

    always_comb begin
        next_state = current_state;
        unique case (current_state)
            S_IDLE:  if (start_i) next_state = S_SUM;
            S_SUM:   next_state = S_INT;
            S_INT:   if (iack_i)  next_state = S_IDLE;
            default: next_state = S_IDLE;
        endcase
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            current_state <= S_IDLE;
            result_o      <= '0;
            irq_o         <= 1'b0;
        end else begin
            current_state <= next_state;
            if (current_state == S_SUM) result_o <= op_a_i + op_b_i;
            irq_o <= (current_state == S_INT);
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, start_i = 0, iack_i = 0, irq_o;
    logic [31:0] op_a_i = 32'd100, op_b_i = 32'd234, result_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_periph_fsm dut (.clk(clk), .reset_n(reset_n), .start_i(start_i), .iack_i(iack_i), .op_a_i(op_a_i), .op_b_i(op_b_i), .irq_o(irq_o), .result_o(result_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #12 reset_n = 1;
        @(negedge clk); start_i = 1;
        @(posedge clk); #1; // Enters S_SUM
        @(negedge clk); start_i = 0;
        @(posedge clk); #1; // Executes S_SUM -> result_o=334, enters S_INT
        if (result_o !== 32'd334) begin $display("FAIL t=%0t: result=%0d (exp 334)", $time, result_o); fails++; end
        @(posedge clk); #1; // irq_o rises while in S_INT
        if (irq_o !== 1'b1) begin $display("FAIL t=%0t: expected irq_o=1", $time); fails++; end
        @(negedge clk); iack_i = 1;
        @(posedge clk); #1; // Exits S_INT -> S_IDLE
        @(negedge clk); iack_i = 0;
        @(posedge clk); #1; // irq_o drops to 0
        if (irq_o !== 1'b0) begin $display("FAIL t=%0t: expected irq_o=0 after iack", $time); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 periph.sv 3-state FSM verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"S_IDLE\s*:.*S_SUM", "message": "Transition S_IDLE -> S_SUM on start_i"},
                {"pattern": r"S_INT\s*:.*S_IDLE", "message": "Transition S_INT -> S_IDLE on iack_i"},
                {"pattern": r"result_o\s*<=\s*op_a_i\s*\+\s*op_b_i", "message": "Compute result_o in S_SUM"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]


# =============================================================================
# PART II MODULES (M5 – M8) — Theory + RS5 Twins + Verified Videos
# =============================================================================

PART2_MODULES: List[Dict[str, Any]] = [
    {
        "id": 5,
        "part": 2,
        "code": "PART II · M5",
        "pillar": "Language Pillar",
        "status": "ready",
        "title": "Stratified Event Scheduler: Blocking (`=`) vs. Nonblocking (`<=`)",
        "subtitle": "Mastering IEEE 1800 Active vs. NBA scheduling regions (V1 Event-Scheduler Stepper), Cummings' 8 Golden Rules & RS5 1-cycle registered chip-select alignment.",
        "sources": "Cummings SNUG 2000 & 2006 · Sutherland Ch. 1 & 6 · RS5_3.pdf Slide 8",
        "visualizerId": "v1-scheduler",
        "exercises": [e["id"] for e in M5_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch4 - Part 6: SystemVerilog Assignments",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "KO6kF3Mkm0s",
                "url": "https://www.youtube.com/watch?v=KO6kF3Mkm0s",
                "whyWatch": "Walks directly through blocking (`=`) vs. nonblocking (`<=`) shift-register behavior and how synthesis maps each.",
            },
            {
                "title": "Verilog Tutorial 6 -- Blocking and Nonblocking Assignments",
                "author": "EDA Playground",
                "duration": "Walkthrough",
                "youtubeId": "kwgvU2MIq1I",
                "url": "https://www.youtube.com/watch?v=kwgvU2MIq1I",
                "whyWatch": "Visualizes exact simulation event-queue differences between `=` and `<=` on sequential circuits.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "5.1 · Cummings SNUG 2000 (Coding Styles That Kill!)",
                "title": "Inside the IEEE 1800 Stratified Event Queue: Active vs. NBA Regions",
                "body": (
                    "Every time step in SystemVerilog runs through ordered **event regions**:\n"
                    "1. **Active Region:** Evaluates continuous `assign`, blocking assignments (`=`), AND the **right-hand side (RHS)** of nonblocking assignments (`<=`).\n"
                    "2. **Inactive Region (`#0`):** Legacy zero-delay updates (avoid in RTL).\n"
                    "3. **NBA (Nonblocking Assignment) Region:** Commits the **left-hand side (LHS)** of all scheduled `<=` updates simultaneously!\n\n"
                    "**Why `=` Breaks Sequential Pipelines:** In `q1 = din; q2 = q1;`, `q1` changes *immediately* in the Active region, so `q2` reads the *new* `din` — collapsing two registers into one wire! "
                    "With `<=`, both RHS values (`din` and old `q1`) are sampled in Active, then both registers update together in NBA — modeling real parallel flip-flops!"
                ),
                "highlights": [
                    "Step through both queues interactively in **V1 — Stratified Event-Scheduler Stepper** right below!",
                    "Rule #1: Sequential `always_ff` → ALWAYS `<=`.",
                    "Rule #3: Combinational `always_comb` → ALWAYS `=`."
                ],
                "vhdlBridge": (
                    "In *Free Range VHDL*, `signal <=` inside `rising_edge(clk)` always behaved like SV's NBA `<=`, while `variable :=` behaved like SV's blocking `=`. In SV, both operators work on `logic` — never mix them in one block!"
                ),
            },
            {
                "tag": "5.2 · Synchronous Timing Alignment",
                "title": "Why Synchronous Bus Reads Need Registered Select Signals (`_r`)",
                "body": (
                    "When a CPU issues a memory read in cycle `T`, synchronous memories and peripherals return `data_o` on the clock edge entering cycle `T+1`. "
                    "By cycle `T+1`, the CPU is ALREADY driving a new address on `mem_address`! Therefore, the top-level read-data multiplexer MUST switch on **1-cycle registered chip-selects** (`enable_*_r <= enable_*`)."
                ),
                "rs5Twin": {
                    "file": "RS5/sim/testbench.sv:135–148 & RS5_3.pdf Slide 8",
                    "title": "In Real RS5 → Registered `enable_*_r` Read-Mux Alignment",
                    "code": (
                        "always_ff @(posedge clk) begin\n"
                        "    enable_tb_r     <= enable_tb;\n"
                        "    enable_rtc_r    <= enable_rtc;\n"
                        "    enable_plic_r   <= enable_plic;\n"
                        "    enable_periph_r <= enable_periph;\n"
                        "end\n"
                        "always_comb begin\n"
                        "    if (enable_periph_r) mem_data_read = data_periph;\n"
                        "    else                 mem_data_read = data_ram;\n"
                        "end"
                    ),
                    "note": "Exact Cummings textbook separation: `always_ff` with `<=` aligns the select, `always_comb` with `=` muxes the data!",
                },
            },
        ],
    },
    {
        "id": 6,
        "part": 2,
        "code": "PART II · M6",
        "pillar": "Component Pillar",
        "status": "ready",
        "title": "Flip-Flops, Registers, Shift Registers, Edge Detectors & Clocked TBs",
        "subtitle": "Building canonical sequential elements (`always_ff`, async active-low `reset_n`, SIPO/parallel shift registers, 2-FF synchronizers & edge detectors) mapped to RS5.",
        "sources": "Sutherland Ch. 8 · Cummings Reset Papers · Harris & Harris Ch. 4.4 · RS5 Peripherals.sv",
        "visualizerId": None,
        "exercises": [e["id"] for e in M6_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch4 - Part 4: Sequential Logic in SystemVerilog",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "9bgTIwAdj70",
                "url": "https://www.youtube.com/watch?v=9bgTIwAdj70",
                "whyWatch": "Demonstrates canonical D flip-flops, async vs. sync resets, and enabled registers using `always_ff`.",
            },
            {
                "title": "Nandland Go Board Project 3 - The Flip-Flop (AKA Register)",
                "author": "Nandland",
                "duration": "Practical Demo",
                "youtubeId": "_7K-ty3Mffg",
                "url": "https://www.youtube.com/watch?v=_7K-ty3Mffg",
                "whyWatch": "Hands-on walkthrough of flip-flops and rising-edge button detection on real FPGA hardware.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "6.1 · Canonical Components: Flip-Flops, Resets & Shift Registers",
                "title": "Async Active-Low `reset_n`, Clock Enables & Race-Free Clocked Testbenches",
                "body": (
                    "• **RS5 Reset Standard:** RS5 uses asynchronous active-low reset (`always_ff @(posedge clk or negedge reset_n) if (!reset_n) ...`). Every control/valid register MUST be reset to avoid `X` propagation in 4-state simulation!\n"
                    "• **Shift Registers:** Shift-left `{sh[W-2:0], sin}` and shift-right `{sin, sh[W-1:1]}` are 1-line concatenations inside `always_ff`.\n"
                    "• **Race-Free Clocked Testbenches:** Generate clocks via `always #5 clk = ~clk;`, drive DUT inputs on **`@(negedge clk)`** (half a cycle away from setup/hold!), and check outputs right after **`@(posedge clk); #1;`**."
                ),
                "rs5Twin": {
                    "file": "RS5/proto/common/rtl/Peripherals.sv:94–110",
                    "title": "In Real RS5 → Button Edge Detector & Pipeline Stage Registers",
                    "code": (
                        "always_ff @(posedge clk or negedge reset_n) begin\n"
                        "    if (!reset_n) BTND_debounced_r <= 1'b0;\n"
                        "    else          BTND_debounced_r <= BTND_debounced;\n"
                        "end\n"
                        "assign button_detected = BTND_debounced && !BTND_debounced_r;"
                    ),
                    "note": "RS5's FPGA peripheral top uses this exact 1-cycle rising-edge detector to trigger a clean single-shot button interrupt!",
                },
            },
            {
                "tag": "6.2 · Pipeline Stage Registers",
                "title": "Anatomy of a RISC-V Stage Register (`Reset` > `Flush` > `Enable` > `Hold`)",
                "body": (
                    "Between every two pipeline stages (`IF → ID → XU → WB`), a stage register supports four mutually exclusive behaviors: "
                    "(1) **Async Reset** clears `valid=0` and loads `NOP` (`32'h0000_0013`), (2) **Flush** squashes wrong-path instructions after a taken branch, "
                    "(3) **Enable** advances the instruction forward, and (4) **Stall (`!enable`)** freezes the stage cleanly without losing state."
                ),
            },
        ],
    },
    {
        "id": 7,
        "part": 2,
        "code": "PART II · M7",
        "pillar": "Component Pillar",
        "status": "ready",
        "title": "Counters, Timers, Register Files & Synchronous RAMs",
        "subtitle": "Building modulo up/down counters, compare-match timers, dual-read register files & byte-enabled synchronous RAMs — mapped directly to `rtc.sv`, `regbank.sv` & `RAM_mem.sv`.",
        "sources": "Harris & Harris Ch. 5.4–5.5 · Pong P. Chu · RS5 rtc.sv, regbank.sv & RAM_mem.sv",
        "visualizerId": None,
        "exercises": [e["id"] for e in M7_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch5 - Part 12: Counters & Shift Registers",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "okczOaycfqk",
                "url": "https://www.youtube.com/watch?v=okczOaycfqk",
                "whyWatch": "Covers canonical binary counters, modulo wraparound, and shift-register hardware architectures.",
            },
            {
                "title": "DDCA Ch5 - Part 13: Memory Introduction",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "x2NfNfMbIJE",
                "url": "https://www.youtube.com/watch?v=x2NfNfMbIJE",
                "whyWatch": "Explains multi-port register files vs. single/dual-port memory arrays and address decoding.",
            },
            {
                "title": "DDCA Ch5 - Part 14: RAM",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "CqZW44iWwYk",
                "url": "https://www.youtube.com/watch?v=CqZW44iWwYk",
                "whyWatch": "Deep dive into SRAM/BRAM read/write timing and why FPGA RAMs use synchronous registered reads.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "7.1 · Canonical Components: Counters & RISC-V Timers",
                "title": "Modulo Counters, Terminal Count & Free-Running `mtime` Timers",
                "body": (
                    "• **Modulo-`N` Counter:** Counts `0 .. N-1` (watch out for the classic off-by-one bug wrapping at `N` instead of `N-1`!), asserting a 1-cycle combinational terminal-count `tc_o` on the wrap boundary.\n"
                    "• **RISC-V Machine Timer (`mtime` / `mtimecmp`):** A free-running counter compared continuously against a memory-mapped threshold (`tip_o = mtime >= mtimecmp`) to fire periodic OS timer interrupts."
                ),
                "rs5Twin": {
                    "file": "RS5/rtl/rtc.sv",
                    "title": "In Real RS5 → 64-Bit Real-Time Clock Counter & Compare Match",
                    "code": (
                        "always_ff @(posedge clk or negedge reset_n) begin\n"
                        "    if (!reset_n) mtime <= '0;\n"
                        "    else          mtime <= mtime + 64'd1;\n"
                        "end\n"
                        "assign irq_o = (mtime >= mtimecmp);"
                    ),
                    "note": "Your M7.1 timer is the exact architecture of `RS5/rtl/rtc.sv`!",
                },
            },
            {
                "tag": "7.2 · Canonical Components: Unpacked Arrays, Register Files & Sync RAMs",
                "title": "Unpacked Memory Arrays (`logic [31:0] mem [0:31]`): Regfile vs. BRAM",
                "body": (
                    "SystemVerilog distinguishes **packed dimensions** (left of name: bit-width of each word `[31:0]`) from **unpacked dimensions** (right of name: number of entries `[0:31]`):\n"
                    "• **Register File (`regbank.sv`):** Small (32 words), async-resettable via `for (int i = 0; i < 32; i++)`, **combinational** dual reads (`assign data1 = regfile[rs1]`), and a hardwired `x0 == 0` write guard (`enable && rd != 5'd0`).\n"
                    "• **Synchronous BRAM (`RAM_mem.sv`):** Large (kilobytes+), NO async reset, **synchronous registered read** (`rdata <= mem[addr]`), and per-byte write strobes (`if (we[b]) mem[addr][8*b +: 8] <= wdata[8*b +: 8]`)."
                ),
                "rs5Twin": {
                    "file": "RS5/rtl/regbank.sv:41–62",
                    "title": "In Real RS5 → Complete 32×32 Register Bank",
                    "code": (
                        "logic [31:0] regfile [31:0];\n"
                        "assign data1_o = regfile[rs1], data2_o = regfile[rs2];\n"
                        "always_ff @(posedge clk or negedge reset_n) begin\n"
                        "    if (!reset_n) for (int i = 0; i < 32; i++) regfile[i] <= '0;\n"
                        "    else if (enable == 1'b1 && rd != '0) regfile[rd] <= data_i;\n"
                        "end"
                    ),
                    "note": "Literally 15 lines of clean SystemVerilog — you build this exact block in M7.4!",
                },
            },
        ],
    },
    {
        "id": 8,
        "part": 2,
        "code": "PART II · M8",
        "pillar": "Component Pillar",
        "status": "ready",
        "title": "Finite State Machines (Moore/Mealy) & Datapath Controllers (FSMD)",
        "subtitle": "Designing glitch-free Moore/Mealy FSMs with `typedef enum`, Cummings' 2-/3-always styles, and multi-cycle FSMD controllers mapped directly to `mul.sv` & `periph.sv`.",
        "sources": "Cummings SV FSM Papers · Sutherland Ch. 9 · Pong P. Chu FSMD · RS5 mul.sv & RS5_3.pdf",
        "visualizerId": None,
        "exercises": [e["id"] for e in M8_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch4 - Part 7: FSMs",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "GLJ9tkHClH4",
                "url": "https://www.youtube.com/watch?v=GLJ9tkHClH4",
                "whyWatch": "Textbook SystemVerilog walkthrough of Moore and Mealy FSMs using `typedef enum`, `always_ff`, and `always_comb`.",
            },
            {
                "title": "Live FPGA Coding - State Machine in Verilog - Use a Keypad to unlock a safe",
                "author": "Nandland",
                "duration": "Practical Demo",
                "youtubeId": "fnPB4bBUZx8",
                "url": "https://www.youtube.com/watch?v=fnPB4bBUZx8",
                "whyWatch": "Real-world live FSM coding showing state diagrams translated cleanly into synthesizable HDL.",
            },
            {
                "title": "DDCA Ch5 - Part 8: Shifters, Multipliers, & Dividers",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "9vK08yitnSo",
                "url": "https://www.youtube.com/watch?v=9vK08yitnSo",
                "whyWatch": "Explains the hardware datapaths behind multi-cycle shift-and-add multipliers and dividers like RS5's `mul.sv` and `div.sv`.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "8.1 · Canonical Component: Moore & Mealy FSMs",
                "title": "Cummings' 2-Always & 3-Always FSM Styles With `typedef enum`",
                "body": (
                    "• **Typed Enum States:** `typedef enum logic [1:0] { S_IDLE, S_RUN, S_DONE } state_e;` gives readable state names in simulators/waveforms and lets you pick binary or explicit one-hot (`5'b00001`, `5'b00010`...) encoding.\n"
                    "• **2-Always Style:** Block 1 (`always_ff`) registers `state <= next_state`; Block 2 (`always_comb`) computes `next_state` (with top-of-block `next_state = state;` + `default: S_IDLE;` so latches are impossible!).\n"
                    "• **3-Always Style (Registered Outputs):** Adds a registered output `always_ff` (like `irq <= (current_state == S_INT);` in `RS5_3.pdf` Slide 12!) to eliminate combinational glitches."
                ),
                "rs5Twin": {
                    "file": "RS5/rtl/mul.sv:26–61 & RS5_3.pdf Slide 12",
                    "title": "In Real RS5 → One-Hot 5-State Multiplier & 3-State `periph.sv` FSM",
                    "code": (
                        "// rtl/mul.sv — one-hot 5-state FSM + pipeline stall handshake:\n"
                        "typedef enum logic [4:0] {\n"
                        "    IDLE = 5'b00001, ALBL = 5'b00010, ALBH = 5'b00100,\n"
                        "    AHBL = 5'b01000, AHBH = 5'b10000\n"
                        "} mul_states_e;\n"
                        "assign hold_o = enable_i && !last_cycle;"
                    ),
                    "note": "Both `rtl/mul.sv` (multi-cycle ALU) and `periph.sv` (MMIO accelerator) use this exact clean FSMD pattern!",
                },
            },
            {
                "tag": "8.2 · FSMD Architecture (Control + Datapath)",
                "title": "Partitioning Control FSM From Datapath Registers (`hold` / `irq` / `iack`)",
                "body": (
                    "An **FSMD (FSM with Datapath)** keeps control transitions cleanly separated from arithmetic registers (`acc`, `mcand`, `result`): "
                    "the FSM sequences states (`IDLE → CALC → DONE/INT`), while the datapath executes one register-transfer operation per state and handshakes with the CPU via `hold_o` (for pipeline units) or `start`/`irq`/`iack` (for memory-mapped accelerators)."
                ),
            },
        ],
    },
]

ALL_PART2_EXERCISES: List[Dict[str, Any]] = M5_EXERCISES + M6_EXERCISES + M7_EXERCISES + M8_EXERCISES


def _hydrate_baked_vcds() -> None:
    import json
    import os
    vcd_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "part2_vcds.json")
    if not os.path.isfile(vcd_path):
        return
    try:
        with open(vcd_path, "r", encoding="utf-8") as f:
            baked = json.load(f)
        for ex in ALL_PART2_EXERCISES:
            entry = baked.get(ex["id"])
            if entry:
                if entry.get("goldenVcd"):
                    ex["goldenVcd"] = entry["goldenVcd"]
                if entry.get("starterVcd"):
                    ex["starterVcd"] = entry["starterVcd"]
    except Exception:
        pass


_hydrate_baked_vcds()
