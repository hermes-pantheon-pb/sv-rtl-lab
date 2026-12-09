#!/usr/bin/env python3
"""
Part V Curriculum Data (ROADMAP v2.0) — Modules 14–16 (12 Full RS5 Capstones)
RS5 4-Stage Pipeline & 6-Event Waveforms, Capstone I (NOR & ADD8S from RS5_2.pdf),
and Capstone II (periph.sv -> periph2.sv Signed Dot-Product Accelerator from RS5_3.pdf).
"""

from __future__ import annotations

from typing import Any, Dict, List

# =============================================================================
# MODULE 14 EXERCISES (M14.1 – M14.4) — RS5 Pipeline & 6-Event Waveform Triage
# =============================================================================

M14_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M14.1",
        "moduleId": 14,
        "code": "M14.1",
        "kind": "rs5",
        "badge": "RS5 Pipeline",
        "difficulty": "Intermediate",
        "title": "RS5 Hazard Detection & Forwarding Mux Unit (`rtl/decode.sv`)",
        "topModule": "rs5_hazard_fwd",
        "editTarget": "dut",
        "waveformSignals": ["rs1_i", "ex_rd_i", "ex_we_i", "ex_is_load_i", "wb_rd_i", "wb_we_i", "stall_o", "op1_fwd_o"],
        "compareSignals": ["stall_o", "op1_fwd_o"],
        "statement": (
            "Implement RS5's operand forwarding and load-use hazard detector (`rtl/decode.sv` & `RS5_1.pdf` Slide 21):\n"
            "1. **Load-Use Hazard (`stall_o`):** Assert `1'b1` when `ex_is_load_i && (ex_rd_i != 5'd0) && ((ex_rd_i == rs1_i) || (ex_rd_i == rs2_i))` (data from D-MEM won't arrive until next cycle — insert 1 bubble!).\n"
            "2. **Operand-1 Forwarding (`op1_fwd_o`):** Priority **EX > WB > Regfile**:\n"
            "   * If `ex_we_i && !ex_is_load_i && (ex_rd_i != 5'd0) && (ex_rd_i == rs1_i)` → `ex_res_i`\n"
            "   * Else if `wb_we_i && (wb_rd_i != 5'd0) && (wb_rd_i == rs1_i)` → `wb_res_i`\n"
            "   * Else → `reg1_i`."
        ),
        "intuition": (
            "Notice the two essential guards: NEVER forward `x0` (`rd != 5'd0`), and ALWAYS give the younger `EX` stage priority over `WB` when both write the same register!"
        ),
        "hints": [
            "Compute `stall_o = ex_is_load_i && (ex_rd_i != 5'd0) && ((ex_rd_i == rs1_i) || (ex_rd_i == rs2_i));`.",
            "Use `always_comb` with priority `if` (`EX`) / `else if` (`WB`) / `else` (`reg1_i`) for `op1_fwd_o`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Verify `x0` never triggers a stall or forward, and `EX` beats `WB` when both target `x5`."
        ],
        "starterDut": """module rs5_hazard_fwd (
    input  logic [ 4:0] rs1_i,
    input  logic [ 4:0] rs2_i,
    input  logic [ 4:0] ex_rd_i,
    input  logic        ex_we_i,
    input  logic        ex_is_load_i,
    input  logic [31:0] ex_res_i,
    input  logic [ 4:0] wb_rd_i,
    input  logic        wb_we_i,
    input  logic [31:0] wb_res_i,
    input  logic [31:0] reg1_i,
    output logic        stall_o,
    output logic [31:0] op1_fwd_o
);
    // TODO: Implement load-use stall_o and EX > WB > regfile forwarding for op1_fwd_o
    assign stall_o   = 1'b0;
    assign op1_fwd_o = reg1_i;
endmodule
""",
        "solutionDut": """module rs5_hazard_fwd (
    input  logic [ 4:0] rs1_i,
    input  logic [ 4:0] rs2_i,
    input  logic [ 4:0] ex_rd_i,
    input  logic        ex_we_i,
    input  logic        ex_is_load_i,
    input  logic [31:0] ex_res_i,
    input  logic [ 4:0] wb_rd_i,
    input  logic        wb_we_i,
    input  logic [31:0] wb_res_i,
    input  logic [31:0] reg1_i,
    output logic        stall_o,
    output logic [31:0] op1_fwd_o
);
    assign stall_o = ex_is_load_i && (ex_rd_i != 5'd0) && ((ex_rd_i == rs1_i) || (ex_rd_i == rs2_i));

    always_comb begin
        if (ex_we_i && !ex_is_load_i && (ex_rd_i != 5'd0) && (ex_rd_i == rs1_i))
            op1_fwd_o = ex_res_i;
        else if (wb_we_i && (wb_rd_i != 5'd0) && (wb_rd_i == rs1_i))
            op1_fwd_o = wb_res_i;
        else
            op1_fwd_o = reg1_i;
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [ 4:0] rs1_i, rs2_i, ex_rd_i, wb_rd_i;
    logic        ex_we_i, ex_is_load_i, wb_we_i, stall_o;
    logic [31:0] ex_res_i = 32'hEEEE_1111, wb_res_i = 32'hBBBB_2222, reg1_i = 32'h1111_0000, op1_fwd_o;
    int fails = 0;

    rs5_hazard_fwd dut (
        .rs1_i(rs1_i), .rs2_i(rs2_i), .ex_rd_i(ex_rd_i), .ex_we_i(ex_we_i), .ex_is_load_i(ex_is_load_i),
        .ex_res_i(ex_res_i), .wb_rd_i(wb_rd_i), .wb_we_i(wb_we_i), .wb_res_i(wb_res_i),
        .reg1_i(reg1_i), .stall_o(stall_o), .op1_fwd_o(op1_fwd_o)
    );

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        // 1. Both EX & WB write x5 -> EX wins!
        rs1_i = 5'd5; rs2_i = 5'd2; ex_rd_i = 5'd5; ex_we_i = 1; ex_is_load_i = 0; wb_rd_i = 5'd5; wb_we_i = 1; #10;
        if (stall_o !== 1'b0 || op1_fwd_o !== 32'hEEEE_1111) begin $display("FAIL t=%0t: EX fwd", $time); fails++; end
        // 2. Only WB writes x5 -> WB forwards
        ex_rd_i = 5'd7; #10;
        if (stall_o !== 1'b0 || op1_fwd_o !== 32'hBBBB_2222) begin $display("FAIL t=%0t: WB fwd", $time); fails++; end
        // 3. Load-use hazard on rs2 -> stall_o=1!
        ex_rd_i = 5'd2; ex_is_load_i = 1; #10;
        if (stall_o !== 1'b1) begin $display("FAIL t=%0t: load-use stall", $time); fails++; end
        // 4. x0 never stalls or forwards!
        rs1_i = 5'd0; rs2_i = 5'd0; ex_rd_i = 5'd0; wb_rd_i = 5'd0; #10;
        if (stall_o !== 1'b0 || op1_fwd_o !== 32'h1111_0000) begin $display("FAIL t=%0t: x0 guard", $time); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 hazard & forwarding unit verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"ex_is_load_i", "message": "Detect load-use hazard on ex_is_load_i"},
                {"pattern": r"ex_rd_i\s*!=\s*(5'd0|'0)", "message": "Guard x0 on EX stage"},
                {"pattern": r"wb_rd_i\s*!=\s*(5'd0|'0)", "message": "Guard x0 on WB stage"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+stall_o\s*=\s*1'b0\s*;", "message": "stall_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M14.2",
        "moduleId": 14,
        "code": "M14.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Debug Broken RS5 SoC Address Overlap & Missing `iack` Routing",
        "topModule": "rs5_soc_irq_bug",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "mem_op_en_i", "addr_hi_i", "irq_in_i", "plic_iack_i", "en_plic_o", "en_periph_o", "irq_latched_o"],
        "compareSignals": ["en_plic_o", "en_periph_o", "irq_latched_o"],
        "statement": (
            "Starter `rs5_soc_irq_bug` has **two SoC integration bugs** common during `RS5_3.pdf` lab bring-up:\n"
            "1. `en_plic_o` wrongly checks `addr_hi_i >= 4'h4` instead of `== 4'h4`, colliding with `en_periph_o` (`>= 4'h9`)!\n"
            "2. `irq_latched_o` sets on `irq_in_i` but NEVER clears on `plic_iack_i`, causing an infinite interrupt storm!"
        ),
        "intuition": (
            "In real SoC integration, address overlaps cause bus contention and missing `iack` routing freezes the CPU inside its trap handler forever!"
        ),
        "hints": [
            "Change `addr_hi_i >= 4'h4` to `addr_hi_i == 4'h4`.",
            "In `always_ff`, clear `irq_latched_o <= 1'b0;` when `plic_iack_i` is asserted."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Verify `addr_hi_i = 4'h9` asserts ONLY `en_periph_o`, and `plic_iack_i = 1` clears `irq_latched_o`."
        ],
        "starterDut": """module rs5_soc_irq_bug (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       mem_op_en_i,
    input  logic [3:0] addr_hi_i,
    input  logic       irq_in_i,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic       plic_iack_i,
    /* verilator lint_on UNUSEDSIGNAL */
    output logic       en_plic_o,
    output logic       en_periph_o,
    output logic       irq_latched_o
);
    // BUG 1: >= 4'h4 overlaps with 4'h9 peripheral region!
    assign en_plic_o   = mem_op_en_i && (addr_hi_i >= 4'h4);
    assign en_periph_o = mem_op_en_i && (addr_hi_i >= 4'h9);

    // BUG 2: Never clears on plic_iack_i!
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n)     irq_latched_o <= 1'b0;
        else if (irq_in_i) irq_latched_o <= 1'b1;
    end
endmodule
""",
        "solutionDut": """module rs5_soc_irq_bug (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       mem_op_en_i,
    input  logic [3:0] addr_hi_i,
    input  logic       irq_in_i,
    input  logic       plic_iack_i,
    output logic       en_plic_o,
    output logic       en_periph_o,
    output logic       irq_latched_o
);
    assign en_plic_o   = mem_op_en_i && (addr_hi_i == 4'h4);
    assign en_periph_o = mem_op_en_i && (addr_hi_i >= 4'h9);

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n)         irq_latched_o <= 1'b0;
        else if (plic_iack_i) irq_latched_o <= 1'b0;
        else if (irq_in_i)    irq_latched_o <= 1'b1;
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 0, reset_n = 0, mem_op_en_i = 0, irq_in_i = 0, plic_iack_i = 0;
    logic [3:0] addr_hi_i = 0;
    logic       en_plic_o, en_periph_o, irq_latched_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_soc_irq_bug dut (.clk(clk), .reset_n(reset_n), .mem_op_en_i(mem_op_en_i), .addr_hi_i(addr_hi_i), .irq_in_i(irq_in_i), .plic_iack_i(plic_iack_i), .en_plic_o(en_plic_o), .en_periph_o(en_periph_o), .irq_latched_o(irq_latched_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        mem_op_en_i = 1; addr_hi_i = 4'h9; irq_in_i = 1;
        @(posedge clk); #1;
        if (en_plic_o !== 1'b0 || en_periph_o !== 1'b1 || irq_latched_o !== 1'b1) begin
            $display("FAIL t=%0t: plic=%b periph=%b irq=%b", $time, en_plic_o, en_periph_o, irq_latched_o); fails++;
        end
        @(negedge clk); irq_in_i = 0; plic_iack_i = 1; addr_hi_i = 4'h4;
        @(posedge clk); #1;
        if (en_plic_o !== 1'b1 || en_periph_o !== 1'b0 || irq_latched_o !== 1'b0) begin
            $display("FAIL t=%0t: after iack plic=%b periph=%b irq=%b", $time, en_plic_o, en_periph_o, irq_latched_o); fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: SoC decode overlap & PLIC iack bug fixed.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"addr_hi_i\s*==\s*4'h4", "message": "Decode PLIC strictly on == 4'h4"},
                {"pattern": r"if\s*\(\s*plic_iack_i\s*\)", "message": "Clear irq_latched_o on plic_iack_i"},
            ],
            "forbidden": [
                {"pattern": r"addr_hi_i\s*>=\s*4'h4", "message": "Remove overlapping >= 4'h4"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M14.3",
        "moduleId": 14,
        "code": "M14.3",
        "kind": "design",
        "badge": "Protocol Monitor",
        "difficulty": "Intermediate",
        "title": "6-Event RS5 Interrupt Transaction Monitor (`RS5_3.pdf` Slides 28–33)",
        "topModule": "rs5_6event_mon",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "start_i", "irq_i", "iack_i", "inflight_o", "completed_cnt_o"],
        "compareSignals": ["inflight_o", "completed_cnt_o"],
        "statement": (
            "Build a hardware protocol monitor tracking the **`RS5_3.pdf` Slides 28–33 6-event peripheral handshake**:\n"
            "* `inflight_o`: rises to `1'b1` when `start_i` is asserted, and clears to `1'b0` when `iack_i` completes the interrupt.\n"
            "* `completed_cnt_o[7:0]`: increments by `8'd1` whenever `inflight_o && irq_i && iack_i` (a complete valid interrupt transaction acknowledged by the PLIC!)."
        ),
        "intuition": (
            "Hardware monitors (and RS5's `sim/HPMProfiler.sv`) observe control handshakes cycle-by-cycle to verify latency and count completed accelerator jobs."
        ),
        "hints": [
            "Reset `inflight_o <= 1'b0; completed_cnt_o <= 8'd0;` on `!reset_n`.",
            "On `posedge clk`: if `inflight_o && irq_i && iack_i` → increment `completed_cnt_o <= completed_cnt_o + 8'd1;` and clear `inflight_o <= 1'b0;`; else if `start_i` → set `inflight_o <= 1'b1;`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Confirm spurious `iack_i` without `irq_i` does NOT increment `completed_cnt_o`."
        ],
        "starterDut": """module rs5_6event_mon (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       start_i,
    input  logic       irq_i,
    input  logic       iack_i,
    output logic       inflight_o,
    output logic [7:0] completed_cnt_o
);
    // TODO: Track inflight_o (start_i -> iack_i) and count valid completions (inflight_o && irq_i && iack_i)
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            inflight_o      <= 1'b0;
            completed_cnt_o <= 8'd0;
        end
    end
endmodule
""",
        "solutionDut": """module rs5_6event_mon (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       start_i,
    input  logic       irq_i,
    input  logic       iack_i,
    output logic       inflight_o,
    output logic [7:0] completed_cnt_o
);
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            inflight_o      <= 1'b0;
            completed_cnt_o <= 8'd0;
        end else begin
            if (inflight_o && irq_i && iack_i) begin
                inflight_o      <= 1'b0;
                completed_cnt_o <= completed_cnt_o + 8'd1;
            end else if (iack_i) begin
                inflight_o <= 1'b0;
            end else if (start_i) begin
                inflight_o <= 1'b1;
            end
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 0, reset_n = 0, start_i = 0, irq_i = 0, iack_i = 0, inflight_o;
    logic [7:0] completed_cnt_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_6event_mon dut (.clk(clk), .reset_n(reset_n), .start_i(start_i), .irq_i(irq_i), .iack_i(iack_i), .inflight_o(inflight_o), .completed_cnt_o(completed_cnt_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        // Job 1: start -> irq -> iack
        start_i = 1; @(posedge clk); #1;
        if (!inflight_o) begin $display("FAIL t=%0t: inflight=0", $time); fails++; end
        @(negedge clk); start_i = 0; irq_i = 1; iack_i = 1;
        @(posedge clk); #1;
        if (inflight_o !== 1'b0 || completed_cnt_o !== 8'd1) begin $display("FAIL t=%0t: cnt=%0d", $time, completed_cnt_o); fails++; end
        // Spurious iack with irq=0 -> must NOT count
        @(negedge clk); irq_i = 0; iack_i = 1;
        @(posedge clk); #1;
        if (completed_cnt_o !== 8'd1) begin $display("FAIL t=%0t: spurious count=%0d", $time, completed_cnt_o); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: 6-event RS5 interrupt monitor verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"completed_cnt_o\s*<=\s*completed_cnt_o\s*\+\s*8'd1", "message": "Increment completed_cnt_o on valid completion"},
                {"pattern": r"inflight_o\s*<=\s*1'b1", "message": "Assert inflight_o on start_i"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M14.4",
        "moduleId": 14,
        "code": "M14.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "RS5 `misa` Parameter Configurator (`RS5_1.pdf` Slides 16–17)",
        "topModule": "rs5_cfg_profile",
        "editTarget": "dut",
        "waveformSignals": ["misa_o", "alu_stall_cycles_o"],
        "compareSignals": ["misa_o", "alu_stall_cycles_o"],
        "statement": (
            "In `RS5_1.pdf` Slides 16–17 (`rtl/CSRBank.sv`), RS5 constructs the read-only **`misa` CSR** directly from compile-time `RS5.sv` parameters!\n"
            "Implement `rs5_cfg_profile #(parameter bit M_EXT=1'b1, parameter bit C_EXT=1'b0, parameter bit V_EXT=1'b0, parameter bit FORWARDING=1'b1)`:\n"
            "* `misa_o[31:0]`: `32'h4000_0100` (RV32 + `I` bit 8) ORed with bit 12 (`M_EXT`), bit 2 (`C_EXT`), and bit 21 (`V_EXT`)!\n"
            "* `alu_stall_cycles_o[1:0]`: `2'd0` when `FORWARDING == 1'b1`, else `2'd2` (RAW ALU dependency stalls without forwarding!)."
        ),
        "intuition": (
            "RISC-V's `misa` register literally encodes each extension letter `'A'..'Z'` as bit `0..25` (`C`=2, `I`=8, `M`=12, `V`=21) with `MXL=1` (`2'b01`) in bits `[31:30]`!"
        ),
        "hints": [
            "`assign misa_o = 32'h4000_0100 | (M_EXT ? 32'h0000_1000 : 32'h0) | (C_EXT ? 32'h0000_0004 : 32'h0) | (V_EXT ? 32'h0020_0000 : 32'h0);`."
        ],
        "triageNotes": [
            "Stage 5 (Synthesis): Pure constant folding — Yosys synthesizes 0 gates!"
        ],
        "starterDut": """module rs5_cfg_profile #(
    parameter bit M_EXT      = 1'b1,
    parameter bit C_EXT      = 1'b0,
    parameter bit V_EXT      = 1'b0,
    parameter bit FORWARDING = 1'b1
) (
    output logic [31:0] misa_o,
    output logic [ 1:0] alu_stall_cycles_o
);
    // TODO: Assemble RV32 misa_o from M_EXT(bit 12), C_EXT(bit 2), V_EXT(bit 21) and set alu_stall_cycles_o
    assign misa_o             = 32'h4000_0100;
    assign alu_stall_cycles_o = 2'd0;
endmodule
""",
        "solutionDut": """module rs5_cfg_profile #(
    parameter bit M_EXT      = 1'b1,
    parameter bit C_EXT      = 1'b0,
    parameter bit V_EXT      = 1'b0,
    parameter bit FORWARDING = 1'b1
) (
    output logic [31:0] misa_o,
    output logic [ 1:0] alu_stall_cycles_o
);
    assign misa_o = 32'h4000_0100
                  | (M_EXT ? 32'h0000_1000 : 32'h0)
                  | (C_EXT ? 32'h0000_0004 : 32'h0)
                  | (V_EXT ? 32'h0020_0000 : 32'h0);

    assign alu_stall_cycles_o = FORWARDING ? 2'd0 : 2'd2;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [31:0] misa_o, misa_full;
    logic [ 1:0] alu_stall_cycles_o, stall_nofwd;
    int fails = 0;

    rs5_cfg_profile #(.M_EXT(1'b1), .C_EXT(1'b0), .V_EXT(1'b0), .FORWARDING(1'b1)) dut (.misa_o(misa_o), .alu_stall_cycles_o(alu_stall_cycles_o));
    rs5_cfg_profile #(.M_EXT(1'b1), .C_EXT(1'b1), .V_EXT(1'b1), .FORWARDING(1'b0)) dut_full (.misa_o(misa_full), .alu_stall_cycles_o(stall_nofwd));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #10;
        if (misa_o !== 32'h4000_1100 || alu_stall_cycles_o !== 2'd0) begin
            $display("FAIL t=%0t: default misa=%8h st=%0d", $time, misa_o, alu_stall_cycles_o); fails++;
        end
        if (misa_full !== 32'h4020_1104 || stall_nofwd !== 2'd2) begin
            $display("FAIL t=%0t: full misa=%8h st=%0d", $time, misa_full, stall_nofwd); fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 misa & parameter profile verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"32'h0000_1000|12", "message": "Encode M_EXT bit 12"},
                {"pattern": r"32'h0020_0000|21", "message": "Encode V_EXT bit 21"},
                {"pattern": r"FORWARDING\s*\?\s*2'd0\s*:\s*2'd2", "message": "Compute alu_stall_cycles_o from FORWARDING"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+misa_o\s*=\s*32'h4000_0100\s*;", "message": "misa_o still ignores extension parameters"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# MODULE 15 EXERCISES (M15.1 – M15.4) — Capstone I: NOR, ADD8S & SUB8S (RS5_2.pdf)
# =============================================================================

M15_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M15.1",
        "moduleId": 15,
        "code": "M15.1",
        "kind": "rs5",
        "badge": "Capstone I · NOR",
        "difficulty": "Applied",
        "title": "RS5 Capstone I-A: End-to-End 2-Stage `NOR` Extension (`RS5_2.pdf`)",
        "topModule": "rs5_cap_nor",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "instr_i", "rs1_data_i", "rs2_data_i", "rd_we_o", "rd_o", "wb_data_o"],
        "compareSignals": ["rd_we_o", "rd_o", "wb_data_o"],
        "statement": (
            "Implement the complete **`RS5_2.pdf` Slides 8–23 `NOR` pipeline extension** across a real 2-stage (`ID` → registered `ID/EX` → `EX`) slice:\n"
            "* **Decode (`ID`):** Unpack `opcode = instr_i[6:0]`, `rd = instr_i[11:7]`, `funct3 = instr_i[14:12]`, `funct7 = instr_i[31:25]`. For R-type `opcode == 7'b0110011`, decode `OR` (`0000000_110`), **`NOR` (`0100000_110`)**, and `ADD` (`0000000_000`) into `exec_ctrl_t` (`is_add`, `is_or`, `is_nor`, `rd_we`).\n"
            "* **ID/EX Pipeline Register:** Register `ctrl_r`, `rd_r`, `op1_r`, `op2_r` on `posedge clk` (async `!reset_n` → `'0`).\n"
            "* **Execute (`EX`):** Output `rd_we_o = ctrl_r.rd_we && (rd_r != 5'd0)`, `rd_o = rd_r`, and `wb_data_o` (`~(op1_r | op2_r)` for `NOR` — verifying `0x43 NOR 0x34 == 0xFFFFFF88`!)."
        ),
        "intuition": (
            "You just built a complete, real `RS5_pkg.sv` → `decode.sv` → `ID/EX` → `execute.sv` pipeline slice using every SV idiom from Parts I–IV!"
        ),
        "hints": [
            "Add `logic is_nor;` to `exec_ctrl_t`, decode `10'b0100000_110: dec_ctrl.is_nor = 1'b1;`, and compute `~(op1_r | op2_r)` in EX!"
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Verify `NOR x5, x1, x2` (`32'h4020_E2B3`) with `0x43, 0x34` outputs `wb_data_o = 32'hFFFF_FF88`, `rd_o = 5`, `rd_we_o = 1` on the next clock edge!"
        ],
        "starterDut": """module rs5_cap_nor (
    input  logic        clk,
    input  logic        reset_n,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] instr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [31:0] rs1_data_i,
    input  logic [31:0] rs2_data_i,
    output logic        rd_we_o,
    output logic [ 4:0] rd_o,
    output logic [31:0] wb_data_o
);
    typedef struct packed {
        logic rd_we;
        logic is_add;
        logic is_or;
        logic is_nor;
    } exec_ctrl_t;

    exec_ctrl_t  dec_ctrl, ex_ctrl;
    logic [ 4:0] ex_rd;
    logic [31:0] ex_op1, ex_op2;

    // TODO 1 (ID Stage): Decode R-type ADD, OR, and custom NOR (funct7=7'b0100000, funct3=3'b110)
    always_comb begin
        dec_ctrl = '0;
        if (instr_i[6:0] == 7'b0110011) begin
            unique case ({instr_i[31:25], instr_i[14:12]})
                10'b0000000_000: begin dec_ctrl.is_add = 1'b1; dec_ctrl.rd_we = 1'b1; end
                10'b0000000_110: begin dec_ctrl.is_or  = 1'b1; dec_ctrl.rd_we = 1'b1; end
                default: ;
            endcase
        end
    end

    // ID -> EX Pipeline Register
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            ex_ctrl <= '0; ex_rd <= '0; ex_op1 <= '0; ex_op2 <= '0;
        end else begin
            ex_ctrl <= dec_ctrl;
            ex_rd   <= instr_i[11:7];
            ex_op1  <= rs1_data_i;
            ex_op2  <= rs2_data_i;
        end
    end

    // TODO 2 (EX Stage): Compute ADD, OR, and NOR (~(ex_op1 | ex_op2))
    always_comb begin
        if      (ex_ctrl.is_add) wb_data_o = ex_op1 + ex_op2;
        else if (ex_ctrl.is_or)  wb_data_o = ex_op1 | ex_op2;
        else                     wb_data_o = '0;
    end

    assign rd_we_o = ex_ctrl.rd_we && (ex_rd != 5'd0);
    assign rd_o    = ex_rd;
endmodule
""",
        "solutionDut": """module rs5_cap_nor (
    input  logic        clk,
    input  logic        reset_n,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] instr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [31:0] rs1_data_i,
    input  logic [31:0] rs2_data_i,
    output logic        rd_we_o,
    output logic [ 4:0] rd_o,
    output logic [31:0] wb_data_o
);
    typedef struct packed {
        logic rd_we;
        logic is_add;
        logic is_or;
        logic is_nor;
    } exec_ctrl_t;

    exec_ctrl_t  dec_ctrl, ex_ctrl;
    logic [ 4:0] ex_rd;
    logic [31:0] ex_op1, ex_op2;

    always_comb begin
        dec_ctrl = '0;
        if (instr_i[6:0] == 7'b0110011) begin
            unique case ({instr_i[31:25], instr_i[14:12]})
                10'b0000000_000: begin dec_ctrl.is_add = 1'b1; dec_ctrl.rd_we = 1'b1; end
                10'b0000000_110: begin dec_ctrl.is_or  = 1'b1; dec_ctrl.rd_we = 1'b1; end
                10'b0100000_110: begin dec_ctrl.is_nor = 1'b1; dec_ctrl.rd_we = 1'b1; end
                default: ;
            endcase
        end
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            ex_ctrl <= '0; ex_rd <= '0; ex_op1 <= '0; ex_op2 <= '0;
        end else begin
            ex_ctrl <= dec_ctrl;
            ex_rd   <= instr_i[11:7];
            ex_op1  <= rs1_data_i;
            ex_op2  <= rs2_data_i;
        end
    end

    always_comb begin
        if      (ex_ctrl.is_add) wb_data_o = ex_op1 + ex_op2;
        else if (ex_ctrl.is_or)  wb_data_o = ex_op1 | ex_op2;
        else if (ex_ctrl.is_nor) wb_data_o = ~(ex_op1 | ex_op2);
        else                     wb_data_o = '0;
    end

    assign rd_we_o = ex_ctrl.rd_we && (ex_rd != 5'd0);
    assign rd_o    = ex_rd;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, rd_we_o;
    logic [ 4:0] rd_o;
    logic [31:0] instr_i = 0, rs1_data_i = 0, rs2_data_i = 0, wb_data_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_cap_nor dut (.clk(clk), .reset_n(reset_n), .instr_i(instr_i), .rs1_data_i(rs1_data_i), .rs2_data_i(rs2_data_i), .rd_we_o(rd_we_o), .rd_o(rd_o), .wb_data_o(wb_data_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        // NOR x5, x1, x2: f7=0100000, rs2=2, rs1=1, f3=110, rd=5, op=0110011 -> 32'h4020_E2B3
        instr_i = 32'h4020_E2B3; rs1_data_i = 32'h0000_0043; rs2_data_i = 32'h0000_0034;
        @(posedge clk); #1;
        if (rd_we_o !== 1'b1 || rd_o !== 5'd5 || wb_data_o !== 32'hFFFF_FF88) begin
            $display("FAIL t=%0t: NOR -> we=%b rd=%0d wb=%8h (exp 1 5 FFFFFF88)", $time, rd_we_o, rd_o, wb_data_o);
            fails++;
        end
        // OR x3, x1, x2: 32'h0020_E1B3
        @(negedge clk); instr_i = 32'h0020_E1B3;
        @(posedge clk); #1;
        if (rd_we_o !== 1'b1 || rd_o !== 5'd3 || wb_data_o !== 32'h0000_0077) begin
            $display("FAIL t=%0t: OR -> wb=%8h", $time, wb_data_o); fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 Capstone I-A (NOR 2-stage pipeline) verified!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"10'b0100000_?110", "message": "Decode NOR funct7/funct3"},
                {"pattern": r"~\s*\(\s*ex_op1\s*\|\s*ex_op2\s*\)", "message": "Compute ~(ex_op1 | ex_op2) in EX"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M15.2",
        "moduleId": 15,
        "code": "M15.2",
        "kind": "rs5",
        "badge": "Capstone I · ADD8S",
        "difficulty": "Applied",
        "title": "RS5 Capstone I-B: Full 2-Stage Packed-SIMD `ADD8S` Pipeline (`RS5_2.pdf`)",
        "topModule": "rs5_cap_add8s",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "instr_i", "rs1_data_i", "rs2_data_i", "rd_we_o", "wb_data_o"],
        "compareSignals": ["rd_we_o", "wb_data_o"],
        "statement": (
            "Extend the 2-stage RS5 pipeline slice to execute **`ADD8S`** (`RS5_2.pdf` Slides 24–31: `opcode=7'b0110011`, `funct7=7'b0001000`, `funct3=3'b000`)!\n"
            "* Decode `10'b0001000_000` into `dec_ctrl.is_add8s = 1'b1; dec_ctrl.rd_we = 1'b1;`.\n"
            "* In the `EX` stage, compute 4 independent 9-bit unsigned lane sums and clamp each overflowing lane (`sum[8] == 1`) to `8'hFF`!"
        ),
        "intuition": (
            "Packed-SIMD instructions like `ADD8S` (`UKADD8`) give 4× throughput on 8-bit image/audio pixels inside a single 32-bit RV32I core — with almost zero hardware overhead!"
        ),
        "hints": [
            "Loop `for (int i = 0; i < 4; i++)` with `s = {1'b0, ex_op1[8*i +: 8]} + {1'b0, ex_op2[8*i +: 8]}; add8s_res[8*i +: 8] = s[8] ? 8'hFF : s[7:0];`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Verify `0x12345678 + 0x87654321 == 0x99999999` (`RS5_2.pdf` Slide 30) AND `0xFF10_FE80 + 0x0520_0590 == 0xFF30_FFFF`."
        ],
        "starterDut": """module rs5_cap_add8s (
    input  logic        clk,
    input  logic        reset_n,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] instr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [31:0] rs1_data_i,
    input  logic [31:0] rs2_data_i,
    output logic        rd_we_o,
    output logic [ 4:0] rd_o,
    output logic [31:0] wb_data_o
);
    typedef struct packed {
        logic rd_we;
        logic is_add;
        logic is_add8s;
    } exec_ctrl_t;

    exec_ctrl_t  dec_ctrl, ex_ctrl;
    logic [ 4:0] ex_rd;
    logic [31:0] ex_op1, ex_op2, add8s_res;

    // TODO 1: Decode ADD8S (funct7=7'b0001000, funct3=3'b000) in ID stage
    always_comb begin
        dec_ctrl = '0;
        if (instr_i[6:0] == 7'b0110011) begin
            unique case ({instr_i[31:25], instr_i[14:12]})
                10'b0000000_000: begin dec_ctrl.is_add = 1'b1; dec_ctrl.rd_we = 1'b1; end
                default: ;
            endcase
        end
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            ex_ctrl <= '0; ex_rd <= '0; ex_op1 <= '0; ex_op2 <= '0;
        end else begin
            ex_ctrl <= dec_ctrl;
            ex_rd   <= instr_i[11:7];
            ex_op1  <= rs1_data_i;
            ex_op2  <= rs2_data_i;
        end
    end

    // TODO 2: Compute 4-lane saturating byte sum add8s_res and mux in EX stage
    always_comb begin
        add8s_res = '0;
        if      (ex_ctrl.is_add)   wb_data_o = ex_op1 + ex_op2;
        else if (ex_ctrl.is_add8s) wb_data_o = add8s_res;
        else                       wb_data_o = '0;
    end

    assign rd_we_o = ex_ctrl.rd_we && (ex_rd != 5'd0);
    assign rd_o    = ex_rd;
endmodule
""",
        "solutionDut": """module rs5_cap_add8s (
    input  logic        clk,
    input  logic        reset_n,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] instr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [31:0] rs1_data_i,
    input  logic [31:0] rs2_data_i,
    output logic        rd_we_o,
    output logic [ 4:0] rd_o,
    output logic [31:0] wb_data_o
);
    typedef struct packed {
        logic rd_we;
        logic is_add;
        logic is_add8s;
    } exec_ctrl_t;

    exec_ctrl_t  dec_ctrl, ex_ctrl;
    logic [ 4:0] ex_rd;
    logic [31:0] ex_op1, ex_op2, add8s_res;

    always_comb begin
        dec_ctrl = '0;
        if (instr_i[6:0] == 7'b0110011) begin
            unique case ({instr_i[31:25], instr_i[14:12]})
                10'b0000000_000: begin dec_ctrl.is_add   = 1'b1; dec_ctrl.rd_we = 1'b1; end
                10'b0001000_000: begin dec_ctrl.is_add8s = 1'b1; dec_ctrl.rd_we = 1'b1; end
                default: ;
            endcase
        end
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            ex_ctrl <= '0; ex_rd <= '0; ex_op1 <= '0; ex_op2 <= '0;
        end else begin
            ex_ctrl <= dec_ctrl;
            ex_rd   <= instr_i[11:7];
            ex_op1  <= rs1_data_i;
            ex_op2  <= rs2_data_i;
        end
    end

    always_comb begin
        for (int i = 0; i < 4; i++) begin
            logic [8:0] s;
            s = {1'b0, ex_op1[(8*i) +: 8]} + {1'b0, ex_op2[(8*i) +: 8]};
            add8s_res[(8*i) +: 8] = s[8] ? 8'hFF : s[7:0];
        end

        if      (ex_ctrl.is_add)   wb_data_o = ex_op1 + ex_op2;
        else if (ex_ctrl.is_add8s) wb_data_o = add8s_res;
        else                       wb_data_o = '0;
    end

    assign rd_we_o = ex_ctrl.rd_we && (ex_rd != 5'd0);
    assign rd_o    = ex_rd;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, rd_we_o;
    logic [ 4:0] rd_o;
    logic [31:0] instr_i = 0, rs1_data_i = 0, rs2_data_i = 0, wb_data_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_cap_add8s dut (.clk(clk), .reset_n(reset_n), .instr_i(instr_i), .rs1_data_i(rs1_data_i), .rs2_data_i(rs2_data_i), .rd_we_o(rd_we_o), .rd_o(rd_o), .wb_data_o(wb_data_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        // ADD8S x6, x1, x2: f7=0001000, rs2=2, rs1=1, f3=000, rd=6, op=0110011 -> 32'h1020_8333
        instr_i = 32'h1020_8333; rs1_data_i = 32'h1234_5678; rs2_data_i = 32'h8765_4321;
        @(posedge clk); #1;
        if (rd_we_o !== 1'b1 || wb_data_o !== 32'h9999_9999) begin
            $display("FAIL t=%0t: ADD8S non-sat -> we=%b wb=%8h", $time, rd_we_o, wb_data_o); fails++;
        end
        @(negedge clk); rs1_data_i = 32'hFF10_FE80; rs2_data_i = 32'h0520_0590;
        @(posedge clk); #1;
        if (wb_data_o !== 32'hFF30_FFFF) begin
            $display("FAIL t=%0t: ADD8S sat -> wb=%8h (exp FF30FFFF)", $time, wb_data_o); fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 Capstone I-B (ADD8S 2-stage pipeline) verified!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"10'b0001000_?000", "message": "Decode ADD8S funct7/funct3"},
                {"pattern": r"8'h[fF]{2}", "message": "Saturate overflowing lanes to 8'hFF"},
            ],
            "forbidden": [
                {"pattern": r"add8s_res\s*=\s*'0\s*;", "message": "add8s_res still stubbed to '0"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M15.3",
        "moduleId": 15,
        "code": "M15.3",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Applied",
        "title": "Triage Buggy `ADD8S`: Inter-Byte Carry Bleed & Missing `rd_we`",
        "topModule": "rs5_add8s_bug",
        "editTarget": "dut",
        "waveformSignals": ["is_add8s_i", "a_i", "b_i", "rd_we_o", "res_o"],
        "compareSignals": ["rd_we_o", "res_o"],
        "statement": (
            "A teammate tried to implement `ADD8S` in RS5, and their test fails silently! Run the 5-Stage Loop to uncover **two classic bugs**:\n"
            "1. They forgot `rd_we_o = is_add8s_i` — so `ADD8S` computed a value that was NEVER written back to `regbank`!\n"
            "2. They added `a_i + b_i` as a single 32-bit word instead of 4 independent 9-bit lanes — so carry from byte 0 (`0xF0 + 0x20`) **bled into byte 1** (`0x01 + 0x02` became `0x04` instead of `0x03`) and byte 0 wrapped to `0x10` instead of saturating to `0xFF`!"
        ),
        "intuition": (
            "This is the #1 real-world bug students hit on `RS5_2.pdf` Slide 31 — forgetting `rd_we` in `decode.sv` OR forgetting to isolate the 4 SIMD byte lanes!"
        ),
        "hints": [
            "Set `assign rd_we_o = is_add8s_i;` and replace `a_i + b_i` with 4 independent 9-bit lane sums clamped at `8'hFF`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Watch `0x0000_01F0 + 0x0000_0220` produce `0x0000_03FF` (NOT `0x0000_0410`!)."
        ],
        "starterDut": """module rs5_add8s_bug (
    input  logic        is_add8s_i,
    input  logic [31:0] a_i,
    input  logic [31:0] b_i,
    output logic        rd_we_o,
    output logic [31:0] res_o
);
    // BUG 1: Forgot to assert rd_we_o when is_add8s_i is active!
    assign rd_we_o = 1'b0;

    // BUG 2: Single 32-bit add causes inter-byte carry bleed and zero saturation!
    assign res_o   = is_add8s_i ? (a_i + b_i) : '0;
endmodule
""",
        "solutionDut": """module rs5_add8s_bug (
    input  logic        is_add8s_i,
    input  logic [31:0] a_i,
    input  logic [31:0] b_i,
    output logic        rd_we_o,
    output logic [31:0] res_o
);
    logic [31:0] lanes;

    always_comb begin
        for (int i = 0; i < 4; i++) begin
            logic [8:0] s;
            s = {1'b0, a_i[(8*i) +: 8]} + {1'b0, b_i[(8*i) +: 8]};
            lanes[(8*i) +: 8] = s[8] ? 8'hFF : s[7:0];
        end
    end

    assign rd_we_o = is_add8s_i;
    assign res_o   = is_add8s_i ? lanes : '0;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        is_add8s_i, rd_we_o;
    logic [31:0] a_i, b_i, res_o;
    int fails = 0;

    rs5_add8s_bug dut (.is_add8s_i(is_add8s_i), .a_i(a_i), .b_i(b_i), .rd_we_o(rd_we_o), .res_o(res_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        is_add8s_i = 1; a_i = 32'h0000_01F0; b_i = 32'h0000_0220; #10;
        if (rd_we_o !== 1'b1 || res_o !== 32'h0000_03FF) begin
            $display("FAIL t=%0t: we=%b res=%8h (exp 1 000003FF)", $time, rd_we_o, res_o); fails++;
        end
        is_add8s_i = 0; #10;
        if (rd_we_o !== 1'b0 || res_o !== 32'h0) begin $display("FAIL t=%0t: off", $time); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Inter-byte carry bleed & rd_we bug fixed!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"rd_we_o\s*=\s*is_add8s_i", "message": "Assert rd_we_o = is_add8s_i"},
                {"pattern": r"8'h[fF]{2}", "message": "Clamp saturating byte lanes to 8'hFF"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+rd_we_o\s*=\s*1'b0\s*;", "message": "rd_we_o still tied to 0"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M15.4",
        "moduleId": 15,
        "code": "M15.4",
        "kind": "design",
        "badge": "Extension Challenge",
        "difficulty": "Applied",
        "title": "Design a New RS5 Packed-SIMD Instruction: `SUB8S` (Saturating Byte Subtract)",
        "topModule": "rs5_cap_sub8s",
        "editTarget": "dut",
        "waveformSignals": ["a_i", "b_i", "res_o"],
        "compareSignals": ["res_o"],
        "statement": (
            "Now design a **brand-new** packed-SIMD instruction (`SUB8S` — RISC-V P-extension `UKSUB8`): "
            "for each of the 4 independent unsigned byte lanes `i = 0..3`, compute `a_lane - b_lane`; if `a_lane < b_lane` (unsigned underflow!), clamp that byte cleanly to `8'h00` instead of wrapping around to `0xFF`!"
        ),
        "intuition": (
            "Unsigned saturating subtraction (`a < b ? 8'h00 : (a - b)`) is essential in DSP/image differencing — and requires zero extra bits beyond an 8-bit unsigned compare per lane!"
        ),
        "hints": [
            "Inside `always_comb`, loop `for (int i = 0; i < 4; i++)`: extract `al = a_i[8*i +: 8]`, `bl = b_i[8*i +: 8]`, and assign `res_o[8*i +: 8] = (al < bl) ? 8'h00 : (al - bl);`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Check `0x5010_00FF - 0x2030_0505 == 0x3000_00FA` (lanes 2 and 1 clamp to `0x00`!)."
        ],
        "starterDut": """module rs5_cap_sub8s (
    input  logic [31:0] a_i,
    input  logic [31:0] b_i,
    output logic [31:0] res_o
);
    // TODO: Implement 4-lane unsigned saturating byte subtraction (clamp underflow to 8'h00)
    always_comb begin
        res_o = '0;
    end
endmodule
""",
        "solutionDut": """module rs5_cap_sub8s (
    input  logic [31:0] a_i,
    input  logic [31:0] b_i,
    output logic [31:0] res_o
);
    always_comb begin
        for (int i = 0; i < 4; i++) begin
            logic [7:0] al, bl;
            al = a_i[(8*i) +: 8];
            bl = b_i[(8*i) +: 8];
            res_o[(8*i) +: 8] = (al < bl) ? 8'h00 : (al - bl);
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [31:0] a_i, b_i, res_o;
    int fails = 0;

    rs5_cap_sub8s dut (.a_i(a_i), .b_i(b_i), .res_o(res_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        a_i = 32'h5010_00FF; b_i = 32'h2030_0505; #10;
        if (res_o !== 32'h3000_00FA) begin $display("FAIL t=%0t: res=%8h (exp 300000FA)", $time, res_o); fails++; end
        a_i = 32'h0505_0505; b_i = 32'h0506_0400; #10;
        if (res_o !== 32'h0000_0105) begin $display("FAIL t=%0t: res=%8h (exp 00000105)", $time, res_o); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Custom RS5 SUB8S saturating byte-sub verified!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"8'h00", "message": "Clamp underflowing lanes to 8'h00"},
                {"pattern": r"\+:\s*8", "message": "Process each 8-bit lane independently"},
            ],
            "forbidden": [
                {"pattern": r"always_comb\s+begin\s+res_o\s*=\s*'0\s*;\s*end", "message": "res_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# MODULE 16 EXERCISES (M16.1 – M16.4) — Capstone II: periph.sv -> periph2.sv (RS5_3.pdf)
# =============================================================================

M16_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M16.1",
        "moduleId": 16,
        "code": "M16.1",
        "kind": "rs5",
        "badge": "Capstone II · periph.sv",
        "difficulty": "Applied",
        "title": "Complete `RS5_3.pdf` `periph.sv` MMIO Slave Peripheral",
        "topModule": "rs5_periph_full",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "en_i", "we_i", "addr_i", "data_i", "data_o", "irq_o", "iack_i"],
        "compareSignals": ["data_o", "irq_o"],
        "statement": (
            "Build the complete **`RS5_3.pdf` Slides 11–15 `periph.sv`** memory-mapped peripheral:\n"
            "* **MMIO Write Map (`en_i && we_i`):** `12'h000` → `opA <= data_i`, `12'h100` → `opB <= data_i`, `12'h300` → `start <= data_i[0]` (`12'h200` `result` is read-only!).\n"
            "* **MMIO Read Map (`en_i && !we_i`):** Synchronous registered `data_o`: `12'h000` → `opA`, `12'h100` → `opB`, `12'h200` → `result`, `12'h300` → `{31'b0, start}`, `default` → `'0`.\n"
            "* **3-State FSM & Datapath:** `S_IDLE` (`start` → `S_SUM`) → `S_SUM` (`result <= opA + opB`, next `S_INT`) → `S_INT` (`irq_o <= 1'b1`, `iack_i` → `S_IDLE`)."
        ),
        "intuition": (
            "This is the exact drop-in `periph.sv` from RS5 Tutorial 3 — combining MMIO register decoding, synchronous reads, read-only status protection, and PLIC interrupt handshaking in one clean module!"
        ),
        "hints": [
            "Keep MMIO writes, MMIO reads, FSM state/datapath, and `irq_o` cleanly separated in `always_ff` + `always_comb`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Watch the exact 6-event sequence: write `opA`, write `opB`, write `start=1`, `irq_o` rises, read `result` at `12'h200`, write `start=0`, pulse `iack_i`!"
        ],
        "starterDut": """module rs5_periph_full (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_i,
    input  logic [11:0] addr_i,
    input  logic        we_i,
    input  logic [31:0] data_i,
    output logic [31:0] data_o,
    output logic        irq_o,
    input  logic        iack_i
);
    typedef enum logic [1:0] { S_IDLE = 2'd0, S_SUM = 2'd1, S_INT = 2'd2 } state_e;
    state_e      st, nxt;
    logic [31:0] opA, opB, result;
    logic        start;

    // TODO: Implement FSM, MMIO writes (000/100/300), MMIO reads (000/100/200/300), result & irq_o
    always_comb nxt = S_IDLE;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            st <= S_IDLE; opA <= '0; opB <= '0; result <= '0; start <= 1'b0; data_o <= '0; irq_o <= 1'b0;
        end else begin
            st <= nxt;
        end
    end
endmodule
""",
        "solutionDut": """module rs5_periph_full (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_i,
    input  logic [11:0] addr_i,
    input  logic        we_i,
    input  logic [31:0] data_i,
    output logic [31:0] data_o,
    output logic        irq_o,
    input  logic        iack_i
);
    typedef enum logic [1:0] { S_IDLE = 2'd0, S_SUM = 2'd1, S_INT = 2'd2 } state_e;
    state_e      st, nxt;
    logic [31:0] opA, opB, result;
    logic        start;

    always_comb begin
        nxt = st;
        unique case (st)
            S_IDLE:  if (start)  nxt = S_SUM;
            S_SUM:   nxt = S_INT;
            S_INT:   if (iack_i) nxt = S_IDLE;
            default: nxt = S_IDLE;
        endcase
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            st <= S_IDLE; opA <= '0; opB <= '0; result <= '0; start <= 1'b0; data_o <= '0; irq_o <= 1'b0;
        end else begin
            st <= nxt;
            if (st == S_SUM) result <= opA + opB;
            irq_o <= (st == S_INT);

            if (en_i && we_i) begin
                unique case (addr_i)
                    12'h000: opA   <= data_i;
                    12'h100: opB   <= data_i;
                    12'h300: start <= data_i[0];
                    default: ;
                endcase
            end else if (en_i && !we_i) begin
                unique case (addr_i)
                    12'h000: data_o <= opA;
                    12'h100: data_o <= opB;
                    12'h200: data_o <= result;
                    12'h300: data_o <= {31'b0, start};
                    default: data_o <= '0;
                endcase
            end
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, en_i = 0, we_i = 0, irq_o, iack_i = 0;
    logic [11:0] addr_i = 0;
    logic [31:0] data_i = 0, data_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_periph_full dut (.clk(clk), .reset_n(reset_n), .en_i(en_i), .addr_i(addr_i), .we_i(we_i), .data_i(data_i), .data_o(data_o), .irq_o(irq_o), .iack_i(iack_i));

    task automatic mmio_wr(input logic [11:0] a, input logic [31:0] d);
        @(negedge clk); en_i = 1; we_i = 1; addr_i = a; data_i = d;
        @(posedge clk);
        @(negedge clk); en_i = 0; we_i = 0;
    endtask

    task automatic mmio_rd_check(input logic [11:0] a, input logic [31:0] exp);
        @(negedge clk); en_i = 1; we_i = 0; addr_i = a;
        @(posedge clk); #1;
        if (data_o !== exp) begin $display("FAIL t=%0t: rd %3h=%0d (exp %0d)", $time, a, data_o, exp); fails++; end
        @(negedge clk); en_i = 0;
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        mmio_wr(12'h000, 32'd123);
        mmio_wr(12'h100, 32'd456);
        mmio_wr(12'h300, 32'd1); // start=1
        repeat (3) @(posedge clk); #1;
        if (irq_o !== 1'b1) begin $display("FAIL t=%0t: irq_o not asserted!", $time); fails++; end
        mmio_rd_check(12'h200, 32'd579);
        mmio_wr(12'h300, 32'd0); // periph_stop()
        @(negedge clk); iack_i = 1; @(posedge clk);
        @(negedge clk); iack_i = 0; @(posedge clk); #1;
        if (irq_o !== 1'b0) begin $display("FAIL t=%0t: irq_o stuck high!", $time); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Complete RS5_3.pdf periph.sv verified!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"12'h000", "message": "Decode opA at 12'h000"},
                {"pattern": r"12'h100", "message": "Decode opB at 12'h100"},
                {"pattern": r"12'h200", "message": "Read result at 12'h200"},
                {"pattern": r"12'h300", "message": "Decode start at 12'h300"},
                {"pattern": r"opA\s*\+\s*opB", "message": "Compute opA + opB in S_SUM"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M16.2",
        "moduleId": 16,
        "code": "M16.2",
        "kind": "rs5",
        "badge": "FINAL CAPSTONE · periph2",
        "difficulty": "Capstone",
        "title": "RS5 Capstone II: Signed 3-Element Dot-Product Accelerator (`periph2.sv`, `RS5_3.pdf` Slide 41)",
        "topModule": "rs5_periph2_dot",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "en_i", "we_i", "addr_i", "data_o", "irq_o", "iack_i"],
        "compareSignals": ["data_o", "irq_o"],
        "statement": (
            "**THE OFFICIAL `RS5_3.pdf` SLIDES 34–43 HARDWARE CAPSTONE (`periph2.sv`)!**\n"
            "Upgrade `periph.sv` into an offset-addressed **Signed 3-Element Dot-Product Accelerator** (`u · v = u0*v0 + u1*v1 + u2*v2`):\n"
            "* Declare `logic signed [31:0] opA [0:2];` and `logic signed [31:0] opB [0:2];`.\n"
            "* **MMIO Offset Writes (`en_i && we_i`):**\n"
            "  * `12'h000`: `opA[0]`, `12'h004`: `opA[1]`, `12'h008`: `opA[2]` (4-byte word offsets matching `set_operand_a(val, j)`!)\n"
            "  * `12'h100`: `opB[0]`, `12'h104`: `opB[1]`, `12'h108`: `opB[2]`\n"
            "  * `12'h300`: `start <= data_i[0]`\n"
            "* **Compute (`st == S_SUM`):** `result <= (opA[0] * opB[0]) + (opA[1] * opB[1]) + (opA[2] * opB[2]);`\n"
            "* **Graded against ALL 6 OFFICIAL `RS5_3.pdf` Slide 41 test vectors:** `32, 2, 0, 6, -3, -33750`!"
        ),
        "intuition": (
            "Notice how negative vector elements like `(-150, 75, 200) · (100, -50, -75) = -33750` work cleanly with `logic signed [31:0]` arrays — and your module can literally drop straight into `gaph-pucrs/RS5/rtl/periph2.sv`!"
        ),
        "hints": [
            "Reset `for (int i = 0; i < 3; i++) begin opA[i] <= '0; opB[i] <= '0; end` on `!reset_n`.",
            "Remember word-aligned offsets: `12'h000`, `12'h004`, `12'h008` and `12'h100`, `12'h104`, `12'h108`!"
        ],
        "triageNotes": [
            "Stage 2 (Directed Test): Must pass all 6 official Slide 41 vectors (`32, 2, 0, 6, -3, -33750`) with 0 lint warnings and 0 latches!"
        ],
        "starterDut": """module rs5_periph2_dot (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_i,
    input  logic [11:0] addr_i,
    input  logic        we_i,
    input  logic [31:0] data_i,
    output logic [31:0] data_o,
    output logic        irq_o,
    input  logic        iack_i
);
    typedef enum logic [1:0] { S_IDLE = 2'd0, S_SUM = 2'd1, S_INT = 2'd2 } state_e;
    state_e             st, nxt;
    logic signed [31:0] opA [0:2];
    logic signed [31:0] opB [0:2];
    logic signed [31:0] result;
    logic               start;

    // TODO: Implement offset-addressed MMIO writes (000/004/008, 100/104/108, 300),
    //       signed dot product in S_SUM, read at 200, and PLIC irq/iack FSM!
    always_comb nxt = S_IDLE;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            st <= S_IDLE; result <= '0; start <= 1'b0; data_o <= '0; irq_o <= 1'b0;
            for (int i = 0; i < 3; i++) begin opA[i] <= '0; opB[i] <= '0; end
        end else begin
            st <= nxt;
        end
    end
endmodule
""",
        "solutionDut": """module rs5_periph2_dot (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_i,
    input  logic [11:0] addr_i,
    input  logic        we_i,
    input  logic [31:0] data_i,
    output logic [31:0] data_o,
    output logic        irq_o,
    input  logic        iack_i
);
    typedef enum logic [1:0] { S_IDLE = 2'd0, S_SUM = 2'd1, S_INT = 2'd2 } state_e;
    state_e             st, nxt;
    logic signed [31:0] opA [0:2];
    logic signed [31:0] opB [0:2];
    logic signed [31:0] result;
    logic               start;

    always_comb begin
        nxt = st;
        unique case (st)
            S_IDLE:  if (start)  nxt = S_SUM;
            S_SUM:   nxt = S_INT;
            S_INT:   if (iack_i) nxt = S_IDLE;
            default: nxt = S_IDLE;
        endcase
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            st <= S_IDLE; result <= '0; start <= 1'b0; data_o <= '0; irq_o <= 1'b0;
            for (int i = 0; i < 3; i++) begin opA[i] <= '0; opB[i] <= '0; end
        end else begin
            st <= nxt;
            if (st == S_SUM) begin
                result <= (opA[0] * opB[0]) + (opA[1] * opB[1]) + (opA[2] * opB[2]);
            end
            irq_o <= (st == S_INT);

            if (en_i && we_i) begin
                unique case (addr_i)
                    12'h000: opA[0] <= $signed(data_i);
                    12'h004: opA[1] <= $signed(data_i);
                    12'h008: opA[2] <= $signed(data_i);
                    12'h100: opB[0] <= $signed(data_i);
                    12'h104: opB[1] <= $signed(data_i);
                    12'h108: opB[2] <= $signed(data_i);
                    12'h300: start  <= data_i[0];
                    default: ;
                endcase
            end else if (en_i && !we_i) begin
                unique case (addr_i)
                    12'h200: data_o <= $unsigned(result);
                    12'h300: data_o <= {31'b0, start};
                    default: data_o <= '0;
                endcase
            end
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, en_i = 0, we_i = 0, irq_o, iack_i = 0;
    logic [11:0] addr_i = 0;
    logic [31:0] data_i = 0, data_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_periph2_dot dut (.clk(clk), .reset_n(reset_n), .en_i(en_i), .addr_i(addr_i), .we_i(we_i), .data_i(data_i), .data_o(data_o), .irq_o(irq_o), .iack_i(iack_i));

    task automatic wr(input logic [11:0] a, input int d);
        @(negedge clk); en_i = 1; we_i = 1; addr_i = a; data_i = d;
        @(posedge clk);
        @(negedge clk); en_i = 0; we_i = 0;
    endtask

    task automatic run_dot(input int u0, input int u1, input int u2, input int v0, input int v1, input int v2, input int exp);
        wr(12'h000, u0); wr(12'h004, u1); wr(12'h008, u2);
        wr(12'h100, v0); wr(12'h104, v1); wr(12'h108, v2);
        wr(12'h300, 1);
        repeat (3) @(posedge clk); #1;
        if (irq_o !== 1'b1) begin $display("FAIL t=%0t: irq_o=0", $time); fails++; end
        @(negedge clk); en_i = 1; we_i = 0; addr_i = 12'h200;
        @(posedge clk); #1;
        if ($signed(data_o) !== exp) begin
            $display("FAIL t=%0t: dot=%0d (exp %0d)", $time, $signed(data_o), exp); fails++;
        end
        @(negedge clk); en_i = 0;
        wr(12'h300, 0);
        @(negedge clk); iack_i = 1; @(posedge clk);
        @(negedge clk); iack_i = 0; @(posedge clk);
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        // All 6 official RS5_3.pdf Slide 41 Dot-Product test vectors!
        run_dot(   1,  2,   3,   4,   5,   6,     32);
        run_dot(   0,  1,   2,   2,   0,   1,      2);
        run_dot(  -1,  0,   3,   3,  -2,   1,      0);
        run_dot(   2,  2,   2,   1,   1,   1,      6);
        run_dot(   1, -1,   0,   0,   3,  -2,     -3);
        run_dot(-150, 75, 200, 100, -50, -75, -33750);
        if (fails == 0) $display("ALL_TESTS_PASSED: All 6 official RS5_3.pdf Slide 41 dot-product vectors passed!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"12'h004", "message": "Decode opA[1] at word offset 12'h004"},
                {"pattern": r"12'h008", "message": "Decode opA[2] at word offset 12'h008"},
                {"pattern": r"12'h104", "message": "Decode opB[1] at word offset 12'h104"},
                {"pattern": r"opA\s*\[\s*0\s*\]\s*\*\s*opB\s*\[\s*0\s*\]", "message": "Compute 3-element dot product"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M16.3",
        "moduleId": 16,
        "code": "M16.3",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Applied",
        "title": "Triage Broken `periph2.sv`: Byte-vs-Word Offset & Spurious Re-Trigger",
        "topModule": "rs5_periph2_bug",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "en_i", "we_i", "addr_i", "data_o", "irq_o", "iack_i"],
        "compareSignals": ["data_o", "irq_o"],
        "statement": (
            "Starter `rs5_periph2_bug` fails with **two classic `RS5_3.pdf` Slide 40 bugs**:\n"
            "1. Address offsets decoded `12'h001`/`12'h002` (word indices!) instead of byte-addressed `12'h004`/`12'h008` (and `12'h104`/`12'h108`), so `opA[1..2]` & `opB[1..2]` never receive CPU writes!\n"
            "2. `start` is NEVER self-cleared upon entering `S_SUM`, so if software clears `start` *after* `iack`, the FSM immediately re-triggers a spurious second interrupt!"
        ),
        "intuition": (
            "Auto-clearing `start <= 1'b0;` as soon as the FSM consumes it in `S_SUM` is a rock-solid hardware handshake defense against spurious re-triggers!"
        ),
        "hints": [
            "Fix offsets to `12'h004`, `12'h008`, `12'h104`, `12'h108`.",
            "Inside `if (st == S_SUM)`, clear `start <= 1'b0;`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Verify `irq_o` stays `0` after `iack_i` even without an explicit software `start=0` write!"
        ],
        "starterDut": """module rs5_periph2_bug (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_i,
    input  logic [11:0] addr_i,
    input  logic        we_i,
    input  logic [31:0] data_i,
    output logic [31:0] data_o,
    output logic        irq_o,
    input  logic        iack_i
);
    typedef enum logic [1:0] { S_IDLE = 2'd0, S_SUM = 2'd1, S_INT = 2'd2 } state_e;
    state_e             st, nxt;
    logic signed [31:0] opA [0:2];
    logic signed [31:0] opB [0:2];
    logic signed [31:0] result;
    logic               start;

    always_comb begin
        nxt = st;
        unique case (st)
            S_IDLE:  if (start)  nxt = S_SUM;
            S_SUM:   nxt = S_INT;
            S_INT:   if (iack_i) nxt = S_IDLE;
            default: nxt = S_IDLE;
        endcase
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            st <= S_IDLE; result <= '0; start <= 1'b0; data_o <= '0; irq_o <= 1'b0;
            for (int i = 0; i < 3; i++) begin opA[i] <= '0; opB[i] <= '0; end
        end else begin
            st <= nxt;
            if (st == S_SUM) begin
                result <= (opA[0] * opB[0]) + (opA[1] * opB[1]) + (opA[2] * opB[2]);
                // BUG 2: start is not self-cleared -> spurious re-trigger after iack!
            end
            irq_o <= (st == S_INT);

            if (en_i && we_i) begin
                unique case (addr_i)
                    12'h000: opA[0] <= $signed(data_i);
                    // BUG 1: Off-by-4 byte-vs-word offsets (001/002 instead of 004/008)!
                    12'h001: opA[1] <= $signed(data_i);
                    12'h002: opA[2] <= $signed(data_i);
                    12'h100: opB[0] <= $signed(data_i);
                    12'h101: opB[1] <= $signed(data_i);
                    12'h102: opB[2] <= $signed(data_i);
                    12'h300: start  <= data_i[0];
                    default: ;
                endcase
            end else if (en_i && !we_i) begin
                if (addr_i == 12'h200) data_o <= $unsigned(result);
                else                   data_o <= '0;
            end
        end
    end
endmodule
""",
        "solutionDut": """module rs5_periph2_bug (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_i,
    input  logic [11:0] addr_i,
    input  logic        we_i,
    input  logic [31:0] data_i,
    output logic [31:0] data_o,
    output logic        irq_o,
    input  logic        iack_i
);
    typedef enum logic [1:0] { S_IDLE = 2'd0, S_SUM = 2'd1, S_INT = 2'd2 } state_e;
    state_e             st, nxt;
    logic signed [31:0] opA [0:2];
    logic signed [31:0] opB [0:2];
    logic signed [31:0] result;
    logic               start;

    always_comb begin
        nxt = st;
        unique case (st)
            S_IDLE:  if (start)  nxt = S_SUM;
            S_SUM:   nxt = S_INT;
            S_INT:   if (iack_i) nxt = S_IDLE;
            default: nxt = S_IDLE;
        endcase
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            st <= S_IDLE; result <= '0; start <= 1'b0; data_o <= '0; irq_o <= 1'b0;
            for (int i = 0; i < 3; i++) begin opA[i] <= '0; opB[i] <= '0; end
        end else begin
            st <= nxt;
            if (st == S_SUM) begin
                result <= (opA[0] * opB[0]) + (opA[1] * opB[1]) + (opA[2] * opB[2]);
                start  <= 1'b0;
            end
            irq_o <= (st == S_INT);

            if (en_i && we_i) begin
                unique case (addr_i)
                    12'h000: opA[0] <= $signed(data_i);
                    12'h004: opA[1] <= $signed(data_i);
                    12'h008: opA[2] <= $signed(data_i);
                    12'h100: opB[0] <= $signed(data_i);
                    12'h104: opB[1] <= $signed(data_i);
                    12'h108: opB[2] <= $signed(data_i);
                    12'h300: start  <= data_i[0];
                    default: ;
                endcase
            end else if (en_i && !we_i) begin
                if (addr_i == 12'h200) data_o <= $unsigned(result);
                else                   data_o <= '0;
            end
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, en_i = 0, we_i = 0, irq_o, iack_i = 0;
    logic [11:0] addr_i = 0;
    logic [31:0] data_i = 0, data_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_periph2_bug dut (.clk(clk), .reset_n(reset_n), .en_i(en_i), .addr_i(addr_i), .we_i(we_i), .data_i(data_i), .data_o(data_o), .irq_o(irq_o), .iack_i(iack_i));

    task automatic wr(input logic [11:0] a, input int d);
        @(negedge clk); en_i = 1; we_i = 1; addr_i = a; data_i = d;
        @(posedge clk);
        @(negedge clk); en_i = 0; we_i = 0;
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        wr(12'h000, 1); wr(12'h004, 2); wr(12'h008, 3);
        wr(12'h100, 4); wr(12'h104, 5); wr(12'h108, 6);
        wr(12'h300, 1);
        repeat (3) @(posedge clk); #1;
        @(negedge clk); en_i = 1; we_i = 0; addr_i = 12'h200;
        @(posedge clk); #1;
        if ($signed(data_o) !== 32) begin $display("FAIL t=%0t: dot=%0d (exp 32)", $time, $signed(data_o)); fails++; end
        @(negedge clk); en_i = 0; iack_i = 1; @(posedge clk);
        @(negedge clk); iack_i = 0;
        repeat (4) @(posedge clk); #1;
        if (irq_o !== 1'b0) begin $display("FAIL t=%0t: spurious re-trigger irq_o=1!", $time); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Offset & self-clear start bugs resolved!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"12'h004", "message": "Fix byte-addressed offset 12'h004"},
                {"pattern": r"12'h008", "message": "Fix byte-addressed offset 12'h008"},
                {"pattern": r"start\s*<=\s*1'b0", "message": "Auto-clear start <= 1'b0 in S_SUM"},
            ],
            "forbidden": [
                {"pattern": r"12'h001", "message": "Remove broken offset 12'h001"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M16.4",
        "moduleId": 16,
        "code": "M16.4",
        "kind": "design",
        "badge": "Area/Latency Trade-Off",
        "difficulty": "Capstone",
        "title": "Scalable Parameterized Multi-Cycle MAC Accelerator (`VEC_LEN = 4`)",
        "topModule": "rs5_mac_param",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "start_i", "iack_i", "irq_o", "result_o"],
        "compareSignals": ["irq_o", "result_o"],
        "statement": (
            "In `M16.2`, computing `opA[0]*opB[0] + opA[1]*opB[1] + opA[2]*opB[2]` in 1 cycle synthesized **3 parallel 32-bit multipliers**! "
            "Now scale to `parameter int VEC_LEN = 4` using **ONE shared MAC multiplier** over `VEC_LEN` cycles (`S_IDLE → S_MAC → S_INT`):\n"
            "* Write `opA[idx]` (`idx = addr_i[3:2]` when `addr_i[11:8] == 4'h0`) and `opB[idx]` (`addr_i[11:8] == 4'h1`).\n"
            "* On `start_i` in `S_IDLE`: clear `acc <= '0`, `mac_idx <= '0`, enter `S_MAC`.\n"
            "* In `S_MAC`: accumulate `acc <= acc + (opA[mac_idx] * opB[mac_idx])`, increment `mac_idx`; when `mac_idx == VEC_LEN - 1`, transition to `S_INT` (`irq_o = 1`, `result_o = acc`), clearing back to `S_IDLE` on `iack_i`!\n"
            "* Check **Stage 5 (Yosys Synthesis)**: ONLY **1 `$mul`** cell for ANY `VEC_LEN`!"
        ),
        "intuition": (
            "Time-multiplexing a single DSP multiplier across `VEC_LEN` cycles is the core area-vs-latency trade-off in real ASIC/FPGA CNN/AI accelerators!"
        ),
        "hints": [
            "Use `localparam int IDX_W = $clog2(VEC_LEN);` and compare `mac_idx == IDX_W'(VEC_LEN - 1)` (or `mac_idx == 2'd3` for `VEC_LEN=4`)."
        ],
        "triageNotes": [
            "Stage 5 (Yosys): Confirm Yosys reports only `1 $mul` cell instead of 4!"
        ],
        "starterDut": """module rs5_mac_param #(
    parameter int VEC_LEN = 4
) (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        we_i,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [11:0] addr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [31:0] data_i,
    input  logic        start_i,
    input  logic        iack_i,
    output logic        irq_o,
    output logic [31:0] result_o
);
    localparam int IDX_W = (VEC_LEN > 1) ? $clog2(VEC_LEN) : 1;
    typedef enum logic [1:0] { S_IDLE = 2'd0, S_MAC = 2'd1, S_INT = 2'd2 } state_e;
    state_e             st, nxt;
    logic signed [31:0] opA [0:VEC_LEN-1];
    logic signed [31:0] opB [0:VEC_LEN-1];
    logic signed [31:0] acc;
    logic [IDX_W-1:0]   mac_idx;

    // TODO: Implement 1-multiplier iterative MAC FSM over 0..VEC_LEN-1
    always_comb nxt = S_IDLE;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            st <= S_IDLE; acc <= '0; mac_idx <= '0;
            for (int i = 0; i < VEC_LEN; i++) begin opA[i] <= '0; opB[i] <= '0; end
        end else begin
            st <= nxt;
        end
    end

    assign irq_o    = (st == S_INT);
    assign result_o = $unsigned(acc);
endmodule
""",
        "solutionDut": """module rs5_mac_param #(
    parameter int VEC_LEN = 4
) (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        we_i,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [11:0] addr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [31:0] data_i,
    input  logic        start_i,
    input  logic        iack_i,
    output logic        irq_o,
    output logic [31:0] result_o
);
    localparam int IDX_W = (VEC_LEN > 1) ? $clog2(VEC_LEN) : 1;
    localparam logic [IDX_W-1:0] LAST_IDX = IDX_W'(VEC_LEN - 1);

    typedef enum logic [1:0] { S_IDLE = 2'd0, S_MAC = 2'd1, S_INT = 2'd2 } state_e;
    state_e             st, nxt;
    logic signed [31:0] opA [0:VEC_LEN-1];
    logic signed [31:0] opB [0:VEC_LEN-1];
    logic signed [31:0] acc;
    logic [IDX_W-1:0]   mac_idx;

    always_comb begin
        nxt = st;
        unique case (st)
            S_IDLE:  if (start_i)              nxt = S_MAC;
            S_MAC:   if (mac_idx == LAST_IDX)  nxt = S_INT;
            S_INT:   if (iack_i)               nxt = S_IDLE;
            default:                           nxt = S_IDLE;
        endcase
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            st <= S_IDLE; acc <= '0; mac_idx <= '0;
            for (int i = 0; i < VEC_LEN; i++) begin opA[i] <= '0; opB[i] <= '0; end
        end else begin
            st <= nxt;
            if (we_i) begin
                if      (addr_i[11:8] == 4'h0) opA[addr_i[IDX_W+1:2]] <= $signed(data_i);
                else if (addr_i[11:8] == 4'h1) opB[addr_i[IDX_W+1:2]] <= $signed(data_i);
            end
            if (st == S_IDLE && start_i) begin
                acc     <= '0;
                mac_idx <= '0;
            end else if (st == S_MAC) begin
                acc     <= acc + (opA[mac_idx] * opB[mac_idx]);
                mac_idx <= mac_idx + IDX_W'(1);
            end
        end
    end

    assign irq_o    = (st == S_INT);
    assign result_o = $unsigned(acc);
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, we_i = 0, start_i = 0, iack_i = 0, irq_o;
    logic [11:0] addr_i = 0;
    logic [31:0] data_i = 0, result_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_mac_param #(.VEC_LEN(4)) dut (
        .clk(clk), .reset_n(reset_n), .we_i(we_i), .addr_i(addr_i), .data_i(data_i),
        .start_i(start_i), .iack_i(iack_i), .irq_o(irq_o), .result_o(result_o)
    );

    task automatic wr(input logic [11:0] a, input int d);
        @(negedge clk); we_i = 1; addr_i = a; data_i = d;
        @(posedge clk);
        @(negedge clk); we_i = 0;
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        // (1, -2, 3, 4) . (5, 6, -7, 8) = 5 - 12 - 21 + 32 = 4
        wr(12'h000, 1); wr(12'h004, -2); wr(12'h008,  3); wr(12'h00C, 4);
        wr(12'h100, 5); wr(12'h104,  6); wr(12'h108, -7); wr(12'h10C, 8);
        @(negedge clk); start_i = 1; @(posedge clk);
        @(negedge clk); start_i = 0;
        repeat (4) @(posedge clk); #1;
        if (irq_o !== 1'b1 || $signed(result_o) !== 4) begin
            $display("FAIL t=%0t: irq=%b res=%0d (exp 1 4)", $time, irq_o, $signed(result_o)); fails++;
        end
        @(negedge clk); iack_i = 1; @(posedge clk); #1;
        if (irq_o !== 1'b0) begin $display("FAIL t=%0t: irq did not clear", $time); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Parameterized 1-multiplier MAC accelerator verified!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"opA\s*\[\s*mac_idx\s*\]\s*\*\s*opB\s*\[\s*mac_idx\s*\]", "message": "Single time-multiplexed MAC multiply"},
                {"pattern": r"S_MAC", "message": "Iterate over VEC_LEN in S_MAC state"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# PART V MODULES (M14 – M16)
# =============================================================================

PART5_MODULES: List[Dict[str, Any]] = [
    {
        "id": 14,
        "part": 5,
        "code": "PART V · M14",
        "pillar": "RS5 Architecture",
        "status": "ready",
        "title": "RS5 4-Stage Pipeline Architecture & 6-Event Interrupt Waveforms",
        "subtitle": "Synthesizing Parts I–IV across the full RS5 processor (`IF → ID → XU → WB`), hazard forwarding, V3 Pipeline & Bus Explorer, and `RS5_3.pdf` Events 1–6.",
        "sources": "RS5_1.pdf Slides 14–36 · RS5_3.pdf Slides 28–33 · RS5/rtl/RS5.sv",
        "visualizerId": "v3-rs5-pipeline",
        "exercises": [e["id"] for e in M14_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch6 - Part 1: RISC-V Architecture Introduction",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "7tM4XkqoFro",
                "url": "https://www.youtube.com/watch?v=7tM4XkqoFro",
                "whyWatch": "Walkthrough of the RV32I base ISA and modular RISC-V extensions that RS5 implements.",
            },
            {
                "title": "RISC V Pipeline Part Two: Hazard Detection and Forwarding",
                "author": "Gedare Bloom",
                "duration": "Lecture",
                "youtubeId": "Ne1qdOUpwHo",
                "url": "https://www.youtube.com/watch?v=Ne1qdOUpwHo",
                "whyWatch": "Clarifies ALU-to-ALU forwarding vs. load-use 1-cycle bubbles — matching RS5's `decode.sv` hazard unit.",
            },
            {
                "title": "Lecture 9: Designing & Implementation of Hazard Unit",
                "author": "RISC-V: From Transistors to AI",
                "duration": "RTL Walkthrough",
                "youtubeId": "79sveBM0OsU",
                "url": "https://www.youtube.com/watch?v=79sveBM0OsU",
                "whyWatch": "Hardware-level walkthrough of forwarding muxes and pipeline stall/flush wiring.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "14.1 · RS5_1.pdf Slides 14–25",
                "title": "End-to-End Map of `RS5.sv`: `IF → ID → XU → WB` + PLIC & RTC",
                "body": (
                    "Every single component you built in Parts I–IV lives inside `gaph-pucrs/RS5`:\n"
                    "• **IF (`fetch.sv`):** PC mux + instruction queue + `imem` request.\n"
                    "• **ID (`decode.sv` + `regbank.sv`):** RV32I field slicing (M1), `unique case` decoders (M3), 32×32 regfile with `x0` guard (M7), forwarding muxes & load-use stall bubble (M6, M14).\n"
                    "• **XU (`execute.sv` + `mul.sv`/`div.sv`/`CSRBank.sv`):** Core ALU + custom `NOR`/`ADD8S` (M4, M15), multi-cycle one-hot FSMs asserting `hold_o` (M8), and CSR trap control.\n"
                    "• **WB (`mem_access.sv` + `retire.sv`):** Synchronous D-MEM read muxing (M5) and writeback into `regbank.sv`."
                ),
                "rs5Twin": {
                    "file": "RS5/rtl/RS5.sv:101–140 & RS5_3.pdf Slides 28–33",
                    "title": "In Real RS5 → 6-Event Peripheral Interrupt Sequence",
                    "code": (
                        "// Event 1: SW writes opA (0x9000_0000)\n"
                        "// Event 2: SW writes opB (0x9000_0100)\n"
                        "// Event 3: SW writes start=1 (0x9000_0300) -> S_SUM -> S_INT -> irq=1\n"
                        "// Event 4: PLIC alerts CPU -> trap.c reads result (0x9000_0200)\n"
                        "// Event 5: SW clears start=0 (periph_stop)\n"
                        "// Event 6: PLIC completes claim -> pulses iack=1 -> S_IDLE!"
                    ),
                    "note": "Step through BOTH the 4-stage pipeline AND the 6-event interrupt sequence interactively in **V3 Explorer** below!",
                },
            },
        ],
    },
    {
        "id": 15,
        "part": 5,
        "code": "PART V · M15",
        "pillar": "RS5 Capstone I",
        "status": "ready",
        "title": "RS5 Capstone I: Custom Pipeline Instructions (`NOR` & `ADD8S`)",
        "subtitle": "Complete end-to-end Tutorial 2 (`RS5_2.pdf`) hardware track: extending `RS5_pkg.sv` → `decode.sv` → `ID/EX` → `execute.sv` for `NOR`, `ADD8S`, and brand-new `SUB8S`.",
        "sources": "RS5_2.pdf (Complete Tutorial 2: Slides 4–34) · rtl/RS5_pkg.sv, decode.sv, execute.sv",
        "visualizerId": None,
        "exercises": [e["id"] for e in M15_EXERCISES],
        "videos": [
            {
                "title": "Part I: An Introduction to the RISC-V Architecture",
                "author": "SiFive",
                "duration": "Architecture Talk",
                "youtubeId": "m8DqCTogb8w",
                "url": "https://www.youtube.com/watch?v=m8DqCTogb8w",
                "whyWatch": "Explains RISC-V's clean opcode/funct3/funct7 encoding space designed specifically for custom extensions like `NOR` and `ADD8S`.",
            },
            {
                "title": "DDCA Ch5 - Part 7: ALUs",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "WXMf0y4NoBw",
                "url": "https://www.youtube.com/watch?v=WXMf0y4NoBw",
                "whyWatch": "Reinforces how custom functional units plug cleanly into an ALU result multiplexer.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "15.1 · RS5_2.pdf Complete Hardware Recipe",
                "title": "The 3-File RS5 Custom Instruction Checklist (`RS5_pkg` → `decode` → `execute`)",
                "body": (
                    "Adding ANY custom R-type instruction to `gaph-pucrs/RS5` follows one clean 3-file recipe:\n"
                    "1. **`rtl/RS5_pkg.sv`:** Add the operation to `iType_e` AND add its decoded flag (`is_nor` / `is_add8s`) to `exec_ctrl_t`.\n"
                    "2. **`rtl/decode.sv`:** Decode `{funct7, funct3}` (`NOR` = `10'b0100000_110`, `ADD8S` = `10'b0001000_000`), set the flag AND remember **`rd_we = 1'b1`**!\n"
                    "3. **`rtl/execute.sv`:** Compute the combinational result (`~(op1 | op2)` or 4 parallel 9-bit clamped sums) and wire it into the `result` mux — then verify with Verilator `-Wall`, Icarus VCDs, and Yosys 0-latch synthesis!"
                ),
            },
        ],
    },
    {
        "id": 16,
        "part": 5,
        "code": "PART V · M16",
        "pillar": "RS5 Capstone II",
        "status": "ready",
        "title": "RS5 Capstone II: MMIO Peripherals & Signed Dot-Product Accelerator (`periph2.sv`)",
        "subtitle": "Complete end-to-end Tutorial 3 (`RS5_3.pdf`) hardware track: `periph.sv`, the official 6-vector signed `periph2.sv` Dot-Product Accelerator & a scalable 1-MAC architecture.",
        "sources": "RS5_3.pdf (Complete Tutorial 3: Slides 4–43) · sim/testbench.sv & rtl/plic.sv",
        "visualizerId": None,
        "exercises": [e["id"] for e in M16_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch9 - Part 3: Memory-Mapped I/O",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "eq7XDJEq_k8",
                "url": "https://www.youtube.com/watch?v=eq7XDJEq_k8",
                "whyWatch": "Directly explains the memory-mapped address decoder, write-enable gating, and read-data multiplexer architecture used in `RS5_3.pdf`.",
            },
            {
                "title": "DDCA Ch9 - Part 1: Embedded Systems Introduction",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "EZID65YxdVI",
                "url": "https://www.youtube.com/watch?v=EZID65YxdVI",
                "whyWatch": "Shows how hardware accelerators offload compute kernels (like CNN dot products) from a RISC-V processor via MMIO & interrupts.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "16.1 · RS5_3.pdf Complete Peripheral & Accelerator Recipe",
                "title": "Scaling From `periph.sv` to Signed Offset-Addressed `periph2.sv` & Multi-Cycle MACs",
                "body": (
                    "Tutorial 3 (`RS5_3.pdf`) builds a full SoC hardware accelerator in three clean evolutions — and you implement **all three** in M16:\n"
                    "1. **`periph.sv` (M16.1):** Scalar `opA` (`12'h000`), `opB` (`12'h100`), read-only `result` (`12'h200`), `start` (`12'h300`), 3-state FSM (`S_IDLE → S_SUM → S_INT`), PLIC `irq`/`iack`.\n"
                    "2. **`periph2.sv` (M16.2):** Unpacked signed arrays `logic signed [31:0] opA[0:2], opB[0:2]` written at word-aligned byte offsets (`000/004/008`, `100/104/108`), verified against ALL 6 official `RS5_3.pdf` Slide 41 vectors (`32, 2, 0, 6, -3, -33750`)!\n"
                    "3. **Parameterized 1-MAC Accelerator (M16.4):** Time-multiplexes ONE multiplier across `VEC_LEN` cycles — check Yosys to see the dramatic silicon area reduction!"
                ),
            },
        ],
    },
]

ALL_PART5_EXERCISES: List[Dict[str, Any]] = M14_EXERCISES + M15_EXERCISES + M16_EXERCISES


def _hydrate_baked_vcds() -> None:
    import json
    import os
    vcd_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "part5_vcds.json")
    if not os.path.isfile(vcd_path):
        return
    try:
        with open(vcd_path, "r", encoding="utf-8") as f:
            baked = json.load(f)
        for ex in ALL_PART5_EXERCISES:
            entry = baked.get(ex["id"])
            if entry:
                if entry.get("goldenVcd"):
                    ex["goldenVcd"] = entry["goldenVcd"]
                if entry.get("starterVcd"):
                    ex["starterVcd"] = entry["starterVcd"]
    except Exception:
        pass


_hydrate_baked_vcds()
