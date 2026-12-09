#!/usr/bin/env python3
"""
Part IV Curriculum Data (ROADMAP v2.0) — Modules 12–13 (8 Full Exercises)
Verification Craft (Bus-Task TBs, Scoreboards, $readmemh, Assertions) & Defensive RTL (Sim-Synth Mismatches & Verilator Linting).
"""

from __future__ import annotations

from typing import Any, Dict, List

# =============================================================================
# MODULE 12 EXERCISES (M12.1 – M12.4) — Bus-Task Testbenches, File I/O & SVA
# =============================================================================

M12_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M12.1",
        "moduleId": 12,
        "code": "M12.1",
        "kind": "drill",
        "badge": "TB Authoring",
        "difficulty": "Intermediate",
        "title": "Reusable `bus_write`/`bus_read_check` Task-Based MMIO Testbench",
        "topModule": "mmio_adder_reg",
        "editTarget": "tb",
        "waveformSignals": ["clk", "reset_n", "en_i", "we_i", "addr_i", "wdata_i", "rdata_o"],
        "compareSignals": ["rdata_o"],
        "statement": (
            "Professional verification engineers encapsulate bus protocols into reusable **`task automatic`** drivers instead of copy-pasting `@(posedge clk)` 50 times!\n\n"
            "You are given an MMIO slave `mmio_adder_reg`: `4'h0` = `opA` (R/W), `4'h4` = `opB` (R/W), `4'h8` = `opA + opB` (Read-Only).\n"
            "Complete `tb.sv` with `bus_write(addr, val)` and `bus_read_check(addr, exp)` to write BOTH `opA` (`4'h0`) and `opB` (`4'h4`), read back `4'h8`, and verify `opA + opB` using 4-state `===`!\n"
            "**Mutation Grader:** Must pass golden DUT AND catch a mutant that ignores writes to `4'h4` (`opB`)!"
        ),
        "intuition": (
            "Always declare TB tasks `task automatic` so local variables are stack-allocated per call rather than statically shared!"
        ),
        "hints": [
            "In `bus_write(a, d)`: drive `en_i=1, we_i=1, addr_i=a, wdata_i=d` on `@(negedge clk)`, wait `@(posedge clk)`, then deassert `en_i=0, we_i=0` on `@(negedge clk)`.",
            "In `bus_read_check(a, exp)`: drive `en_i=1, we_i=0, addr_i=a` on `@(negedge clk)`, wait `@(posedge clk); #1;`, assert `rdata_o === exp`!"
        ],
        "triageNotes": [
            "Stage 2 (Mutation Test): Verify your TB writes non-zero `opB` to `4'h4` and asserts `rdata_o === (opA + opB)` at `4'h8`."
        ],
        "solutionDut": """module mmio_adder_reg (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_i,
    input  logic        we_i,
    input  logic [ 3:0] addr_i,
    input  logic [31:0] wdata_i,
    output logic [31:0] rdata_o
);
    logic [31:0] op_a, op_b;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            op_a    <= '0;
            op_b    <= '0;
            rdata_o <= '0;
        end else if (en_i) begin
            if (we_i) begin
                unique case (addr_i)
                    4'h0:    op_a <= wdata_i;
                    4'h4:    op_b <= wdata_i;
                    default: ;
                endcase
            end else begin
                unique case (addr_i)
                    4'h0:    rdata_o <= op_a;
                    4'h4:    rdata_o <= op_b;
                    4'h8:    rdata_o <= op_a + op_b;
                    default: rdata_o <= '0;
                endcase
            end
        end
    end
endmodule
""",
        "buggyDut": """module mmio_adder_reg (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_i,
    input  logic        we_i,
    input  logic [ 3:0] addr_i,
    input  logic [31:0] wdata_i,
    output logic [31:0] rdata_o
);
    logic [31:0] op_a, op_b;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            op_a    <= '0;
            op_b    <= '0;
            rdata_o <= '0;
        end else if (en_i) begin
            if (we_i) begin
                unique case (addr_i)
                    4'h0:    op_a <= wdata_i;
                    // MUTANT: drops writes to 4'h4 (op_b)!
                    default: ;
                endcase
            end else begin
                unique case (addr_i)
                    4'h0:    rdata_o <= op_a;
                    4'h4:    rdata_o <= op_b;
                    4'h8:    rdata_o <= op_a + op_b;
                    default: rdata_o <= '0;
                endcase
            end
        end
    end
endmodule
""",
        "starterDut": """// Read-only DUT reference — edit the `tb.sv` tab!
module mmio_adder_reg (
    input  logic        clk,
    input  logic        reset_n,
    input  logic        en_i,
    input  logic        we_i,
    input  logic [ 3:0] addr_i,
    input  logic [31:0] wdata_i,
    output logic [31:0] rdata_o
);
    logic [31:0] op_a, op_b;
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin op_a <= '0; op_b <= '0; rdata_o <= '0; end
        else if (en_i) begin
            if (we_i) begin
                unique case (addr_i)
                    4'h0: op_a <= wdata_i;
                    4'h4: op_b <= wdata_i;
                    default: ;
                endcase
            end else begin
                unique case (addr_i)
                    4'h0: rdata_o <= op_a;
                    4'h4: rdata_o <= op_b;
                    4'h8: rdata_o <= op_a + op_b;
                    default: rdata_o <= '0;
                endcase
            end
        end
    end
endmodule
""",
        "starterTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, en_i = 0, we_i = 0;
    logic [ 3:0] addr_i = 0;
    logic [31:0] wdata_i = 0, rdata_o;
    int fails = 0;

    always #5 clk = ~clk;
    mmio_adder_reg dut (.clk(clk), .reset_n(reset_n), .en_i(en_i), .we_i(we_i), .addr_i(addr_i), .wdata_i(wdata_i), .rdata_o(rdata_o));

    task automatic bus_write(input logic [3:0] a, input logic [31:0] d);
        @(negedge clk); en_i = 1; we_i = 1; addr_i = a; wdata_i = d;
        @(posedge clk);
        @(negedge clk); en_i = 0; we_i = 0;
    endtask

    // TODO: Add bus_read_check(addr, exp) and test opA (4'h0), opB (4'h4), and sum (4'h8)!
    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        bus_write(4'h0, 32'd10);
        if (fails == 0) $display("ALL_TESTS_PASSED");
        $finish;
    end
endmodule
""",
        "solutionTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, reset_n = 0, en_i = 0, we_i = 0;
    logic [ 3:0] addr_i = 0;
    logic [31:0] wdata_i = 0, rdata_o;
    int fails = 0;

    always #5 clk = ~clk;
    mmio_adder_reg dut (.clk(clk), .reset_n(reset_n), .en_i(en_i), .we_i(we_i), .addr_i(addr_i), .wdata_i(wdata_i), .rdata_o(rdata_o));

    task automatic bus_write(input logic [3:0] a, input logic [31:0] d);
        @(negedge clk); en_i = 1; we_i = 1; addr_i = a; wdata_i = d;
        @(posedge clk);
        @(negedge clk); en_i = 0; we_i = 0;
    endtask

    task automatic bus_read_check(input logic [3:0] a, input logic [31:0] exp);
        @(negedge clk); en_i = 1; we_i = 0; addr_i = a;
        @(posedge clk); #1;
        assert (rdata_o === exp)
        else begin
            $display("FAIL t=%0t: addr=%h rdata=%0d (exp %0d)", $time, a, rdata_o, exp);
            fails++;
        end
        @(negedge clk); en_i = 0;
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        bus_write(4'h0, 32'd125);
        bus_write(4'h4, 32'd375);
        bus_read_check(4'h0, 32'd125);
        bus_read_check(4'h4, 32'd375);
        bus_read_check(4'h8, 32'd500);
        if (fails == 0) $display("ALL_TESTS_PASSED");
        $finish;
    end
endmodule
""",
        "gradeTb": "",
        "standaloneChecks": {
            "required": [
                {"pattern": r"task\s+automatic\s+bus_read", "message": "Implement reusable task automatic bus_read_check"},
                {"pattern": r"bus_write\s*\(\s*4'h4", "message": "Write non-zero operand to 4'h4 (opB)"},
                {"pattern": r"4'h8", "message": "Read & check sum at 4'h8"},
                {"pattern": r"===|!==", "message": "Use 4-state equality check"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M12.2",
        "moduleId": 12,
        "code": "M12.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Fix the False-Passing Testbench (`!=` Missing `X` Outputs!)",
        "topModule": "sync_flag_reg",
        "editTarget": "tb",
        "waveformSignals": ["clk", "reset_n", "set_i", "flag_o"],
        "compareSignals": ["flag_o"],
        "statement": (
            "The starter testbench checks `if (flag_o != 1'b0) $display(\"FAIL\");` during reset — **AND IT FALSELY PASSES EVEN WHEN THE MUTANT LEAVES `flag_o === 1'bx`!**\n"
            "Why?! Because in SystemVerilog, `1'bx != 1'b0` evaluates to `1'bx` (which `if (...)` treats as **FALSE**, skipping the `FAIL` branch completely!).\n\n"
            "Fix `tb.sv` to use 4-state case inequality (`!==` or `assert (flag_o === 1'b0)`) right after reset AND after `set_i = 1`, so it passes golden AND catches the unreset `X`-leaking mutant!"
        ),
        "intuition": (
            "This is one of the deadliest verification bugs in industry: `if (got != exp)` silently ignores `X`! **ALWAYS** write `if (got !== exp)` or `assert (got === exp)` in testbenches!"
        ),
        "hints": [
            "Replace `if (flag_o != 1'b0)` with `if (flag_o !== 1'b0)` (and `if (flag_o !== 1'b1)` after setting `set_i = 1`)."
        ],
        "triageNotes": [
            "Stage 4 (4-State Audit): Your fixed TB must fail the mutant DUT whose `flag_o` stays `X` during reset."
        ],
        "solutionDut": """module sync_flag_reg (
    input  logic clk,
    input  logic reset_n,
    input  logic set_i,
    output logic flag_o
);
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) flag_o <= 1'b0;
        else if (set_i) flag_o <= 1'b1;
    end
endmodule
""",
        "buggyDut": """module sync_flag_reg (
    input  logic clk,
    input  logic reset_n,
    input  logic set_i,
    output logic flag_o
);
    // MUTANT: forgets to reset flag_o -> flag_o is X after reset!
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) ;
        else if (set_i) flag_o <= 1'b1;
    end
endmodule
""",
        "starterDut": """// Read-only DUT reference — edit the `tb.sv` tab!
module sync_flag_reg (
    input  logic clk,
    input  logic reset_n,
    input  logic set_i,
    output logic flag_o
);
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) flag_o <= 1'b0;
        else if (set_i) flag_o <= 1'b1;
    end
endmodule
""",
        "starterTb": """`timescale 1ns/1ps
module tb;
    logic clk = 0, reset_n = 0, set_i = 0, flag_o;
    int fails = 0;

    always #5 clk = ~clk;
    sync_flag_reg dut (.clk(clk), .reset_n(reset_n), .set_i(set_i), .flag_o(flag_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #7;
        // BUG: 1'bx != 1'b0 evaluates to X (FALSE), so X outputs silently pass!
        if (flag_o != 1'b0) begin
            $display("FAIL t=%0t: flag_o=%b during reset", $time, flag_o);
            fails++;
        end
        @(negedge clk); reset_n = 1; set_i = 1;
        @(posedge clk); #1;
        if (flag_o != 1'b1) begin
            $display("FAIL t=%0t: flag_o=%b after set", $time, flag_o);
            fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED");
        $finish;
    end
endmodule
""",
        "solutionTb": """`timescale 1ns/1ps
module tb;
    logic clk = 0, reset_n = 0, set_i = 0, flag_o;
    int fails = 0;

    always #5 clk = ~clk;
    sync_flag_reg dut (.clk(clk), .reset_n(reset_n), .set_i(set_i), .flag_o(flag_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #7;
        if (flag_o !== 1'b0) begin
            $display("FAIL t=%0t: flag_o=%b during reset (exp 0)", $time, flag_o);
            fails++;
        end
        @(negedge clk); reset_n = 1; set_i = 1;
        @(posedge clk); #1;
        if (flag_o !== 1'b1) begin
            $display("FAIL t=%0t: flag_o=%b after set (exp 1)", $time, flag_o);
            fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED");
        $finish;
    end
endmodule
""",
        "gradeTb": "",
        "standaloneChecks": {
            "required": [
                {"pattern": r"flag_o\s*(!==|===)\s*1'b0", "message": "Use 4-state !== / === for reset check"},
                {"pattern": r"flag_o\s*(!==|===)\s*1'b1", "message": "Use 4-state !== / === for set check"},
            ],
            "forbidden": [
                {"pattern": r"flag_o\s*!=\s*1'b0", "message": "Remove 2-state != comparison that misses X!"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M12.3",
        "moduleId": 12,
        "code": "M12.3",
        "kind": "design",
        "badge": "File I/O Drill",
        "difficulty": "Intermediate",
        "title": "Hex Program ROM Loaded via `$readmemh`",
        "topModule": "rom_readmemh",
        "editTarget": "dut",
        "waveformSignals": ["clk", "addr_i", "instr_o"],
        "compareSignals": ["instr_o"],
        "dataFiles": {
            "prog.hex": "00100093\n00208113\n002081B3\n00000013\n",
        },
        "statement": (
            "Just like FPGA boot ROMs and RS5's `RAM_mem.sv` load compiled RISC-V firmware binaries into memory arrays, implement `rom_readmemh`:\n"
            "* Declare `logic [31:0] rom [0:3];`.\n"
            "* Initialize `rom` from file `\"prog.hex\"` using `initial $readmemh(\"prog.hex\", rom);` (`prog.hex` contains 4 RV32I instructions: `00100093`, `00208113`, `002081B3`, `00000013`).\n"
            "* Perform a synchronous registered read `always_ff @(posedge clk) instr_o <= rom[addr_i];`."
        ),
        "intuition": (
            "`$readmemh` is both simulation-standard AND FPGA-synthesizable (Vivado/Yosys infer pre-initialized BRAM from `initial $readmemh(...)`) — while on ASICs, `initial` is simulation-only!"
        ),
        "hints": [
            "`initial $readmemh(\"prog.hex\", rom);` followed by `always_ff @(posedge clk) instr_o <= rom[addr_i];`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Confirm `addr_i = 0..3` returns `00100093`, `00208113`, `002081B3`, `00000013` with 1-cycle sync latency."
        ],
        "starterDut": """module rom_readmemh (
    input  logic        clk,
    input  logic [ 1:0] addr_i,
    output logic [31:0] instr_o
);
    logic [31:0] rom [0:3];

    // TODO: Load "prog.hex" via $readmemh and perform synchronous read instr_o <= rom[addr_i]
    always_ff @(posedge clk) begin
        instr_o <= '0;
    end
endmodule
""",
        "solutionDut": """module rom_readmemh (
    input  logic        clk,
    input  logic [ 1:0] addr_i,
    output logic [31:0] instr_o
);
    logic [31:0] rom [0:3];

    initial begin
        $readmemh("prog.hex", rom);
    end

    always_ff @(posedge clk) begin
        instr_o <= rom[addr_i];
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0;
    logic [ 1:0] addr_i = 0;
    logic [31:0] instr_o;
    int fails = 0;

    always #5 clk = ~clk;
    rom_readmemh dut (.clk(clk), .addr_i(addr_i), .instr_o(instr_o));

    task automatic check(input logic [1:0] a, input logic [31:0] exp);
        @(negedge clk); addr_i = a;
        @(posedge clk); #1;
        if (instr_o !== exp) begin
            $display("FAIL t=%0t: addr=%0d -> instr=%8h (exp %8h)", $time, a, instr_o, exp);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(2'd0, 32'h0010_0093);
        check(2'd1, 32'h0020_8113);
        check(2'd2, 32'h0020_81B3);
        check(2'd3, 32'h0000_0013);
        if (fails == 0) $display("ALL_TESTS_PASSED: $readmemh RV32I boot ROM verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"\$readmemh\s*\(\s*\"prog\.hex\"\s*,\s*rom\s*\)", "message": "Load prog.hex via $readmemh"},
                {"pattern": r"instr_o\s*<=\s*rom\s*\[\s*addr_i\s*\]", "message": "Synchronous ROM read"},
            ],
            "forbidden": [
                {"pattern": r"instr_o\s*<=\s*'0\s*;", "message": "instr_o still stubbed to '0"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M12.4",
        "moduleId": 12,
        "code": "M12.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "RS5 Byte-Addressed Simulation Memory (`sim/RAM_mem.sv` Core)",
        "topModule": "rs5_byte_ram",
        "editTarget": "dut",
        "waveformSignals": ["clk", "en_i", "we_i", "addr_i", "wdata_i", "rdata_o"],
        "compareSignals": ["rdata_o"],
        "statement": (
            "RS5's `sim/RAM_mem.sv` stores memory as a **byte array** (`logic [7:0] ram [0:31]`) so `$fread` loads raw RISC-V `.bin` files directly! "
            "Implement `rs5_byte_ram` (5-bit byte address `addr_i[4:0]`):\n"
            "* On `posedge clk`, when `en_i`:\n"
            "  * If `we_i != 4'b0000`: for `int i = 0; i < 4; i++`, if `we_i[i]`, write `ram[addr_i + i[4:0]] <= wdata_i[(8*i) +: 8]`.\n"
            "  * Else (`we_i == 4'b0000`): read 4 little-endian bytes `for (int i = 0; i < 4; i++) rdata_o[(8*i) +: 8] <= ram[addr_i + i[4:0]];`."
        ),
        "intuition": (
            "Notice writing `addr_i + i[4:0]` instead of `addr_i + i` eliminates the exact `WIDTHEXPAND` warning that RS5's `sim/RAM_mem.sv` had to silence with `/* verilator lint_off WIDTHEXPAND */`!"
        ),
        "hints": [
            "Use `addr_i + i[4:0]` (both 5 bits!) and `[(8*i) +: 8]` for both write and read loops."
        ],
        "triageNotes": [
            "Stage 1 (Lint): Confirm 0 `WIDTHEXPAND` warnings — cleaner than `lint_off`!"
        ],
        "starterDut": """module rs5_byte_ram (
    input  logic        clk,
    input  logic        en_i,
    input  logic [ 3:0] we_i,
    input  logic [ 4:0] addr_i,
    input  logic [31:0] wdata_i,
    output logic [31:0] rdata_o
);
    logic [7:0] ram [0:31];

    // TODO: Implement byte-addressed little-endian 4-byte write & read loops (sim/RAM_mem.sv)
    always_ff @(posedge clk) begin
        if (en_i) rdata_o <= '0;
    end
endmodule
""",
        "solutionDut": """module rs5_byte_ram (
    input  logic        clk,
    input  logic        en_i,
    input  logic [ 3:0] we_i,
    input  logic [ 4:0] addr_i,
    input  logic [31:0] wdata_i,
    output logic [31:0] rdata_o
);
    logic [7:0] ram [0:31];

    always_ff @(posedge clk) begin
        if (en_i) begin
            if (we_i != 4'b0000) begin
                for (int i = 0; i < 4; i++) begin
                    if (we_i[i]) ram[addr_i + i[4:0]] <= wdata_i[(8*i) +: 8];
                end
            end else begin
                for (int i = 0; i < 4; i++) begin
                    rdata_o[(8*i) +: 8] <= ram[addr_i + i[4:0]];
                end
            end
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        clk = 0, en_i = 0;
    logic [ 3:0] we_i = 0;
    logic [ 4:0] addr_i = 0;
    logic [31:0] wdata_i = 0, rdata_o;
    int fails = 0;

    always #5 clk = ~clk;
    rs5_byte_ram dut (.clk(clk), .en_i(en_i), .we_i(we_i), .addr_i(addr_i), .wdata_i(wdata_i), .rdata_o(rdata_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        // Write 32'hDEAD_BEEF at byte address 4
        @(negedge clk); en_i = 1; we_i = 4'b1111; addr_i = 5'd4; wdata_i = 32'hDEAD_BEEF;
        @(posedge clk); #1;
        // Overwrite byte 2 (0xAD -> 0x55) via we_i = 4'b0100
        @(negedge clk); en_i = 1; we_i = 4'b0100; addr_i = 5'd4; wdata_i = 32'h0055_0000;
        @(posedge clk); #1;
        // Read word back from byte address 4
        @(negedge clk); en_i = 1; we_i = 4'b0000; addr_i = 5'd4;
        @(posedge clk); #1;
        if (rdata_o !== 32'hDE55_BEEF) begin
            $display("FAIL t=%0t: rdata=%8h (exp DE55BEEF)", $time, rdata_o);
            fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 byte-addressed RAM_mem core verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"ram\s*\[\s*addr_i\s*\+", "message": "Byte-address ram[addr_i + i]"},
                {"pattern": r"\+:\s*8", "message": "Use indexed part-select +: 8 for byte lanes"},
            ],
            "forbidden": [
                {"pattern": r"if\s*\(\s*en_i\s*\)\s*rdata_o\s*<=\s*'0\s*;", "message": "rdata_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# MODULE 13 EXERCISES (M13.1 – M13.4) — Sim-Synth Mismatches & Verilator Linting
# =============================================================================

M13_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M13.1",
        "moduleId": 13,
        "code": "M13.1",
        "kind": "debug",
        "badge": "Cummings Gauntlet",
        "difficulty": "Intermediate",
        "title": "The Cummings & Mills Sim–Synth Mismatch Gauntlet (4 Traps)",
        "topModule": "cummings_gauntlet",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "sel_i", "din_i", "q_o"],
        "compareSignals": ["q_o"],
        "statement": (
            "Starter `cummings_gauntlet` packs **4 classic Cummings & Mills SNUG 1999 simulation-vs-synthesis mismatches** into 25 lines:\n"
            "1. `#2` delay inside synthesizable RTL (ignored by silicon!).\n"
            "2. Legacy `casex` (dangerously treats `X` as a don't-care wildcard!) → replace with `casez`.\n"
            "3. Missing `default:` in `always_comb` → inferred `$dlatch`.\n"
            "4. Blocking `=` in `always_ff` → `BLKSEQ` violation.\n\n"
            "Repair all four so Verilator, Icarus, and Yosys all pass 5/5 green!"
        ),
        "intuition": (
            "Every single one of these four constructs was banned in real ASIC/FPGA sign-off flows after causing expensive silicon respins."
        ),
        "hints": [
            "Remove `#2`, change `casex` → `casez`, add `default: next_val = '0;`, and change `=` → `<=` in `always_ff`."
        ],
        "triageNotes": [
            "Stage 1 & 5: Verilator + Yosys flag every single trap before you even open a waveform."
        ],
        "starterDut": """module cummings_gauntlet (
    input  logic       clk,
    input  logic       reset_n,
    input  logic [1:0] sel_i,
    input  logic [7:0] din_i,
    output logic [7:0] q_o
);
    logic [7:0] next_val;

    // BUG 1: casex treats X as wildcard! BUG 2: Missing default -> $dlatch!
    always_comb begin
        casex (sel_i)
            2'b1?: next_val = din_i + 8'd1;
            2'b01: next_val = ~din_i;
        endcase
    end

    // BUG 3: Blocking = in always_ff! BUG 4: #2 delay in synthesizable RTL!
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) q_o = '0;
        else          #2 q_o = next_val;
    end
endmodule
""",
        "solutionDut": """module cummings_gauntlet (
    input  logic       clk,
    input  logic       reset_n,
    input  logic [1:0] sel_i,
    input  logic [7:0] din_i,
    output logic [7:0] q_o
);
    logic [7:0] next_val;

    always_comb begin
        casez (sel_i)
            2'b1?:   next_val = din_i + 8'd1;
            2'b01:   next_val = ~din_i;
            default: next_val = '0;
        endcase
    end

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) q_o <= '0;
        else          q_o <= next_val;
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 0, reset_n = 0;
    logic [1:0] sel_i = 0;
    logic [7:0] din_i = 0, q_o;
    int fails = 0;

    always #5 clk = ~clk;
    cummings_gauntlet dut (.clk(clk), .reset_n(reset_n), .sel_i(sel_i), .din_i(din_i), .q_o(q_o));

    task automatic step(input logic [1:0] s, input logic [7:0] d, input logic [7:0] exp);
        @(negedge clk); sel_i = s; din_i = d;
        @(posedge clk); #1;
        if (q_o !== exp) begin $display("FAIL t=%0t: s=%2b d=%2h -> q=%2h (exp %2h)", $time, s, d, q_o, exp); fails++; end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        @(negedge clk); reset_n = 1;
        step(2'b10, 8'h10, 8'h11);
        step(2'b01, 8'h0F, 8'hF0);
        step(2'b00, 8'hAA, 8'h00);
        if (fails == 0) $display("ALL_TESTS_PASSED: All 4 Cummings/Mills traps defeated.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"\bcasez\b", "message": "Replace casex with casez"},
                {"pattern": r"\bdefault\s*:", "message": "Add default branch"},
                {"pattern": r"q_o\s*<=\s*next_val", "message": "Use nonblocking <= with no #delay"},
            ],
            "forbidden": [
                {"pattern": r"\bcasex\b", "message": "Remove dangerous casex"},
                {"pattern": r"#\d+", "message": "Remove #delay from synthesizable RTL"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M13.2",
        "moduleId": 13,
        "code": "M13.2",
        "kind": "debug",
        "badge": "4-State X Audit",
        "difficulty": "Intermediate",
        "title": "Eliminate 4-State `X`-Optimism in Reset & Control Logic",
        "topModule": "x_optimism_bug",
        "editTarget": "dut",
        "waveformSignals": ["clk", "reset_n", "mode_i", "a_i", "b_i", "out_o"],
        "compareSignals": ["out_o"],
        "statement": (
            "Starter `x_optimism_bug` leaves `mode_r` uninitialized on reset! "
            "In 2-state simulation, `mode_r` might look like `0`, hiding the bug — while in 4-state `iverilog`, `mode_r` stays `X` and `if (mode_r)` optimistically falls into the `else` branch (masking the `X` on `out_o` while `mode_r` itself is corrupt!).\n\n"
            "Fix `x_optimism_bug` so `mode_r` resets cleanly to `1'b0` on `!reset_n` and updates `mode_r <= mode_i` when `en_i` is high, outputting `out_o = mode_r ? a_i : b_i`."
        ),
        "intuition": (
            "In Verilog, `if (1'bx)` silently executes the `else` branch — known as **`X`-optimism**! Always reset every control/mode flip-flop so control signals NEVER sit at `X`."
        ),
        "hints": [
            "Add `if (!reset_n) mode_r <= 1'b0; else if (en_i) mode_r <= mode_i;`."
        ],
        "triageNotes": [
            "Stage 4 (4-State X Audit): Watch `mode_r` turn from red `X` to clean `0` during reset!"
        ],
        "starterDut": """module x_optimism_bug (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       en_i,
    input  logic       mode_i,
    input  logic [7:0] a_i,
    input  logic [7:0] b_i,
    output logic [7:0] out_o,
    output logic       mode_r_o
);
    logic mode_r;

    // BUG: mode_r is never reset -> stays X in 4-state simulation!
    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n) begin
            // missing mode_r reset!
        end else if (en_i) begin
            mode_r <= mode_i;
        end
    end

    always_comb begin
        if (mode_r) out_o = a_i;
        else        out_o = b_i;
    end
    assign mode_r_o = mode_r;
endmodule
""",
        "solutionDut": """module x_optimism_bug (
    input  logic       clk,
    input  logic       reset_n,
    input  logic       en_i,
    input  logic       mode_i,
    input  logic [7:0] a_i,
    input  logic [7:0] b_i,
    output logic [7:0] out_o,
    output logic       mode_r_o
);
    logic mode_r;

    always_ff @(posedge clk or negedge reset_n) begin
        if (!reset_n)   mode_r <= 1'b0;
        else if (en_i)  mode_r <= mode_i;
    end

    assign out_o    = mode_r ? a_i : b_i;
    assign mode_r_o = mode_r;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       clk = 0, reset_n = 0, en_i = 0, mode_i = 0, mode_r_o;
    logic [7:0] a_i = 8'hAA, b_i = 8'h55, out_o;
    int fails = 0;

    always #5 clk = ~clk;
    x_optimism_bug dut (.clk(clk), .reset_n(reset_n), .en_i(en_i), .mode_i(mode_i), .a_i(a_i), .b_i(b_i), .out_o(out_o), .mode_r_o(mode_r_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        #7;
        if (mode_r_o !== 1'b0 || out_o !== 8'h55) begin
            $display("FAIL t=%0t (reset): mode_r=%b out=%2h (exp 0 55)", $time, mode_r_o, out_o);
            fails++;
        end
        @(negedge clk); reset_n = 1; en_i = 1; mode_i = 1;
        @(posedge clk); #1;
        if (mode_r_o !== 1'b1 || out_o !== 8'hAA) begin
            $display("FAIL t=%0t (mode=1): mode_r=%b out=%2h (exp 1 AA)", $time, mode_r_o, out_o);
            fails++;
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: Clean 4-state reset eliminates X-optimism.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"if\s*\(\s*!\s*reset_n\s*\)\s*(begin\s*)?mode_r\s*<=\s*(1'b0|'0)", "message": "Reset mode_r <= 1'b0 on !reset_n"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M13.3",
        "moduleId": 13,
        "code": "M13.3",
        "kind": "debug",
        "badge": "Verilator Lint Audit",
        "difficulty": "Intermediate",
        "title": "Zero-Warning Verilator `-Wall` Cleanup Audit",
        "topModule": "verilator_lint_clean",
        "editTarget": "dut",
        "waveformSignals": ["sel_i", "a_i", "b_i", "sum9_o", "low4_o"],
        "compareSignals": ["sum9_o", "low4_o"],
        "statement": (
            "Starter `verilator_lint_clean` passes functional simulation — **yet fails Stage 1 with 3 Verilator `-Wall` warnings** (`WIDTHEXPAND`, `WIDTHTRUNC`, `UNUSEDSIGNAL`)!\n"
            "Clean every single warning properly via explicit sizing & slicing (WITHOUT wrapping the whole module in `lint_off`!):\n"
            "1. `sum9_o[8:0]`: explicitly widen `{1'b0, a_i} + {1'b0, b_i}`.\n"
            "2. `low4_o[3:0]`: slice explicitly `sel_i ? a_i[3:0] : b_i[3:0]` instead of silently truncating 8 bits to 4.\n"
            "3. Remove dead unused wire `unused_tmp`."
        ),
        "intuition": (
            "Treating Verilator `-Wall` warnings as hard CI errors is standard practice in top open-source RISC-V cores (Ibex, CVA6, RS5)."
        ),
        "hints": [
            "Delete `unused_tmp`, write `sum9_o = {1'b0, a_i} + {1'b0, b_i};`, and write `low4_o = sel_i ? a_i[3:0] : b_i[3:0];`."
        ],
        "triageNotes": [
            "Stage 1 (Lint): Must achieve 0 errors, 0 warnings with ZERO `lint_off` pragmas!"
        ],
        "starterDut": """module verilator_lint_clean (
    input  logic       sel_i,
    input  logic [7:0] a_i,
    input  logic [7:0] b_i,
    output logic [8:0] sum9_o,
    output logic [3:0] low4_o
);
    logic [7:0] unused_tmp;           // Warning 1: UNUSEDSIGNAL
    assign unused_tmp = a_i ^ b_i;

    assign sum9_o = a_i + b_i;        // Warning 2: WIDTHEXPAND (8b -> 9b)
    assign low4_o = sel_i ? a_i : b_i;// Warning 3: WIDTHTRUNC (8b -> 4b)
endmodule
""",
        "solutionDut": """module verilator_lint_clean (
    input  logic       sel_i,
    input  logic [7:0] a_i,
    input  logic [7:0] b_i,
    output logic [8:0] sum9_o,
    output logic [3:0] low4_o
);
    assign sum9_o = {1'b0, a_i} + {1'b0, b_i};
    assign low4_o = sel_i ? a_i[3:0] : b_i[3:0];
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       sel_i;
    logic [7:0] a_i, b_i;
    logic [8:0] sum9_o;
    logic [3:0] low4_o;
    int fails = 0;

    verilator_lint_clean dut (.sel_i(sel_i), .a_i(a_i), .b_i(b_i), .sum9_o(sum9_o), .low4_o(low4_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        sel_i = 1'b1; a_i = 8'hF5; b_i = 8'h2A; #10;
        if (sum9_o !== 9'h11F || low4_o !== 4'h5) begin $display("FAIL t=%0t", $time); fails++; end
        sel_i = 1'b0; a_i = 8'h12; b_i = 8'h3C; #10;
        if (sum9_o !== 9'h04E || low4_o !== 4'hC) begin $display("FAIL t=%0t", $time); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: Zero-warning Verilator -Wall audit passed!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"\{\s*1'b0\s*,\s*a_i\s*\}\s*\+\s*\{\s*1'b0\s*,\s*b_i\s*\}", "message": "Explicitly zero-extend operands for sum9_o"},
                {"pattern": r"a_i\s*\[\s*3\s*:\s*0\s*\].*b_i\s*\[\s*3\s*:\s*0\s*\]", "message": "Explicitly slice [3:0] for low4_o"},
            ],
            "forbidden": [
                {"pattern": r"unused_tmp", "message": "Remove dead unused_tmp signal"},
                {"pattern": r"lint_off", "message": "Fix warnings properly instead of suppressing with lint_off"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M13.4",
        "moduleId": 13,
        "code": "M13.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "RS5 Lint Audit: Fix Real `WIDTHEXPAND` & Scoped `UNUSEDSIGNAL`",
        "topModule": "rs5_lint_audit",
        "editTarget": "dut",
        "waveformSignals": ["addr_i", "lane_idx_i", "byte_addr_o", "reg_hit_o"],
        "compareSignals": ["byte_addr_o", "reg_hit_o"],
        "statement": (
            "Audit this RS5-style peripheral address helper modeled on `sim/RAM_mem.sv` line 76 & `rtl/plic.sv`:\n"
            "* `addr_i[31:0]` intentionally reads ONLY the bottom 12 bits `[11:0]` (keep a tight `/* verilator lint_off UNUSEDSIGNAL */` scoped ONLY around `addr_i`!).\n"
            "* Fix `byte_addr_o[11:0] = addr_i[11:0] + lane_idx_i;` (`2`-bit + `12`-bit → `WIDTHEXPAND`!) by writing `addr_i[11:0] + {10'd0, lane_idx_i}`.\n"
            "* Fix `reg_hit_o = (addr_i[11:0] == 256);` (unsized 32-bit `256` → `WIDTHEXPAND`!) by writing `12'h100` (`opB` offset in `RS5_3.pdf`!)."
        ),
        "intuition": (
            "Now you know the exact engineering rule for `verilator lint_off`: **FIX** every real width mismatch (`{10'd0, lane_idx_i}`, `12'h100`), and **ONLY** scope `lint_off UNUSEDSIGNAL` on wide bus ports whose upper bits are structurally decoded upstream!"
        ),
        "hints": [
            "Replace `+ lane_idx_i` with `+ {10'd0, lane_idx_i}` and `== 256` with `== 12'h100`."
        ],
        "triageNotes": [
            "Stage 1 (Lint): Verify 0 errors, 0 warnings in Verilator `-Wall`."
        ],
        "starterDut": """module rs5_lint_audit (
    /* Top-level decodes [31:12]; peripheral uses [11:0] */
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] addr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [ 1:0] lane_idx_i,
    output logic [11:0] byte_addr_o,
    output logic        reg_hit_o
);
    // BUG 1: 12b + 2b triggers Verilator WIDTHEXPAND!
    assign byte_addr_o = addr_i[11:0] + lane_idx_i;

    // BUG 2: Unsized 32-bit integer 256 triggers WIDTHEXPAND!
    assign reg_hit_o   = (addr_i[11:0] == 256);
endmodule
""",
        "solutionDut": """module rs5_lint_audit (
    /* Top-level decodes [31:12]; peripheral uses [11:0] */
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] addr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [ 1:0] lane_idx_i,
    output logic [11:0] byte_addr_o,
    output logic        reg_hit_o
);
    assign byte_addr_o = addr_i[11:0] + {10'd0, lane_idx_i};
    assign reg_hit_o   = (addr_i[11:0] == 12'h100);
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [31:0] addr_i;
    logic [ 1:0] lane_idx_i;
    logic [11:0] byte_addr_o;
    logic        reg_hit_o;
    int fails = 0;

    rs5_lint_audit dut (.addr_i(addr_i), .lane_idx_i(lane_idx_i), .byte_addr_o(byte_addr_o), .reg_hit_o(reg_hit_o));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        addr_i = 32'h9000_0100; lane_idx_i = 2'd3; #10;
        if (byte_addr_o !== 12'h103 || reg_hit_o !== 1'b1) begin $display("FAIL t=%0t", $time); fails++; end
        addr_i = 32'h9000_0200; lane_idx_i = 2'd1; #10;
        if (byte_addr_o !== 12'h201 || reg_hit_o !== 1'b0) begin $display("FAIL t=%0t", $time); fails++; end
        if (fails == 0) $display("ALL_TESTS_PASSED: RS5 lint audit clean!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"\{\s*10'd0\s*,\s*lane_idx_i\s*\}|\{\s*10'b0+\s*,\s*lane_idx_i\s*\}", "message": "Zero-extend lane_idx_i to 12 bits"},
                {"pattern": r"12'h100", "message": "Use sized 12'h100 literal"},
            ],
            "forbidden": [
                {"pattern": r"==\s*256\b", "message": "Replace unsized 256 with 12'h100"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# PART IV MODULES (M12 – M13)
# =============================================================================

PART4_MODULES: List[Dict[str, Any]] = [
    {
        "id": 12,
        "part": 4,
        "code": "PART IV · M12",
        "pillar": "Verification Pillar",
        "status": "ready",
        "title": "Bus-Task Testbenches, Scoreboards, File I/O & SVA Basics",
        "subtitle": "Scaling from simple TBs to modular `task automatic` bus drivers, 4-state `===` mutation-proof assertions, `$readmemh` boot loaders & `sim/RAM_mem.sv`.",
        "sources": "Cummings SNUG 2009 · Sutherland · RS5 sim/RAM_mem.sv & sim/testbench.sv",
        "visualizerId": None,
        "exercises": [e["id"] for e in M12_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch4 - Part 9: Testbenches",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "V14aROKd6zU",
                "url": "https://www.youtube.com/watch?v=V14aROKd6zU",
                "whyWatch": "Reinforces self-checking testbenches loading external test vectors from files.",
            },
            {
                "title": "SPI Master in FPGA, Verilog Testbench",
                "author": "Nandland",
                "duration": "Practical Demo",
                "youtubeId": "aRvbvjyDmag",
                "url": "https://www.youtube.com/watch?v=aRvbvjyDmag",
                "whyWatch": "Shows real-world task-based bus transaction testbenches driving sequential peripherals cleanly.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "12.1 · Scalable Verification Engineering",
                "title": "`task automatic` Bus Drivers, 4-State `===` & `$readmemh` / `$fread`",
                "body": (
                    "• **`task automatic` Bus Drivers:** Encapsulate multi-cycle bus transactions (`bus_write(addr, data)`, `bus_read_check(addr, exp)`) so your test sequence reads like C driver code!\n"
                    "• **Why `!=` Is a Trap in TBs:** `1'bx != 1'b0` returns `1'bx` (treated as FALSE in `if`), letting broken `X` outputs pass silently! **Always** use 4-state `===` / `!==`.\n"
                    "• **Loading Firmware Images:** Use `$readmemh(\"prog.hex\", rom)` for hex arrays or `$value$plusargs(\"BIN_FILE=%s\", ...)` + `$fopen`/`$fread` (RS5's exact `RAM_mem.sv` mechanism!)."
                ),
                "rs5Twin": {
                    "file": "RS5/sim/RAM_mem.sv:54–79",
                    "title": "In Real RS5 → Runtime `+BIN_FILE` Loading & Byte-Addressed Stores",
                    "code": (
                        "initial begin\n"
                        "    void'($value$plusargs(\"BIN_FILE=%s\", bin_file));\n"
                        "    fd = $fopen(bin_file, \"r\");\n"
                        "    void'($fread(RAM, fd)); $fclose(fd);\n"
                        "end\n"
                        "RAM[addrA_i + i] <= dataA_i[(8*i) +: 8];"
                    ),
                    "note": "One compiled simulator binary can run ANY compiled RISC-V firmware via `+BIN_FILE=...`!",
                },
            },
        ],
    },
    {
        "id": 13,
        "part": 4,
        "code": "PART IV · M13",
        "pillar": "Defensive RTL",
        "status": "ready",
        "title": "Simulation–Synthesis Mismatches, 4-State `X`-Optimism & Verilator Linting",
        "subtitle": "Mastering the Cummings & Mills mismatch taxonomy (`casex`, `#delay`, `X`-optimism) and auditing real Verilator `-Wall` pragmas in RS5.",
        "sources": "Cummings & Mills SNUG 1999 · Sutherland Ch. 12 · Verilator Manual · RS5 lint_off audits",
        "visualizerId": None,
        "exercises": [e["id"] for e in M13_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch4 - Part 6: SystemVerilog Assignments",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "KO6kF3Mkm0s",
                "url": "https://www.youtube.com/watch?v=KO6kF3Mkm0s",
                "whyWatch": "Reviews how blocking/nonblocking mistakes cause silent simulation-vs-synthesis divergence.",
            },
            {
                "title": "DDCA Ch4 - Part 5: Combinational logic using always blocks",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "Fhp83VG2fag",
                "url": "https://www.youtube.com/watch?v=Fhp83VG2fag",
                "whyWatch": "Reinforces latch prevention and complete combinational coverage for clean synthesis.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "13.1 · Cummings & Mills SNUG 1999",
                "title": "The Sim–Synth Mismatch Taxonomy & Responsible Verilator Linting",
                "body": (
                    "Memorize the **5 lethal mismatches** where simulation lies about silicon:\n"
                    "1. **`#delay` in RTL:** Simulators obey `#2`, synthesis ignores it completely.\n"
                    "2. **`casex`:** Treats `X` as a wildcard (hiding uninitialized bugs) — ALWAYS use `casez`.\n"
                    "3. **`X`-Optimism:** `if (1'bx)` silently enters `else` — ALWAYS reset control registers!\n"
                    "4. **Incomplete `always_comb`:** Infers unintended `$dlatch`.\n"
                    "5. **Blocking `=` in `always_ff`:** Collapses shift chains and creates inter-block races.\n\n"
                    "**Verilator Lint Discipline:** Fix every `WIDTHEXPAND`/`WIDTHTRUNC`/`LATCH`/`BLKSEQ` in RTL; scope `/* verilator lint_off UNUSEDSIGNAL */` strictly around wide bus ports whose upper bits are decoded upstream."
                ),
                "rs5Twin": {
                    "file": "RS5/rtl/plic.sv:31–34 & RS5/sim/RAM_mem.sv:76–78",
                    "title": "In Real RS5 → Tightly Scoped `verilator lint_off` Pragmas",
                    "code": (
                        "/* Only a reduced number of bits is used depending on i_cnt */\n"
                        "/* verilator lint_off UNUSEDSIGNAL */\n"
                        "input logic [31:0] data_i,\n"
                        "/* verilator lint_on UNUSEDSIGNAL */"
                    ),
                    "note": "Notice RS5 ALWAYS pairs `lint_off` with an immediate `lint_on` + an engineering comment explaining WHY!",
                },
            },
        ],
    },
]

ALL_PART4_EXERCISES: List[Dict[str, Any]] = M12_EXERCISES + M13_EXERCISES


def _hydrate_baked_vcds() -> None:
    import json
    import os
    vcd_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "part4_vcds.json")
    if not os.path.isfile(vcd_path):
        return
    try:
        with open(vcd_path, "r", encoding="utf-8") as f:
            baked = json.load(f)
        for ex in ALL_PART4_EXERCISES:
            entry = baked.get(ex["id"])
            if entry:
                if entry.get("goldenVcd"):
                    ex["goldenVcd"] = entry["goldenVcd"]
                if entry.get("starterVcd"):
                    ex["starterVcd"] = entry["starterVcd"]
    except Exception:
        pass


_hydrate_baked_vcds()
