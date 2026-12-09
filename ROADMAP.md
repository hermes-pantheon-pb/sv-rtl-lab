# SystemVerilog RTL Engineering Lab — Master Curriculum & Architecture Roadmap (`sv-rtl-lab`)

> **Status:** Master Specification v2.0 — Uncompressed 5-Part · 16-Module Architecture  
> **Language:** English  
> **Target Audience:** Hardware learners who already know digital logic and VHDL (via *Free Range VHDL*) and want to master **idiomatic, synthesizable Verilog / SystemVerilog (IEEE 1800-2017)**, **canonical digital hardware design** (muxes, decoders, adders, ALUs, flip-flops, shift registers, counters, register files, RAMs, FSMs, FSMDs), **real EDA verification & debugging workflows**, and **RS5 RISC-V processor RTL engineering** (`gaph-pucrs/RS5`).

---

## 1. Pedagogical Philosophy & Cohesion Contract

This lab balances **two equally essential halves** without compressing either one:

1. **Dedicated SystemVerilog Language & Semantics Pillars** — so zero critical language mechanics or silent Verilog/SV traps (`logic` vs. `wire`/`reg`, 4-state `X`/`Z`, fill literals, bit-width/signedness coercion, `always_comb` latch inference, `unique`/`priority`/`casez`, blocking `=` vs. nonblocking `<=` event-scheduler regions, `parameter`/`generate`, `package`/`typedef struct packed`/`interface`, sim–synth mismatches & Verilator linting) are ever glossed over or left to surface by accident.
2. **Canonical Digital Hardware Building-Block Pillars → Direct RS5 Twins** — so the language is never trained in an abstract vacuum. Every classic hardware architecture (**gates, multiplexers, decoders, priority encoders, half/full/ripple-carry adders, comparators, barrel shifters, ALUs, flip-flops, registers, shift registers, edge detectors, counters, timers, register files, synchronous RAMs, Moore/Mealy FSMs, FSMD controllers, parameterized arbiters**) is designed, simulated, and synthesized first-hand — and immediately paired with an explicit **"In Real RS5 → `rtl/...`"** side-by-side card showing that exact building block living inside `gaph-pucrs/RS5`!

### Primary Authoritative Sources (Integrated Seamlessly)
1. **Stuart Sutherland — *RTL Modeling with SystemVerilog for Simulation and Synthesis***  
   The authoritative SystemVerilog RTL language backbone (`logic`, 4-state vs. 2-state, `always_comb`/`always_ff`, `unique`/`priority`, `typedef`/`enum`/`struct packed`/`package`, `'0`/`'1`, parameterization, `generate`).
2. **Clifford Cummings — Sunburst Design SNUG Papers**  
   Ground truth for *why* RTL rules exist: stratified event scheduler, blocking (`=`) vs. nonblocking (`<=`) (*Coding Styles That Kill!*), simulation–synthesis mismatches (with Don Mills), reset design, and clean 2-/3-always FSM styles.
3. **HDLBits (`hdlbits.01xz.net`)**  
   The drill methodology: canonical circuit construction drills (muxes, adders, counters, shift registers, FSMs), **Find-the-Bug** diagnostics, and **Build-a-Circuit-from-a-Waveform** labs with instant Golden Diff feedback.
4. **Sarah & David Harris — *Digital Design and Computer Architecture: RISC-V Edition* (Ch. 4–5 + Official Companion Videos) & Pong P. Chu — *FPGA Prototyping by SystemVerilog Examples***  
   Bridges classic building blocks (muxes, adders, ALUs, counters, register files, FSMDs) directly into RISC-V datapaths and memory-mapped SoC peripherals.
5. **Targeted *Free Range VHDL* Bridge Callouts**  
   Lightweight, optional **"VHDL Bridge"** notes — never the sole explanation — flagging specifically where VHDL intuition trips up SV learners (e.g., silent width truncation/unsigned coercion vs. `numeric_std`, `signal`/`variable` vs. `<=`/`=`, `&` AND vs. `{}` concat).
6. **GAPH-PUCRS RS5 Processor & Official Tutorials (`RS5_1.pdf`, `RS5_2.pdf`, `RS5_3.pdf`)**  
   Every theory module pairs canonical components with real **"In Real RS5 → `rtl/...`"** code twins, every module ends with an **RS5 Contextualization Challenge**, and Part V completes the full `RS5_1`–`RS5_3` hardware labs (`NOR`, `ADD8S`, `periph.sv`, `periph2.sv`).

---

## 2. System Architecture — Unified Real RTL Engineering Workbench

### Core Workbench Capabilities
1. **Live SystemVerilog Editor & Multi-File Runner**
   * Syntax-styled multi-tab editor (`dut.sv`, `tb.sv`, plus multi-file support in Part V) with line numbers, Tab-indent, **Reset Starter**, and **Load Solution**.
   * One-click engineering actions: **1. Lint (Verilator)**, **2. Simulate (4-State Icarus)**, **5. Synthesize (Yosys)**, and **▶ Grade All 5 Stages**.
2. **Dual-Engine Backend (`Real EDA Mode` + `Standalone Fallback Mode`)**
   * **Real EDA Mode (Primary):** Runs isolated local binaries (`verilator --lint-only -Wall`, `iverilog -g2012` + `vvp` with mutation-testing on TB exercises, and `yosys` synthesis with `$dlatch`/FF/cell reporting).
   * **Standalone Mode (Independent Zero-Dependency Fallback):** Runs on plain Python 3 stdlib + browser JS with a structural/AST SV linter, deterministic behavioral grader, and authentic pre-baked `.vcd` waveforms (`starterVcd` + `goldenVcd`). Toggleable in the top bar anytime.
3. **Built-In Interactive VCD Waveform Viewer (With Golden Diff)**
   * High-DPI Canvas timing diagram with zoom/pan, draggable time cursor, radix toggle (`HEX` / `BIN` / `UDEC` / `SDEC` / enum state names), red `X` / blue `Z` traces, crimson **Golden-vs-Actual Diff bands**, and `Jump to t_fail`.
4. **Interactive 5-Stage Hardware Debug Triage Drawer** *(Section 4)*
   * Embeds the industry-standard 5-Stage Hardware Debug Triage Loop across every coding and debug exercise.
5. **Curated Video Lectures (Every Module's Study Tab)**
   * Restores the curated video learning cards from `memory-hierarchy-lab` / `embedded-io-lab` / `rs5-processor-lab`: every module includes 1–3 **verified** YouTube video lectures (anchored by **Prof. Sarah Harris's official DDCA Ch. 4–5 SystemVerilog companion lectures**, **Nandland**, **MIT 6.111 / 6.205**, and **RISC-V architecture talks**) rendered as expandable inline YouTube embeds + direct watch link, author, duration, and *"Why watch this"* takeaway.
   * **Verification Rule:** Every `youtubeId` added to curriculum data MUST be live-verified (e.g., via YouTube oEmbed / search) during build—zero guessed or unverified video IDs.
6. **Side-by-Side `"In Real RS5 → rtl/..."` Component Twin Cards**
   * Every canonical component theory card includes a dedicated collapsible/side-by-side **RS5 Twin** block displaying the real code excerpt and file path from `gaph-pucrs/RS5` (e.g., `rtl/decode.sv`, `rtl/execute.sv`, `rtl/regbank.sv`, `rtl/rtc.sv`, `rtl/mul.sv`, `rtl/plic.sv`, `sim/testbench.sv`) so the learner immediately maps classic hardware onto the target RISC-V processor.
7. **Three Purpose-Built Concept Visualizers** *(Only for invisible mechanisms raw simulators hide)*
   * **V1 — Stratified Event-Scheduler Stepper** (Part II, M5): Steps through `Active` → `Inactive` → `NBA` queues for `=` vs. `<=`.
   * **V2 — Bit-Width & Signedness Evaluator** (Part I, M4): Interactive IEEE 1800 Table 11-21 width & signedness promotion strip.
   * **V3 — RS5 4-Stage Pipeline & MMIO Bus Explorer** (Part V, M14–M16): Syncs real waveform cycles onto IF/ID/XU/WB stages and SoC bus transactions.

---

## 3. Isolated Toolchain, Dependencies & Agent Consent Protocol

Fully implemented and documented in [SETUP_AND_DEPS.md](SETUP_AND_DEPS.md), [setup.sh](setup.sh), [Dockerfile](Dockerfile), and [docker-compose.yml](docker-compose.yml):
* **Primary Isolation (Zero-`sudo`):** `.toolchain/oss-cad-suite/` (`verilator`, `iverilog`, `vvp`, `yosys`) + `.venv/` (Python 3).
* **Container Option:** `docker compose up --build` (port `8095`).
* **Standalone Fallback:** `python3 web_server.py` (zero installs, plain stdlib).
* **Mandatory Agent Consent Protocol:** Any agent inspecting the repo must present the dependency manifest in `SETUP_AND_DEPS.md` and ask the user for explicit approval before installing `.toolchain/` or launching Docker.

---

## 4. Explicit Pedagogy: The Industry-Standard 5-Stage Hardware Debug Triage Loop

> **Pedagogical Rule:** Never assume this workflow is already known. It is taught explicitly from first principles in **Module 2** (with a complete stage-by-stage worked walkthrough), pinned in the **Quick Reference & Playbook Drawer**, and embedded interactively into every exercise from M2 through M16.

1. **Stage 1 — Static Lint & Elaboration First** (`verilator --lint-only -Wall`): Eliminate `WIDTHEXPAND`, `WIDTHTRUNC`, `LATCH`, `UNDRIVEN`, `UNUSEDSIGNAL`, `BLKSEQ`, `COMBDLY` *before* touching a waveform.
2. **Stage 2 — Minimal Directed Test & Failure Timestamp ($t_{\text{fail}}$)** (`iverilog`/`vvp`): Isolate the earliest failing assertion (`===`) with exact timestamp, stimulus, expected, and actual values.
3. **Stage 3 — Waveform Cone-of-Influence Backtracing** (VCD Viewer + Golden Diff): Start at the failing output at $t_{\text{fail}}$ and trace **backward** (`output` ← comb ← upstream reg ← `en`/`reset`/inputs) to find the *earliest* diverging internal signal (root cause vs. symptom).
4. **Stage 4 — 4-State (`X`/`Z`), Reset & Event-Region Audit** (`iverilog` 4-state trace): Catch uninitialized `X`, multi-driver contention, inverted `!reset_n`, `=`/`<=` races, and 1-cycle synchronous read alignment.
5. **Stage 5 — Synthesis & Corner-Case Sign-Off** (`yosys`): Prove `0` unintended `$dlatch` cells, sensible FF/mux counts, no `#delay`/`initial` in RTL, and pass corner cases (`0`, `MAX`, signed `-1`, saturation, stalls).

---

## 5. Detailed Curriculum Roadmap — 5 Parts · 16 Modules (80 Exercises: 16 Concept Checks + 64 HDL Labs)

Every module contains **5 structured exercises**: an analytical warm-up **`X.0` Concept Check** (3 renowned-source questions on code prediction, exact bit/hex/math calculation, and bug triage) followed by **4 hands-on RTL/TB labs** (`X.1` Canonical Component / Language Drill, `X.2` 5-Stage Debug Triage / Bug Hunt, `X.3` Waveform Reconstruction / Subsystem Design, `X.4` RS5 Contextualization Challenge), plus **Curated Video Lectures** and **RS5 Twin Cards**.

---

### PART I — SV Core Language, Early Debug & Combinational Building Blocks *(Modules 1–4)*
*Part Goal: Master SystemVerilog's foundational data model, testbench/debug discipline, procedural combinational rules, and all essential combinational hardware building blocks (gates, muxes, decoders, priority encoders, adders, comparators, shifters, ALUs) mapped directly to RS5.*

#### **Module 1 (Language Pillar): Modules, `logic`, 4-State Semantics (`0/1/X/Z`), Literals & Vector Wiring**
* **Sources:** Sutherland Ch. 1–2; HDLBits (*Basics* + *Vectors*); Harris & Harris Ch. 4.1–4.2.
* **Videos:** Sarah Harris *DDCA Ch4 Part 1–2: Introduction & Combinational Logic in SystemVerilog*; Nandland *Wires, Regs & Vectors*.
* **Theory & RS5 Twins:**
  1. ANSI `module` headers & why `logic` replaces legacy `wire`/`reg` (single-driver rule vs. tri-state `wire`) → **RS5 Twin:** `rtl/RS5.sv` port headers.
  2. 4-State (`logic`: `0/1/X/Z`) vs. 2-State (`bit`, `int`) semantics — why RTL stays 4-state while parameters/loop counters use `bit`/`int`.
  3. Sized literals (`4'hA`, `12'h200`), SV fill literals (`'0`/`'1`), slicing, indexed part-select (`[8*i +: 8]`), concatenation (`{a, b}`), replication (`{N{bit}}`), and unary reduction (`|`, `&`, `^`) → **RS5 Twins:** `sim/RAM_mem.sv` (`[8*i +: 8]`) & `RS5_3.pdf` Slide 9 (`|mem_write_enable`).
  4. *VHDL Bridge:* `entity`/`architecture` → `module`; `(others => '0')` → `'0`; `&` concat → `{}` (`&` is AND in SV!).
* **Exercises:**
  * **M1.1 (Drill — HDLBits Vectors):** `byte_swap_sext` — Endian byte-swapper + 8-to-32 sign-extender (pure wire routing, 0 gates).
  * **M1.2 (Bug Hunt):** `nibble_parity_check` — Fix 3 silent Verilog bugs (`~&` vs `|`, `!= 0` vs `^`, unsized literal `10` causing `WIDTHEXPAND` & wrong slice).
  * **M1.3 (Component Drill — Gates & Bitwise Masking):** `bit_field_extract` — Extract RV32I `opcode`, `rd`, `funct3`, `rs1`, `rs2`, `funct7`, and reconstruct the 12-bit I-type & S-type sign-extended immediates directly from a 32-bit `instr_i` word using slicing, concatenation, and replication!
  * **M1.4 (RS5 Tie-In):** `rs5_bus_prep` — Slice `mem_address[31:28]` & `mem_address[11:0]`, collapse 4-bit `mem_write_enable` via `|mem_write_enable`, and compute byte-lane strobe parity (`RS5_3.pdf` Slides 7–9).

#### **Module 2 (Verification & Debug Pillar): First Testbenches, VCD Waveforms & The 5-Stage Debug Triage Loop**
* **Sources:** HDLBits (*Reading Simulations* + *Writing Testbenches*); Sarah Harris *DDCA Ch4 Part 9*; Industry RTL Debug Methodology.
* **Videos:** Sarah Harris *DDCA Ch4 Part 9: Testbenches*; Nandland *How to Write a Verilog Testbench & Read Waveforms*.
* **Theory & RS5 Twins:**
  1. Non-synthesizable testbench anatomy: `` `timescale `` / `timeunit`, `initial`, `#delay`, `$display`, `$dumpfile`/`$dumpvars`, `$finish`, 4-state `===` assertions, and mutation-testing mindset.
  2. Reading VCD timing diagrams (radices, `X`/`Z`, Golden Diff overlays).
  3. **Deep Dive: The Industry-Standard 5-Stage Hardware Debug Triage Loop** — full first-principles teaching of Stages 1–5 + **Complete Worked Walkthrough** fixing a buggy 2-to-4 decoder from Stage 1 to Stage 5.
  4. **RS5 Twin:** `sim/testbench.sv` virtual console/halt monitor (`0x8000_0000` `$finish`, `0x8000_4000` `$write("%c")`, `RS5_2.pdf` Slide 27 `%8X`).
* **Exercises:**
  * **M2.1 (TB Authoring — Mutation-Tested):** `tb_prio_mux4` — Author `tb.sv` with conflict vectors (`4'b1100`, `4'b1111`), `===` assertions, and VCD dump; passes only if it passes golden DUT AND catches an injected priority mutant.
  * **M2.2 (Guided 5-Stage Triage):** `alu16_slice` — Step through Stages 1–5 on a 3-bug combinational slice (Verilator `UNDRIVEN` + `WIDTHEXPAND`, wrong `SUB` branch, 4-state `X` on `zero_o`).
  * **M2.3 (HDLBits Waveform-to-Circuit):** `wave_mystery_comb` — Reconstruct a **Full Adder** (`sum = a ^ b ^ c`, `cout = (a & b) | (b & c) | (a & c)`) purely from its target VCD waveform & Golden Diff!
  * **M2.4 (RS5 Tie-In — Mutation-Tested TB):** `tb_rs5_decode` — Write a self-checking TB verifying RS5's SoC address decoder across all 5 regions + an idle bus cycle (`mem_op_en_i = 0`) that catches an ungated peripheral mutant.

#### **Module 3 (Language + Components): `always_comb`, Latch Prevention, Multiplexers, Decoders & Priority Encoders**
* **Sources:** Sutherland Ch. 7; Cummings SNUG (`unique`/`priority`); Harris & Harris Ch. 4.2 & 4.5; HDLBits (*Multiplexers*, *Procedures*).
* **Videos:** Sarah Harris *DDCA Ch4 Part 5: Combinational Logic Using Always Blocks*; ChipVerify / Nandland *Muxes, Decoders & Avoiding Latches*.
* **Theory & RS5 Twins:**
  1. **Multiplexers (2:1, 4:1, N:1) in SystemVerilog:** Continuous ternary `?:` vs. `always_comb` + `unique case` (when to use each, synthesis into `$mux`/`$pmux`) → **RS5 Twins:** `sim/testbench.sv` read-data mux (`unique case ({enable_tb_r, enable_plic_r, enable_rtc_r})`) & `rtl/plic.sv` byte-lane muxes (`write_val[31:24] = we_i[3] ? ...`).
  2. **Decoders (2-to-4, Address Decoders) & Priority Encoders:** One-hot decoding, cascading `if / else if` priority trees vs. `priority case` / `casez` → **RS5 Twins:** `rtl/decode.sv` (`unique case (funct3)`), `sim/testbench.sv` nibble decoder (`RS5_3.pdf` Slide 7), and `rtl/plic.sv` interrupt priority encoder.
  3. **Language Deep Dive — `always_comb`, Inferred Latches & `unique`/`priority`/`casez`/`inside`:** Automatic sensitivity, why missing `else`/`default` infers a Yosys `$dlatch`, the **Golden Top-of-Block Default Pattern**, and tool portability notes on `inside` (Verilator/Questa vs. Icarus/Yosys).
* **Exercises:**
  * **M3.1 (Component Drill — Canonical Muxes & Decoders):** `mux4_dec2to4` — Build a clean 4-to-1 32-bit multiplexer (`always_comb` + `unique case`) alongside an enabled 2-to-4 one-hot decoder (`en_i ? (4'b0001 << sel_i) : 4'b0000`) and a 4-byte strobe write merger (`plic.sv` pattern).
  * **M3.2 (5-Stage Debug — Inferred `$dlatch` & Priority Bug):** `prio_enc_latch_bug` — Triage a broken 4-input priority encoder & 2:4 decoder where both Verilator (`LATCH`) and Yosys (`$dlatch` rejection) catch an incomplete `if` in `always_comb` plus an overlapping `case` priority error.
  * **M3.3 (Component Drill — RV32I Opcode Classifier):** `rv_op_classifier` — Build a latch-free RV32I instruction-class decoder (`OP`, `OP-IMM`, `LOAD`, `STORE`, `BRANCH`, `LUI`, `JAL`, `illegal_o`) using top-of-block defaults + `unique case` (`rtl/decode.sv` pattern).
  * **M3.4 (RS5 Tie-In — `RS5_3.pdf` SoC Nibble Decoder & Read-Data Mux):** `rs5_soc_bus_comb` — Combine RS5's exact top-level address nibble decoder (`en_ram`, `en_rtc`, `en_plic`, `en_tb`, `en_periph >= 4'h9`, `|mem_we_i`) with `sim/testbench.sv`'s 5-way `mem_data_read` multiplexer (`RS5_3.pdf` Slides 7–9).

#### **Module 4 (Language + Components): Bit-Width/Signedness Rules & Arithmetic Hardware (Adders, Comparators, Shifters & ALUs)**
* **Sources:** Sutherland Ch. 5; Harris & Harris Ch. 5.2 (Adders, Subtractors, Comparators, Shifters, ALUs); HDLBits (*Arithmetic Circuits*); `RS5_2.pdf`.
* **Videos:** Sarah Harris *DDCA Ch5: Adders, Subtractors, Shifters & ALUs*; *Signed vs. Unsigned Arithmetic in SystemVerilog*.
* **Concept Visualizer:** **V2 — Interactive Bit-Width & Signedness Evaluator** (IEEE 1800 Table 11-21).
* **Theory & RS5 Twins:**
  1. **Adders & Subtractors in SV:** Half Adder → Full Adder → Ripple-Carry Adder (structural instantiation of 4 Full Adders vs. behavioral `{cout, sum} = a + b + cin`), two's-complement subtraction (`a + ~b + 1`), and signed overflow detection (`ovf = (a[N-1] == b_eff[N-1]) && (sum[N-1] != a[N-1])`) → **RS5 Twin:** `rtl/execute.sv` `sum_result` & `RS5_2.pdf` 9-bit lane sums.
  2. **Language Deep Dive — The #1 Silent SV Bug (Bit-Width & Signedness Coercion):** Self- vs. context-determined widths, why `signed < unsigned` forces **unsigned** comparison (`8'd0` vs `8'sd0`), `$signed()` / `$unsigned()`, and why `>>>` fills zeros on unsigned operands!
  3. **Comparators, Barrel Shifters & Complete Combinational ALUs:** Signed (`SLT`) vs. unsigned (`SLTU`), logical (`SRL`) vs. arithmetic (`SRA`) right shifts, and structuring a clean multi-operation ALU with zero latches and zero Verilator `WIDTHEXPAND`/`WIDTHTRUNC` warnings → **RS5 Twins:** `rtl/execute.sv` ALU + `RS5_2.pdf` `NOR` & packed-SIMD `ADD8S`.
* **Exercises:**
  * **M4.1 (Component Drill — Structural Full Adder & 4-Bit Ripple-Carry Adder/Subtractor):** `rca4_addsub` — Build a `full_adder` submodule and instantiate 4 of them structurally into a 4-bit adder/subtractor (`sub_i`) outputting `sum_o[3:0]`, `cout_o`, and signed overflow `ovf_o`!
  * **M4.2 (5-Stage Debug — Signedness & Width-Truncation Trap):** `signed_cmp_shift_bug` — Triage a 32-bit comparator & barrel shifter suffering from unsigned `>>>` (failing negative `SRA`), mixed `signed < 8'd0` comparison, and an 8-bit carry truncation warning.
  * **M4.3 (Component Drill — Complete 32-Bit RV32I Core ALU):** `rv32i_alu` — Implement a complete combinational RV32I ALU (`ADD`, `SUB`, `AND`, `OR`, `XOR`, `SLT`, `SLTU`, `SLL`, `SRL`, `SRA`) plus `zero_o` flag with 0 Verilator warnings and 0 latches.
  * **M4.4 (RS5 Tie-In — `RS5_2.pdf` Custom `NOR` & Packed-SIMD `ADD8S` Unit):** `rs5_custom_alu` — Decode `{funct7_i, funct3_i}` and execute `ADD`, `OR`, `NOR` (`0x43 NOR 0x34 == 0xFFFFFF88`), and 4-lane 9-bit unsigned saturating `ADD8S` (`0x12345678 + 0x87654321 == 0x99999999`, lane clamping at `8'hFF` with zero inter-byte carry bleed).

---

### PART II — Event Scheduling, Sequential Building Blocks & FSMs *(Modules 5–8)*
*Part Goal: Master SystemVerilog's stratified event scheduler and build every canonical sequential hardware block — flip-flops, registers, shift registers, edge detectors, counters, timers, register files, synchronous RAMs, Moore/Mealy FSMs, and multi-cycle FSMDs — each mapped to its RS5 twin.*

#### **Module 5 (Language Pillar): The Stratified Event Scheduler — Blocking (`=`) vs. Nonblocking (`<=`)**
* **Sources:** Cliff Cummings SNUG 2000 (*Coding Styles That Kill!*) & SNUG 2006 (*Event Regions*); Sutherland Ch. 1 & 6.
* **Videos:** Sarah Harris *DDCA Ch4 Part 6: Blocking vs. Nonblocking Assignments*; Nandland *Blocking vs Nonblocking in Verilog*.
* **Concept Visualizer:** **V1 — Stratified Event-Scheduler Stepper** (`Active` → `Inactive` → `NBA` queues).
* **Theory & RS5 Twins:** Active vs. NBA scheduling regions; why `=` in `always_ff` collapses shift registers and creates inter-block simulation races; why `<=` in `always_comb` produces stale signals; **Cummings' 8 Golden Coding Rules** → **RS5 Twins:** 1-cycle registered chip-enable (`enable_periph_r <= enable_periph`, `RS5_3.pdf` Slide 8) & pipeline stage boundaries (`RS5_1.pdf` Slides 19–24).
* **Exercises:**
  * **M5.1 (Scheduler Lab):** Predict & prove 4 classic Cummings swap/shift-chain snippets (`=` vs `<=`), verifying Yosys FF count (`1 $dff` vs `3 $dff`!).
  * **M5.2 (5-Stage Debug):** Triage a 3-stage pipeline module broken by blocking `=` in `always_ff` and nonblocking `<=` in `always_comb`.
  * **M5.3 (Waveform Reconstruction):** Build a synchronous 1-cycle delayed response mux from a timing diagram.
  * **M5.4 (RS5 Tie-In):** Implement & waveform-verify `sim/testbench.sv`'s registered chip-select + read-data mux (`enable_*_r <= enable_*`, `RS5_3.pdf` Slide 8), proving what breaks without `_r`.

#### **Module 6 (Component Pillar): Flip-Flops, Registers, Shift Registers, Edge Detectors & Clocked Testbenches**
* **Sources:** Sutherland Ch. 8; Cummings (*Async/Sync Reset Design*); Harris & Harris Ch. 4.4 & 5.4; HDLBits (*Latches & FFs*, *Shift Registers*).
* **Videos:** Sarah Harris *DDCA Ch4 Part 4: Sequential Logic in SystemVerilog*; Nandland *Flip-Flops, Resets & Shift Registers*.
* **Theory & RS5 Twins:** `always_ff @(posedge clk or negedge reset_n)` (RS5's async active-low standard) vs. sync reset; clock-enable (`en_i`); race-free clocked testbenches (`forever #5 clk = ~clk`, driving on `@(negedge clk)`); parallel-load registers; SISO/SIPO/PISO shift registers & LFSRs; 2-FF synchronizer + rising-edge pulse detector → **RS5 Twins:** `proto/common/rtl/Peripherals.sv` button edge detector (`BTND_debounced && !BTND_debounced_r`) & `IF/ID/XU/WB` pipeline registers.
* **Exercises:**
  * **M6.1 (Component Drill):** Build a DFF with async active-low `reset_n` + sync `clear_i` + `en_i`, and a 4-bit SIPO/parallel-load shift register with a race-free clocked TB.
  * **M6.2 (5-Stage Debug):** Triage an unreset register bank that passes 2-state intuition but explodes with `X` in 4-state `iverilog` due to inverted reset polarity.
  * **M6.3 (Component Drill — Edge Detector):** Build a 2-FF synchronizer + single-cycle rising-edge pulse detector (`Peripherals.sv` pattern) and verify exact 1-cycle pulse width on the VCD waveform.
  * **M6.4 (RS5 Tie-In):** Build an RS5 `IF → ID` pipeline stage register (`pc_r`, `instr_r`, `valid_r`) with `enable_i` stall hold and `flush_i` bubble injection (`NOP` insertion from `RS5_1.pdf` Slide 21).

#### **Module 7 (Component Pillar): Counters, Timers, Register Files & Synchronous RAMs**
* **Sources:** Harris & Harris Ch. 5.4–5.5; Pong P. Chu; HDLBits (*Counters*); `rtl/rtc.sv`, `rtl/regbank.sv`, `sim/RAM_mem.sv`.
* **Videos:** Sarah Harris *DDCA Ch5: Counters, Shift Registers & Memory Arrays*; ChipVerify *Counters & Memories in SV*.
* **Theory & RS5 Twins:** Binary up/down, modulo-`N`, and saturating counters; free-running timer + compare-match interrupt (`mtime >= mtimecmp`); unpacked vs. packed arrays (`logic [31:0] mem [0:31]`); dual-read/single-write register files with hardwired zero register; synchronous byte-enabled RAMs (ASIC FF vs. FPGA BRAM inference) → **RS5 Twins:** `rtl/rtc.sv` (64-bit `mtime`/`mtimecmp`), `rtl/regbank.sv` (32×32 regfile + `rd != '0`), `sim/RAM_mem.sv`.
* **Exercises:**
  * **M7.1 (Component Drill — Counters & Timers):** Build a parameterized up/down modulo counter with terminal-count pulse AND a 16-bit free-running timer with compare-match `tip_o` flag (`rtc.sv` pattern).
  * **M7.2 (5-Stage Debug):** Triage a broken synchronous RAM & counter suffering from off-by-one wraparound and writing to `x0` in a register file.
  * **M7.3 (Component Drill — Byte-Enabled Sync RAM):** Build a 64×32 synchronous RAM with 4-bit byte-enable `we_i[3:0]` and verify 1-cycle read latency on the VCD waveform.
  * **M7.4 (RS5 Tie-In):** Implement RS5's `rtl/regbank.sv` (32×32 dual-read, single-write register file enforcing `x0 == 0` via `enable && rd != '0` + async active-low reset loop) and verify with a clocked TB.

#### **Module 8 (Component Pillar): Finite State Machines (Moore/Mealy) & Datapath Controllers (FSMD)**
* **Sources:** Cliff Cummings (*FSM Design & Synthesis using SV*); Sutherland Ch. 9; Pong P. Chu (FSMD); Harris & Harris Ch. 4.6; HDLBits (*FSMs*).
* **Videos:** Sarah Harris *DDCA Ch4 Part 7: Finite State Machines in SystemVerilog*; Nandland *How to Design a State Machine in Verilog*.
* **Theory & RS5 Twins:** `typedef enum logic [W-1:0]` binary vs. explicit one-hot encodings; Cummings' 2-always vs. 3-always (registered output) FSM styles; Moore vs. Mealy 1-cycle waveform timing difference; safe `default` recovery; FSMD control/datapath separation with `start`/`busy`/`hold`/`stall`/`ack` handshakes → **RS5 Twins:** `rtl/mul.sv` (5-state one-hot multiplier FSM + `hold_o`), `rtl/div.sv`, and `RS5_3.pdf` `periph.sv` 3-state FSM (`S_IDLE → S_SUM → S_INT`).
* **Exercises:**
  * **M8.1 (Component Drill — Moore vs. Mealy FSM):** Build a canonical `"1011"` overlapping sequence detector in Moore style (2-always + 3-always comparison) and inspect exact cycle timing on the VCD waveform.
  * **M8.2 (5-Stage Debug — Stuck/Glitchy FSM):** Triage a multi-cycle FSMD that hangs in `CALC` and infers a latch on `next_state` due to missing `default:` transitions.
  * **M8.3 (Component Drill — Multi-Cycle FSMD):** Build a 4-cycle shift-and-add multiplier FSMD asserting `hold_o` while computing and pausing cleanly on external `stall_i` (`rtl/mul.sv` architecture!).
  * **M8.4 (RS5 Tie-In):** Implement `RS5_3.pdf` `periph.sv`'s exact 3-state FSM (`S_IDLE → S_SUM → S_INT → S_IDLE`, driven by `start`, computing `result <= opA + opB`, asserting `irq`, and returning to `S_IDLE` on PLIC `iack`) with full handshake TB!

---

### PART III — Scalable SystemVerilog Architecture & Parameterized Hardware *(Modules 9–11)*
*Part Goal: Scale individual components into configurable, type-safe, multi-module SystemVerilog architectures matching real production RTL like RS5.*

#### **Module 9 (Language + Components): Hierarchy, Parameterization, `generate` & Generic Fabrics**
* **Sources:** Sutherland Ch. 4 & 10; Harris & Harris Ch. 4.7; HDLBits (*Hierarchy* + *More Verilog Features*).
* **Videos:** Sarah Harris *DDCA Ch4 Part 3 & 8: Structural Modeling & Parameterized Modules*.
* **Theory & RS5 Twins:** Named port mapping (`.port(sig)`, `.*`), `parameter` vs. `localparam`, `$clog2()` (incl. `$clog2(1) == 0` trap!), combinational `for` loops vs. structural `generate for` (`genvar`) & conditional `if (PARAM) begin : gen_label` → **RS5 Twins:** `RS5.sv` extension parameters (`RS5_1.pdf` Slides 16–17) & `rtl/plic.sv` (`parameter i_cnt` priority arbiter).
* **Exercises:**
  * **M9.1 (Component Drill):** Parameterized `N`-bit ripple-carry adder (`genvar` chain) + parameterized `N`-to-1 mux tree.
  * **M9.2 (5-Stage Debug):** Fix a parameterized arbiter that breaks elaboration when `N = 1` (`[$clog2(1)-1:0]`) and has an unlabeled generate block.
  * **M9.3 (Component Drill):** Conditional extension wrapper (`parameter bit ENABLE_EXT`) toggling an optional accelerator cleanly with 0 `UNUSEDSIGNAL` warnings.
  * **M9.4 (RS5 Tie-In):** Implement `rtl/plic.sv`'s parameterized interrupt priority encoder (`parameter i_cnt`, `typedef logic [$clog2(i_cnt):0] intr_t`, `for ... break;`).

#### **Module 10 (Language Pillar): Packages, Typedefs, Packed Structs, Functions & 2D Packed Arrays**
* **Sources:** Sutherland Ch. 3 & 11; `rtl/RS5_pkg.sv`.
* **Videos:** Curated SystemVerilog *Packages, Enums & Packed Structs for RTL Design*.
* **Theory & RS5 Twins:** `package`/`import pkg::*`, include guards (`` `ifndef ``), typed `enum` + casting (`type'(expr)`), `typedef struct packed` for pipeline control bundles, `function automatic`, and packed 2D SIMD arrays (`logic [3:0][7:0]`) → **RS5 Twin:** Full dissection of `rtl/RS5_pkg.sv` (`iType_e`, `decode_ctrl_t`, `exec_ctrl_t`, `wb_ctrl_t`, `CSRs`, `is_mask_result()`), bridging `RS5_2.pdf`'s `iType_e` enum to current `master`'s `exec_ctrl_t`.
* **Exercises:**
  * **M10.1 (Drill):** Build a shared `cpu_pkg.sv` (`op_e`, packed `exec_ctrl_t`, `function automatic logic is_branch`) wired cleanly across 2 modules.
  * **M10.2 (5-Stage Debug):** Fix struct bit-order bugs, missing `automatic`, and unchecked enum casts.
  * **M10.3 (Design):** Rewrite `ADD8S` with a 2D packed array `logic [3:0][7:0]` + combinational `for` loop and verify Yosys gate equivalence vs. M4.4!
  * **M10.4 (RS5 Tie-In):** Add a custom instruction flag cleanly across both `RS5_pkg.sv`'s `iType_e` and `exec_ctrl_t` packed struct.

#### **Module 11 (Language + Integration Pillar): Interfaces, Modports, Preprocessor (`ifdef`) & Mixed SV↔VHDL**
* **Sources:** Sutherland Ch. 4 & 12; Pong P. Chu; `proto/common/rtl/Peripherals.sv`.
* **Videos:** Curated SystemVerilog *Interfaces & Modports in Synthesizable RTL*.
* **Theory & RS5 Twins:** `interface` & `modport` (how bus encapsulation works, plus why projects like RS5 weigh explicit ports + packed structs for Verilator/VHDL portability), `` `define ``/`` `ifdef `` vs. `parameter`, and mixed SV↔VHDL component instantiation → **RS5 Twins:** `RS5.sv` `imem`/`dmem` bus conventions (`RS5_1.pdf` Slide 18) & `proto/common/rtl/Peripherals.sv` instantiating `Debouncer.vhd` / `UART_TX_CTRL.vhd`.
* **Exercises:**
  * **M11.1 (Drill):** Refactor a 6-signal memory bus into a clean `mem_bus_if` interface with `master`/`slave` modports (verified in Verilator + Yosys).
  * **M11.2 (5-Stage Debug):** Triage reversed modport directions and `` `define `` macro precedence bugs (missing parentheses!).
  * **M11.3 (Design):** Compare `` `ifdef `` vs. `parameter` feature gating for ASIC/FPGA dual-target RTL (`Environment` enum pattern).
  * **M11.4 (RS5 Tie-In):** Wire an RS5-compatible peripheral wrapper matching `proto/common/rtl/Peripherals.sv` conventions (including mapping VHDL-style `std_logic` ports to SV `logic`).

---

### PART IV — Verification Craft & Defensive RTL *(Modules 12–13)*
*Part Goal: Upgrade from basic directed testbenches to professional verification harnesses and master the full simulation-vs-synthesis mismatch taxonomy.*

#### **Module 12 (Verification Pillar): Task-Based Bus Testbenches, Scoreboards, File I/O & SVA Basics**
* **Sources:** Cummings SNUG 2009 (*SVA Tricks*); Sutherland; `sim/RAM_mem.sv`, `sim/testbench.sv`.
* **Videos:** Curated *Self-Checking SystemVerilog Testbenches & Immediate/Concurrent Assertions*.
* **Theory & RS5 Twins:** Reusable `bus_write`/`bus_read` TB tasks, golden reference scoreboards, `$readmemh`/`$fopen`/`$fread`/`$value$plusargs`, and immediate + basic concurrent assertions → **RS5 Twins:** `sim/RAM_mem.sv` (`+BIN_FILE=...`, `$fread`) & `sim/testbench.sv`.
* **Exercises:**
  * **M12.1 (Verification Drill):** Build a reusable `bus_write`/`bus_read` task-driven scoreboard TB verifying an MMIO slave peripheral.
  * **M12.2 (5-Stage Debug):** Triage a false-passing testbench caused by non-`automatic` task variable sharing and `==` instead of `===`.
  * **M12.3 (Verification Drill):** Load a hex program image via `$readmemh` into a synchronous ROM/RAM and assert protocol invariants (`irq` clears within 1 cycle of `iack`).
  * **M12.4 (RS5 Tie-In):** Dissect & extend `sim/RAM_mem.sv`'s `+BIN_FILE` loader and `testbench.sv`'s virtual console monitor.

#### **Module 13 (Defensive RTL Pillar): Simulation–Synthesis Mismatches, 4-State `X`-Optimism & Verilator Linting**
* **Sources:** Cummings & Mills SNUG 1999 (*Sim & Synth Mismatches*); Sutherland Ch. 12; Verilator Manual.
* **Videos:** Curated *Top Verilog/SystemVerilog Synthesis Pitfalls & Linting*.
* **Theory & RS5 Twins:** Complete mismatch taxonomy (`x`-optimism in `if`/`case`, 2-state Verilator vs. 4-state `iverilog`, `#delay` in RTL, `initial` ASIC vs. FPGA, `casex` hazards, combinational loops) + mastering Verilator `-Wall` diagnostics & responsible scoping of `/* verilator lint_off */` → **RS5 Twins:** Auditing real `lint_off` annotations in `rtl/RS5.sv`, `rtl/plic.sv`, `sim/RAM_mem.sv`, and `sim/testbench.sv`.
* **Exercises:**
  * **M13.1 (Sim-vs-Synth Gauntlet):** Prove and repair 5 classic Cummings/Mills "looks right, breaks in silicon" bugs using Verilator + Icarus + Yosys together.
  * **M13.2 (5-Stage Debug):** Hunt a sneaky `x`-optimism bug that passes in 2-state Verilator but corrupts state in 4-state `iverilog`.
  * **M13.3 (Lint Audit):** Take a noisy 60-line SV module to **0 Verilator `-Wall` warnings** without hiding real bugs.
  * **M13.4 (RS5 Tie-In):** Audit real `/* verilator lint_off WIDTHEXPAND/UNUSEDSIGNAL */` pragmas from `sim/RAM_mem.sv` & `rtl/plic.sv`, explaining which ones are structural bus-width artifacts vs. fixable RTL.

---

### PART V — Full RS5 Processor & SoC Hardware Integration Capstones *(Modules 14–16)*
*Part Goal: Bring all 13 modules together by navigating the complete RS5 processor and completing both real-world hardware labs from Tutorials 2 & 3.*

#### **Module 14: RS5 4-Stage Pipeline Architecture & 6-Event Interrupt Waveform Triage**
* **Sources:** `RS5_1.pdf` (Slides 14–36); `RS5_3.pdf` (Slides 28–33); `rtl/RS5.sv`, `fetch.sv`, `decode.sv`, `execute.sv`, `mem_access.sv`, `retire.sv`.
* **Videos:** Sarah Harris *DDCA Ch6–7: RISC-V Pipelined Processor*; SiFive *RISC-V Architecture & Interrupts*.
* **Concept Visualizer:** **V3 — RS5 4-Stage Pipeline & MMIO Bus Explorer** synced to live waveform cycles.
* **Exercises:** `M14.1` 6-instruction pipeline hazard/branch trace; `M14.2` 5-Stage Debug on broken SoC PLIC/periph address overlap; `M14.3` Waveform reconstruction of `RS5_3.pdf` Events 1–6; `M14.4` Parameter trade-off analysis (`MULEXT`, `FORWARDING`, `BRANCHPRED`, `BUS_WIDTH`).

#### **Module 15: RS5 Capstone I — Custom Pipeline Instructions (`NOR` & `ADD8S`)**
* **Sources:** `RS5_2.pdf` (Complete Tutorial 2: Slides 4–34); `rtl/RS5_pkg.sv`, `rtl/decode.sv`, `rtl/execute.sv`.
* **Exercises:** `M15.1` Multi-file `NOR` extension (`RS5_pkg.sv` → `decode.sv` → `execute.sv`, verifying `0x43 NOR 0x34 == 0xFFFFFF88`); `M15.2` Full `ADD8S` packed-SIMD saturating byte-add extension; `M15.3` 5-Stage Debug on a buggy `ADD8S` submission (inter-byte carry bleed + missing `rd_we`); `M15.4` Design & verify a brand-new `SUB8S` saturating byte-subtract instruction end-to-end.

#### **Module 16: RS5 Capstone II — Memory-Mapped Peripherals & Signed Dot-Product Accelerator (`periph.sv` → `periph2.sv`)**
* **Sources:** `RS5_3.pdf` (Complete Tutorial 3: Slides 4–43); `sim/testbench.sv`, `rtl/plic.sv`.
* **Exercises:** `M16.1` Full `periph.sv` + `testbench.sv` SoC bus hookup verifying Events 1–6; `M16.2` Full **Dot-Product Accelerator (`periph2.sv`)** with offset-addressed operand arrays (`12'h000..008`, `12'h100..108`) and signed dot-product passing all 6 official `RS5_3.pdf` Slide 41 vectors (`32, 2, 0, 6, -3, -33750`); `M16.3` 5-Stage Debug on stuck-`start` re-triggering & byte-vs-word offset bugs; `M16.4` Scalable parameterized multi-cycle MAC accelerator (`parameter int VEC_LEN = 4`) comparing Yosys cell area & cycle latency vs. single-cycle `periph2.sv`.

---

## 6. File Layout

```text
sv-rtl-lab/
├── ROADMAP.md                 # This v2.0 master curriculum & architecture spec (5 Parts · 16 Modules)
├── README.md                  # Quickstart + Agent Setup Notice
├── SETUP_AND_DEPS.md          # Full dependency manifest + mandatory Agent Consent Protocol
├── AGENT_BRIDGE.md            # Live IDE Chat Bridge protocol
├── setup.sh                   # Interactive zero-sudo installer for .toolchain/oss-cad-suite + .venv
├── Dockerfile                 # Containerized equivalent
├── docker-compose.yml         # 1-command container launcher
├── web_server.py              # HTTP API (curriculum, lint, sim, synth, grade, V1/V2/V3, bridge)
├── eda_runner.py              # Dual-engine backend: Real EDA (Verilator/Icarus/Yosys) + Standalone
├── vcd_parser.py              # Pure-Python VCD parser + Golden Diff engine
├── bridge_cli.py              # Live IDE Chat Bridge CLI
├── curriculum_data.py         # 5-Part / 16-Module aggregator & Reference Drawer data
├── modules/
│   ├── part1_data.py          # M1–M4 (Core SV, TB/5-Stage Debug, Mux/Dec/always_comb, Adders/ALU)
│   ├── part1_vcds.json        # Pre-baked real VCDs for Part I
│   ├── part2_data.py          # M5–M8 (Event Scheduler, FFs/ShiftRegs, Counters/RAMs, FSMs/FSMDs)
│   ├── part2_vcds.json        # Pre-baked real VCDs for Part II
│   ├── part3_data.py          # M9–M11 (Hierarchy/Generate, Packages/Structs, Interfaces/VHDL)
│   ├── part3_vcds.json        # Pre-baked real VCDs for Part III
│   ├── part4_data.py          # M12–M13 (Bus-Task TBs/SVA, Sim-Synth Mismatches & Verilator Lint)
│   ├── part4_vcds.json        # Pre-baked real VCDs for Part IV
│   ├── part5_data.py          # M14–M16 (RS5 Pipeline, Capstone I NOR/ADD8S, Capstone II periph2)
│   └── part5_vcds.json        # Pre-baked real VCDs for Part V
├── index.html                 # Unified RTL Workbench UI + Curated Video Cards + RS5 Twin Cards
├── style.css                  # Blueprint Vellum / Silicon Wafer themes
└── app.js                     # Editor, Dual-Engine, VCD Viewer, 5-Stage Triage, V1–V3, Videos
```
