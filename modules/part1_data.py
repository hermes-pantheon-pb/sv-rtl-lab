#!/usr/bin/env python3
"""
Part I Curriculum Data (ROADMAP v2.0) — Modules 1–4 (16 Full Exercises)
Balanced Language Pillars + Canonical Hardware Building Blocks -> Direct RS5 Twins + Verified Videos.
"""

from __future__ import annotations

from typing import Any, Dict, List

# =============================================================================
# MODULE 1 EXERCISES (M1.1 – M1.4) — Language Pillar: Data Model & Vectors
# =============================================================================

M1_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M1.1",
        "moduleId": 1,
        "code": "M1.1",
        "kind": "drill",
        "badge": "HDLBits Drill",
        "difficulty": "Foundational",
        "title": "Endian Byte-Swapper & 32-Bit Sign Extender",
        "topModule": "byte_swap_sext",
        "editTarget": "dut",
        "waveformSignals": ["word_i", "imm8_i", "bswap_o", "sext32_o"],
        "compareSignals": ["bswap_o", "sext32_o"],
        "statement": (
            "Implement a purely combinational SystemVerilog module `byte_swap_sext` with two outputs:\n"
            "1. `bswap_o`: reverses the 4 bytes of `word_i[31:0]` (e.g., `32'h1234_5678` → `32'h7856_3412`).\n"
            "2. `sext32_o`: sign-extends `imm8_i[7:0]` to 32 bits using SystemVerilog's replication operator `{N{bit}}`."
        ),
        "intuition": (
            "In silicon, byte-swapping and sign-extension require **zero logic gates** — pure copper wire routing! "
            "Check Stage 5 (Yosys Synthesis): your solution should report `0` cells."
        ),
        "vhdlBridge": (
            "In *Free Range VHDL*, concatenation used `&` and sign-extension used `resize(signed(imm), 32)`. "
            "In SystemVerilog, `&` is AND — **always** use `{a, b}` for concatenation and `{{24{bit}}, vec}` for replication."
        ),
        "hints": [
            "Slice `word_i` into `[7:0]`, `[15:8]`, `[23:16]`, `[31:24]` and pack them MSB-first inside `{ ... }`.",
            "Replicate the sign bit `imm8_i[7]` 24 times: `assign sext32_o = {{24{imm8_i[7]}}, imm8_i};`."
        ],
        "triageNotes": [
            "Stage 1 (Lint): Verify 0 `WIDTHEXPAND`/`WIDTHTRUNC` warnings — your concatenation must total 32 bits.",
            "Stage 5 (Synthesis): Confirm Yosys reports 0 latches and 0 gates."
        ],
        "starterDut": """module byte_swap_sext (
    input  logic [31:0] word_i,
    input  logic [ 7:0] imm8_i,
    output logic [31:0] bswap_o,
    output logic [31:0] sext32_o
);
    // TODO 1: Reverse the 4 bytes of word_i using slicing & concatenation
    assign bswap_o  = '0;

    // TODO 2: Sign-extend imm8_i[7:0] to 32 bits using replication
    assign sext32_o = '0;
endmodule
""",
        "solutionDut": """module byte_swap_sext (
    input  logic [31:0] word_i,
    input  logic [ 7:0] imm8_i,
    output logic [31:0] bswap_o,
    output logic [31:0] sext32_o
);
    assign bswap_o  = {word_i[7:0], word_i[15:8], word_i[23:16], word_i[31:24]};
    assign sext32_o = {{24{imm8_i[7]}}, imm8_i};
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [31:0] word_i, bswap_o, sext32_o;
    logic [ 7:0] imm8_i;
    int fails = 0;

    byte_swap_sext dut (.word_i(word_i), .imm8_i(imm8_i), .bswap_o(bswap_o), .sext32_o(sext32_o));

    task automatic check(input logic [31:0] w, input logic [7:0] im, input logic [31:0] exp_b, input logic [31:0] exp_s);
        word_i = w; imm8_i = im; #10;
        if (bswap_o !== exp_b || sext32_o !== exp_s) begin
            $display("FAIL t=%0t: w=%8h im=%2h -> bswap=%8h sext=%8h (exp %8h %8h)", $time, w, im, bswap_o, sext32_o, exp_b, exp_s);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(32'h1234_5678, 8'h7F, 32'h7856_3412, 32'h0000_007F);
        check(32'hDEAD_BEEF, 8'h80, 32'hEFBE_ADDE, 32'hFFFF_FF80);
        check(32'hA0B1_C2D3, 8'hFF, 32'hD3C2_B1A0, 32'hFFFF_FFFF);
        check(32'h0000_0001, 8'h00, 32'h0100_0000, 32'h0000_0000);
        if (fails == 0) $display("ALL_TESTS_PASSED: 4/4 vectors verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"bswap_o\s*=\s*\{[^}]*word_i\s*\[\s*7\s*:\s*0\s*\][^}]*word_i\s*\[\s*15\s*:\s*8\s*\][^}]*word_i\s*\[\s*23\s*:\s*16\s*\][^}]*word_i\s*\[\s*31\s*:\s*24\s*\]", "message": "Reverse all 4 bytes of word_i in bswap_o"},
                {"pattern": r"sext32_o\s*=\s*\{\s*\{\s*24\s*\{\s*imm8_i\s*\[\s*7\s*\]\s*\}\s*\}\s*,\s*imm8_i\s*\}", "message": "Sign-extend imm8_i[7] 24 times into sext32_o"},
            ],
            "forbidden": [
                {"pattern": r"bswap_o\s*=\s*'0\s*;", "message": "bswap_o still tied to '0"},
                {"pattern": r"sext32_o\s*=\s*'0\s*;", "message": "sext32_o still tied to '0"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M1.2",
        "moduleId": 1,
        "code": "M1.2",
        "kind": "debug",
        "badge": "Bug Hunt",
        "difficulty": "Foundational",
        "title": "Fix the Broken Nibble & Parity Checker",
        "topModule": "nibble_parity_check",
        "editTarget": "dut",
        "waveformSignals": ["data_i", "nonzero_o", "odd_parity_o", "high_nibble_hit_o"],
        "compareSignals": ["nonzero_o", "odd_parity_o", "high_nibble_hit_o"],
        "statement": (
            "Fix 3 classic silent Verilog/SV bugs in `nibble_parity_check`:\n"
            "1. `nonzero_o`: `1'b1` if ANY bit of `data_i[15:0]` is `1` (reduction OR `|data_i`).\n"
            "2. `odd_parity_o`: `1'b1` if `data_i` has an odd number of `1` bits (reduction XOR `^data_i`).\n"
            "3. `high_nibble_hit_o`: `1'b1` if top nibble `data_i[15:12]` equals sized literal `4'hA`."
        ),
        "intuition": (
            "Verilog lets unsized literals (`10`) and wrong reduction operators (`~(&data_i)` NAND vs `|data_i` OR) compile quietly. "
            "Verilator `-Wall` immediately exposes the `WIDTHEXPAND` width bug in Stage 1!"
        ),
        "vhdlBridge": (
            "VHDL refuses to compare a 4-bit vector with an integer `10`; SystemVerilog silently widens the 4-bit slice to 32 bits."
        ),
        "hints": [
            "Run **1. Lint** first to catch `WIDTHEXPAND` on `== 10` — use sized `4'hA` and slice `[15:12]`.",
            "Use unary reduction OR `|data_i` for `nonzero_o` and unary reduction XOR `^data_i` for `odd_parity_o`."
        ],
        "triageNotes": [
            "Stage 1 (Lint): Fix `WIDTHEXPAND` by replacing unsized `10` with `4'hA`.",
            "Stage 3 (Waveform): Check `16'hA001` (odd parity = 1) vs `16'hA003` (even parity = 0)."
        ],
        "starterDut": """module nibble_parity_check (
    input  logic [15:0] data_i,
    output logic        nonzero_o,
    output logic        odd_parity_o,
    output logic        high_nibble_hit_o
);
    // BUG 1: ~(&data_i) is NAND (0 only when ALL bits are 1), not OR!
    assign nonzero_o         = ~(&data_i);

    // BUG 2: Computes nonzero instead of odd parity!
    assign odd_parity_o      = (data_i != 16'h0000);

    // BUG 3: Unsized 32-bit integer literal (WIDTHEXPAND) & wrong nibble slice!
    assign high_nibble_hit_o = (data_i[11:8] == 10);
endmodule
""",
        "solutionDut": """module nibble_parity_check (
    input  logic [15:0] data_i,
    output logic        nonzero_o,
    output logic        odd_parity_o,
    output logic        high_nibble_hit_o
);
    assign nonzero_o         = |data_i;
    assign odd_parity_o      = ^data_i;
    assign high_nibble_hit_o = (data_i[15:12] == 4'hA);
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [15:0] data_i;
    logic nonzero_o, odd_parity_o, high_nibble_hit_o;
    int fails = 0;

    nibble_parity_check dut (.data_i(data_i), .nonzero_o(nonzero_o), .odd_parity_o(odd_parity_o), .high_nibble_hit_o(high_nibble_hit_o));

    task automatic check(input logic [15:0] d, input logic nz, input logic op, input logic hi);
        data_i = d; #10;
        if ({nonzero_o, odd_parity_o, high_nibble_hit_o} !== {nz, op, hi}) begin
            $display("FAIL t=%0t: data=%4h -> got %b%b%b (exp %b%b%b)", $time, d, nonzero_o, odd_parity_o, high_nibble_hit_o, nz, op, hi);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(16'h0000, 1'b0, 1'b0, 1'b0);
        check(16'hFFFF, 1'b1, 1'b0, 1'b0);
        check(16'hA001, 1'b1, 1'b1, 1'b1);
        check(16'hA003, 1'b1, 1'b0, 1'b1);
        check(16'h0A01, 1'b1, 1'b1, 1'b0);
        if (fails == 0) $display("ALL_TESTS_PASSED: 5/5 vectors verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"nonzero_o\s*=\s*\|\s*data_i", "message": "Use `|data_i` for nonzero_o"},
                {"pattern": r"odd_parity_o\s*=\s*\^\s*data_i", "message": "Use `^data_i` for odd_parity_o"},
                {"pattern": r"data_i\s*\[\s*15\s*:\s*12\s*\]\s*==\s*4'h[aA]", "message": "Compare data_i[15:12] == 4'hA"},
            ],
            "forbidden": [
                {"pattern": r"~\s*\(\s*&\s*data_i\s*\)", "message": "Remove ~(&data_i) bug"},
                {"pattern": r"data_i\s*\[\s*11\s*:\s*8\s*\]", "message": "Fix nibble slice [15:12]"},
                {"pattern": r"==\s*10\b", "message": "Replace unsized literal 10 with 4'hA"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M1.3",
        "moduleId": 1,
        "code": "M1.3",
        "kind": "design",
        "badge": "Component Drill",
        "difficulty": "Intermediate",
        "title": "RV32I Instruction Field & Immediate Slicer (`rtl/decode.sv` Twin)",
        "topModule": "bit_field_extract",
        "editTarget": "dut",
        "waveformSignals": ["instr_i", "opcode_o", "rd_o", "funct3_o", "rs1_o", "rs2_o", "funct7_o", "imm_i_o", "imm_s_o"],
        "compareSignals": ["opcode_o", "rd_o", "funct3_o", "rs1_o", "rs2_o", "funct7_o", "imm_i_o", "imm_s_o"],
        "statement": (
            "Every RISC-V decoder begins with pure bit-slicing and immediate sign-extension (zero gates!). "
            "Implement `bit_field_extract` to unpack a 32-bit RV32I instruction `instr_i[31:0]`:\n"
            "* `opcode_o = instr_i[6:0]`, `rd_o = instr_i[11:7]`, `funct3_o = instr_i[14:12]`\n"
            "* `rs1_o = instr_i[19:15]`, `rs2_o = instr_i[24:20]`, `funct7_o = instr_i[31:25]`\n"
            "* `imm_i_o`: 32-bit sign-extended I-type immediate `{{20{instr_i[31]}}, instr_i[31:20]}`\n"
            "* `imm_s_o`: 32-bit sign-extended S-type immediate `{{20{instr_i[31]}}, instr_i[31:25], instr_i[11:7]}`"
        ),
        "intuition": (
            "Look at `RS5/rtl/decode.sv` lines 119–121 and immediate generation: unpacking an entire 32-bit RISC-V instruction into fields and 32-bit immediates is 100% continuous slicing, concatenation, and replication — **0 gates** in Yosys!"
        ),
        "hints": [
            "Every immediate format in RISC-V puts the sign bit at `instr_i[31]`, so replicate `instr_i[31]` 20 times for 12-bit I- and S-immediates.",
            "For S-type (`SW`/`SB`), the 12-bit offset is split across `instr_i[31:25]` (upper 7 bits) and `instr_i[11:7]` (lower 5 bits)."
        ],
        "triageNotes": [
            "Stage 5 (Synthesis): Yosys should synthesize 0 logic cells — pure wire extraction!"
        ],
        "starterDut": """module bit_field_extract (
    input  logic [31:0] instr_i,
    output logic [ 6:0] opcode_o,
    output logic [ 4:0] rd_o,
    output logic [ 2:0] funct3_o,
    output logic [ 4:0] rs1_o,
    output logic [ 4:0] rs2_o,
    output logic [ 6:0] funct7_o,
    output logic [31:0] imm_i_o,
    output logic [31:0] imm_s_o
);
    // TODO: Slice RV32I fields and sign-extend I-type and S-type immediates
    assign opcode_o = '0;
    assign rd_o     = '0;
    assign funct3_o = '0;
    assign rs1_o    = '0;
    assign rs2_o    = '0;
    assign funct7_o = '0;
    assign imm_i_o  = '0;
    assign imm_s_o  = '0;
endmodule
""",
        "solutionDut": """module bit_field_extract (
    input  logic [31:0] instr_i,
    output logic [ 6:0] opcode_o,
    output logic [ 4:0] rd_o,
    output logic [ 2:0] funct3_o,
    output logic [ 4:0] rs1_o,
    output logic [ 4:0] rs2_o,
    output logic [ 6:0] funct7_o,
    output logic [31:0] imm_i_o,
    output logic [31:0] imm_s_o
);
    assign opcode_o = instr_i[ 6: 0];
    assign rd_o     = instr_i[11: 7];
    assign funct3_o = instr_i[14:12];
    assign rs1_o    = instr_i[19:15];
    assign rs2_o    = instr_i[24:20];
    assign funct7_o = instr_i[31:25];
    assign imm_i_o  = {{20{instr_i[31]}}, instr_i[31:20]};
    assign imm_s_o  = {{20{instr_i[31]}}, instr_i[31:25], instr_i[11:7]};
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [31:0] instr_i, imm_i_o, imm_s_o;
    logic [ 6:0] opcode_o, funct7_o;
    logic [ 4:0] rd_o, rs1_o, rs2_o;
    logic [ 2:0] funct3_o;
    int fails = 0;

    bit_field_extract dut (
        .instr_i(instr_i), .opcode_o(opcode_o), .rd_o(rd_o), .funct3_o(funct3_o),
        .rs1_o(rs1_o), .rs2_o(rs2_o), .funct7_o(funct7_o), .imm_i_o(imm_i_o), .imm_s_o(imm_s_o)
    );

    task automatic check(
        input logic [31:0] ins, input logic [6:0] op, input logic [4:0] rd, input logic [2:0] f3,
        input logic [4:0] rs1, input logic [4:0] rs2, input logic [6:0] f7,
        input logic [31:0] ei, input logic [31:0] es
    );
        instr_i = ins; #10;
        if (opcode_o !== op || rd_o !== rd || funct3_o !== f3 || rs1_o !== rs1 ||
            rs2_o !== rs2 || funct7_o !== f7 || imm_i_o !== ei || imm_s_o !== es) begin
            $display("FAIL t=%0t: instr=%8h -> imm_i=%8h imm_s=%8h (exp %8h %8h)", $time, ins, imm_i_o, imm_s_o, ei, es);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        // addi x5, x1, 16 (0x01008293)
        check(32'h0100_8293, 7'b0010011, 5'd5, 3'b000, 5'd1, 5'd16, 7'b0000000, 32'h0000_0010, 32'h0000_0005);
        // addi x1, x1, -4 (0xFFC08093)
        check(32'hFFC0_8093, 7'b0010011, 5'd1, 3'b000, 5'd1, 5'd28, 7'b1111111, 32'hFFFF_FFFC, 32'hFFFF_FFE1);
        // sw x2, -16(x3) -> imm_s = -16 = 0xFF0 -> f7=7'b1111111, rs2=2, rs1=3, f3=010, rd=16, op=0100011 -> 0xFE21A823
        check(32'hFE21_A823, 7'b0100011, 5'd16, 3'b010, 5'd3, 5'd2, 7'b1111111, 32'hFFFF_FFE2, 32'hFFFF_FFF0);
        if (fails == 0) $display("ALL_TESTS_PASSED: 3/3 RV32I instructions unpacked cleanly.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"instr_i\s*\[\s*6\s*:\s*0\s*\]", "message": "Extract opcode_o = instr_i[6:0]"},
                {"pattern": r"\{\s*\{\s*20\s*\{\s*instr_i\s*\[\s*31\s*\]\s*\}\s*\}\s*,\s*instr_i\s*\[\s*31\s*:\s*20\s*\]\s*\}", "message": "Sign-extend I-type immediate"},
                {"pattern": r"\{\s*\{\s*20\s*\{\s*instr_i\s*\[\s*31\s*\]\s*\}\s*\}\s*,\s*instr_i\s*\[\s*31\s*:\s*25\s*\]\s*,\s*instr_i\s*\[\s*11\s*:\s*7\s*\]\s*\}", "message": "Sign-extend S-type immediate"},
            ],
            "forbidden": [
                {"pattern": r"imm_i_o\s*=\s*'0\s*;", "message": "imm_i_o still tied to '0"},
                {"pattern": r"imm_s_o\s*=\s*'0\s*;", "message": "imm_s_o still tied to '0"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M1.4",
        "moduleId": 1,
        "code": "M1.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "RS5 Bus Wiring Prep: Region Nibble, Offset & `|mem_we_i` (`RS5_3.pdf`)",
        "topModule": "rs5_bus_prep",
        "editTarget": "dut",
        "waveformSignals": ["mem_addr_i", "mem_we_i", "region_o", "periph_offset_o", "periph_we_o", "full_word_we_o"],
        "compareSignals": ["region_o", "periph_offset_o", "periph_we_o", "full_word_we_o"],
        "statement": (
            "In `RS5_3.pdf` (Slides 7–13), wiring a custom peripheral to RS5's 32-bit data bus requires four clean vector operations:\n"
            "1. `region_o[3:0]`: top 4 bits `mem_addr_i[31:28]` (selects RAM/RTC/PLIC/TB/PERIPH).\n"
            "2. `periph_offset_o[11:0]`: bottom 12 bits `mem_addr_i[11:0]` (routed into `periph.addr_i` for `0x000`/`0x100`/`0x200`/`0x300`).\n"
            "3. `periph_we_o`: 1-bit write enable collapsed from `mem_we_i[3:0]` via unary reduction OR (`|mem_we_i`).\n"
            "4. `full_word_we_o`: `1'b1` iff ALL 4 byte-enables are asserted (unary reduction AND `&mem_we_i`, i.e., a 32-bit `SW` store)."
        ),
        "intuition": (
            "Notice how RS5's top-level testbench passes `.addr_i(mem_address[11:0])` and `.we_i(|mem_write_enable)` straight into `periph.sv` — using `/* verilator lint_off UNUSEDSIGNAL */` because bits `[27:12]` of the 32-bit address are intentionally unused at this bus boundary."
        ),
        "hints": [
            "`assign region_o = mem_addr_i[31:28];` and `assign periph_offset_o = mem_addr_i[11:0];`.",
            "`assign periph_we_o = |mem_we_i;` and `assign full_word_we_o = &mem_we_i;`."
        ],
        "triageNotes": [
            "Stage 1 (Lint): Verify 0 Verilator warnings.",
            "Stage 3 (Waveform): Check `mem_we_i = 4'b0001` (`SB`) gives `periph_we_o=1, full_word_we_o=0`, whereas `4'b1111` (`SW`) gives `1, 1`."
        ],
        "starterDut": """module rs5_bus_prep (
    /* Bits [27:12] are intentionally unused at this bus slice (RS5 convention) */
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] mem_addr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [ 3:0] mem_we_i,
    output logic [ 3:0] region_o,
    output logic [11:0] periph_offset_o,
    output logic        periph_we_o,
    output logic        full_word_we_o
);
    // TODO: Slice region_o, periph_offset_o, and apply reduction OR / AND on mem_we_i
    assign region_o        = '0;
    assign periph_offset_o = '0;
    assign periph_we_o     = 1'b0;
    assign full_word_we_o  = 1'b0;
endmodule
""",
        "solutionDut": """module rs5_bus_prep (
    /* Bits [27:12] are intentionally unused at this bus slice (RS5 convention) */
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] mem_addr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [ 3:0] mem_we_i,
    output logic [ 3:0] region_o,
    output logic [11:0] periph_offset_o,
    output logic        periph_we_o,
    output logic        full_word_we_o
);
    assign region_o        = mem_addr_i[31:28];
    assign periph_offset_o = mem_addr_i[11: 0];
    assign periph_we_o     = |mem_we_i;
    assign full_word_we_o  = &mem_we_i;
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [31:0] mem_addr_i;
    logic [ 3:0] mem_we_i, region_o;
    logic [11:0] periph_offset_o;
    logic        periph_we_o, full_word_we_o;
    int fails = 0;

    rs5_bus_prep dut (
        .mem_addr_i(mem_addr_i), .mem_we_i(mem_we_i),
        .region_o(region_o), .periph_offset_o(periph_offset_o),
        .periph_we_o(periph_we_o), .full_word_we_o(full_word_we_o)
    );

    task automatic check(input logic [31:0] a, input logic [3:0] w, input logic [3:0] er, input logic [11:0] eo, input logic ep, input logic ef);
        mem_addr_i = a; mem_we_i = w; #10;
        if (region_o !== er || periph_offset_o !== eo || periph_we_o !== ep || full_word_we_o !== ef) begin
            $display("FAIL t=%0t: a=%8h w=%4b -> r=%h off=%3h we=%b fw=%b", $time, a, w, region_o, periph_offset_o, periph_we_o, full_word_we_o);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(32'h9000_0200, 4'b0000, 4'h9, 12'h200, 1'b0, 1'b0);
        check(32'h9000_0300, 4'b0001, 4'h9, 12'h300, 1'b1, 1'b0);
        check(32'h9000_0104, 4'b1111, 4'h9, 12'h104, 1'b1, 1'b1);
        check(32'h4020_0004, 4'b0011, 4'h4, 12'h004, 1'b1, 1'b0);
        if (fails == 0) $display("ALL_TESTS_PASSED: 4/4 RS5 bus prep vectors verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"region_o\s*=\s*mem_addr_i\s*\[\s*31\s*:\s*28\s*\]", "message": "Slice region_o = mem_addr_i[31:28]"},
                {"pattern": r"periph_offset_o\s*=\s*mem_addr_i\s*\[\s*11\s*:\s*0\s*\]", "message": "Slice periph_offset_o = mem_addr_i[11:0]"},
                {"pattern": r"periph_we_o\s*=\s*\|\s*mem_we_i", "message": "Use unary reduction OR `|mem_we_i`"},
                {"pattern": r"full_word_we_o\s*=\s*&\s*mem_we_i", "message": "Use unary reduction AND `&mem_we_i`"},
            ],
            "forbidden": [
                {"pattern": r"periph_we_o\s*=\s*1'b0\s*;", "message": "periph_we_o still tied to 1'b0"},
                {"pattern": r"full_word_we_o\s*=\s*1'b0\s*;", "message": "full_word_we_o still tied to 1'b0"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# MODULE 2 EXERCISES (M2.1 – M2.4) — Verification & 5-Stage Debug Triage Pillar
# =============================================================================

M2_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M2.1",
        "moduleId": 2,
        "code": "M2.1",
        "kind": "drill",
        "badge": "TB Authoring",
        "difficulty": "Foundational",
        "title": "Write a Mutation-Tested Self-Checking Testbench",
        "topModule": "prio_mux4",
        "editTarget": "tb",
        "waveformSignals": ["req_i", "grant_o", "valid_o"],
        "compareSignals": ["grant_o", "valid_o"],
        "statement": (
            "You are given a 4-input priority encoder `prio_mux4` (highest priority is `req_i[3]`, lowest is `req_i[0]`).\n\n"
            "Author `tb.sv` to:\n"
            "1. Dump waveforms with `$dumpfile(\"wave.vcd\"); $dumpvars(0, tb);`.\n"
            "2. Test `4'b0000`, all single-bit requests, AND **multi-bit priority conflicts** (`4'b1100`, `4'b1111`).\n"
            "3. Assert outputs with 4-state `===` and terminate with `$finish;`.\n\n"
            "**Mutation Grader:** Real EDA Mode runs your TB against BOTH the golden DUT and a mutated buggy DUT where `req_i[2]` wrongly outranks `req_i[3]`!"
        ),
        "intuition": (
            "A testbench that only tests one-hot inputs never verifies priority resolution. Professional verification engineers always target **competing-rule corners**."
        ),
        "vhdlBridge": (
            "Replace VHDL's `wait for 10 ns; assert ...` with `#10; assert (grant_o === 2'd3) else $display(\"FAIL ...\");` — using 4-state `===` so an `X` never silently slips past!"
        ),
        "hints": [
            "Drive `req_i = 4'b1100` (expect `grant_o === 2'd3`, `valid_o === 1'b1`) to catch the mutant!",
            "Drive `req_i = 4'b0000` (expect `valid_o === 1'b0`) to verify idle behavior."
        ],
        "triageNotes": [
            "Stage 2: Check that your TB passes the golden DUT and triggers a `FAIL` print on the mutant DUT."
        ],
        "solutionDut": """module prio_mux4 (
    input  logic [3:0] req_i,
    output logic [1:0] grant_o,
    output logic       valid_o
);
    always_comb begin
        valid_o = |req_i;
        if      (req_i[3]) grant_o = 2'd3;
        else if (req_i[2]) grant_o = 2'd2;
        else if (req_i[1]) grant_o = 2'd1;
        else               grant_o = 2'd0;
    end
endmodule
""",
        "buggyDut": """module prio_mux4 (
    input  logic [3:0] req_i,
    output logic [1:0] grant_o,
    output logic       valid_o
);
    always_comb begin
        valid_o = |req_i;
        if      (req_i[2]) grant_o = 2'd2;
        else if (req_i[3]) grant_o = 2'd3;
        else if (req_i[1]) grant_o = 2'd1;
        else               grant_o = 2'd0;
    end
endmodule
""",
        "starterDut": """// Read-only DUT reference for M2.1 — edit the `tb.sv` tab!
module prio_mux4 (
    input  logic [3:0] req_i,
    output logic [1:0] grant_o,
    output logic       valid_o
);
    always_comb begin
        valid_o = |req_i;
        if      (req_i[3]) grant_o = 2'd3;
        else if (req_i[2]) grant_o = 2'd2;
        else if (req_i[1]) grant_o = 2'd1;
        else               grant_o = 2'd0;
    end
endmodule
""",
        "starterTb": """`timescale 1ns/1ps
module tb;
    logic [3:0] req_i;
    logic [1:0] grant_o;
    logic       valid_o;

    prio_mux4 dut (.req_i(req_i), .grant_o(grant_o), .valid_o(valid_o));

    initial begin
        $dumpfile("wave.vcd");
        $dumpvars(0, tb);

        req_i = 4'b0001; #10;
        assert (grant_o === 2'd0 && valid_o === 1'b1)
            else $display("FAIL t=%0t: req=%b grant=%0d valid=%b", $time, req_i, grant_o, valid_o);

        // TODO: Add 4'b0000, single-bit requests, and conflict cases (4'b1100, 4'b1111)

        $display("ALL_TESTS_PASSED");
        $finish;
    end
endmodule
""",
        "solutionTb": """`timescale 1ns/1ps
module tb;
    logic [3:0] req_i;
    logic [1:0] grant_o;
    logic       valid_o;
    int fails = 0;

    prio_mux4 dut (.req_i(req_i), .grant_o(grant_o), .valid_o(valid_o));

    task automatic check(input logic [3:0] r, input logic [1:0] exp_g, input logic exp_v);
        req_i = r; #10;
        assert (grant_o === exp_g && valid_o === exp_v)
        else begin
            $display("FAIL t=%0t: req=%4b -> grant=%0d valid=%b (exp %0d, %b)", $time, r, grant_o, valid_o, exp_g, exp_v);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(4'b0000, 2'd0, 1'b0);
        check(4'b0001, 2'd0, 1'b1);
        check(4'b0010, 2'd1, 1'b1);
        check(4'b0100, 2'd2, 1'b1);
        check(4'b1000, 2'd3, 1'b1);
        check(4'b0110, 2'd2, 1'b1);
        check(4'b1100, 2'd3, 1'b1);
        check(4'b1111, 2'd3, 1'b1);
        if (fails == 0) $display("ALL_TESTS_PASSED");
        $finish;
    end
endmodule
""",
        "gradeTb": "",
        "standaloneChecks": {
            "required": [
                {"pattern": r"\$dumpfile\s*\(\s*\"wave\.vcd\"\s*\)", "message": "Include $dumpfile(\"wave.vcd\")"},
                {"pattern": r"\$dumpvars", "message": "Include $dumpvars"},
                {"pattern": r"4'b1100|4'b1111|4'b1101|4'b1110|4'h[cdefCDEF]", "message": "Test conflict where req_i[3] and req_i[2] are both high"},
                {"pattern": r"4'b0000|4'h0", "message": "Test idle req_i = 4'b0000"},
                {"pattern": r"assert\s*\(|if\s*\([^)]*!==", "message": "Use 4-state assertions"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M2.2",
        "moduleId": 2,
        "code": "M2.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Guided 5-Stage Triage: 3-Bug 16-Bit ALU Slice",
        "topModule": "alu16_slice",
        "editTarget": "dut",
        "waveformSignals": ["op_i", "a_i", "b_i", "res_o", "zero_o"],
        "compareSignals": ["res_o", "zero_o"],
        "statement": (
            "Apply the **5-Stage Hardware Debug Triage Loop** to a broken 16-bit ALU slice (`2'b00`: `a+b`, `2'b01`: `a-b`, `2'b10`: `a&b`, `2'b11`: `a|b`; `zero_o` = `res_o == 0`).\n\n"
            "Three layered bugs span Stages 1–4:\n"
            "* **Stage 1 (Lint):** Exposes `UNDRIVEN` on `z_flag_undriven` and `WIDTHEXPAND` on `1'b0`.\n"
            "* **Stage 2–3 (Test + Waveform Backtrace):** Pinpoints `op_i == 2'b01` computing `+` instead of `-`.\n"
            "* **Stage 4 (4-State X Audit):** Shows `zero_o` painted crimson `X` in 4-state `iverilog`!"
        ),
        "intuition": (
            "Notice how Stage 1 immediately reveals *why* Stage 4 had `X` on `zero_o`: an undriven 4-state `logic` net stays `X` forever."
        ),
        "hints": [
            "Remove `z_flag_undriven` and assign `zero_o = (res_o == 16'h0000);`.",
            "Fix `2'b01` to `res_o = a_i - b_i;` and `default:` to `res_o = '0;`."
        ],
        "triageNotes": [
            "Stage 1: Eliminate `UNDRIVEN` & `WIDTHEXPAND`.",
            "Stage 3–4: Verify 0 Golden Diff mismatches and 0 `X` transitions on `zero_o`."
        ],
        "starterDut": """module alu16_slice (
    input  logic [ 1:0] op_i,
    input  logic [15:0] a_i,
    input  logic [15:0] b_i,
    output logic [15:0] res_o,
    output logic        zero_o
);
    logic z_flag_undriven; // BUG 1 (Stage 1 & 4): Never driven -> stays X!

    always_comb begin
        unique case (op_i)
            2'b00:   res_o = a_i + b_i;
            2'b01:   res_o = a_i + b_i;  // BUG 2 (Stage 3): Should be a_i - b_i!
            2'b10:   res_o = a_i & b_i;
            2'b11:   res_o = a_i | b_i;
            default: res_o = 1'b0;       // BUG 3 (Stage 1): 1-bit literal -> WIDTHEXPAND
        endcase
    end

    assign zero_o = z_flag_undriven;
endmodule
""",
        "solutionDut": """module alu16_slice (
    input  logic [ 1:0] op_i,
    input  logic [15:0] a_i,
    input  logic [15:0] b_i,
    output logic [15:0] res_o,
    output logic        zero_o
);
    always_comb begin
        unique case (op_i)
            2'b00:   res_o = a_i + b_i;
            2'b01:   res_o = a_i - b_i;
            2'b10:   res_o = a_i & b_i;
            2'b11:   res_o = a_i | b_i;
            default: res_o = '0;
        endcase
    end

    assign zero_o = (res_o == 16'h0000);
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [ 1:0] op_i;
    logic [15:0] a_i, b_i, res_o;
    logic        zero_o;
    int fails = 0;

    alu16_slice dut (.op_i(op_i), .a_i(a_i), .b_i(b_i), .res_o(res_o), .zero_o(zero_o));

    task automatic check(input logic [1:0] op, input logic [15:0] a, input logic [15:0] b, input logic [15:0] er, input logic ez);
        op_i = op; a_i = a; b_i = b; #10;
        if (res_o !== er || zero_o !== ez) begin
            $display("FAIL t=%0t: op=%2b a=%4h b=%4h -> res=%4h z=%b (exp %4h %b)", $time, op, a, b, res_o, zero_o, er, ez);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(2'b00, 16'h0010, 16'h0025, 16'h0035, 1'b0);
        check(2'b01, 16'h0050, 16'h0050, 16'h0000, 1'b1);
        check(2'b01, 16'h0100, 16'h0001, 16'h00FF, 1'b0);
        check(2'b10, 16'hF0F0, 16'h0F0F, 16'h0000, 1'b1);
        check(2'b11, 16'hA000, 16'h0055, 16'hA055, 1'b0);
        if (fails == 0) $display("ALL_TESTS_PASSED: 5/5 ALU vectors verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"2'b01\s*:\s*res_o\s*=\s*a_i\s*-\s*b_i", "message": "Fix 2'b01 branch to a_i - b_i"},
                {"pattern": r"zero_o\s*=\s*(\(\s*res_o\s*==\s*(16'h0+|'0)\s*\)|~\s*\(\s*\|\s*res_o\s*\)|~\|res_o|!\(\|res_o\))", "message": "Drive zero_o from res_o == 0"},
                {"pattern": r"default\s*:\s*res_o\s*=\s*('0|16'h0+|16'd0)", "message": "Use sized/fill literal in default branch"},
            ],
            "forbidden": [
                {"pattern": r"z_flag_undriven", "message": "Remove undriven signal z_flag_undriven"},
                {"pattern": r"default\s*:\s*res_o\s*=\s*1'b0", "message": "Fix 1-bit literal width mismatch in default"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M2.3",
        "moduleId": 2,
        "code": "M2.3",
        "kind": "design",
        "badge": "HDLBits Waveform",
        "difficulty": "Intermediate",
        "title": "Build a Full Adder From a Simulation Waveform",
        "topModule": "wave_mystery_comb",
        "editTarget": "dut",
        "waveformSignals": ["a", "b", "c", "y", "z"],
        "compareSignals": ["y", "z"],
        "statement": (
            "Inspired by **HDLBits: Build a Circuit from a Simulation Waveform**!\n\n"
            "Click **Simulate** on the starter first to inspect the target VCD waveform & Golden Diff across all 8 input states of `(a, b, c)` (`000`..`111`). "
            "Read the expected `(y, z)` values from the diff table & waveform, recognize the canonical **1-bit Full Adder** (`y = sum`, `z = cout`), and implement it until Golden Diff is 100% green!"
        ),
        "intuition": (
            "Reverse-engineering truth tables from waveforms is an everyday skill when debugging FPGA ILA captures — and this very Full Adder becomes the building block of Module 4's Ripple-Carry Adder!"
        ),
        "hints": [
            "`y` is `1` when 1 or 3 inputs are `1` (Full Adder sum): `assign y = a ^ b ^ c;`.",
            "`z` is `1` when ≥ 2 inputs are `1` (Full Adder carry-out): `assign z = (a & b) | (b & c) | (a & c);`."
        ],
        "triageNotes": [
            "Stage 2 & 3: Run Simulate on starter to read the expected truth table from the console & waveform diff."
        ],
        "starterDut": """module wave_mystery_comb (
    input  logic a,
    input  logic b,
    input  logic c,
    output logic y,
    output logic z
);
    // Run Simulate first to inspect the target waveform & Golden Diff!
    assign y = 1'b0;
    assign z = 1'b0;
endmodule
""",
        "solutionDut": """module wave_mystery_comb (
    input  logic a,
    input  logic b,
    input  logic c,
    output logic y,
    output logic z
);
    assign y = a ^ b ^ c;
    assign z = (a & b) | (b & c) | (a & c);
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic a, b, c, y, z;
    int fails = 0;

    wave_mystery_comb dut (.a(a), .b(b), .c(c), .y(y), .z(z));

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        for (int idx = 0; idx < 8; idx++) begin
            logic ey, ez;
            {a, b, c} = idx[2:0]; #10;
            ey = a ^ b ^ c;
            ez = (a & b) | (b & c) | (a & c);
            if (y !== ey || z !== ez) begin
                $display("FAIL t=%0t: abc=%b%b%b -> got y=%b z=%b (expected y=%b z=%b)", $time, a, b, c, y, z, ey, ez);
                fails++;
            end
        end
        if (fails == 0) $display("ALL_TESTS_PASSED: Full-adder waveform matched 8/8 states!");
        else            $display("FAILED: %0d state(s) diverged from target waveform.", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"y\s*=\s*[^;]*\^", "message": "Compute XOR sum for y"},
                {"pattern": r"z\s*=\s*[^;]*(\&|\+)", "message": "Compute carry-out majority logic for z"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+y\s*=\s*1'b0\s*;", "message": "y still stubbed"},
                {"pattern": r"assign\s+z\s*=\s*1'b0\s*;", "message": "z still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M2.4",
        "moduleId": 2,
        "code": "M2.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "Author an RS5 SoC Bus-Decode Verification Testbench",
        "topModule": "rs5_addr_decode",
        "editTarget": "tb",
        "waveformSignals": ["mem_op_en_i", "mem_addr_i", "mem_we_i", "en_ram_o", "en_rtc_o", "en_plic_o", "en_tb_o", "en_periph_o", "periph_we_o"],
        "compareSignals": ["en_ram_o", "en_rtc_o", "en_plic_o", "en_tb_o", "en_periph_o", "periph_we_o"],
        "statement": (
            "Write a self-checking testbench (`tb.sv`) for RS5's SoC address decoder (`RS5_3.pdf` Slides 5–9):\n"
            "1. Exercise RAM (`0x0000_0100`), RTC (`0x2000_0000`), PLIC (`0x4020_0004`), TB Console (`0x8000_4000`), and Custom Peripheral (`0x9000_0200`).\n"
            "2. Include an **idle bus cycle** (`mem_op_en_i = 1'b0` with `mem_addr_i = 32'h9000_0000`) asserting `en_periph_o === 1'b0` — catching the injected ungated-peripheral mutant!"
        ),
        "intuition": (
            "Without testing `mem_op_en_i == 0`, an ungated address decoder triggers phantom peripheral writes on every idle CPU cycle when the address bus rests at `0x9000_xxxx`."
        ),
        "hints": [
            "Write a `task automatic check(...)` and verify `{en_ram_o, en_rtc_o, en_plic_o, en_tb_o, en_periph_o, periph_we_o} === exp`.",
            "Test `check(1'b0, 32'h9000_0000, 4'b1111, 6'b00000_1);` to catch the mutant!"
        ],
        "triageNotes": [
            "Stage 2: Mutation grader confirms your TB passes golden AND fails the ungated mutant."
        ],
        "solutionDut": """module rs5_addr_decode (
    input  logic        mem_op_en_i,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] mem_addr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [ 3:0] mem_we_i,
    output logic        en_ram_o,
    output logic        en_rtc_o,
    output logic        en_plic_o,
    output logic        en_tb_o,
    output logic        en_periph_o,
    output logic        periph_we_o
);
    logic [3:0] nibble;
    assign nibble      = mem_addr_i[31:28];
    assign en_ram_o    = mem_op_en_i && (nibble <  4'h2);
    assign en_rtc_o    = mem_op_en_i && (nibble == 4'h2);
    assign en_plic_o   = mem_op_en_i && (nibble == 4'h4);
    assign en_tb_o     = mem_op_en_i && (nibble == 4'h8);
    assign en_periph_o = mem_op_en_i && (nibble >= 4'h9);
    assign periph_we_o = |mem_we_i;
endmodule
""",
        "buggyDut": """module rs5_addr_decode (
    input  logic        mem_op_en_i,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] mem_addr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [ 3:0] mem_we_i,
    output logic        en_ram_o,
    output logic        en_rtc_o,
    output logic        en_plic_o,
    output logic        en_tb_o,
    output logic        en_periph_o,
    output logic        periph_we_o
);
    logic [3:0] nibble;
    assign nibble      = mem_addr_i[31:28];
    assign en_ram_o    = mem_op_en_i && (nibble <  4'h2);
    assign en_rtc_o    = mem_op_en_i && (nibble == 4'h2);
    assign en_plic_o   = mem_op_en_i && (nibble == 4'h4);
    assign en_tb_o     = mem_op_en_i && (nibble == 4'h8);
    assign en_periph_o = (nibble >= 4'h9); // MUTANT: ungated!
    assign periph_we_o = |mem_we_i;
endmodule
""",
        "starterDut": """// Read-only DUT reference — edit the `tb.sv` tab!
module rs5_addr_decode (
    input  logic        mem_op_en_i,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] mem_addr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    input  logic [ 3:0] mem_we_i,
    output logic        en_ram_o,
    output logic        en_rtc_o,
    output logic        en_plic_o,
    output logic        en_tb_o,
    output logic        en_periph_o,
    output logic        periph_we_o
);
    logic [3:0] nibble;
    assign nibble      = mem_addr_i[31:28];
    assign en_ram_o    = mem_op_en_i && (nibble <  4'h2);
    assign en_rtc_o    = mem_op_en_i && (nibble == 4'h2);
    assign en_plic_o   = mem_op_en_i && (nibble == 4'h4);
    assign en_tb_o     = mem_op_en_i && (nibble == 4'h8);
    assign en_periph_o = mem_op_en_i && (nibble >= 4'h9);
    assign periph_we_o = |mem_we_i;
endmodule
""",
        "starterTb": """`timescale 1ns/1ps
module tb;
    logic        mem_op_en_i;
    logic [31:0] mem_addr_i;
    logic [ 3:0] mem_we_i;
    logic        en_ram_o, en_rtc_o, en_plic_o, en_tb_o, en_periph_o, periph_we_o;

    rs5_addr_decode dut (
        .mem_op_en_i(mem_op_en_i), .mem_addr_i(mem_addr_i), .mem_we_i(mem_we_i),
        .en_ram_o(en_ram_o), .en_rtc_o(en_rtc_o), .en_plic_o(en_plic_o),
        .en_tb_o(en_tb_o), .en_periph_o(en_periph_o), .periph_we_o(periph_we_o)
    );

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        mem_op_en_i = 1'b1; mem_addr_i = 32'h0000_0100; mem_we_i = 4'b0000; #10;
        assert (en_ram_o === 1'b1 && periph_we_o === 1'b0)
            else $display("FAIL t=%0t addr=%8X", $time, mem_addr_i);

        // TODO: Test RTC, PLIC, TB, PERIPH, and IDLE cycle (mem_op_en_i=0 on 0x9000_0000)!

        $display("ALL_TESTS_PASSED");
        $finish;
    end
endmodule
""",
        "solutionTb": """`timescale 1ns/1ps
module tb;
    logic        mem_op_en_i;
    logic [31:0] mem_addr_i;
    logic [ 3:0] mem_we_i;
    logic        en_ram_o, en_rtc_o, en_plic_o, en_tb_o, en_periph_o, periph_we_o;
    int fails = 0;

    rs5_addr_decode dut (
        .mem_op_en_i(mem_op_en_i), .mem_addr_i(mem_addr_i), .mem_we_i(mem_we_i),
        .en_ram_o(en_ram_o), .en_rtc_o(en_rtc_o), .en_plic_o(en_plic_o),
        .en_tb_o(en_tb_o), .en_periph_o(en_periph_o), .periph_we_o(periph_we_o)
    );

    task automatic check(input logic op, input logic [31:0] addr, input logic [3:0] we, input logic [5:0] exp);
        logic [5:0] got;
        mem_op_en_i = op; mem_addr_i = addr; mem_we_i = we; #10;
        got = {en_ram_o, en_rtc_o, en_plic_o, en_tb_o, en_periph_o, periph_we_o};
        assert (got === exp)
        else begin
            $display("FAIL t=%0t: op=%b addr=%8X -> got=%6b exp=%6b", $time, op, addr, got, exp);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(1'b1, 32'h0000_0100, 4'b0000, 6'b10000_0);
        check(1'b1, 32'h2000_0000, 4'b0000, 6'b01000_0);
        check(1'b1, 32'h4020_0004, 4'b0001, 6'b00100_1);
        check(1'b1, 32'h8000_4000, 4'b0001, 6'b00010_1);
        check(1'b1, 32'h9000_0200, 4'b1111, 6'b00001_1);
        check(1'b0, 32'h9000_0000, 4'b1111, 6'b00000_1);
        if (fails == 0) $display("ALL_TESTS_PASSED");
        $finish;
    end
endmodule
""",
        "gradeTb": "",
        "standaloneChecks": {
            "required": [
                {"pattern": r"\$dumpfile\s*\(\s*\"wave\.vcd\"\s*\)", "message": "Include $dumpfile(\"wave.vcd\")"},
                {"pattern": r"32'h9000", "message": "Test peripheral address 0x9000_xxxx"},
                {"pattern": r"mem_op_en_i\s*=\s*1'b0|check\s*\(\s*1'b0", "message": "Test idle cycle mem_op_en_i = 0"},
                {"pattern": r"assert\s*\(|if\s*\([^)]*!==", "message": "Use 4-state equality assertions"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# MODULE 3 EXERCISES (M3.1 – M3.4) — always_comb, Latches, Muxes, Decoders & Priority Encoders
# =============================================================================

M3_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M3.1",
        "moduleId": 3,
        "code": "M3.1",
        "kind": "drill",
        "badge": "Component Drill",
        "difficulty": "Foundational",
        "title": "Canonical 4:1 Mux, Enabled 2-to-4 Decoder & Byte-Lane Mux",
        "topModule": "mux4_dec2to4",
        "editTarget": "dut",
        "waveformSignals": ["sel_i", "en_i", "we_i", "mux_o", "dec_o", "merged_o"],
        "compareSignals": ["mux_o", "dec_o", "merged_o"],
        "statement": (
            "Build the three canonical routing blocks that appear everywhere in digital architecture:\n"
            "1. **4-to-1 32-bit Multiplexer (`mux_o`):** Use `always_comb` + `unique case (sel_i)` to select among `d0_i`..`d3_i`.\n"
            "2. **Enabled 2-to-4 One-Hot Decoder (`dec_o[3:0]`):** When `en_i == 1'b1`, set bit `sel_i` (`4'b0001 << sel_i`); when `en_i == 1'b0`, output `4'b0000`.\n"
            "3. **4-Byte Strobe Write Merger (`merged_o[31:0]` — `rtl/plic.sv` twin):** For each byte lane `b = 0..3`, select `d1_i[8*b +: 8]` when `we_i[b]` is `1`, else keep `d0_i[8*b +: 8]`."
        ),
        "intuition": (
            "Multiplexers and decoders are the skeleton of every processor datapath: `mux_o` models RS5's result/read-data muxes, `dec_o` models chip-select decoding, and `merged_o` is verbatim `rtl/plic.sv` lines 100–103!"
        ),
        "vhdlBridge": (
            "In *Free Range VHDL*, you used `with sel select` or `when ... else`. In SystemVerilog, ternary `?:` shines for 2:1 muxes while `always_comb` + `unique case` shines for 4:1 / N:1 muxes."
        ),
        "hints": [
            "For `mux_o`: use `unique case (sel_i) 2'd0: mux_o = d0_i; ... default: mux_o = '0; endcase`.",
            "For `dec_o`: `assign dec_o = en_i ? (4'b0001 << sel_i) : 4'b0000;` (sized `4'b0001` avoids `WIDTHEXPAND`!).",
            "For `merged_o`: four 2:1 ternary `assign`s per byte lane `[31:24]`, `[23:16]`, `[15:8]`, `[7:0]`."
        ],
        "triageNotes": [
            "Stage 5 (Synthesis): Inspect Yosys cell counts — expect `$mux`/`$pmux` and `0` latches!"
        ],
        "starterDut": """module mux4_dec2to4 (
    input  logic [ 1:0] sel_i,
    input  logic        en_i,
    input  logic [ 3:0] we_i,
    input  logic [31:0] d0_i,
    input  logic [31:0] d1_i,
    input  logic [31:0] d2_i,
    input  logic [31:0] d3_i,
    output logic [31:0] mux_o,
    output logic [ 3:0] dec_o,
    output logic [31:0] merged_o
);
    // TODO 1: 4:1 32-bit multiplexer using always_comb + unique case
    always_comb begin
        mux_o = '0;
    end

    // TODO 2: Enabled 2-to-4 one-hot decoder
    assign dec_o = 4'b0000;

    // TODO 3: 4-byte strobe write merger (we_i[b] ? d1_i byte : d0_i byte)
    assign merged_o = d0_i;
endmodule
""",
        "solutionDut": """module mux4_dec2to4 (
    input  logic [ 1:0] sel_i,
    input  logic        en_i,
    input  logic [ 3:0] we_i,
    input  logic [31:0] d0_i,
    input  logic [31:0] d1_i,
    input  logic [31:0] d2_i,
    input  logic [31:0] d3_i,
    output logic [31:0] mux_o,
    output logic [ 3:0] dec_o,
    output logic [31:0] merged_o
);
    always_comb begin
        unique case (sel_i)
            2'd0:    mux_o = d0_i;
            2'd1:    mux_o = d1_i;
            2'd2:    mux_o = d2_i;
            2'd3:    mux_o = d3_i;
            default: mux_o = '0;
        endcase
    end

    assign dec_o = en_i ? (4'b0001 << sel_i) : 4'b0000;

    assign merged_o[31:24] = we_i[3] ? d1_i[31:24] : d0_i[31:24];
    assign merged_o[23:16] = we_i[2] ? d1_i[23:16] : d0_i[23:16];
    assign merged_o[15: 8] = we_i[1] ? d1_i[15: 8] : d0_i[15: 8];
    assign merged_o[ 7: 0] = we_i[0] ? d1_i[ 7: 0] : d0_i[ 7: 0];
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [ 1:0] sel_i;
    logic        en_i;
    logic [ 3:0] we_i, dec_o;
    logic [31:0] d0_i, d1_i, d2_i, d3_i, mux_o, merged_o;
    int fails = 0;

    mux4_dec2to4 dut (
        .sel_i(sel_i), .en_i(en_i), .we_i(we_i),
        .d0_i(d0_i), .d1_i(d1_i), .d2_i(d2_i), .d3_i(d3_i),
        .mux_o(mux_o), .dec_o(dec_o), .merged_o(merged_o)
    );

    task automatic check(input logic [1:0] s, input logic e, input logic [3:0] w, input logic [31:0] em, input logic [3:0] ed, input logic [31:0] emg);
        sel_i = s; en_i = e; we_i = w; #10;
        if (mux_o !== em || dec_o !== ed || merged_o !== emg) begin
            $display("FAIL t=%0t: sel=%0d en=%b we=%4b -> mux=%8h dec=%4b mrg=%8h", $time, s, e, w, mux_o, dec_o, merged_o);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        d0_i = 32'h1122_3344; d1_i = 32'hAABB_CCDD; d2_i = 32'h5566_7788; d3_i = 32'hCAFE_BABE;
        check(2'd0, 1'b1, 4'b0000, 32'h1122_3344, 4'b0001, 32'h1122_3344);
        check(2'd1, 1'b1, 4'b0101, 32'hAABB_CCDD, 4'b0010, 32'h11BB_33DD);
        check(2'd2, 1'b1, 4'b1100, 32'h5566_7788, 4'b0100, 32'hAABB_3344);
        check(2'd3, 1'b1, 4'b1111, 32'hCAFE_BABE, 4'b1000, 32'hAABB_CCDD);
        check(2'd3, 1'b0, 4'b0001, 32'hCAFE_BABE, 4'b0000, 32'h1122_33DD);
        if (fails == 0) $display("ALL_TESTS_PASSED: 5/5 mux/decoder/byte-merge vectors verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"unique\s+case\s*\(\s*sel_i\s*\)", "message": "Use `unique case (sel_i)` for 4:1 mux"},
                {"pattern": r"4'b0001\s*<<\s*sel_i|unique\s+case", "message": "Implement enabled 2-to-4 one-hot decoder"},
                {"pattern": r"we_i\s*\[\s*3\s*\].*31\s*:\s*24", "message": "Implement 4-byte lane muxing"},
            ],
            "forbidden": [
                {"pattern": r"dec_o\s*=\s*4'b0000\s*;", "message": "dec_o still tied to 4'b0000"},
                {"pattern": r"merged_o\s*=\s*d0_i\s*;", "message": "merged_o still passes d0_i unchanged"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M3.2",
        "moduleId": 3,
        "code": "M3.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Eliminate the Inferred `$dlatch` & Priority Inversion Bug",
        "topModule": "prio_enc_latch_bug",
        "editTarget": "dut",
        "waveformSignals": ["en_i", "req_i", "idx_o", "valid_o"],
        "compareSignals": ["idx_o", "valid_o"],
        "statement": (
            "Run **1. Lint** and **5. Synthesize (Yosys)** on `prio_enc_latch_bug` right now — watch **BOTH** Verilator (`%Warning-LATCH`) and Yosys (`REJECTED: inferred latch in always_comb`) catch the structural bug immediately!\n\n"
            "Spec: When `en_i == 1'b1`, output `valid_o = |req_i` and `idx_o` = highest set bit of `req_i[3:0]` (`3 > 2 > 1 > 0`). When `en_i == 1'b0`, both `idx_o` and `valid_o` must cleanly drive `0` with **zero inferred latches**."
        ),
        "intuition": (
            "1. An `if (en_i)` inside `always_comb` without an `else` or top-of-block default tells synthesis: *'Hold the old value when `en_i == 0`'* → unintended `$dlatch`!\n"
            "2. Check the priority chain too: `req_i[2]` was accidentally placed before `req_i[3]`!"
        ),
        "hints": [
            "Assign `idx_o = 2'd0; valid_o = 1'b0;` at the very top of `always_comb` (Golden Latch-Prevention Pattern).",
            "Order the priority chain `req_i[3]`, then `req_i[2]`, then `req_i[1]`."
        ],
        "triageNotes": [
            "Stage 1 (Lint): Verilator flags `%Warning-LATCH` on `idx_o` & `valid_o`.",
            "Stage 5 (Yosys): Starter is REJECTED for inferred latch; after fix, confirm `0 latches`!"
        ],
        "starterDut": """module prio_enc_latch_bug (
    input  logic       en_i,
    input  logic [3:0] req_i,
    output logic [1:0] idx_o,
    output logic       valid_o
);
    // BUG 1: Missing top-of-block defaults / else -> infers $dlatch on idx_o and valid_o!
    always_comb begin
        if (en_i) begin
            valid_o = |req_i;
            // BUG 2: Priority inversion (req_i[2] checked before req_i[3]!)
            if      (req_i[2]) idx_o = 2'd2;
            else if (req_i[3]) idx_o = 2'd3;
            else if (req_i[1]) idx_o = 2'd1;
            else               idx_o = 2'd0;
        end
    end
endmodule
""",
        "solutionDut": """module prio_enc_latch_bug (
    input  logic       en_i,
    input  logic [3:0] req_i,
    output logic [1:0] idx_o,
    output logic       valid_o
);
    always_comb begin
        idx_o   = 2'd0;
        valid_o = 1'b0;
        if (en_i) begin
            valid_o = |req_i;
            if      (req_i[3]) idx_o = 2'd3;
            else if (req_i[2]) idx_o = 2'd2;
            else if (req_i[1]) idx_o = 2'd1;
        end
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic       en_i, valid_o;
    logic [3:0] req_i;
    logic [1:0] idx_o;
    int fails = 0;

    prio_enc_latch_bug dut (.en_i(en_i), .req_i(req_i), .idx_o(idx_o), .valid_o(valid_o));

    task automatic check(input logic e, input logic [3:0] r, input logic [1:0] ei, input logic ev);
        en_i = e; req_i = r; #10;
        if (idx_o !== ei || valid_o !== ev) begin
            $display("FAIL t=%0t: en=%b req=%4b -> idx=%0d v=%b (exp %0d %b)", $time, e, r, idx_o, valid_o, ei, ev);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(1'b1, 4'b1100, 2'd3, 1'b1); // Catches priority inversion!
        check(1'b0, 4'b1111, 2'd0, 1'b0); // Catches latch holding previous state!
        check(1'b1, 4'b0110, 2'd2, 1'b1);
        check(1'b1, 4'b0001, 2'd0, 1'b1);
        check(1'b1, 4'b0000, 2'd0, 1'b0);
        if (fails == 0) $display("ALL_TESTS_PASSED: 5/5 priority encoder vectors verified with 0 latches.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"if\s*\(\s*req_i\s*\[\s*3\s*\]\s*\).*else\s+if\s*\(\s*req_i\s*\[\s*2\s*\]\s*\)", "message": "Check req_i[3] before req_i[2]"},
            ],
            "forbidden": [
                {"pattern": r"if\s*\(\s*req_i\s*\[\s*2\s*\]\s*\)\s*idx_o\s*=\s*2'd2\s*;\s*else\s+if\s*\(\s*req_i\s*\[\s*3\s*\]\s*\)", "message": "Fix priority inversion (req_i[3] must beat req_i[2])"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M3.3",
        "moduleId": 3,
        "code": "M3.3",
        "kind": "design",
        "badge": "Component Drill",
        "difficulty": "Intermediate",
        "title": "RV32I Opcode Classifier (`rtl/decode.sv` Pattern)",
        "topModule": "rv_op_classifier",
        "editTarget": "dut",
        "waveformSignals": ["opcode_i", "is_alu_r_o", "is_alu_i_o", "is_load_o", "is_store_o", "is_branch_o", "illegal_o"],
        "compareSignals": ["is_alu_r_o", "is_alu_i_o", "is_load_o", "is_store_o", "is_branch_o", "illegal_o"],
        "statement": (
            "Write a latch-free RV32I instruction-class decoder `rv_op_classifier` using top-of-block defaults + `unique case (opcode_i)`:\n"
            "* `7'b0110011` (`OP`): `is_alu_r_o = 1'b1`\n"
            "* `7'b0010011` (`OP-IMM`): `is_alu_i_o = 1'b1`\n"
            "* `7'b0000011` (`LOAD`): `is_load_o = 1'b1`\n"
            "* `7'b0100011` (`STORE`): `is_store_o = 1'b1`\n"
            "* `7'b1100011` (`BRANCH`): `is_branch_o = 1'b1`\n"
            "* `default:` → `illegal_o = 1'b1`."
        ),
        "intuition": (
            "Default-assigning all 6 outputs to `1'b0` at the top of `always_comb` turns each opcode branch into a crisp 1-liner while guaranteeing 0 latches."
        ),
        "hints": [
            "Assign all 6 outputs to `1'b0` first, then assert only the matching output inside `unique case (opcode_i)`."
        ],
        "triageNotes": [
            "Stage 1 & 5: Confirm 0 Verilator warnings and 0 Yosys `$dlatch` cells."
        ],
        "starterDut": """module rv_op_classifier (
    input  logic [6:0] opcode_i,
    output logic       is_alu_r_o,
    output logic       is_alu_i_o,
    output logic       is_load_o,
    output logic       is_store_o,
    output logic       is_branch_o,
    output logic       illegal_o
);
    always_comb begin
        // TODO: Default-assign all 6 flags to 1'b0, then decode opcode_i via unique case
        is_alu_r_o  = 1'b0;
        is_alu_i_o  = 1'b0;
        is_load_o   = 1'b0;
        is_store_o  = 1'b0;
        is_branch_o = 1'b0;
        illegal_o   = 1'b1;
    end
endmodule
""",
        "solutionDut": """module rv_op_classifier (
    input  logic [6:0] opcode_i,
    output logic       is_alu_r_o,
    output logic       is_alu_i_o,
    output logic       is_load_o,
    output logic       is_store_o,
    output logic       is_branch_o,
    output logic       illegal_o
);
    always_comb begin
        is_alu_r_o  = 1'b0;
        is_alu_i_o  = 1'b0;
        is_load_o   = 1'b0;
        is_store_o  = 1'b0;
        is_branch_o = 1'b0;
        illegal_o   = 1'b0;

        unique case (opcode_i)
            7'b0110011: is_alu_r_o  = 1'b1;
            7'b0010011: is_alu_i_o  = 1'b1;
            7'b0000011: is_load_o   = 1'b1;
            7'b0100011: is_store_o  = 1'b1;
            7'b1100011: is_branch_o = 1'b1;
            default:    illegal_o   = 1'b1;
        endcase
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [6:0] opcode_i;
    logic is_alu_r_o, is_alu_i_o, is_load_o, is_store_o, is_branch_o, illegal_o;
    int fails = 0;

    rv_op_classifier dut (
        .opcode_i(opcode_i), .is_alu_r_o(is_alu_r_o), .is_alu_i_o(is_alu_i_o),
        .is_load_o(is_load_o), .is_store_o(is_store_o), .is_branch_o(is_branch_o), .illegal_o(illegal_o)
    );

    task automatic check(input logic [6:0] op, input logic [5:0] exp);
        logic [5:0] got;
        opcode_i = op; #10;
        got = {is_alu_r_o, is_alu_i_o, is_load_o, is_store_o, is_branch_o, illegal_o};
        if (got !== exp) begin
            $display("FAIL t=%0t: opcode=%7b -> got=%6b exp=%6b", $time, op, got, exp);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(7'b0110011, 6'b100000);
        check(7'b0010011, 6'b010000);
        check(7'b0000011, 6'b001000);
        check(7'b0100011, 6'b000100);
        check(7'b1100011, 6'b000010);
        check(7'b1111111, 6'b000001);
        check(7'b0000000, 6'b000001);
        if (fails == 0) $display("ALL_TESTS_PASSED: 7/7 opcode classifications verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"unique\s+case\s*\(\s*opcode_i\s*\)", "message": "Use `unique case (opcode_i)`"},
                {"pattern": r"7'b0110011", "message": "Decode R-type OP"},
                {"pattern": r"7'b0010011", "message": "Decode I-type OP-IMM"},
                {"pattern": r"7'b0000011", "message": "Decode LOAD"},
                {"pattern": r"7'b0100011", "message": "Decode STORE"},
                {"pattern": r"7'b1100011", "message": "Decode BRANCH"},
                {"pattern": r"default\s*:", "message": "Include default illegal branch"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M3.4",
        "moduleId": 3,
        "code": "M3.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "RS5 SoC Address Decoder + 5-Way Read-Data Mux (`RS5_3.pdf`)",
        "topModule": "rs5_soc_bus_comb",
        "editTarget": "dut",
        "waveformSignals": ["mem_op_en_i", "mem_addr_i", "en_ram_o", "en_rtc_o", "en_plic_o", "en_tb_o", "en_periph_o", "mem_data_read_o"],
        "compareSignals": ["en_ram_o", "en_rtc_o", "en_plic_o", "en_tb_o", "en_periph_o", "mem_data_read_o"],
        "statement": (
            "Assemble the complete combinational bus fabric from **`RS5_3.pdf` Slides 7–8** (`sim/testbench.sv`):\n"
            "1. **Address Decoder (`always_comb`):** Gated by `mem_op_en_i`, decode `mem_addr_i[31:28]` into `en_ram_o` (`< 4'h2`), `en_rtc_o` (`== 4'h2`), `en_plic_o` (`== 4'h4`), `en_tb_o` (`== 4'h8`), and `en_periph_o` (`>= 4'h9`), with top-of-block `1'b0` defaults.\n"
            "2. **5-Way Read-Data Multiplexer (`always_comb`):** Using registered select inputs `{sel_tb_r_i, sel_plic_r_i, sel_rtc_r_i, sel_periph_r_i}`, mux `mem_data_read_o` among `data_tb_i`, `data_plic_i`, `data_rtc_i`, `data_periph_i`, and `default: data_ram_i`!"
        ),
        "intuition": (
            "This is the EXACT combinational top-level interconnect you edit when attaching a custom accelerator to RS5 (`RS5_3.pdf` Slides 7–8) — a canonical decoder + a canonical 5:1 multiplexer!"
        ),
        "hints": [
            "Default all five `en_*_o = 1'b0;` at the top of the first `always_comb`, then decode `mem_addr_i[31:28]` when `mem_op_en_i` is high.",
            "In the second `always_comb`, use `unique case ({sel_tb_r_i, sel_plic_r_i, sel_rtc_r_i, sel_periph_r_i})` or priority `if / else if` selecting `data_ram_i` in `default`."
        ],
        "triageNotes": [
            "Stage 1 & 5: Verify 0 latches and 0 Verilator warnings."
        ],
        "starterDut": """module rs5_soc_bus_comb (
    input  logic        mem_op_en_i,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] mem_addr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    output logic        en_ram_o,
    output logic        en_rtc_o,
    output logic        en_plic_o,
    output logic        en_tb_o,
    output logic        en_periph_o,

    input  logic        sel_tb_r_i,
    input  logic        sel_plic_r_i,
    input  logic        sel_rtc_r_i,
    input  logic        sel_periph_r_i,
    input  logic [31:0] data_ram_i,
    input  logic [31:0] data_rtc_i,
    input  logic [31:0] data_plic_i,
    input  logic [31:0] data_tb_i,
    input  logic [31:0] data_periph_i,
    output logic [31:0] mem_data_read_o
);
    // TODO 1: High-nibble address decoder (RS5_3.pdf Slide 7)
    always_comb begin
        en_ram_o    = 1'b0;
        en_rtc_o    = 1'b0;
        en_plic_o   = 1'b0;
        en_tb_o     = 1'b0;
        en_periph_o = 1'b0;
    end

    // TODO 2: 5-way read-data multiplexer (RS5_3.pdf Slide 8)
    always_comb begin
        mem_data_read_o = data_ram_i;
    end
endmodule
""",
        "solutionDut": """module rs5_soc_bus_comb (
    input  logic        mem_op_en_i,
    /* verilator lint_off UNUSEDSIGNAL */
    input  logic [31:0] mem_addr_i,
    /* verilator lint_on UNUSEDSIGNAL */
    output logic        en_ram_o,
    output logic        en_rtc_o,
    output logic        en_plic_o,
    output logic        en_tb_o,
    output logic        en_periph_o,

    input  logic        sel_tb_r_i,
    input  logic        sel_plic_r_i,
    input  logic        sel_rtc_r_i,
    input  logic        sel_periph_r_i,
    input  logic [31:0] data_ram_i,
    input  logic [31:0] data_rtc_i,
    input  logic [31:0] data_plic_i,
    input  logic [31:0] data_tb_i,
    input  logic [31:0] data_periph_i,
    output logic [31:0] mem_data_read_o
);
    always_comb begin
        en_ram_o    = 1'b0;
        en_rtc_o    = 1'b0;
        en_plic_o   = 1'b0;
        en_tb_o     = 1'b0;
        en_periph_o = 1'b0;
        if (mem_op_en_i) begin
            if      (mem_addr_i[31:28] <  4'h2) en_ram_o    = 1'b1;
            else if (mem_addr_i[31:28] == 4'h2) en_rtc_o    = 1'b1;
            else if (mem_addr_i[31:28] == 4'h4) en_plic_o   = 1'b1;
            else if (mem_addr_i[31:28] == 4'h8) en_tb_o     = 1'b1;
            else if (mem_addr_i[31:28] >= 4'h9) en_periph_o = 1'b1;
        end
    end

    always_comb begin
        if      (sel_tb_r_i)     mem_data_read_o = data_tb_i;
        else if (sel_plic_r_i)   mem_data_read_o = data_plic_i;
        else if (sel_rtc_r_i)    mem_data_read_o = data_rtc_i;
        else if (sel_periph_r_i) mem_data_read_o = data_periph_i;
        else                     mem_data_read_o = data_ram_i;
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic        mem_op_en_i, en_ram_o, en_rtc_o, en_plic_o, en_tb_o, en_periph_o;
    logic        sel_tb_r_i, sel_plic_r_i, sel_rtc_r_i, sel_periph_r_i;
    logic [31:0] mem_addr_i, data_ram_i, data_rtc_i, data_plic_i, data_tb_i, data_periph_i, mem_data_read_o;
    int fails = 0;

    rs5_soc_bus_comb dut (
        .mem_op_en_i(mem_op_en_i), .mem_addr_i(mem_addr_i),
        .en_ram_o(en_ram_o), .en_rtc_o(en_rtc_o), .en_plic_o(en_plic_o), .en_tb_o(en_tb_o), .en_periph_o(en_periph_o),
        .sel_tb_r_i(sel_tb_r_i), .sel_plic_r_i(sel_plic_r_i), .sel_rtc_r_i(sel_rtc_r_i), .sel_periph_r_i(sel_periph_r_i),
        .data_ram_i(data_ram_i), .data_rtc_i(data_rtc_i), .data_plic_i(data_plic_i), .data_tb_i(data_tb_i), .data_periph_i(data_periph_i),
        .mem_data_read_o(mem_data_read_o)
    );

    task automatic check(input logic op, input logic [31:0] addr, input logic [3:0] sels, input logic [4:0] exp_en, input logic [31:0] exp_rd);
        logic [4:0] got_en;
        mem_op_en_i = op; mem_addr_i = addr;
        {sel_tb_r_i, sel_plic_r_i, sel_rtc_r_i, sel_periph_r_i} = sels;
        #10;
        got_en = {en_ram_o, en_rtc_o, en_plic_o, en_tb_o, en_periph_o};
        if (got_en !== exp_en || mem_data_read_o !== exp_rd) begin
            $display("FAIL t=%0t: addr=%8h sels=%4b -> en=%5b rd=%8h (exp %5b %8h)", $time, addr, sels, got_en, mem_data_read_o, exp_en, exp_rd);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        data_ram_i = 32'h1111_0001; data_rtc_i = 32'h2222_0002; data_plic_i = 32'h4444_0004;
        data_tb_i  = 32'h8888_0008; data_periph_i = 32'h9999_0009;
        check(1'b1, 32'h0000_0400, 4'b0000, 5'b10000, 32'h1111_0001);
        check(1'b1, 32'h2000_0000, 4'b0010, 5'b01000, 32'h2222_0002);
        check(1'b1, 32'h4020_0004, 4'b0100, 5'b00100, 32'h4444_0004);
        check(1'b1, 32'h8000_4000, 4'b1000, 5'b00010, 32'h8888_0008);
        check(1'b1, 32'h9000_0200, 4'b0001, 5'b00001, 32'h9999_0009);
        check(1'b0, 32'h9000_0200, 4'b0000, 5'b00000, 32'h1111_0001);
        if (fails == 0) $display("ALL_TESTS_PASSED: 6/6 RS5 SoC decode + read-mux vectors verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"mem_addr_i\s*\[\s*31\s*:\s*28\s*\]", "message": "Decode top nibble mem_addr_i[31:28]"},
                {"pattern": r"4'h9", "message": "Decode custom peripheral >= 4'h9"},
                {"pattern": r"data_periph_i", "message": "Mux data_periph_i into mem_data_read_o"},
                {"pattern": r"data_plic_i", "message": "Mux data_plic_i into mem_data_read_o"},
            ],
            "forbidden": [
                {"pattern": r"always_comb\s+begin\s+mem_data_read_o\s*=\s*data_ram_i\s*;\s*end", "message": "Read-data mux still returns only data_ram_i"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]

# =============================================================================
# MODULE 4 EXERCISES (M4.1 – M4.4) — Bit-Width/Signedness & Arithmetic Hardware
# =============================================================================

M4_EXERCISES: List[Dict[str, Any]] = [
    {
        "id": "M4.1",
        "moduleId": 4,
        "code": "M4.1",
        "kind": "drill",
        "badge": "Component Drill",
        "difficulty": "Foundational",
        "title": "Structural Full Adder & 4-Bit Ripple-Carry Adder/Subtractor",
        "topModule": "rca4_addsub",
        "editTarget": "dut",
        "waveformSignals": ["sub_i", "a_i", "b_i", "sum_o", "cout_o", "ovf_o"],
        "compareSignals": ["sum_o", "cout_o", "ovf_o"],
        "statement": (
            "Build arithmetic hardware from the ground up (Harris & Harris Ch. 5.2 + HDLBits Arithmetic Circuits):\n"
            "1. Complete the 1-bit `full_adder` submodule (`sum_o = a_i ^ b_i ^ cin_i`, `cout_o = (a_i & b_i) | (b_i & cin_i) | (a_i & cin_i)`).\n"
            "2. Inside `rca4_addsub`, structurally instantiate **4 `full_adder` instances** (`fa0`..`fa3`) to compute `a_i + b_i` when `sub_i == 0`, or `a_i - b_i` (`a_i + ~b_i + 1`) when `sub_i == 1`.\n"
            "3. Output `sum_o[3:0]`, unsigned carry-out `cout_o = c[4]`, and **two's-complement signed overflow** `ovf_o = c[4] ^ c[3]`!"
        ),
        "intuition": (
            "XORing each bit of `b_i` with `sub_i` (`b_eff = b_i ^ {4{sub_i}}`) and feeding `sub_i` into `c[0]` turns a Ripple-Carry Adder into a combined Adder/Subtractor for just 4 XOR gates! "
            "And `c[4] ^ c[3]` (carry-out XOR carry-into-MSB) is the classic universal hardware overflow detector."
        ),
        "vhdlBridge": (
            "This mirrors *Free Range VHDL*'s structural Ripple-Carry Adder lab — notice how SystemVerilog's named port connections (`.a_i(a_i[0])`) replace VHDL's `port map (a_i => a_i(0))` without needing a separate `component` declaration!"
        ),
        "hints": [
            "Compute `logic [3:0] b_eff; assign b_eff = b_i ^ {4{sub_i}};` and `logic [4:0] c; assign c[0] = sub_i;`.",
            "Instantiate `full_adder fa0 (.a_i(a_i[0]), .b_i(b_eff[0]), .cin_i(c[0]), .sum_o(sum_o[0]), .cout_o(c[1]));` and repeat for bits 1, 2, 3.",
            "`assign cout_o = c[4]; assign ovf_o = c[4] ^ c[3];`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Check signed overflow `4'sd7 + 4'sd1 = -8` (`4'h8`) → `ovf_o == 1`, whereas `-4'sd1 + 4'sd1 = 0` → `cout_o == 1, ovf_o == 0`!"
        ],
        "starterDut": """module full_adder (
    input  logic a_i,
    input  logic b_i,
    input  logic cin_i,
    output logic sum_o,
    output logic cout_o
);
    // TODO 1: Implement 1-bit full adder
    assign sum_o  = 1'b0;
    assign cout_o = 1'b0;
endmodule

module rca4_addsub (
    input  logic [3:0] a_i,
    input  logic [3:0] b_i,
    input  logic       sub_i,
    output logic [3:0] sum_o,
    output logic       cout_o,
    output logic       ovf_o
);
    // TODO 2: Invert b_i when sub_i=1, instantiate 4 full_adder instances (fa0..fa3),
    //         and drive sum_o, cout_o, and signed overflow ovf_o = c[4] ^ c[3].
    assign sum_o  = '0;
    assign cout_o = 1'b0;
    assign ovf_o  = 1'b0;
endmodule
""",
        "solutionDut": """module full_adder (
    input  logic a_i,
    input  logic b_i,
    input  logic cin_i,
    output logic sum_o,
    output logic cout_o
);
    assign sum_o  = a_i ^ b_i ^ cin_i;
    assign cout_o = (a_i & b_i) | (b_i & cin_i) | (a_i & cin_i);
endmodule

module rca4_addsub (
    input  logic [3:0] a_i,
    input  logic [3:0] b_i,
    input  logic       sub_i,
    output logic [3:0] sum_o,
    output logic       cout_o,
    output logic       ovf_o
);
    logic [3:0] b_eff;
    logic [4:0] c;

    assign b_eff = b_i ^ {4{sub_i}};
    assign c[0]  = sub_i;

    full_adder fa0 (.a_i(a_i[0]), .b_i(b_eff[0]), .cin_i(c[0]), .sum_o(sum_o[0]), .cout_o(c[1]));
    full_adder fa1 (.a_i(a_i[1]), .b_i(b_eff[1]), .cin_i(c[1]), .sum_o(sum_o[1]), .cout_o(c[2]));
    full_adder fa2 (.a_i(a_i[2]), .b_i(b_eff[2]), .cin_i(c[2]), .sum_o(sum_o[2]), .cout_o(c[3]));
    full_adder fa3 (.a_i(a_i[3]), .b_i(b_eff[3]), .cin_i(c[3]), .sum_o(sum_o[3]), .cout_o(c[4]));

    assign cout_o = c[4];
    assign ovf_o  = c[4] ^ c[3];
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [3:0] a_i, b_i, sum_o;
    logic       sub_i, cout_o, ovf_o;
    int fails = 0;

    rca4_addsub dut (.a_i(a_i), .b_i(b_i), .sub_i(sub_i), .sum_o(sum_o), .cout_o(cout_o), .ovf_o(ovf_o));

    task automatic check(input logic [3:0] a, input logic [3:0] b, input logic sub, input logic [3:0] es, input logic ec, input logic eo);
        a_i = a; b_i = b; sub_i = sub; #10;
        if (sum_o !== es || cout_o !== ec || ovf_o !== eo) begin
            $display("FAIL t=%0t: a=%h b=%h sub=%b -> sum=%h c=%b ovf=%b (exp %h %b %b)", $time, a, b, sub, sum_o, cout_o, ovf_o, es, ec, eo);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(4'd3,  4'd4,  1'b0, 4'd7,  1'b0, 1'b0); // 3 + 4 = 7 (no ovf)
        check(4'd7,  4'd1,  1'b0, 4'd8,  1'b0, 1'b1); // +7 + +1 = -8 (signed ovf!)
        check(4'hF,  4'd1,  1'b0, 4'd0,  1'b1, 1'b0); // -1 + 1 = 0 (cout=1, no signed ovf)
        check(4'd5,  4'd3,  1'b1, 4'd2,  1'b1, 1'b0); // 5 - 3 = 2
        check(4'h8,  4'd1,  1'b1, 4'd7,  1'b1, 1'b1); // -8 - 1 = +7 (signed ovf!)
        if (fails == 0) $display("ALL_TESTS_PASSED: 5/5 ripple-carry adder/subtractor vectors verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"full_adder\s+fa0", "message": "Instantiate full_adder structurally inside rca4_addsub"},
                {"pattern": r"\^\s*\{4\{sub_i\}\}|sub_i\s*\?\s*~b_i\s*:\s*b_i", "message": "Conditionally invert b_i on sub_i"},
                {"pattern": r"ovf_o\s*=\s*c\s*\[\s*4\s*\]\s*\^\s*c\s*\[\s*3\s*\]", "message": "Compute signed overflow as c[4] ^ c[3]"},
            ],
            "forbidden": [
                {"pattern": r"assign\s+sum_o\s*=\s*'0\s*;", "message": "sum_o still stubbed"},
                {"pattern": r"assign\s+ovf_o\s*=\s*1'b0\s*;", "message": "ovf_o still stubbed"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M4.2",
        "moduleId": 4,
        "code": "M4.2",
        "kind": "debug",
        "badge": "5-Stage Triage",
        "difficulty": "Intermediate",
        "title": "Defeat the 3 Classic SV Bit-Width & Signedness Traps",
        "topModule": "signed_cmp_shift_bug",
        "editTarget": "dut",
        "waveformSignals": ["a_i", "b_i", "shamt_i", "is_neg_o", "sra_o", "sum9_o"],
        "compareSignals": ["is_neg_o", "sra_o", "sum9_o"],
        "statement": (
            "Starter `signed_cmp_shift_bug` looks innocent on paper, yet commits **all three notorious SystemVerilog arithmetic traps** (use the **V2 Evaluator** in Theory to inspect each!):\n"
            "1. `is_neg_o`: checks `sval_i < 8'd0` (signed vs. UNSIGNED literal → always `0`!).\n"
            "2. `sra_o`: computes `a_i >>> shamt_i` on an UNSIGNED `logic [7:0]` (fills `0`s instead of sign-extending!).\n"
            "3. `sum9_o[8:0]`: computes `a_i + b_i` without explicit 9-bit operand widening (triggers Verilator `WIDTHEXPAND`!).\n\n"
            "Eliminate all three traps cleanly with 0 Verilator warnings."
        ),
        "intuition": (
            "1. Replace unsigned `8'd0` with signed `8'sd0` (`sval_i < 8'sd0`).\n"
            "2. Wrap `a_i` in `$signed(a_i)` before `>>>` (`$unsigned($signed(a_i) >>> shamt_i)`).\n"
            "3. Zero-extend both 8-bit addends explicitly: `{1'b0, a_i} + {1'b0, b_i}`!"
        ),
        "hints": [
            "Run **1. Lint** first — Verilator flags `WIDTHEXPAND` on `sum9_o = a_i + b_i`.",
            "Compare `sval_i < 8'sd0` (note the `s` for signed!) and shift `$unsigned($signed(a_i) >>> shamt_i)`."
        ],
        "triageNotes": [
            "Stage 1 (Lint): Fix `WIDTHEXPAND` via `{1'b0, a_i} + {1'b0, b_i}`.",
            "Stage 3 (Waveform): Check `a_i = 8'h80`, `shamt_i = 2` → `sra_o == 8'hE0` (NOT `8'h20`!)."
        ],
        "starterDut": """module signed_cmp_shift_bug (
    input  logic signed [7:0] sval_i,
    input  logic        [7:0] a_i,
    input  logic        [7:0] b_i,
    input  logic        [2:0] shamt_i,
    output logic              is_neg_o,
    output logic        [7:0] sra_o,
    output logic        [8:0] sum9_o
);
    // BUG 1: Mixing signed sval_i with UNSIGNED literal 8'd0 forces unsigned compare!
    assign is_neg_o = (sval_i < 8'd0);

    // BUG 2: >>> on unsigned a_i behaves like logical >> (zero-fills instead of sign-extending)!
    assign sra_o    = a_i >>> shamt_i;

    // BUG 3: Implicit width expansion triggers Verilator WIDTHEXPAND!
    assign sum9_o   = a_i + b_i;
endmodule
""",
        "solutionDut": """module signed_cmp_shift_bug (
    input  logic signed [7:0] sval_i,
    input  logic        [7:0] a_i,
    input  logic        [7:0] b_i,
    input  logic        [2:0] shamt_i,
    output logic              is_neg_o,
    output logic        [7:0] sra_o,
    output logic        [8:0] sum9_o
);
    assign is_neg_o = (sval_i < 8'sd0);
    assign sra_o    = $unsigned($signed(a_i) >>> shamt_i);
    assign sum9_o   = {1'b0, a_i} + {1'b0, b_i};
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic signed [7:0] sval_i;
    logic        [7:0] a_i, b_i, sra_o;
    logic        [2:0] shamt_i;
    logic              is_neg_o;
    logic        [8:0] sum9_o;
    int fails = 0;

    signed_cmp_shift_bug dut (
        .sval_i(sval_i), .a_i(a_i), .b_i(b_i), .shamt_i(shamt_i),
        .is_neg_o(is_neg_o), .sra_o(sra_o), .sum9_o(sum9_o)
    );

    task automatic check(input logic signed [7:0] sv, input logic [7:0] a, input logic [7:0] b, input logic [2:0] sh,
                         input logic en, input logic [7:0] esra, input logic [8:0] esum);
        sval_i = sv; a_i = a; b_i = b; shamt_i = sh; #10;
        if (is_neg_o !== en || sra_o !== esra || sum9_o !== esum) begin
            $display("FAIL t=%0t: sv=%0d a=%2h b=%2h sh=%0d -> neg=%b sra=%2h sum9=%3h (exp %b %2h %3h)",
                     $time, sv, a, b, sh, is_neg_o, sra_o, sum9_o, en, esra, esum);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(-8'sd5,   8'h80, 8'd200, 3'd2, 1'b1, 8'hE0, 9'd328);
        check(-8'sd128, 8'hF0, 8'h20,  3'd3, 1'b1, 8'hFE, 9'h110);
        check( 8'sd0,   8'h70, 8'h10,  3'd2, 1'b0, 8'h1C, 9'h080);
        check( 8'sd127, 8'hFF, 8'hFF,  3'd4, 1'b0, 8'hFF, 9'h1FE);
        if (fails == 0) $display("ALL_TESTS_PASSED: 4/4 signedness & width vectors verified.");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"8'sd0|sval_i\s*\[\s*7\s*\]", "message": "Use signed literal 8'sd0 (or sign bit)"},
                {"pattern": r"\$signed\s*\(\s*a_i\s*\)\s*>>>\s*shamt_i", "message": "Wrap a_i in $signed() for >>>"},
                {"pattern": r"\{\s*1'b0\s*,\s*a_i\s*\}\s*\+\s*\{\s*1'b0\s*,\s*b_i\s*\}", "message": "Explicitly zero-extend operands to 9 bits"},
            ],
            "forbidden": [
                {"pattern": r"sval_i\s*<\s*8'd0", "message": "Still comparing signed sval_i against unsigned 8'd0"},
                {"pattern": r"sra_o\s*=\s*a_i\s*>>>", "message": "Still shifting unsigned a_i with >>>"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M4.3",
        "moduleId": 4,
        "code": "M4.3",
        "kind": "design",
        "badge": "Component Drill",
        "difficulty": "Intermediate",
        "title": "Complete 32-Bit RV32I Core ALU (`rtl/execute.sv` Twin)",
        "topModule": "rv32i_alu",
        "editTarget": "dut",
        "waveformSignals": ["alu_op_i", "a_i", "b_i", "result_o", "zero_o"],
        "compareSignals": ["result_o", "zero_o"],
        "statement": (
            "Combine everything in Part I (muxing, arithmetic, signed/unsigned comparisons, barrel shifts, latch-free `always_comb`) into a complete **32-bit RV32I Core ALU** (`rv32i_alu`):\n"
            "* `4'd0` (`ADD`): `a_i + b_i` | `4'd1` (`SUB`): `a_i - b_i`\n"
            "* `4'd2` (`AND`): `a_i & b_i` | `4'd3` (`OR`): `a_i | b_i` | `4'd4` (`XOR`): `a_i ^ b_i`\n"
            "* `4'd5` (`SLT`): `{31'b0, ($signed(a_i) < $signed(b_i))}` | `4'd6` (`SLTU`): `{31'b0, (a_i < b_i)}`\n"
            "* `4'd7` (`SLL`): `a_i << b_i[4:0]` | `4'd8` (`SRL`): `a_i >> b_i[4:0]` | `4'd9` (`SRA`): `$unsigned($signed(a_i) >>> b_i[4:0])`\n"
            "* `default`: `'0`; plus `zero_o = (result_o == 32'h0)`."
        ),
        "intuition": (
            "Notice how cleanly `SLT` pads a 1-bit comparison into 32 bits (`{31'b0, ...}` — exact `RS5/rtl/execute.sv` idiom!), avoiding any Verilator `WIDTHEXPAND` warning, while `b_i[4:0]` masks the shift amount to 0..31 per RV32I spec."
        ),
        "hints": [
            "Use `logic [4:0] shamt; assign shamt = b_i[4:0];` for `SLL`, `SRL`, `SRA`.",
            "Remember `{31'b0, ($signed(a_i) < $signed(b_i))}` and `$unsigned($signed(a_i) >>> shamt)`."
        ],
        "triageNotes": [
            "Stage 1 & 5: Must pass with 0 Verilator `-Wall` warnings and 0 Yosys `$dlatch` cells."
        ],
        "starterDut": """module rv32i_alu (
    input  logic [ 3:0] alu_op_i,
    input  logic [31:0] a_i,
    input  logic [31:0] b_i,
    output logic [31:0] result_o,
    output logic        zero_o
);
    // TODO: Implement all 10 RV32I ALU operations in always_comb + unique case
    always_comb begin
        result_o = '0;
    end

    assign zero_o = (result_o == 32'h0);
endmodule
""",
        "solutionDut": """module rv32i_alu (
    input  logic [ 3:0] alu_op_i,
    input  logic [31:0] a_i,
    input  logic [31:0] b_i,
    output logic [31:0] result_o,
    output logic        zero_o
);
    logic [4:0] shamt;
    assign shamt = b_i[4:0];

    always_comb begin
        unique case (alu_op_i)
            4'd0:    result_o = a_i + b_i;
            4'd1:    result_o = a_i - b_i;
            4'd2:    result_o = a_i & b_i;
            4'd3:    result_o = a_i | b_i;
            4'd4:    result_o = a_i ^ b_i;
            4'd5:    result_o = {31'b0, ($signed(a_i) < $signed(b_i))};
            4'd6:    result_o = {31'b0, (a_i < b_i)};
            4'd7:    result_o = a_i << shamt;
            4'd8:    result_o = a_i >> shamt;
            4'd9:    result_o = $unsigned($signed(a_i) >>> shamt);
            default: result_o = '0;
        endcase
    end

    assign zero_o = (result_o == 32'h0);
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [ 3:0] alu_op_i;
    logic [31:0] a_i, b_i, result_o;
    logic        zero_o;
    int fails = 0;

    rv32i_alu dut (.alu_op_i(alu_op_i), .a_i(a_i), .b_i(b_i), .result_o(result_o), .zero_o(zero_o));

    task automatic check(input logic [3:0] op, input logic [31:0] a, input logic [31:0] b, input logic [31:0] er, input logic ez);
        alu_op_i = op; a_i = a; b_i = b; #10;
        if (result_o !== er || zero_o !== ez) begin
            $display("FAIL t=%0t: op=%0d a=%8h b=%8h -> res=%8h z=%b (exp %8h %b)", $time, op, a, b, result_o, zero_o, er, ez);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(4'd0, 32'h0000_0010, 32'h0000_0025, 32'h0000_0035, 1'b0); // ADD
        check(4'd1, 32'h0000_0040, 32'h0000_0040, 32'h0000_0000, 1'b1); // SUB -> zero
        check(4'd2, 32'hF0F0_1234, 32'h0FF0_FFFF, 32'h00F0_1234, 1'b0); // AND
        check(4'd3, 32'hA000_0000, 32'h0000_0055, 32'hA000_0055, 1'b0); // OR
        check(4'd4, 32'hFFFF_0000, 32'h0F0F_0F0F, 32'hF0F0_0F0F, 1'b0); // XOR
        check(4'd5, 32'h8000_0000, 32'h0000_0001, 32'h0000_0001, 1'b0); // SLT (-2^31 < 1)
        check(4'd6, 32'h8000_0000, 32'h0000_0001, 32'h0000_0000, 1'b1); // SLTU (2^31 < 1 false)
        check(4'd7, 32'h0000_0001, 32'h0000_0024, 32'h0000_0010, 1'b0); // SLL (shamt=4)
        check(4'd8, 32'h8000_0000, 32'h0000_0004, 32'h0800_0000, 1'b0); // SRL
        check(4'd9, 32'h8000_0000, 32'h0000_0004, 32'hF800_0000, 1'b0); // SRA
        if (fails == 0) $display("ALL_TESTS_PASSED: 10/10 RV32I ALU operations verified!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"unique\s+case\s*\(\s*alu_op_i\s*\)", "message": "Use `unique case (alu_op_i)`"},
                {"pattern": r"\$signed\s*\(\s*a_i\s*\)\s*<\s*\$signed\s*\(\s*b_i\s*\)", "message": "Signed comparison for SLT"},
                {"pattern": r"\$signed\s*\(\s*a_i\s*\)\s*>>>", "message": "Arithmetic right shift for SRA"},
                {"pattern": r"b_i\s*\[\s*4\s*:\s*0\s*\]", "message": "Mask shift amount to 5 bits b_i[4:0]"},
            ],
            "forbidden": [
                {"pattern": r"always_comb\s+begin\s+result_o\s*=\s*'0\s*;\s*end", "message": "ALU still stubbed to '0"},
            ],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
    {
        "id": "M4.4",
        "moduleId": 4,
        "code": "M4.4",
        "kind": "rs5",
        "badge": "RS5 Tie-In",
        "difficulty": "Applied",
        "title": "RS5 Custom ALU Extension: `NOR` & Packed-SIMD `ADD8S` (`RS5_2.pdf`)",
        "topModule": "rs5_custom_alu",
        "editTarget": "dut",
        "waveformSignals": ["funct7_i", "funct3_i", "op1_i", "op2_i", "result_o", "valid_op_o"],
        "compareSignals": ["result_o", "valid_op_o"],
        "statement": (
            "Directly implements **Tutorial 2 (`RS5_2.pdf` Slides 10–15 & 24–31)**! Build `rs5_custom_alu` decoding `{funct7_i, funct3_i}`:\n"
            "* `10'b0000000_000` (`ADD`): `op1_i + op2_i`\n"
            "* `10'b0000000_110` (`OR`): `op1_i | op2_i`\n"
            "* `10'b0100000_110` (**`NOR`**, `RS5_2.pdf` Slide 14): `~(op1_i | op2_i)`\n"
            "* `10'b0001000_000` (**`ADD8S`**, `RS5_2.pdf` Slides 25–31): 4 independent **8-bit unsigned saturating additions** in parallel (`{1'b0, op1_lane} + {1'b0, op2_lane}`, clamp to `8'hFF` when bit `[8]` is `1`).\n"
            "* `default:` → `valid_op_o = 1'b0`, `result_o = '0`."
        ),
        "intuition": (
            "Every single Part I skill — bit-slicing, explicit 9-bit lane widening, latch-free `always_comb` + `unique case`, and 5-stage verification — converges directly on the exact custom hardware instructions from RS5 Tutorial 2!"
        ),
        "hints": [
            "Compute four 9-bit sums `s0..s3 = {1'b0, op1_i[...]} + {1'b0, op2_i[...]}` so Verilator emits 0 `WIDTHEXPAND` warnings.",
            "Pack `add8s_res = { s3[8] ? 8'hFF : s3[7:0], s2[8] ? 8'hFF : s2[7:0], s1[8] ? 8'hFF : s1[7:0], s0[8] ? 8'hFF : s0[7:0] };`."
        ],
        "triageNotes": [
            "Stage 3 (Waveform): Check `0x43 NOR 0x34 == 0xFFFFFF88` (`RS5_2.pdf` Slide 23) and `0x12345678 ADD8S 0x87654321 == 0x99999999` (Slide 30)."
        ],
        "starterDut": """module rs5_custom_alu (
    input  logic [ 6:0] funct7_i,
    input  logic [ 2:0] funct3_i,
    input  logic [31:0] op1_i,
    input  logic [31:0] op2_i,
    output logic [31:0] result_o,
    output logic        valid_op_o
);
    // TODO 1: Compute 4 parallel 9-bit unsigned lane sums for ADD8S
    // TODO 2: Decode {funct7_i, funct3_i} using always_comb + unique case for ADD, OR, NOR, ADD8S
    always_comb begin
        result_o   = '0;
        valid_op_o = 1'b0;
    end
endmodule
""",
        "solutionDut": """module rs5_custom_alu (
    input  logic [ 6:0] funct7_i,
    input  logic [ 2:0] funct3_i,
    input  logic [31:0] op1_i,
    input  logic [31:0] op2_i,
    output logic [31:0] result_o,
    output logic        valid_op_o
);
    logic [ 8:0] s0, s1, s2, s3;
    logic [31:0] add8s_res;

    assign s0 = {1'b0, op1_i[ 7: 0]} + {1'b0, op2_i[ 7: 0]};
    assign s1 = {1'b0, op1_i[15: 8]} + {1'b0, op2_i[15: 8]};
    assign s2 = {1'b0, op1_i[23:16]} + {1'b0, op2_i[23:16]};
    assign s3 = {1'b0, op1_i[31:24]} + {1'b0, op2_i[31:24]};

    assign add8s_res = {
        s3[8] ? 8'hFF : s3[7:0],
        s2[8] ? 8'hFF : s2[7:0],
        s1[8] ? 8'hFF : s1[7:0],
        s0[8] ? 8'hFF : s0[7:0]
    };

    always_comb begin
        result_o   = '0;
        valid_op_o = 1'b1;
        unique case ({funct7_i, funct3_i})
            10'b0000000_000: result_o = op1_i + op2_i;
            10'b0000000_110: result_o = op1_i | op2_i;
            10'b0100000_110: result_o = ~(op1_i | op2_i);
            10'b0001000_000: result_o = add8s_res;
            default: begin
                result_o   = '0;
                valid_op_o = 1'b0;
            end
        endcase
    end
endmodule
""",
        "gradeTb": """`timescale 1ns/1ps
module tb;
    logic [ 6:0] funct7_i;
    logic [ 2:0] funct3_i;
    logic [31:0] op1_i, op2_i, result_o;
    logic        valid_op_o;
    int fails = 0;

    rs5_custom_alu dut (
        .funct7_i(funct7_i), .funct3_i(funct3_i),
        .op1_i(op1_i), .op2_i(op2_i),
        .result_o(result_o), .valid_op_o(valid_op_o)
    );

    task automatic check(input logic [6:0] f7, input logic [2:0] f3, input logic [31:0] a, input logic [31:0] b,
                         input logic [31:0] exp_r, input logic exp_v);
        funct7_i = f7; funct3_i = f3; op1_i = a; op2_i = b; #10;
        if (result_o !== exp_r || valid_op_o !== exp_v) begin
            $display("FAIL t=%0t: f7=%7b f3=%3b a=%8h b=%8h -> res=%8h v=%b (exp %8h %b)",
                     $time, f7, f3, a, b, result_o, valid_op_o, exp_r, exp_v);
            fails++;
        end
    endtask

    initial begin
        $dumpfile("wave.vcd"); $dumpvars(0, tb);
        check(7'b0000000, 3'b000, 32'h0000_0010, 32'h0000_0022, 32'h0000_0032, 1'b1);
        check(7'b0000000, 3'b110, 32'h0000_0043, 32'h0000_0034, 32'h0000_0077, 1'b1);
        check(7'b0100000, 3'b110, 32'h0000_0043, 32'h0000_0034, 32'hFFFF_FF88, 1'b1);
        check(7'b0001000, 3'b000, 32'h1234_5678, 32'h8765_4321, 32'h9999_9999, 1'b1);
        check(7'b0001000, 3'b000, 32'hFF80_01F0, 32'h0590_0220, 32'hFFFF_03FF, 1'b1);
        check(7'b1111111, 3'b111, 32'h1234_5678, 32'h1111_1111, 32'h0000_0000, 1'b0);
        if (fails == 0) $display("ALL_TESTS_PASSED: 6/6 RS5 NOR & ADD8S vectors verified!");
        else            $display("FAILED: %0d mismatch(es).", fails);
        $finish;
    end
endmodule
""",
        "standaloneChecks": {
            "required": [
                {"pattern": r"~\s*\(\s*op1_i\s*\|\s*op2_i\s*\)", "message": "Implement NOR as `~(op1_i | op2_i)`"},
                {"pattern": r"8'h[fF]{2}", "message": "Saturate overflowing byte lanes to 8'hFF"},
                {"pattern": r"10'b0100000_?110", "message": "Decode NOR encoding 10'b0100000_110"},
                {"pattern": r"10'b0001000_?000", "message": "Decode ADD8S encoding 10'b0001000_000"},
                {"pattern": r"unique\s+case", "message": "Use unique case on {funct7_i, funct3_i}"},
            ],
            "forbidden": [],
        },
        "starterVcd": "",
        "goldenVcd": "",
    },
]


# =============================================================================
# PART I MODULES (M1 – M4) — Theory Blocks + RS5 Twins + Verified Video Lectures
# =============================================================================

PART1_MODULES: List[Dict[str, Any]] = [
    {
        "id": 1,
        "part": 1,
        "code": "PART I · M1",
        "pillar": "Language Pillar",
        "status": "ready",
        "title": "Modules, `logic`, 4-State Semantics (`0/1/X/Z`), Literals & Vector Wiring",
        "subtitle": "Dedicated SystemVerilog data-model pillar: ANSI modules, `logic` vs. `wire`/`reg`, 4-state vs. 2-state, `'0`/`'1` fill literals, slicing, replication & reductions.",
        "sources": "Sutherland Ch. 1–2 · HDLBits Basics/Vectors · Harris & Harris Ch. 4.1–4.2 · RS5.sv",
        "visualizerId": None,
        "exercises": [e["id"] for e in M1_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch4 - Part 1: SystemVerilog Introduction",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "sVy31HJj4lA",
                "url": "https://www.youtube.com/watch?v=sVy31HJj4lA",
                "whyWatch": "Clear, concise introduction to SystemVerilog modules, structural vs. behavioral modeling, and how HDL maps directly to physical hardware.",
            },
            {
                "title": "FPGA Tutorial 4 | Verilog Wire vs. Reg: Which to use and when?",
                "author": "Ween's Lab",
                "duration": "Tutorial",
                "youtubeId": "YirA1-ibpw4",
                "url": "https://www.youtube.com/watch?v=YirA1-ibpw4",
                "whyWatch": "Explains the historical Verilog `wire` vs. `reg` headache so you immediately appreciate why SystemVerilog unified both into `logic`.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "1.1 · Sutherland Ch. 1–2",
                "title": "ANSI Modules & Why `logic` Replaced Legacy `wire`/`reg`",
                "body": (
                    "Classic Verilog-1995 forced engineers to constantly toggle declarations between `wire` (continuous `assign` & ports) and `reg` (anything written in an `always` block — even combinational logic with **zero** flip-flops!). "
                    "SystemVerilog eliminates that trap with **`logic`**: a single 4-state type legal for `assign`, `always_comb`, `always_ff`, and module ports, while enforcing a **single-driver compile-time check** (leaving `wire` strictly for multi-driver tri-state nets)."
                ),
                "code": (
                    "module byte_lane (\n"
                    "    input  logic [31:0] data_i,\n"
                    "    input  logic        en_i,\n"
                    "    output logic [ 7:0] low_o\n"
                    ");\n"
                    "    assign low_o = en_i ? data_i[7:0] : '0;\n"
                    "endmodule"
                ),
                "rs5Twin": {
                    "file": "RS5/rtl/RS5.sv (lines 59–81)",
                    "title": "In Real RS5 → ANSI `logic` Top-Level Ports",
                    "code": (
                        "module RS5 import RS5_pkg::*; #(\n"
                        "    parameter int BUS_WIDTH = 32\n"
                        ") (\n"
                        "    input  logic                   clk,\n"
                        "    input  logic                   reset_n,\n"
                        "    output logic [BUS_WIDTH/8-1:0] mem_write_enable_o,\n"
                        "    output logic [31:0]            mem_address_o\n"
                        ");"
                    ),
                    "note": "Every single port in RS5 uses ANSI `input/output logic [...]` — zero legacy `wire`/`reg` boilerplate.",
                },
                "vhdlBridge": (
                    "In *Free Range VHDL*, every component split into `entity` + `architecture`. SystemVerilog merges both into one `module (...) ... endmodule`, and `logic [31:0]` replaces `std_logic_vector(31 downto 0)`."
                ),
            },
            {
                "tag": "1.2 · 4-State vs. 2-State Data Model",
                "title": "Why RTL Uses 4-State `logic` (`0, 1, X, Z`) While Parameters Use `bit`/`int`",
                "body": (
                    "At power-up, uninitialized silicon registers hold **unknown (`X`)** and floating buses sit at **high-impedance (`Z`)**. "
                    "Always use **4-state `logic`** for synthesizable datapaths/ports so missing resets or undriven wires shout `X` in 4-state simulators (`iverilog`), and reserve **2-state `bit`/`int`** for compile-time `parameter` flags and `for`-loop counters."
                ),
                "highlights": [
                    "`logic` (4-state): `0`, `1`, `X` (unknown/contention), `Z` (high-Z) — default for all RTL signals.",
                    "`bit` / `int` (2-state): `0`, `1` only — ideal for `parameter bit`, loop counters `int i`, and TB counters.",
                    "Why we ship BOTH Verilator and Icarus: Verilator optimizes to 2-state speed, while `iverilog` preserves exact 4-state `X`/`Z` propagation!"
                ],
                "vhdlBridge": (
                    "VHDL's 9-state `std_logic` (`U, X, 0, 1, Z, ...`) maps cleanly onto SV's 4-state `logic`: uninitialized `U` and conflict `X` both appear as `X`."
                ),
            },
            {
                "tag": "1.3 · Literals, Slicing, Concatenation & Reductions",
                "title": "Zero-Gate Wire Routing: `'0`/`'1`, `{}`, `{N{}}`, `+:` & `|/&/^`",
                "body": (
                    "Master these five SV vector idioms — they synthesize to **pure copper wires** (or compact 1-gate trees):\n"
                    "• **Sized literals:** `4'hA`, `12'h200`, `7'b0110011` (`_` allowed for readability: `32'hDEAD_BEEF`).\n"
                    "• **SV Fill literals:** `'0` and `'1` auto-fill the full target width (used in **34 of 46** RS5 `.sv` files!).\n"
                    "• **Concatenation & Replication:** `{a, b}` packs bits MSB-first; `{{20{instr[31]}}, instr[31:20]}` sign-extends a 12-bit RV32I immediate.\n"
                    "• **Indexed Part-Select (`+:`):** `data[(8*i) +: 8]` selects an 8-bit lane starting at bit `8*i`.\n"
                    "• **Unary Reduction Ops:** `|v` (any bit 1), `&v` (all bits 1), `^v` (odd parity)."
                ),
                "rs5Twin": {
                    "file": "RS5/sim/RAM_mem.sv:77 & RS5_3.pdf Slide 9",
                    "title": "In Real RS5 → Indexed Part-Select & Reduction OR",
                    "code": (
                        "// sim/RAM_mem.sv — indexed part-select +: for byte stores:\n"
                        "RAM[addrA_i + i] <= dataA_i[(8*i) +: 8];\n\n"
                        "// RS5_3.pdf Slide 9 — collapsing 4 byte-enables to 1 bit:\n"
                        "periph u_periph (\n"
                        "    .addr_i (mem_address[11:0]),\n"
                        "    .we_i   (|mem_write_enable)\n"
                        ");"
                    ),
                    "note": "Look at how cleanly `|mem_write_enable` collapses 4 byte-strobes into 1 peripheral write-enable!",
                },
                "vhdlBridge": (
                    "`(others => '0')` → `'0`. **Watch out:** `&` in SV is bitwise/reduction AND — NEVER concatenation! Concatenation is `{a, b}`."
                ),
            },
        ],
    },
    {
        "id": 2,
        "part": 1,
        "code": "PART I · M2",
        "pillar": "Verification & Debug Pillar",
        "status": "ready",
        "title": "First Testbenches, VCD Waveforms & The 5-Stage Debug Triage Loop",
        "subtitle": "Authoring mutation-tested self-checking testbenches early, reading VCD traces with Golden Diff, and mastering the 5-Stage Hardware Debug Triage Loop from first principles.",
        "sources": "HDLBits Reading/Writing TBs · Sarah Harris DDCA Ch4.9 · RS5 sim/testbench.sv",
        "visualizerId": None,
        "exercises": [e["id"] for e in M2_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch4 - Part 9: Testbenches",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "V14aROKd6zU",
                "url": "https://www.youtube.com/watch?v=V14aROKd6zU",
                "whyWatch": "Walks directly through simple, self-checking, and test-vector-driven SystemVerilog testbenches using `assert` and `$display`.",
            },
            {
                "title": "Nandland Go Board Project 6 - Simulating LEDs Blinking",
                "author": "Nandland",
                "duration": "Practical Demo",
                "youtubeId": "V-Kmj8T_Byg",
                "url": "https://www.youtube.com/watch?v=V-Kmj8T_Byg",
                "whyWatch": "Hands-on demonstration of why hardware engineers simulate with testbenches and inspect waveforms before touching real silicon.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "2.1 · Testbench Anatomy",
                "title": "Writing Self-Checking Testbenches Early (With 4-State `===`)",
                "body": (
                    "A SystemVerilog testbench is a portless wrapper (`module tb; ... endmodule`) using **non-synthesizable** verification constructs "
                    "(`initial`, `#delay`, `$display`, `$dumpfile`/`$dumpvars`, `assert`, `$finish`) to stimulate your DUT and compare outputs automatically. "
                    "**Critical Rule:** Always compare against expected values with **4-state case equality (`===` / `!==`)** inside testbenches — logical `==` returns `X` (treated as false) if a signal is unknown!"
                ),
                "code": (
                    "`timescale 1ns/1ps\n"
                    "module tb;\n"
                    "    logic [3:0] req_i; logic [1:0] grant_o; logic valid_o;\n"
                    "    prio_mux4 dut (.req_i(req_i), .grant_o(grant_o), .valid_o(valid_o));\n\n"
                    "    initial begin\n"
                    "        $dumpfile(\"wave.vcd\"); $dumpvars(0, tb);\n"
                    "        req_i = 4'b1100; #10;\n"
                    "        assert (grant_o === 2'd3 && valid_o === 1'b1)\n"
                    "            else $display(\"FAIL t=%0t: got %0d\", $time, grant_o);\n"
                    "        $finish;\n"
                    "    end\n"
                    "endmodule"
                ),
                "rs5Twin": {
                    "file": "RS5/sim/testbench.sv & RS5_2.pdf Slide 27",
                    "title": "In Real RS5 → Memory-Mapped Console & `$finish`",
                    "code": (
                        "if (mem_address == 32'h8000_0000) begin\n"
                        "    $display(\"#%0t END OF SIMULATION\", $time);\n"
                        "    $finish;\n"
                        "end else if (mem_address == 32'h8000_4000) begin\n"
                        "    $write(\"%c\", mem_data_write[7:0]); // %8X in RS5_2.pdf\n"
                        "end"
                    ),
                    "note": "RS5's SoC testbench watches writes to `0x8000_xxxx` to print characters/hex and terminate simulation cleanly.",
                },
                "vhdlBridge": (
                    "VHDL's `process` + `wait for 10 ns; ... wait;` becomes SV's `initial begin ... #10; ... $finish; end`."
                ),
            },
            {
                "tag": "2.2 · CORE METHODOLOGY (First Principles)",
                "title": "The Industry-Standard 5-Stage Hardware Debug Triage Loop",
                "body": (
                    "Practicing ASIC/FPGA engineers never debug by guessing. Follow this exact 5-stage loop on every bug (built directly into our Workbench right pane):\n\n"
                    "**Stage 1 — Static Lint & Elaboration First (`verilator --lint-only -Wall`):** Never open a waveform while Lint has warnings! Catches ~40% of RTL bugs instantly (`WIDTHEXPAND`, `WIDTHTRUNC`, `UNDRIVEN`, `LATCH`, `BLKSEQ`).\n\n"
                    "**Stage 2 — Minimal Directed Test & Failure Timestamp ($t_{\\text{fail}}$):** Run minimal directed vectors and read console assertions to pin down the exact failing timestamp $t_{\\text{fail}}$, inputs, `expected`, and `actual`.\n\n"
                    "**Stage 3 — Waveform Cone-of-Influence Backtracing:** Open the VCD Viewer at $t_{\\text{fail}}$ (crimson Golden Diff band) and trace **backward** (`output` ← comb ← upstream reg ← `en`/`reset`) to find the *earliest* diverging internal signal (root cause vs. symptom).\n\n"
                    "**Stage 4 — 4-State (`X`/`Z`), Reset & Event-Region Audit:** Inspect 4-state `iverilog` traces for uninitialized `X`, multi-driver contention, inverted `!reset_n`, or `=`/`<=` races.\n\n"
                    "**Stage 5 — Synthesis & Corner-Case Sign-Off (`yosys`):** Prove `0` unintended `$dlatch` cells, sensible FF/mux counts, no `#delay`/`initial` in RTL, and pass corner cases (`0`, `MAX`, signed `-1`, saturation)."
                ),
                "highlights": [
                    "Rule #1: Fix Stage 1 (Lint) BEFORE staring at a waveform.",
                    "Rule #2: Backtrace from `t_fail` to the earliest diverging signal — fix root causes, not symptoms.",
                    "Rule #3: Simulation green ≠ valid hardware until Stage 4 (no `X`) AND Stage 5 (`0` latches) pass!"
                ],
            },
            {
                "tag": "2.3 · COMPLETE WORKED EXAMPLE",
                "title": "Worked Walkthrough: Triage of a Buggy 2-to-4 Decoder (Stages 1 → 5)",
                "body": (
                    "Watch the 5-Stage Loop solve a broken decoder `y = en ? (1'b1 << sel) : 4'b0;` in 30 seconds:\n"
                    "• **Stage 1 (Lint):** Verilator immediately warns `WIDTHEXPAND`: shifting a **1-bit** literal `1'b1` left overflows 1 bit!\n"
                    "• **Stage 2 (Directed Test):** Console prints `FAIL t=20: en=1 sel=2'b10 -> y=4'b0000 (exp 4'b0100)`.\n"
                    "• **Stage 3 (Waveform Backtrace):** At `t=20ns`, `en=1` and `sel=2` are valid — divergence originates right inside the shift.\n"
                    "• **Stage 4 (4-State Audit):** Zero `X`/`Z` on inputs — confirms a pure width bug.\n"
                    "• **Stage 5 (Fix & Synthesis Sign-Off):** Change `1'b1 << sel` to sized `4'b0001 << sel`. Re-run → Verilator `0` warnings, Icarus `ALL_TESTS_PASSED`, VCD Diff `0`, Yosys `0` latches!"
                ),
                "code": (
                    "// BEFORE (Stage 1 WIDTHEXPAND + Stage 2 FAIL at sel=2):\n"
                    "logic [3:0] shifted = 1'b1 << sel; // 1-bit literal overflows!\n\n"
                    "// AFTER (5/5 Stages Green):\n"
                    "assign y = en ? (4'b0001 << sel) : 4'b0000;"
                ),
            },
        ],
    },
    {
        "id": 3,
        "part": 1,
        "code": "PART I · M3",
        "pillar": "Language + Components",
        "status": "ready",
        "title": "`always_comb`, Latch Prevention, Multiplexers, Decoders & Priority Encoders",
        "subtitle": "Building canonical routing hardware (2:1/4:1/N:1 muxes, one-hot & address decoders, priority encoders) while mastering `always_comb`, `$dlatch` prevention & `unique case`.",
        "sources": "Sutherland Ch. 7 · Cummings SNUG · Harris & Harris Ch. 4.2/4.5 · HDLBits Muxes · RS5_3.pdf",
        "visualizerId": None,
        "exercises": [e["id"] for e in M3_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch4 - Part 2: Combinational logic in SystemVerilog",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "maCEFkAwIbc",
                "url": "https://www.youtube.com/watch?v=maCEFkAwIbc",
                "whyWatch": "Shows canonical 2:1 and 4:1 multiplexers, bitwise operations, and structural composition in clean SystemVerilog.",
            },
            {
                "title": "DDCA Ch4 - Part 5: Combinational logic using always blocks",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "Fhp83VG2fag",
                "url": "https://www.youtube.com/watch?v=Fhp83VG2fag",
                "whyWatch": "Demonstrates `always_comb`, `case`/`casez` decoders, priority circuits, and exactly how missing defaults accidentally infer latches.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "3.1 · Canonical Component: Multiplexers (2:1, 4:1, N:1)",
                "title": "Building Multiplexers: Ternary `?:` vs. `always_comb` + `unique case`",
                "body": (
                    "A multiplexer selects one of `N` inputs onto a single bus. In SystemVerilog:\n"
                    "• **2:1 Mux (and byte-lane muxes):** Continuous ternary `assign y = sel ? d1 : d0;` is concise and synthesizes to one `$mux`.\n"
                    "• **4:1 / N:1 Mux:** `always_comb` with `unique case (sel)` tells both simulation and synthesis that all cases are mutually exclusive (a parallel `$pmux`, not a slow priority chain!)."
                ),
                "code": (
                    "// 2:1 Mux (continuous)\n"
                    "assign y2 = sel ? d1 : d0;\n\n"
                    "// 4:1 Mux (procedural — parallel mux)\n"
                    "always_comb begin\n"
                    "    unique case (sel2)\n"
                    "        2'd0:    y4 = d0;\n"
                    "        2'd1:    y4 = d1;\n"
                    "        2'd2:    y4 = d2;\n"
                    "        2'd3:    y4 = d3;\n"
                    "        default: y4 = '0;\n"
                    "    endcase\n"
                    "end"
                ),
                "rs5Twin": {
                    "file": "RS5/sim/testbench.sv:141–148 & RS5/rtl/plic.sv:100–103",
                    "title": "In Real RS5 → SoC Read-Data Mux & PLIC Byte-Lane Muxes",
                    "code": (
                        "// sim/testbench.sv — 4-way SoC read-data multiplexer:\n"
                        "always_comb begin\n"
                        "    unique case ({enable_tb_r, enable_plic_r, enable_rtc_r})\n"
                        "        3'b100:  mem_data_read = data_tb;\n"
                        "        3'b010:  mem_data_read = data_plic;\n"
                        "        3'b001:  mem_data_read = data_rtc[31:0];\n"
                        "        default: mem_data_read = data_ram;\n"
                        "    endcase\n"
                        "end\n\n"
                        "// rtl/plic.sv — 4 byte-lane 2:1 muxes:\n"
                        "assign write_val[31:24] = we_i[3] ? data_i[31:24] : reg_val[31:24];"
                    ),
                    "note": "Exact twins: RS5 uses `unique case` for its SoC read mux and ternary `?:` for its 4 byte-lane muxes!",
                },
            },
            {
                "tag": "3.2 · Canonical Components: Decoders & Priority Encoders",
                "title": "One-Hot Decoders, Address Decoders & Priority Encoders",
                "body": (
                    "• **2-to-4 / N-to-2^N One-Hot Decoder:** Turns an `N`-bit binary select into a one-hot mask: `assign dec_o = en_i ? (4'b0001 << sel_i) : 4'b0000;`.\n"
                    "• **Address Decoder:** Slices upper address bits (`mem_address[31:28]`) gated by `mem_op_en` to assert at most one peripheral chip-select.\n"
                    "• **Priority Encoder:** Opposite of a decoder — takes `N` request lines and outputs the binary index of the **highest-priority** active bit using cascading `if / else if` (or `priority casez`)."
                ),
                "rs5Twin": {
                    "file": "RS5/rtl/decode.sv:124–134 & RS5/rtl/plic.sv:61–69",
                    "title": "In Real RS5 → Branch Decoder & PLIC Interrupt Priority Encoder",
                    "code": (
                        "// rtl/decode.sv — funct3 decoder:\n"
                        "always_comb begin\n"
                        "    unique case (funct3)\n"
                        "        3'b000:  decode_branch = BEQ;\n"
                        "        3'b001:  decode_branch = BNE;\n"
                        "        ...\n"
                        "        default: decode_branch = INVALID;\n"
                        "    endcase\n"
                        "end"
                    ),
                    "note": "Inside RS5, `decode.sv` is built from half a dozen clean `always_comb` + `unique case` decoders just like this!",
                },
            },
            {
                "tag": "3.3 · Language Pillar: `always_comb`, Latches & `unique`/`casez`/`inside`",
                "title": "Eliminating Inferred `$dlatch`es (Verified Live With Yosys)",
                "body": (
                    "SystemVerilog's **`always_comb`** replaces error-prone Verilog `always @(*)`: it auto-tracks every read signal, runs at `t=0`, forbids multi-drivers, and signals synthesis intent (*pure combinational logic — NO storage!*).\n\n"
                    "**How Latches Sneak In:** If ANY output assigned inside `always_comb` is skipped on some `if`/`case` path (e.g., `if (en)` with no `else`, or `case` with no `default:`), hardware must *remember the old value* → **inferred `$dlatch`** (which Yosys actively rejects in `always_comb`!).\n\n"
                    "**Golden Latch-Prevention Pattern:** Assign a safe default to **every output at the very top of `always_comb`**, AND always include `default:` in every `case`. Use `casez` (`?` wildcards) instead of dangerous `casex`; note that SV's `inside` operator works in Verilator/Questa (used in `RS5_pkg.sv`), while `unique case`/`casez` are 100% portable across Verilator, Icarus, and Yosys."
                ),
                "highlights": [
                    "Always use blocking `=` inside `always_comb` (never `<=`).",
                    "Top-of-block default assignments make accidental `$dlatch`es structurally impossible.",
                    "In `M3.2`, watch Verilator (`%Warning-LATCH`) AND Yosys (`REJECTED: inferred latch`) catch a real latch live!"
                ],
                "vhdlBridge": (
                    "Same rule as *Free Range VHDL*'s combinational `process`: every output needs an assignment on every path — SV's `always_comb` + Yosys enforces it automatically."
                ),
            },
        ],
    },
    {
        "id": 4,
        "part": 1,
        "code": "PART I · M4",
        "pillar": "Language + Components",
        "status": "ready",
        "title": "Bit-Width/Signedness Rules & Arithmetic Hardware (Adders, Comparators, Shifters & ALUs)",
        "subtitle": "Defeating SystemVerilog's silent width/signedness coercion (V2 Evaluator) while building Full Adders, Ripple-Carry Adders/Subtractors, Comparators, Barrel Shifters & the RV32I ALU.",
        "sources": "Sutherland Ch. 5 · Harris & Harris Ch. 5.2 · HDLBits Arithmetic · RS5 rtl/execute.sv & RS5_2.pdf",
        "visualizerId": "v2-bitwidth",
        "exercises": [e["id"] for e in M4_EXERCISES],
        "videos": [
            {
                "title": "DDCA Ch5 - Part 2: Adders Introduction",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "hZq1Fj-j630",
                "url": "https://www.youtube.com/watch?v=hZq1Fj-j630",
                "whyWatch": "Derives the Half Adder and Full Adder cleanly before scaling up to multi-bit binary addition.",
            },
            {
                "title": "DDCA Ch5 - Part 3: Ripple Carry Adders",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "mSwJvYz8nOQ",
                "url": "https://www.youtube.com/watch?v=mSwJvYz8nOQ",
                "whyWatch": "Shows structural chaining of Full Adders into an N-bit Ripple-Carry Adder and analyzes carry propagation delay.",
            },
            {
                "title": "DDCA Ch5 - Part 6: Subtractors & Comparators",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "ZbZ33tj-ncg",
                "url": "https://www.youtube.com/watch?v=ZbZ33tj-ncg",
                "whyWatch": "Explains two's-complement subtraction (`a + ~b + 1`), signed overflow detection, and signed vs. unsigned magnitude comparison.",
            },
            {
                "title": "DDCA Ch5 - Part 7: ALUs",
                "author": "Prof. Sarah Harris (Official DDCA Companion)",
                "duration": "Companion Lecture",
                "youtubeId": "WXMf0y4NoBw",
                "url": "https://www.youtube.com/watch?v=WXMf0y4NoBw",
                "whyWatch": "Pulls adders, subtractors, logic gates, comparators, and output muxes together into the canonical RISC-V ALU.",
            },
        ],
        "theoryBlocks": [
            {
                "tag": "4.1 · Canonical Components: Adders, Subtractors & Overflow",
                "title": "From 1-Bit Full Adder to Ripple-Carry Adder/Subtractor",
                "body": (
                    "Every CPU datapath builds on binary addition:\n"
                    "• **Full Adder:** `sum = a ^ b ^ cin`, `cout = (a & b) | (b & cin) | (a & cin)`.\n"
                    "• **Structural Ripple-Carry Adder/Subtractor:** Chain `N` Full Adders (`fa0..fa3`), conditionally inverting `b` via `b_eff = b ^ {N{sub}}` and setting `c[0] = sub` so `sub=1` computes `a + ~b + 1 = a - b`!\n"
                    "• **Behavioral Equivalent:** `{cout, sum} = {1'b0, a} + {1'b0, b} + {{(N){1'b0}}, cin};` lets synthesis pick fast FPGA carry chains.\n"
                    "• **Signed Overflow:** Unsigned wrap is `c[N]`, whereas **two's-complement signed overflow** is `ovf = c[N] ^ c[N-1]` (carry out of MSB ≠ carry into MSB)!"
                ),
                "rs5Twin": {
                    "file": "RS5_2.pdf Slide 31 & RS5/rtl/execute.sv",
                    "title": "In Real RS5 → 9-Bit Saturating Lane Adders (`ADD8S`)",
                    "code": (
                        "// RS5_2.pdf Slide 31 — 4 independent 8-bit lanes widened to 9 bits:\n"
                        "logic [8:0] aux0;\n"
                        "assign aux0     = {1'b0, op1[7:0]} + {1'b0, op2[7:0]};\n"
                        "assign res[7:0] = aux0[8] ? 8'hFF : aux0[7:0]; // Saturate on carry!"
                    ),
                    "note": "Explicit 9-bit zero-extension preserves carry-out `aux0[8]` cleanly with zero inter-byte carry bleed and zero Verilator warnings!",
                },
            },
            {
                "tag": "4.2 · Language Pillar: Sutherland Ch. 5 (V2 Evaluator Below!)",
                "title": "The #1 Silent SV Bug: Bit-Width & Signedness Coercion Rules",
                "body": (
                    "Unlike VHDL (`numeric_std`), SystemVerilog **silently resizes and coerces types** per IEEE 1800 Table 11-21:\n"
                    "1. **Context-Determined Widths (`+`, `-`, `&`, `|`, `^`):** Evaluated at `max(W(LHS), W(A), W(B))` — narrow LHS silently drops carry bits!\n"
                    "2. **Self-Determined Widths (`<`, `==`, `{a, b}`):** Comparisons evaluate at `max(W(A), W(B))` regardless of LHS; `{a, b}` is *always* unsigned.\n"
                    "3. **Mixed-Signedness Trap:** An expression is signed **ONLY if EVERY operand is signed**! `signed_val < 8'd0` mixes signed + unsigned `8'd0` → forced **UNSIGNED** → always `0`! Always write `8'sd0` or `$signed(a) < $signed(b)`.\n"
                    "4. **Arithmetic Shift Trap (`>>>`):** `>>>` sign-extends ONLY when the left operand is signed (`$signed(a) >>> shamt`). On unsigned `logic [31:0]`, `>>>` fills with `0`s just like `>>`!"
                ),
                "highlights": [
                    "Test every trap live in the **V2 Bit-Width & Signedness Evaluator** right below!",
                    "Treat Verilator `-Wall` (`WIDTHEXPAND`, `WIDTHTRUNC`, `SIGNED`) as your VHDL-grade type checker."
                ],
                "vhdlBridge": (
                    "In *Free Range VHDL*, mismatched widths or signed/unsigned mixes failed compilation. In SystemVerilog, they compile silently and corrupt data — explicit `{1'b0, x}`, `8'sd0`, and `$signed()` keep you safe."
                ),
            },
            {
                "tag": "4.3 · Canonical Components: Comparators, Barrel Shifters & Complete ALU",
                "title": "Combining Arithmetic, Shifts & Logic Into the RV32I ALU",
                "body": (
                    "A RISC-V ALU unifies four canonical circuits behind one `unique case` output mux:\n"
                    "• **Adder/Subtractor:** `ADD`, `SUB`\n"
                    "• **Signed & Unsigned Comparators:** `SLT` (`{31'b0, ($signed(a) < $signed(b))}`) vs. `SLTU` (`{31'b0, (a < b)}`)\n"
                    "• **Barrel Shifters (5-bit `shamt = b[4:0]`):** `SLL` (`<<`), `SRL` (`>>`), `SRA` (`$unsigned($signed(a) >>> shamt)`)\n"
                    "• **Bitwise Logic & Extensions:** `AND`, `OR`, `XOR`, plus RS5 Tutorial 2's custom **`NOR`** (`~(a | b)`) and packed-SIMD **`ADD8S`**!"
                ),
                "rs5Twin": {
                    "file": "RS5/rtl/execute.sv & RS5_2.pdf Slides 14–15",
                    "title": "In Real RS5 → `execute.sv` Result Mux & `SLT`/`NOR`",
                    "code": (
                        "assign or_result  = first_operand | second_operand_i;\n"
                        "assign nor_result = ~(first_operand | second_operand_i);\n"
                        "...\n"
                        "always_comb begin\n"
                        "    unique case (instruction_operation_i)\n"
                        "        SLT:  result = {31'b0, less_than};\n"
                        "        SLTU: result = {31'b0, less_than_unsigned};\n"
                        "        NOR:  result = nor_result;\n"
                        "    endcase\n"
                        "end"
                    ),
                    "note": "Your M4.3 (`rv32i_alu`) and M4.4 (`rs5_custom_alu`) build this exact `execute.sv` architecture!",
                },
            },
        ],
    },
]

ALL_PART1_EXERCISES: List[Dict[str, Any]] = M1_EXERCISES + M2_EXERCISES + M3_EXERCISES + M4_EXERCISES


def _hydrate_baked_vcds() -> None:
    import json
    import os
    vcd_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "part1_vcds.json")
    if not os.path.isfile(vcd_path):
        return
    try:
        with open(vcd_path, "r", encoding="utf-8") as f:
            baked = json.load(f)
        for ex in ALL_PART1_EXERCISES:
            entry = baked.get(ex["id"])
            if entry:
                if entry.get("goldenVcd"):
                    ex["goldenVcd"] = entry["goldenVcd"]
                if entry.get("starterVcd"):
                    ex["starterVcd"] = entry["starterVcd"]
    except Exception:
        pass


_hydrate_baked_vcds()
