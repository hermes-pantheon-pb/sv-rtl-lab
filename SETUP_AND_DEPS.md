# 🛠️ SETUP_AND_DEPS.md — Isolated Toolchain, Dependencies & Agent Consent Protocol

> [!IMPORTANT]
> **MANDATORY PROTOCOL FOR ALL AI AGENTS & CODING ASSISTANTS**
>
> Before downloading, installing, or running `./setup.sh` or `docker compose up` for a user, you **MUST**:
> 1. Inspect whether `.toolchain/oss-cad-suite/bin/` (or system `verilator`, `iverilog`, `vvp`, `yosys`) is already available.
> 2. If not installed, **present the Dependency Manifest below** (tools, versions/sources, approximate disk size, and exact isolated install paths `.toolchain/` and `.venv/`) and **explicitly ask the user for approval** to choose one of the three modes:
>    * **(A) Isolated Local Toolchain (Recommended, Zero-`sudo`):** Run `./setup.sh` to install YosysHQ `oss-cad-suite` into `.toolchain/oss-cad-suite/` and Python into `.venv/`.
>    * **(B) Containerized Mode (Docker/Podman):** Run `docker compose up --build` (no host installs).
>    * **(C) Standalone Mode (Zero Installs):** Run `python3 web_server.py` immediately with zero external dependencies (uses built-in AST linter, behavioral evaluator, and pre-baked golden/buggy VCD waveforms).
> 3. **Never** modify global system packages (`apt`, global `pip`) unless the user explicitly requests it.

---

## 1. Dependency Manifest

| Component | Version / Source | Required By | Install Path (Isolated) | Disk Footprint | Purpose |
|---|---|---|---|---|---|
| **Python 3** | ≥ 3.10 (stdlib only required) | Standalone & Real EDA | System `python3` + `.venv/` | ~15 MB (`.venv`) | Threaded workbench HTTP server, VCD parser, Golden Diff engine, Standalone evaluator |
| **Verilator** | Bundled in YosysHQ `oss-cad-suite` (`2026-12-09`) | Real EDA Mode | `.toolchain/oss-cad-suite/` | Included in bundle | Strict SV-2017 static linting (`--lint-only -Wall`: `LATCH`, `WIDTHEXPAND`, `WIDTHTRUNC`, `UNUSEDSIGNAL`, `BLKSEQ`, `COMBDLY`), matching `gaph-pucrs/RS5` |
| **Icarus Verilog (`iverilog` + `vvp`)** | Bundled in YosysHQ `oss-cad-suite` (`2026-12-09`) | Real EDA Mode | `.toolchain/oss-cad-suite/` | Included in bundle | Event-driven 4-state (`0/1/X/Z`) simulation (`-g2012`), `#delay` testbenches, VCD waveform dumping, and event-scheduler race exposure |
| **Yosys** | Bundled in YosysHQ `oss-cad-suite` (`2026-12-09`) | Real EDA Mode | `.toolchain/oss-cad-suite/` | Included in bundle | Real RTL synthesis (`read_verilog -sv; proc; opt; stat`) reporting actual inferred flip-flops, muxes, gates, and unintended `$dlatch` cells |
| **YosysHQ `oss-cad-suite` Archive** | `oss-cad-suite-linux-x64-20261209.tgz` (or latest) | Real EDA Mode | `.toolchain/oss-cad-suite/` | ~705 MB download / ~2.3 GB extracted (tarball deleted after extract) | Self-contained, relocatable open-source EDA bundle (no `sudo` required) |
| **`g++` / `make` (Optional)** | System compiler | Optional Verilator C++ binary sim | System | N/A | Only needed if invoking `verilator --binary`; all lab Lint (`verilator --lint-only`), 4-State Sim (`iverilog`/`vvp`), and Synthesis (`yosys`) features run **without `g++`** |

### Why Both Verilator *and* Icarus Verilog *and* Yosys?
* **Verilator** is the real industry & RS5 simulator/linter: its `-Wall` static analysis catches width mismatches, blocking-in-`always_ff`, and unused/undriven signals with unmatched precision.
* **Icarus Verilog** is an event-driven **4-state (`0/1/X/Z`)** simulator: whereas Verilator optimizes to 2-state cycle-based semantics, `iverilog` authentically exposes uninitialized `X` propagation, `#delay` testbenches, and blocking/nonblocking event-scheduler race conditions.
* **Yosys** performs **actual RTL synthesis**: showing you the exact inferred hardware cells (`$dff`, `$adff`, `$dlatch`, `$mux`, `$add`) so you can prove your `always_comb` inferred zero latches.

---

## 2. Option A — Isolated Local Installation (Zero-`sudo`, Recommended)

```bash
cd sv-rtl-lab
./setup.sh            # Interactive prompt with dependency summary
# Or non-interactive after explicit user approval:
./setup.sh --yes
```

What `./setup.sh` does:
1. Creates a local Python virtual environment at `.venv/` (if `python3 -m venv` is available; falls back cleanly to system `python3` stdlib if `python3-venv` is absent).
2. Downloads the pinned YosysHQ `oss-cad-suite` release for Linux `x86_64` into `.toolchain/`, extracts it to `.toolchain/oss-cad-suite/`, removes the temporary archive, and runs smoke tests on `verilator --version`, `iverilog -V`, and `yosys -V`.
3. Prints the launch command (`python3 web_server.py` or `.venv/bin/python web_server.py`).

### Clean Uninstall
Delete the isolated folders—zero system state was modified:
```bash
rm -rf .toolchain .venv
```

---

## 3. Option B — Containerized Execution (Docker / Podman)

```bash
cd sv-rtl-lab
docker compose up --build
# Open http://localhost:8095
```

The `Dockerfile` builds the exact same Debian + `oss-cad-suite` + Python `.venv` environment with port `8095` exposed.

---

## 4. Option C — Standalone Mode (Zero Installs)

If you do not want to download `oss-cad-suite` or run Docker, launch the workbench immediately:
```bash
cd sv-rtl-lab
python3 web_server.py
# Open http://localhost:8095
```

The server automatically detects the missing EDA binaries and starts in **Standalone Mode**, providing:
* Pure-Python structural/AST SystemVerilog linter (catches inferred latches, width/sign traps, `|` vs `||`, `=` in `always_ff`, missing `default`, unsized literals).
* Deterministic behavioral grader for all lab exercises.
* Authentic pre-baked `.vcd` waveforms (both starter/buggy and golden traces) rendered in the interactive VCD Waveform Viewer with Golden Diff and the 5-Stage Hardware Debug Triage Drawer.
