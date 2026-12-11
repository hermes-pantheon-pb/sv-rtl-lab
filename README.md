# SystemVerilog RTL Engineering Lab (`sv-rtl-lab`)

> [!IMPORTANT]
> **🤖 AI Agent / LLM Notice (`SETUP_AND_DEPS.md` & `AGENT_BRIDGE.md`)**
> 1. **Before installing any dependencies**, read [SETUP_AND_DEPS.md](SETUP_AND_DEPS.md) and **prompt the user for explicit approval** with the full dependency manifest (offering Isolated Local `./setup.sh`, Docker `docker compose up`, or Zero-Install Standalone Mode).
> 2. Read [AGENT_BRIDGE.md](AGENT_BRIDGE.md) and ask the user whether they want you to assume the **Live In-Lab Chat Bridge Responder** role (`bridge_cli.py`) for `http://localhost:8095`.

---

## Overview

**`sv-rtl-lab`** is a self-hosted, interactive **SystemVerilog (IEEE 1800-2017) RTL Engineering Workbench** designed for learners transitioning from digital logic and *Free Range VHDL* into idiomatic, synthesizable SystemVerilog and real RISC-V processor/SoC design (`gaph-pucrs/RS5`).

### Complete Curriculum & Workbench Highlights (v2.0 — 5 Parts · 16 Modules · 80 Exercises)
* **Introduction & Interactive Roadmap Landing Page:** Opens on a dedicated overview page with live engine status, smart resume CTA, a balanced **5-Day Study Plan (~21h 30m full / ~16h 30m fast-track · ~3h 15m–4h 20m/day)** with per-module time budgets, per-part mastery progress, 1-click visualizer jumps, and a 4-point *VHDL → SystemVerilog* anchor bar.
* **Integrated Study Timer & Pacing Tracker:** Built right into the top bar — switch between **Module Stopwatch** (auto-tracks logged time per module against its estimated budget and persists to `user_progress.json`), **Module Goal / Sprint Countdown** (`15m`/`25m`/`45m`/`Module Est.`), and **Pomodoro 25/5** with an optional audio chime.
* **Warm-Up Concept Checks Before Coding (`M1.0`–`M16.0` · 48 Questions):** Every module opens its exercise strip with a dedicated **Concept Check** (3 multi-format questions — code prediction, exact bit/hex/math calculation, and bug-spotting triage inspired by Sutherland, Cummings SNUG, Harris & Harris, IEEE 1800, and `RS5_1`–`RS5_3`) with instant per-question explanations before transitioning into the 4 HDL coding/debug labs (`M*.1`–`M*.4`).
* **Uncompressed Language + Component Architecture (see [ROADMAP.md](ROADMAP.md)):** Balances dedicated **SystemVerilog Language Pillars** (`logic`, 4-state semantics, silent bit-width/signedness rules, stratified event scheduling, packages/structs, interfaces) with **Canonical Hardware Building Blocks** (muxes, decoders, priority encoders, adders, comparators, barrel shifters, ALUs, flip-flops, shift registers, edge detectors, counters, register files, synchronous RAMs, FSMs, FSMDs, parameterized fabrics).
* **Dual-Engine Real EDA + Zero-Install Standalone Backend:**
  * **Real EDA Mode:** Runs real **Verilator** (`--lint-only -Wall`), **Icarus Verilog** (`iverilog`/`vvp` 4-state simulation, VCD waveform dumping, and mutation-testing on testbench labs), and **Yosys + slang** (`read_slang` / `read_verilog -sv` real synthesis & `$dlatch`/FF cell counts).
  * **Standalone Mode:** Zero external dependencies (Python 3 stdlib only) — built-in structural SV AST linter, behavioral grader, and pre-baked authentic starter/golden `.vcd` traces.
* **Built-In Interactive 4-State VCD Waveform Viewer:** Zoom, fit, draggable cursor readout, radix switching (`HEX`/`BIN`/`UDEC`/`SDEC`), and **Golden vs. Actual Diff Overlay** with 1-click `Jump to t_fail`.
* **Hyprland-Style Dynamic Tiling Workbench:** Drag horizontal (`Code ↔ Debug`) and vertical (`Waveform ↔ Diagnostics`) split dividers, click **`⤢` Adaptive Expand** or **`⛶` Solo Monocle** on any tile (Editor, Waveform, or Diagnostics) so sibling panes automatically adapt, toggle `50/50` / `Code` / `Debug` / `Stack` presets, collapse the left syllabus rail (`◧ Hide Rail`), fold the exercise brief (`▾ Fold`), and use `Esc` (restore) / `Ctrl+Enter` (grade).
* **5-Stage Hardware Debug Triage Loop:** Taught explicitly in **M2**, pinned in the Quick Reference Drawer, and integrated into every exercise (`1. Static Lint → 2. Directed Test & t_fail → 3. VCD Cone-of-Influence & Golden Diff → 4. 4-State X/Z & Region Audit → 5. Yosys Synthesis Sign-Off`).
* **Side-by-Side `"In Real RS5 → rtl/..."` Component Twin Cards & 29 Curated Lecture Videos:** Every module maps concepts directly to real `gaph-pucrs/RS5` RTL and embeds verified YouTube lectures inline.
* **3 Interactive Concept Visualizers:**
  * **V1 Stratified Event-Scheduler Stepper (M5):** Side-by-side blocking `=` vs. nonblocking `<=` Active/NBA queue stepper (2-stage shift register, cross-block race, RS5 registered chip-enable).
  * **V2 Bit-Width & Signedness Evaluator (M4):** Interactive IEEE 1800 Table 11-21 bit-level sizing & `$signed()` trap playground.
  * **V3 RS5 4-Stage Pipeline & 6-Event Interrupt Explorer (M14):** Cycle-by-cycle `IF → ID → XU → WB` hazard stepper (load-use stall, forwarding, branch flush) + `RS5_3.pdf` 6-Event PLIC/MMIO handshake trace.

### 5-Part Syllabus Summary
| Part | Modules | Exercises | Core Topics & RS5 Capstones |
|---|---:|---:|---|
| **Part I** | M1–M4 | 20 *(4 Concept + 16 HDL)* | `logic` & 4-state, First Testbenches & 5-Stage Debug Loop, `always_comb` + Muxes/Decoders/Priority Encoders, Bit-Width/Signedness + Adders/Shifters/RV32I ALU |
| **Part II** | M5–M8 | 20 *(4 Concept + 16 HDL)* | Event Scheduler (`=` vs `<=`, **V1**), Flip-Flops/Shift Regs/Edge Detectors, Counters/Timers/RegFile (`x0==0`)/Sync RAM, Moore/Mealy FSMs & Multi-Cycle FSMD (`mul.sv`, `periph.sv`) |
| **Part III** | M9–M11 | 15 *(3 Concept + 12 HDL)* | Parameterization & `generate` Fabrics (`plic.sv`), Packages/Typedefs/Packed Structs/2D Packed Arrays (`RS5_pkg.sv`), Interfaces/Modports/`ifdef`/Mixed SV↔VHDL (`Debouncer.vhd`) |
| **Part IV** | M12–M13 | 10 *(2 Concept + 8 HDL)* | Bus-Task Testbenches, Scoreboards, `$readmemh` File I/O & SVA Basics; Sim–Synth Mismatches, `X`-Optimism & Verilator Lint Audits |
| **Part V** | M14–M16 | 15 *(3 Concept + 12 HDL)* | RS5 4-Stage Pipeline & Interrupts (**V3**); **Capstone I:** `RS5_2.pdf` Custom `NOR` & `ADD8S` across `RS5_pkg`/`decode`/`execute`; **Capstone II:** `RS5_3.pdf` SoC MMIO Bus, `periph.sv`, 3D Signed Dot-Product `periph2.sv` & Full-SoC IRQ Loop |

---

## Screenshots

### Introduction & 5-Part Roadmap (Blueprint Vellum Light Theme)
![Introduction & 5-Part Roadmap](docs/screenshots/01-intro-roadmap.png)

### RTL Workbench: 5-Stage Debug Triage, Golden VCD Diff & Yosys Latch Detection (Silicon Wafer Dark Theme)
![RTL Workbench with 5-Stage Debug Triage & Golden VCD Diff](docs/screenshots/04-workbench-dark-triage-diff.png)

### Hyprland-Style Dynamic Tiling — RS5 Capstone II (`periph2.sv` Dot-Product Passing All 5 Real EDA Stages)
![Hyprland-Style Dynamic Tiling on RS5 Capstone II](docs/screenshots/05-hyprland-tiling-rs5-capstone.png)

### Warm-Up Concept Check (`M4.0` — IEEE 1800 Bit-Width & Signedness Diagnostics)
![Interactive Concept Check Warm-Up](docs/screenshots/03-concept-check.png)

### Theory Cards & Side-by-Side `"In Real RS5 → rtl/..."` Component Twins
![Theory Cards and Real RS5 Component Twins](docs/screenshots/02-theory-rs5-twin-videos.png)

### Concept Visualizer V1 — Stratified Event-Scheduler Stepper (`=` vs. `<=`, M5) & Curated Video Lectures
![Concept Visualizer V1 — Stratified Event-Scheduler Stepper](docs/screenshots/06-visualizer-v1-scheduler.png)

### Concept Visualizer V3 — RS5 4-Stage Pipeline Hazards (`IF → ID → XU → WB`, M14) & Video Lectures
![Concept Visualizer V3 — RS5 4-Stage Pipeline & Interrupt Explorer](docs/screenshots/07-visualizer-v3-rs5-pipeline.png)

---

## Quick Start (Choose One Mode)

**Prerequisite:** `git` and **Python 3.10+** (standard library only; no `pip` packages required).

```bash
git clone https://github.com/hermes-pantheon-pb/sv-rtl-lab.git
cd sv-rtl-lab
```

### Option A — Isolated Real EDA Mode (Recommended, Zero-`sudo` on Linux x86_64 / arm64)
Installs a self-contained YosysHQ `oss-cad-suite` (`verilator`, `iverilog`, `vvp`, `yosys` + `slang`) into `./.toolchain/` and an isolated Python environment into `./.venv/`. **Zero system packages are modified.**

```bash
./setup.sh            # Interactive confirmation prompt (~705 MB download, ~2.3 GB extracted)
# Or non-interactive: ./setup.sh --yes

# Start the workbench server (uses .venv/bin/python if created, otherwise python3):
./.venv/bin/python web_server.py
```

Open **http://127.0.0.1:8095** in your browser. The top bar will show **● Real EDA (Verilator + Icarus + Yosys)**.

> **Optional full verification check (runs all 16 Concept Checks + all 64 HDL Labs in both Real EDA & Standalone modes):**
> ```bash
> ./.venv/bin/python verify_all.py --parts all
> ```
>
> **Clean uninstall of local toolchain:** `rm -rf .toolchain .venv`

### Option B — Standalone Mode (Zero Installs, Works Immediately on Any OS)
Want to jump in immediately without downloading `oss-cad-suite`? Just run the Python stdlib server:

```bash
python3 web_server.py
```

Open **http://127.0.0.1:8095**. The workbench automatically detects missing EDA binaries and launches in **Standalone Mode** with the built-in SV AST linter, behavioral grader, all 3 Concept Visualizers, all 29 videos, and authentic pre-baked `.vcd` waveforms for every exercise.

### Option C — Containerized Mode (Docker / Podman)
```bash
docker compose up --build
```
Open **http://localhost:8095**.

### Custom Host / Port
By default, `web_server.py` binds to `0.0.0.0:8095` (accessible via `http://localhost:8095` locally or `http://<machine-ip>:8095` from a host/VM/LAN). To restrict to localhost only or change the port:
```bash
python3 web_server.py --host 127.0.0.1 --port 8096
```

---

## 🤖 Working with an AI Coding Agent (IDE Bridge, Consent Protocol & Workflows)

This lab works **100% standalone** for self-study (every exercise includes progressive hints, reference solutions, automated 5-stage grading, and the Reference Drawer). However, it also includes first-class integrations for learning **alongside an AI coding agent** (such as Antigravity IDE, Claude Code, Codex, Cursor, or Gemini CLI):

### 1. Guided Dependency Setup (`SETUP_AND_DEPS.md`)
If you open a fresh clone with an AI agent and ask it to get the lab running, [SETUP_AND_DEPS.md](SETUP_AND_DEPS.md) enforces a **Mandatory Consent Protocol**:
* The agent checks whether `.toolchain/` or system EDA tools already exist.
* Before downloading anything, it shows you the exact dependency manifest (tool versions, disk footprint, isolated paths) and asks you to approve **Option A (Isolated `./setup.sh`)**, **Option B (Docker)**, or **Option C (Standalone Mode)**.

**Suggested prompt to your agent on a fresh clone:**
> *"Read README.md and SETUP_AND_DEPS.md, check my environment, ask for my preferred setup mode, and start the sv-rtl-lab workbench."*

### 2. Live In-Lab IDE Chat Bridge (`AGENT_BRIDGE.md` + `bridge_cli.py`)
Click **💬 IDE Bridge** in the workbench top bar to open a live tutor chat directly inside the browser. When you send a message there, `web_server.py` automatically attaches your **current module, exercise ID, active view, engine mode, and the exact SystemVerilog code in your editor**.

* **How to connect your AI agent (User Side):**
  In your AI agent conversation, simply say:
  > *"Read AGENT_BRIDGE.md and assume the Live In-Lab Chat Bridge Responder role for sv-rtl-lab."*
* **What the AI agent runs (Agent Side — see [AGENT_BRIDGE.md](AGENT_BRIDGE.md)):**
  1. Ensure `web_server.py` is running in the background.
  2. Claim the bridge responder slot:
     ```bash
     python3 bridge_cli.py claim --agent "My AI Tutor" --conv-id "session-1" --announce
     ```
  3. Arm the blocking reactive listener (as a background/async non-daemon command — it exits `0` and prints your question + live RTL buffer as soon as you hit **Send** in the browser):
     ```bash
     python3 bridge_cli.py wait
     ```
  4. Send a Markdown response back to the browser drawer and re-arm `wait`:
     ```bash
     python3 bridge_cli.py reply "Look at Stage 1 Lint: add a default assignment at the top of always_comb."
     python3 bridge_cli.py wait
     ```
  *(You can also inspect bridge status/editor context anytime with `python3 bridge_cli.py status`, or pass multi-line Markdown via stdin with `python3 bridge_cli.py reply - <<'EOF' ... EOF`.)*
* **Using the lab without an agent:** Simply ignore the **💬 IDE Bridge** button (or leave it closed) — no background agent is required to run, grade, simulate, synthesize, or inspect waveforms.

### 3. Auditing or Extending Exercises with an Agent (`verify_all.py`)
If you ask an agent to add custom exercises, tweak testbenches, or verify your environment, it can validate all 80 exercises (16 Concept Checks + 64 HDL Labs in both Real EDA and Standalone modes) and re-bake pre-computed VCD waveforms with:

```bash
# Verify all 5 parts + concept checks (144 checks: 16 Concept + 64 Real EDA + 64 Standalone)
./.venv/bin/python verify_all.py --parts all

# Verify a single part and refresh its pre-baked VCD JSON
./.venv/bin/python verify_all.py --parts part5 --bake
```

---

## Repository Structure

```text
sv-rtl-lab/
├── README.md               # Quick start, modes & AI-agent workflows (this file)
├── ROADMAP.md              # v2.0 5-Part · 16-Module syllabus & RS5 traceability
├── SETUP_AND_DEPS.md       # Dependency manifest & mandatory Agent Consent Protocol
├── AGENT_BRIDGE.md         # Protocol for connecting an AI agent to the IDE Bridge
├── setup.sh                # Zero-sudo isolated installer (.toolchain/ + .venv/)
├── Dockerfile              # Containerized Debian + oss-cad-suite + Python image
├── docker-compose.yml      # One-command container startup on port 8095
├── web_server.py           # Threaded Python HTTP server & REST API
├── eda_runner.py           # Dual-engine runner (Verilator, Icarus, Yosys/slang, Standalone)
├── vcd_parser.py           # IEEE 1364 VCD parser & Golden Diff comparator
├── bridge_cli.py           # CLI & lock-safe state manager for the Live IDE Bridge
├── curriculum_data.py      # Aggregates Parts I–V & Quick Reference Drawer tables
├── verify_all.py           # End-to-end 80-exercise verification & VCD baking suite
├── index.html              # Workbench UI shell (Intro, Study/Visualizers, Concept & RTL IDE)
├── style.css               # Blueprint Vellum (Light) & Silicon Wafer (Dark) themes
├── app.js                  # Frontend logic, Concept Checks, V1/V2/V3 visualizers & VCD viewer
└── modules/
    ├── concept_checks.py   # 16 Concept Checks (M1.0–M16.0 · 48 renowned-source questions)
    ├── part1_data.py       # Part I (M1–M4) theory, RS5 twins, videos & 16 exercises
    ├── part1_vcds.json     # Pre-baked real VCDs for Part I Standalone Mode
    ├── part2_data.py       # Part II (M5–M8) + part2_vcds.json
    ├── part3_data.py       # Part III (M9–M11) + part3_vcds.json
    ├── part4_data.py       # Part IV (M12–M13) + part4_vcds.json
    └── part5_data.py       # Part V (M14–M16 RS5 Capstones) + part5_vcds.json
```

---

## Troubleshooting

* **`Address already in use` on port `8095`:** Launch with `python3 web_server.py --port 8096` and open `http://127.0.0.1:8096`.
* **`python3-venv` missing on Ubuntu/Debian:** `./setup.sh` handles this automatically and falls back cleanly to system `python3` (the server uses Python stdlib only). Launch with `python3 web_server.py` — it still auto-discovers `./.toolchain/oss-cad-suite/bin/`.
* **Switching between Real EDA and Standalone Mode:** Click **Switch** inside the engine pill in the top bar at any time.
* **Resetting progress:** Delete `user_progress.json` (git-ignored) and reload the page.
