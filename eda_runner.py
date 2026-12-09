#!/usr/bin/env python3
"""
Dual-Engine SystemVerilog RTL Runner (eda_runner.py)
Supports:
  1. Real EDA Mode: isolated Verilator (--lint-only -Wall), Icarus Verilog (iverilog/vvp 4-state + VCD),
     and Yosys (real RTL synthesis + $dlatch/FF/cell inspection).
  2. Standalone Mode: zero-dependency pure-Python structural/AST linter, behavioral evaluator,
     and pre-baked golden/buggy VCD waveforms + Golden Diff engine.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

from vcd_parser import compute_golden_diff, parse_vcd

LAB_DIR = os.path.dirname(os.path.abspath(__file__))
LOCAL_BIN = os.path.join(LAB_DIR, ".toolchain", "oss-cad-suite", "bin")


def _find_bin(name: str) -> Optional[str]:
    local = os.path.join(LOCAL_BIN, name)
    if os.path.isfile(local) and os.access(local, os.X_OK):
        return local
    return shutil.which(name)


def _tool_version(path: Optional[str], args: List[str]) -> Optional[str]:
    if not path:
        return None
    try:
        res = subprocess.run([path] + args, capture_output=True, text=True, timeout=5)
        out = (res.stdout or res.stderr or "").strip().splitlines()
        return out[0].strip() if out else "available"
    except Exception:
        return None


def detect_toolchain() -> Dict[str, Any]:
    verilator = _find_bin("verilator")
    iverilog = _find_bin("iverilog")
    vvp = _find_bin("vvp")
    yosys = _find_bin("yosys")

    tools = {
        "verilator": {"path": verilator, "available": bool(verilator), "version": _tool_version(verilator, ["--version"])},
        "iverilog": {"path": iverilog, "available": bool(iverilog), "version": _tool_version(iverilog, ["-V"])},
        "vvp": {"path": vvp, "available": bool(vvp), "version": _tool_version(vvp, ["-V"])},
        "yosys": {"path": yosys, "available": bool(yosys), "version": _tool_version(yosys, ["-V"])},
    }
    real_ready = bool(verilator and iverilog and vvp and yosys)
    isolated = bool(verilator and verilator.startswith(LOCAL_BIN))
    return {
        "realEdaAvailable": real_ready,
        "isolated": isolated,
        "defaultMode": "real" if real_ready else "standalone",
        "tools": tools,
    }


def _eda_env() -> Dict[str, str]:
    env = os.environ.copy()
    if os.path.isdir(LOCAL_BIN):
        suite_root = os.path.dirname(LOCAL_BIN)
        env["PATH"] = LOCAL_BIN + os.pathsep + env.get("PATH", "")
        env["VERILATOR_ROOT"] = os.path.join(suite_root, "share", "verilator")
    return env


# ---------------------------------------------------------------------------
# Verilator Lint Parsing
# ---------------------------------------------------------------------------

_VERILATOR_LINE_RE = re.compile(
    r"^%(Warning|Error)(?:-([A-Z0-9_]+))?:\s*([^:]+):(\d+)(?::(\d+))?:\s*(.+)$"
)

_LINT_GUIDANCE = {
    "WIDTHEXPAND": "Left-hand and right-hand bit widths differ; SystemVerilog silently zero-extends the narrower side. Match bit widths explicitly (e.g., {1'b0, a} or sized literal).",
    "WIDTHTRUNC": "Assigning a wider expression to a narrower target silently drops the upper MSBs. Slice explicitly or widen the target.",
    "LATCH": "A combinational signal is not assigned on every control path, inferring a level-sensitive latch. Assign a safe default at the top of always_comb and include a default: case.",
    "UNUSEDSIGNAL": "A declared signal or port bit is never read. Check for typos or unfinished logic.",
    "UNDRIVEN": "A signal is read without ever being driven — in 4-state simulation this stays X.",
    "BLKSEQ": "Blocking assignment (=) used inside always_ff. Follow Cummings' Rule #1: always use nonblocking (<=) in sequential blocks.",
    "COMBDLY": "Nonblocking assignment (<=) used inside always_comb. Follow Cummings' Rule #3: always use blocking (=) in combinational blocks.",
    "CASEINCOMPLETE": "Not all case combinations are covered. Add a default: branch to prevent unintended latches.",
    "CASEOVERLAP": "Multiple case items overlap inside a unique case.",
    "IMPLICIT": "Undeclared identifier implicitly created as a 1-bit wire — a notorious Verilog typo trap.",
    "SIGNED": "Mixing signed and unsigned operands forces unsigned arithmetic unless all operands are explicitly signed.",
}


def run_verilator_lint(dut_code: str, top_module: str, extra_files: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    verilator = _find_bin("verilator")
    if not verilator:
        return {"ok": False, "available": False, "issues": [], "raw": "verilator not installed"}

    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="svlab_lint_") as td:
        files: List[str] = []
        if extra_files:
            for fname, content in extra_files.items():
                p = os.path.join(td, fname)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(content)
                files.append(p)
        dut_path = os.path.join(td, "dut.sv")
        with open(dut_path, "w", encoding="utf-8") as f:
            f.write(dut_code)
        files.append(dut_path)

        cmd = [
            verilator,
            "--lint-only",
            "-Wall",
            "-Wno-DECLFILENAME",
            "-Wno-EOFNEWLINE",
            "--timing",
            "--top-module",
            top_module,
        ] + files
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=15, env=_eda_env())
        except subprocess.TimeoutExpired:
            return {"ok": False, "available": True, "issues": [{"severity": "Error", "code": "TIMEOUT", "line": 0, "message": "Verilator lint timed out"}], "raw": "Timeout"}

        raw = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        issues: List[Dict[str, Any]] = []
        for line in raw.splitlines():
            m = _VERILATOR_LINE_RE.match(line.strip())
            if m:
                sev, code, fname, lno, col, msg = m.groups()
                code = code or "SYNTAX"
                issues.append({
                    "severity": sev,
                    "code": code,
                    "file": os.path.basename(fname),
                    "line": int(lno),
                    "col": int(col) if col else 0,
                    "message": msg.strip(),
                    "guidance": _LINT_GUIDANCE.get(code, ""),
                })
        # If non-zero exit with unparsed error, add fallback message
        if proc.returncode != 0 and not issues:
            issues.append({
                "severity": "Error",
                "code": "ELAB",
                "file": "dut.sv",
                "line": 0,
                "col": 0,
                "message": raw[:400] or "Verilator lint failed",
                "guidance": "Fix syntax or elaboration errors before simulating.",
            })

        errors = [x for x in issues if x["severity"] == "Error"]
        warnings = [x for x in issues if x["severity"] == "Warning"]
        return {
            "ok": proc.returncode == 0 and len(issues) == 0,
            "elaborated": len(errors) == 0,
            "available": True,
            "tool": "verilator --lint-only -Wall",
            "elapsedMs": int((time.time() - t0) * 1000),
            "errorCount": len(errors),
            "warningCount": len(warnings),
            "issues": issues,
            "raw": raw or "Clean: 0 errors, 0 warnings.",
        }


# ---------------------------------------------------------------------------
# Icarus Verilog 4-State Simulation + VCD Parsing
# ---------------------------------------------------------------------------

def run_iverilog_sim(
    dut_code: str,
    tb_code: str,
    extra_files: Optional[Dict[str, str]] = None,
    preferred_signals: Optional[List[str]] = None,
    data_files: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    iverilog = _find_bin("iverilog")
    vvp = _find_bin("vvp")
    if not iverilog or not vvp:
        return {"ok": False, "available": False, "stdout": "", "stderr": "iverilog/vvp not installed", "waveform": None}

    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="svlab_sim_") as td:
        files: List[str] = []
        if data_files:
            for fname, content in data_files.items():
                p = os.path.join(td, fname)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(content)
        if extra_files:
            for fname, content in extra_files.items():
                p = os.path.join(td, fname)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(content)
                files.append(p)
        dut_path = os.path.join(td, "dut.sv")
        tb_path = os.path.join(td, "tb.sv")
        out_vvp = os.path.join(td, "sim.vvp")
        with open(dut_path, "w", encoding="utf-8") as f:
            f.write(dut_code)
        with open(tb_path, "w", encoding="utf-8") as f:
            f.write(tb_code)
        files.extend([dut_path, tb_path])

        comp = subprocess.run(
            [iverilog, "-g2012", "-Wall", "-o", out_vvp] + files,
            capture_output=True,
            text=True,
            timeout=15,
            cwd=td,
            env=_eda_env(),
        )
        comp_log = ((comp.stdout or "") + "\n" + (comp.stderr or "")).strip()
        if comp.returncode != 0:
            return {
                "ok": False,
                "compiled": False,
                "available": True,
                "tool": "iverilog -g2012 + vvp",
                "elapsedMs": int((time.time() - t0) * 1000),
                "compileLog": comp_log,
                "stdout": "",
                "stderr": comp_log,
                "waveform": None,
                "rawVcd": "",
                "failures": [{"time": 0, "message": "Compilation failed in iverilog"}],
            }

        try:
            sim = subprocess.run(
                [vvp, out_vvp],
                capture_output=True,
                text=True,
                timeout=10,
                cwd=td,
                env=_eda_env(),
            )
        except subprocess.TimeoutExpired:
            return {
                "ok": False,
                "compiled": True,
                "available": True,
                "tool": "iverilog -g2012 + vvp",
                "elapsedMs": int((time.time() - t0) * 1000),
                "compileLog": comp_log,
                "stdout": "",
                "stderr": "Simulation timed out (possible infinite loop or missing $finish).",
                "waveform": None,
                "rawVcd": "",
                "failures": [{"time": 0, "message": "Simulation timeout (missing $finish?)"}],
            }

        stdout = (sim.stdout or "").strip()
        stderr = (sim.stderr or "").strip()

        # Find any generated VCD file (prefer wave.vcd)
        raw_vcd = ""
        vcd_candidates = [os.path.join(td, "wave.vcd")] + [
            os.path.join(td, f) for f in os.listdir(td) if f.endswith(".vcd")
        ]
        for vp in vcd_candidates:
            if os.path.isfile(vp):
                with open(vp, "r", encoding="utf-8", errors="ignore") as f:
                    raw_vcd = f.read()
                break

        waveform = parse_vcd(raw_vcd, preferred_signals=preferred_signals) if raw_vcd else None

        # Parse FAIL / ERROR lines from stdout/stderr
        failures: List[Dict[str, Any]] = []
        pass_markers = 0
        for line in (stdout + "\n" + stderr).splitlines():
            u = line.upper()
            if "PASS" in u and "ALL_TESTS_PASSED" in u:
                pass_markers += 1
            if "FAIL" in u or "ERROR" in u or "ASSERTION" in u:
                tm = re.search(r"t\s*=\s*(\d+)", line, re.IGNORECASE)
                t_val = int(tm.group(1)) if tm else None
                failures.append({"time": t_val, "message": line.strip()})

        sim_passed = sim.returncode == 0 and len(failures) == 0 and ("ALL_TESTS_PASSED" in stdout or "PASS" in stdout.upper())
        return {
            "ok": sim_passed,
            "compiled": True,
            "available": True,
            "tool": "iverilog -g2012 + vvp",
            "elapsedMs": int((time.time() - t0) * 1000),
            "compileLog": comp_log,
            "stdout": stdout,
            "stderr": stderr,
            "waveform": waveform,
            "rawVcd": raw_vcd,
            "failures": failures,
            "firstFailTime": next((f["time"] for f in failures if f["time"] is not None), None),
        }


# ---------------------------------------------------------------------------
# Yosys Real RTL Synthesis & Latch/Cell Inspection
# ---------------------------------------------------------------------------

def run_yosys_synth(
    dut_code: str,
    top_module: str,
    extra_files: Optional[Dict[str, str]] = None,
    data_files: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    yosys = _find_bin("yosys")
    if not yosys:
        return {"ok": False, "available": False, "cells": {}, "latches": 0, "ffs": 0, "raw": "yosys not installed"}

    t0 = time.time()
    with tempfile.TemporaryDirectory(prefix="svlab_synth_") as td:
        if data_files:
            for fname, content in data_files.items():
                p = os.path.join(td, fname)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(content)
        sv_paths: List[str] = []
        read_cmds: List[str] = []
        if extra_files:
            for fname, content in extra_files.items():
                p = os.path.join(td, fname)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(content)
                sv_paths.append(p)
                read_cmds.append(f"read_verilog -sv {p}")
        dut_path = os.path.join(td, "dut.sv")
        with open(dut_path, "w", encoding="utf-8") as f:
            f.write(dut_code)
        sv_paths.append(dut_path)
        read_cmds.append(f"read_verilog -sv {dut_path}")

        all_src = dut_code + "\n" + "\n".join((extra_files or {}).values())
        needs_slang = bool(re.search(r"\b(package|import\s+\w+::|typedef\s+struct|interface\s+\w+)\b", all_src))

        if needs_slang:
            script = f"read_slang --top {top_module} {' '.join(sv_paths)}; proc; opt; stat"
            tool_label = "yosys + slang (read_slang; proc; opt; stat)"
        else:
            script = "; ".join(read_cmds + [
                f"hierarchy -check -top {top_module}",
                "proc",
                "opt",
                "stat",
            ])
            tool_label = "yosys (read_verilog -sv; proc; opt; stat)"
        try:
            proc = subprocess.run(
                [yosys, "-p", script],
                capture_output=True,
                text=True,
                timeout=20,
                cwd=td,
                env=_eda_env(),
            )
            # If read_verilog -sv failed on a non-latch SV-2017 construct, retry with read_slang
            if proc.returncode != 0 and not needs_slang and "Latch inferred" not in ((proc.stdout or "") + (proc.stderr or "")):
                slang_script = f"read_slang --top {top_module} {' '.join(sv_paths)}; proc; opt; stat"
                proc2 = subprocess.run(
                    [yosys, "-p", slang_script],
                    capture_output=True,
                    text=True,
                    timeout=20,
                    cwd=td,
                    env=_eda_env(),
                )
                if proc2.returncode == 0:
                    proc = proc2
                    tool_label = "yosys + slang (read_slang; proc; opt; stat)"
        except subprocess.TimeoutExpired:
            return {"ok": False, "available": True, "cells": {}, "latches": 0, "ffs": 0, "raw": "Yosys synthesis timed out"}

        raw = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip()
        if proc.returncode != 0:
            err_lines = [l for l in raw.splitlines() if "ERROR" in l.upper()]
            latch_sigs = re.findall(r"Latch inferred for signal\s+`[^']*\.\\?([A-Za-z_]\w*)'", raw)
            inferred_latches = len(set(latch_sigs)) if latch_sigs else (1 if "Latch inferred" in raw else 0)
            return {
                "ok": False,
                "synthesized": False,
                "available": True,
                "tool": tool_label,
                "elapsedMs": int((time.time() - t0) * 1000),
                "cells": {"$dlatch (rejected in always_comb)": inferred_latches} if inferred_latches else {},
                "totalCells": inferred_latches,
                "latches": inferred_latches,
                "latchSignals": sorted(set(latch_sigs)),
                "ffs": 0,
                "combCells": 0,
                "warnings": err_lines,
                "raw": "\n".join(err_lines) or raw[-1000:],
            }

        # Parse the final stat block
        cells: Dict[str, int] = {}
        in_stat = False
        for line in raw.splitlines():
            if "Printing statistics." in line:
                in_stat = True
                cells = {}
                continue
            if in_stat:
                # Lines like "   $mux                           4" or "   12 $mux"
                m1 = re.match(r"^\s+(\$\w+)\s+(\d+)\s*$", line)
                m2 = re.match(r"^\s+(\d+)\s+(\$\w+)\s*$", line)
                if m1:
                    cells[m1.group(1)] = int(m1.group(2))
                elif m2:
                    cells[m2.group(2)] = int(m2.group(1))
                elif "End of script." in line:
                    in_stat = False

        latches = sum(cnt for cname, cnt in cells.items() if "latch" in cname.lower() or "dlatch" in cname.lower())
        ffs = sum(cnt for cname, cnt in cells.items() if "dff" in cname.lower() and "latch" not in cname.lower())
        total_cells = sum(cells.values())
        comb_cells = total_cells - latches - ffs

        # Extract compact stat excerpt
        stat_idx = raw.rfind("Printing statistics.")
        stat_excerpt = raw[stat_idx:].strip() if stat_idx != -1 else raw[-800:]

        return {
            "ok": latches == 0,
            "synthesized": True,
            "available": True,
            "tool": tool_label,
            "elapsedMs": int((time.time() - t0) * 1000),
            "cells": cells,
            "totalCells": total_cells,
            "latches": latches,
            "ffs": ffs,
            "combCells": comb_cells,
            "raw": stat_excerpt,
        }


# ---------------------------------------------------------------------------
# Standalone Pure-Python Structural / AST Linter & Grader (Zero Dependencies)
# ---------------------------------------------------------------------------

def _strip_sv_comments(code: str) -> str:
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.DOTALL)
    code = re.sub(r"//[^\n]*", "", code)
    return code


def run_standalone_lint(dut_code: str, top_module: str) -> Dict[str, Any]:
    """Zero-dependency SystemVerilog structural/AST linter for Standalone Mode."""
    issues: List[Dict[str, Any]] = []
    clean = _strip_sv_comments(dut_code)
    lines = dut_code.splitlines()

    if not re.search(rf"\bmodule\s+{re.escape(top_module)}\b", clean):
        issues.append({
            "severity": "Error",
            "code": "TOPMODULE",
            "file": "dut.sv",
            "line": 1,
            "col": 1,
            "message": f"Expected module `{top_module}` declaration not found.",
            "guidance": f"Ensure your module header declares `module {top_module} (...)`.",
        })

    if clean.count("module ") > clean.count("endmodule") and not re.search(r"\bendmodule\b", clean):
        issues.append({
            "severity": "Error",
            "code": "SYNTAX",
            "file": "dut.sv",
            "line": len(lines),
            "col": 1,
            "message": "Missing `endmodule`.",
            "guidance": "Every `module` must be closed with `endmodule`.",
        })

    # Detect non-synthesizable delays or initial blocks in DUT
    for idx, line in enumerate(lines, 1):
        nc = re.sub(r"//.*", "", line)
        if re.search(r"#\d+", nc):
            issues.append({
                "severity": "Warning",
                "code": "DELAY_IN_RTL",
                "file": "dut.sv",
                "line": idx,
                "col": 1,
                "message": "Time delay `#N` found in synthesizable RTL.",
                "guidance": "Delays are ignored by synthesis tools; use them only in testbenches.",
            })
        # Blocking in always_ff check (basic window)
        if re.search(r"\bcase\s*\(", nc) and "unique" not in nc and "priority" not in nc:
            pass

    # Extract each always_comb block with balanced begin/end tracking
    inferred_latch_hint = False
    for m_comb in re.finditer(r"\balways_comb\s+begin\b", clean):
        start_pos = m_comb.end()
        depth = 1
        pos = start_pos
        for tok in re.finditer(r"\b(begin|end)\b", clean[start_pos:]):
            if tok.group(1) == "begin":
                depth += 1
            else:
                depth -= 1
                if depth == 0:
                    pos = start_pos + tok.start()
                    break
        body = clean[start_pos:pos]
        line_no = clean[:m_comb.start()].count("\n") + 1

        body_no_cond = re.sub(r"\b(for|if|else\s+if|while)\s*\([^)]*\)", "", body)
        if re.search(r"<=", body_no_cond):
            issues.append({
                "severity": "Warning",
                "code": "COMBDLY",
                "file": "dut.sv",
                "line": line_no,
                "col": 1,
                "message": "Nonblocking assignment (`<=`) used inside `always_comb`.",
                "guidance": _LINT_GUIDANCE["COMBDLY"],
            })
        if re.search(r"\bcase[zx]?\s*\(", body) and not re.search(r"\bdefault\s*:", body):
            inferred_latch_hint = True
            issues.append({
                "severity": "Warning",
                "code": "LATCH",
                "file": "dut.sv",
                "line": line_no,
                "col": 1,
                "message": "Possible inferred latch: `case` inside `always_comb` has no `default:` branch.",
                "guidance": _LINT_GUIDANCE["LATCH"],
            })
        # Check top-level `if (...) begin ... end` inside always_comb with no trailing `else`
        lhs_re = r"(?<![.\w])([a-zA-Z_]\w*)(?:\.[a-zA-Z_]\w*|\[[^\]]*\])*\s*(?<![=!<>])=(?![=])"
        first_if = re.search(r"\bif\s*\([^)]*\)\s*begin\b", body)
        if first_if:
            pre_if = re.sub(r"\bfor\s*\([^)]*\)", "", body[:first_if.start()])
            pre_lhs = set(re.findall(lhs_re, pre_if))
            # Find matching `end` of this outer `if`
            sub_start = first_if.end()
            d2 = 1
            sub_end = len(body)
            for tok in re.finditer(r"\b(begin|end)\b", body[sub_start:]):
                if tok.group(1) == "begin":
                    d2 += 1
                else:
                    d2 -= 1
                    if d2 == 0:
                        sub_end = sub_start + tok.end()
                        break
            after_outer_if = body[sub_end:].lstrip()
            has_outer_else = bool(re.match(r"\belse\b", after_outer_if))
            if not has_outer_else:
                inner_body = re.sub(r"\bfor\s*\([^)]*\)", "", body[sub_start:sub_end])
                inner_lhs = set(re.findall(lhs_re, inner_body))
                missing = [s for s in inner_lhs if s not in pre_lhs]
                if missing:
                    inferred_latch_hint = True
                    issues.append({
                        "severity": "Warning",
                        "code": "LATCH",
                        "file": "dut.sv",
                        "line": line_no,
                        "col": 1,
                        "message": f"Inferred latch on `{', '.join(sorted(missing))}`: outer `if` has no `else` and no top-of-block default assignment.",
                        "guidance": _LINT_GUIDANCE["LATCH"],
                    })

    # Check always_ff blocks for blocking assignments (ignoring for-loop initializers `for (int i = 0; ...)`)
    for m_ff in re.finditer(r"\balways_ff\b[^{;]*?\bbegin\b", clean):
        start_pos = m_ff.end()
        depth = 1
        pos = start_pos
        for tok in re.finditer(r"\b(begin|end)\b", clean[start_pos:]):
            if tok.group(1) == "begin":
                depth += 1
            else:
                depth -= 1
                if depth == 0:
                    pos = start_pos + tok.start()
                    break
        body = re.sub(r"\bfor\s*\([^)]*\)", "", clean[start_pos:pos])
        if re.search(r"(?<![=!<>])=(?![=])", body):
            issues.append({
                "severity": "Warning",
                "code": "BLKSEQ",
                "file": "dut.sv",
                "line": clean[:m_ff.start()].count("\n") + 1,
                "col": 1,
                "message": "Blocking assignment (`=`) detected inside `always_ff`.",
                "guidance": _LINT_GUIDANCE["BLKSEQ"],
            })

    errors = [x for x in issues if x["severity"] == "Error"]
    warnings = [x for x in issues if x["severity"] == "Warning"]
    return {
        "ok": len(issues) == 0,
        "elaborated": len(errors) == 0,
        "available": True,
        "tool": "Standalone Structural SV Linter (Zero-Dep)",
        "elapsedMs": 1,
        "errorCount": len(errors),
        "warningCount": len(warnings),
        "issues": issues,
        "inferredLatchHint": inferred_latch_hint,
        "raw": "Clean (Standalone AST check): 0 errors, 0 warnings." if not issues else "\n".join(
            f"%{x['severity']}-{x['code']}: dut.sv:{x['line']}: {x['message']}" for x in issues
        ),
    }


def run_standalone_synth(dut_code: str, lint_res: Dict[str, Any]) -> Dict[str, Any]:
    clean = _strip_sv_comments(dut_code)
    latches = 1 if lint_res.get("inferredLatchHint") else 0
    ffs = len(re.findall(r"\balways_ff\b", clean))
    muxes = len(re.findall(r"\?|case[zx]?\b|\bif\s*\(", clean))
    ops = len(re.findall(r"[+\-*&|^~]|<<|>>|>>>", clean))
    cells: Dict[str, int] = {}
    if latches:
        cells["$dlatch (estimated)"] = latches
    if ffs:
        cells["$dff (estimated)"] = ffs
    if muxes:
        cells["$mux (estimated)"] = muxes
    if ops:
        cells["$comb_ops (estimated)"] = ops
    total = sum(cells.values())
    return {
        "ok": latches == 0 and lint_res.get("elaborated", False),
        "synthesized": lint_res.get("elaborated", False),
        "available": True,
        "tool": "Standalone Structural Estimator (Install oss-cad-suite for exact Yosys netlist)",
        "elapsedMs": 1,
        "cells": cells,
        "totalCells": total,
        "latches": latches,
        "ffs": ffs,
        "combCells": total - latches - ffs,
        "raw": (
            "Standalone structural check: "
            + ("WARNING: Inferred latch detected in always_comb!" if latches else "0 unintended latches detected.")
        ),
    }


def _evaluate_standalone_checks(exercise: Dict[str, Any], code_to_check: str) -> Tuple[bool, List[str], List[str]]:
    """
    Evaluate deterministic standalone checks defined on each exercise:
    - requiredPatterns: list of (regex, description) that MUST match (comment-stripped)
    - forbiddenPatterns: list of (regex, description) that MUST NOT match (comment-stripped)
    """
    clean = _strip_sv_comments(code_to_check)
    passed_msgs: List[str] = []
    failed_msgs: List[str] = []

    checks = exercise.get("standaloneChecks") or {}
    for item in checks.get("forbidden", []):
        pat, desc = item["pattern"], item["message"]
        if re.search(pat, clean, flags=re.DOTALL):
            failed_msgs.append(f"FAIL [Standalone]: {desc}")
        else:
            passed_msgs.append(f"OK: Avoided bug — {desc}")

    for item in checks.get("required", []):
        pat, desc = item["pattern"], item["message"]
        if re.search(pat, clean, flags=re.DOTALL):
            passed_msgs.append(f"OK: {desc}")
        else:
            failed_msgs.append(f"FAIL [Standalone]: Missing required logic — {desc}")

    return len(failed_msgs) == 0, passed_msgs, failed_msgs


# ---------------------------------------------------------------------------
# Unified 5-Stage Triage Runner (Both Real EDA & Standalone)
# ---------------------------------------------------------------------------

def run_exercise_action(
    exercise: Dict[str, Any],
    action: str,
    dut_code: str,
    tb_code: Optional[str] = None,
    requested_mode: str = "auto",
) -> Dict[str, Any]:
    """
    Execute lint / sim / synth / grade on an exercise in either Real EDA Mode or Standalone Mode.
    Returns a unified response containing all 5 Hardware Debug Triage stages.
    """
    tc = detect_toolchain()
    if requested_mode == "real" and not tc["realEdaAvailable"]:
        mode = "standalone"
        fallback_note = "Real EDA tools not installed locally — automatically fell back to Standalone Mode. Run `./setup.sh` to enable Verilator, Icarus Verilog & Yosys."
    elif requested_mode == "standalone":
        mode = "standalone"
        fallback_note = ""
    else:
        mode = "real" if tc["realEdaAvailable"] else "standalone"
        fallback_note = ""

    top_module = exercise.get("topModule", "dut")
    edit_target = exercise.get("editTarget", "dut")  # "dut" or "tb" or "both"
    extra_files = exercise.get("extraFiles") or {}
    data_files = exercise.get("dataFiles") or {}
    preferred_signals = exercise.get("waveformSignals") or []
    compare_signals = exercise.get("compareSignals") or []

    # Determine effective DUT & TB code
    effective_dut = dut_code if edit_target in ("dut", "both") else exercise.get("dutCode", dut_code)
    if action == "grade":
        # Grading always uses the official grading TB for DUT exercises, or student TB for TB exercises
        if edit_target == "tb":
            effective_tb = tb_code if tb_code is not None else exercise.get("starterTb", "")
            effective_dut = exercise.get("solutionDut", effective_dut)
        else:
            effective_tb = exercise.get("gradeTb") or exercise.get("starterTb", "")
    else:
        if tb_code is not None and tb_code.strip():
            effective_tb = tb_code
        else:
            effective_tb = exercise.get("gradeTb") or exercise.get("starterTb", "")

    golden_vcd_raw = exercise.get("goldenVcd", "")
    golden_wave = parse_vcd(golden_vcd_raw, preferred_signals=preferred_signals) if golden_vcd_raw else None

    lint_res: Optional[Dict[str, Any]] = None
    sim_res: Optional[Dict[str, Any]] = None
    synth_res: Optional[Dict[str, Any]] = None
    diff_res: Dict[str, Any] = {"hasDiff": False, "firstFailTime": None, "mismatches": {}, "summary": []}

    if mode == "real":
        # Stage 1: Verilator Lint
        if action in ("lint", "grade", "sim", "synth"):
            lint_target = effective_dut
            lint_res = run_verilator_lint(lint_target, top_module, extra_files=extra_files)

        # Stage 2, 3, 4: Icarus 4-state Sim + VCD + Golden Diff
        if action in ("sim", "grade"):
            # For TB-authoring exercises in grade mode, run student TB against BOTH good DUT and buggy DUT!
            if edit_target == "tb" and action == "grade" and exercise.get("buggyDut"):
                sim_good = run_iverilog_sim(exercise["solutionDut"], effective_tb, extra_files=extra_files, preferred_signals=preferred_signals, data_files=data_files)
                sim_bug = run_iverilog_sim(exercise["buggyDut"], effective_tb, extra_files=extra_files, preferred_signals=preferred_signals, data_files=data_files)
                caught_bug = bool(sim_bug.get("compiled") and (len(sim_bug.get("failures", [])) > 0 or not sim_bug.get("ok")))
                # Also require $dumpvars / VCD and assertions or FAIL checks
                has_vcd = bool(sim_good.get("waveform") and len(sim_good["waveform"].get("signals", [])) > 0)
                has_good_pass = bool(sim_good.get("compiled") and len(sim_good.get("failures", [])) == 0)
                sim_res = sim_good.copy()
                notes = []
                if not has_good_pass:
                    notes.append("FAIL: Your testbench reported errors on the GOLDEN (bug-free) DUT.")
                else:
                    notes.append("PASS [1/3]: Testbench passed cleanly on the golden DUT.")
                if not caught_bug:
                    notes.append("FAIL: Your testbench FAILED to catch the injected bug in the faulty DUT! Add stronger assertions / corner-case stimulus.")
                else:
                    notes.append("PASS [2/3]: Testbench successfully caught the injected bug in the faulty DUT!")
                if not has_vcd:
                    notes.append("FAIL: No VCD waveform generated. Include `$dumpfile(\"wave.vcd\"); $dumpvars(0, ...);`.")
                else:
                    notes.append("PASS [3/3]: VCD waveform captured for interactive inspection.")
                sim_res["stdout"] = (sim_res.get("stdout", "") + "\n\n--- Mutation-Testing Grader ---\n" + "\n".join(notes)).strip()
                sim_res["ok"] = has_good_pass and caught_bug and has_vcd
                if not sim_res["ok"]:
                    sim_res["failures"] = sim_res.get("failures", []) + [
                        {"time": None, "message": n} for n in notes if n.startswith("FAIL")
                    ]
            else:
                sim_res = run_iverilog_sim(effective_dut, effective_tb, extra_files=extra_files, preferred_signals=preferred_signals, data_files=data_files)

            if sim_res and sim_res.get("waveform") and golden_wave and edit_target != "tb":
                diff_res = compute_golden_diff(sim_res["waveform"], golden_wave, compare_signals=compare_signals)

        # Stage 5: Yosys Synthesis
        if action in ("synth", "grade"):
            synth_res = run_yosys_synth(effective_dut, top_module, extra_files=extra_files, data_files=data_files)
    else:
        # Standalone Mode (Zero Dependencies)
        lint_res = run_standalone_lint(effective_dut, top_module)
        synth_res = run_standalone_synth(effective_dut, lint_res)

        target_code = effective_tb if edit_target == "tb" else effective_dut
        sa_ok, sa_pass, sa_fail = _evaluate_standalone_checks(exercise, target_code)

        # Choose authentic pre-baked VCD: golden if passing, starter/buggy if failing
        chosen_vcd_raw = golden_vcd_raw if (sa_ok and lint_res["ok"]) else (exercise.get("starterVcd") or golden_vcd_raw)
        actual_wave = parse_vcd(chosen_vcd_raw, preferred_signals=preferred_signals) if chosen_vcd_raw else None
        if actual_wave and golden_wave and edit_target != "tb":
            diff_res = compute_golden_diff(actual_wave, golden_wave, compare_signals=compare_signals)

        sim_lines = ["[Standalone Mode — Deterministic Behavioral & Waveform Verification]"] + sa_pass + sa_fail
        if sa_ok and lint_res["ok"]:
            sim_lines.append("ALL_TESTS_PASSED (Standalone Mode)")
        sim_res = {
            "ok": sa_ok and lint_res["elaborated"],
            "compiled": lint_res["elaborated"],
            "available": True,
            "tool": "Standalone Evaluator + Pre-Baked Real VCDs",
            "elapsedMs": 2,
            "compileLog": "",
            "stdout": "\n".join(sim_lines),
            "stderr": "",
            "waveform": actual_wave,
            "rawVcd": chosen_vcd_raw,
            "failures": [{"time": diff_res.get("firstFailTime"), "message": m} for m in sa_fail],
            "firstFailTime": diff_res.get("firstFailTime"),
        }

    # Assemble 5-Stage Hardware Debug Triage Summary
    x_sigs = (sim_res.get("waveform") or {}).get("xSignals", []) if sim_res else []
    z_sigs = (sim_res.get("waveform") or {}).get("zSignals", []) if sim_res else []

    require_lint_clean = exercise.get("requireLintClean", True)
    require_zero_latches = exercise.get("requireZeroLatches", True)

    stage1_ok = bool(lint_res and (lint_res["ok"] if require_lint_clean else lint_res.get("elaborated")))
    stage2_ok = bool(sim_res and sim_res.get("ok"))
    stage3_ok = bool(sim_res and sim_res.get("waveform") and not diff_res.get("hasDiff"))
    stage4_ok = bool(sim_res and sim_res.get("ok") and not (exercise.get("forbidOutputX", True) and any(s in x_sigs for s in compare_signals)))
    stage5_ok = bool(synth_res and synth_res.get("synthesized") and (synth_res.get("latches", 0) == 0 if require_zero_latches else True))

    stages = [
        {
            "stage": 1,
            "name": "Static Lint & Elaboration",
            "status": "pass" if stage1_ok else ("pending" if lint_res is None else "fail"),
            "summary": (
                "0 errors, 0 warnings" if (lint_res and lint_res["ok"])
                else (f"{lint_res['errorCount']} error(s), {lint_res['warningCount']} warning(s)" if lint_res else "Not run yet")
            ),
        },
        {
            "stage": 2,
            "name": "Directed Test & t_fail",
            "status": "pass" if stage2_ok else ("pending" if sim_res is None else "fail"),
            "summary": (
                "All assertions passed" if stage2_ok
                else (
                    f"{len(sim_res['failures'])} failure(s)" + (f" (first at t={sim_res['firstFailTime']})" if sim_res.get("firstFailTime") is not None else "")
                    if sim_res else "Not run yet"
                )
            ),
        },
        {
            "stage": 3,
            "name": "Waveform & Golden Diff",
            "status": "pass" if stage3_ok else ("pending" if sim_res is None else ("fail" if diff_res.get("hasDiff") else "pass")),
            "summary": (
                "0 waveform mismatches vs. golden" if (sim_res and not diff_res.get("hasDiff"))
                else (f"Diverged at t={diff_res['firstFailTime']} on {', '.join(m['signal'] for m in diff_res['summary'][:3])}" if diff_res.get("hasDiff") else "Not run yet")
            ),
        },
        {
            "stage": 4,
            "name": "4-State (X/Z) & Timing Audit",
            "status": "pass" if stage4_ok else ("pending" if sim_res is None else "warn"),
            "summary": (
                f"X detected on: {', '.join(x_sigs[:4])}" if x_sigs
                else ("Clean 0/1 transitions (no X/Z contention)" if sim_res else "Not run yet")
            ),
        },
        {
            "stage": 5,
            "name": "Synthesis & Latch Sign-Off",
            "status": "pass" if stage5_ok else ("pending" if synth_res is None else "fail"),
            "summary": (
                f"{synth_res['totalCells']} cells, {synth_res['ffs']} FFs, {synth_res['latches']} latches"
                if (synth_res and synth_res.get("synthesized"))
                else (
                    f"REJECTED: {synth_res['latches']} inferred latch(es) in always_comb!"
                    if (synth_res and synth_res.get("latches", 0) > 0)
                    else ("Synthesis failed" if synth_res else "Not run yet")
                )
            ),
        },
    ]

    overall_pass = False
    if action == "grade":
        overall_pass = stage1_ok and stage2_ok and stage5_ok and (not diff_res.get("hasDiff") or edit_target == "tb")
    elif action == "lint":
        overall_pass = stage1_ok
    elif action == "sim":
        overall_pass = stage2_ok
    elif action == "synth":
        overall_pass = stage5_ok

    return {
        "action": action,
        "mode": mode,
        "fallbackNote": fallback_note,
        "passed": overall_pass,
        "exerciseId": exercise.get("id"),
        "stages": stages,
        "lint": lint_res,
        "sim": sim_res,
        "synth": synth_res,
        "diff": diff_res,
        "goldenWaveform": golden_wave,
    }


# ---------------------------------------------------------------------------
# Concept Visualizer V2: Bit-Width & Signedness Evaluator (M3)
# ---------------------------------------------------------------------------

def _to_signed(val: int, width: int) -> int:
    mask = (1 << width) - 1
    v = val & mask
    if v & (1 << (width - 1)):
        return v - (1 << width)
    return v


def _fmt_bits(val: int, width: int) -> str:
    mask = (1 << width) - 1
    return format(val & mask, f"0{width}b")


def evaluate_bitwidth_expr(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Evaluate an IEEE 1800 SystemVerilog binary expression showing exact:
    - Self-determined vs. context-determined evaluation width
    - Signedness rule (signed ONLY if ALL operands are signed)
    - Operand bit-extension before operation
    - Final assignment truncation/extension to target LHS width
    """
    a_w = max(1, min(32, int(payload.get("aWidth", 8))))
    b_w = max(1, min(32, int(payload.get("bWidth", 8))))
    lhs_w = max(1, min(32, int(payload.get("lhsWidth", 8))))
    a_signed = bool(payload.get("aSigned", False))
    b_signed = bool(payload.get("bSigned", False))
    op = str(payload.get("op", "+"))

    def parse_int(raw: Any) -> int:
        s = str(raw).strip().lower()
        if s.startswith("0x"):
            return int(s, 16)
        if s.startswith("0b"):
            return int(s, 2)
        return int(s, 0)

    a_raw = parse_int(payload.get("aVal", 200))
    b_raw = parse_int(payload.get("bVal", 100))

    a_mask = (1 << a_w) - 1
    b_mask = (1 << b_w) - 1
    a_u = a_raw & a_mask
    b_u = b_raw & b_mask
    a_s = _to_signed(a_u, a_w)
    b_s = _to_signed(b_u, b_w)

    # IEEE 1800 Table 11-21 width & signedness rules
    is_comparison = op in ("<", ">", "<=", ">=", "==", "!=")
    is_shift = op in (">>", ">>>", "<<")
    is_concat = op == "{a,b}"

    if is_concat:
        eval_w = a_w + b_w
        expr_signed = False
        rule_name = "Self-Determined Concatenation"
        rule_detail = "Concatenation `{a, b}` is ALWAYS unsigned and self-determined with width `width(a) + width(b)`."
        eval_raw = (a_u << b_w) | b_u
        a_ext = a_u
        b_ext = b_u
    elif is_comparison:
        eval_w = max(a_w, b_w)
        expr_signed = a_signed and b_signed
        rule_name = "Self-Determined Relational Comparison"
        rule_detail = (
            f"Relational `{op}` compares at `max({a_w}, {b_w}) = {eval_w}` bits (ignoring LHS width). "
            + ("Both operands are signed → **signed** comparison." if expr_signed else "At least one operand is unsigned → **UNSIGNED** comparison (classic SV trap!).")
        )
        a_ext = a_s if expr_signed else a_u
        b_ext = b_s if expr_signed else b_u
        cmp_map = {
            "<": a_ext < b_ext,
            ">": a_ext > b_ext,
            "<=": a_ext <= b_ext,
            ">=": a_ext >= b_ext,
            "==": a_ext == b_ext,
            "!=": a_ext != b_ext,
        }
        eval_raw = 1 if cmp_map[op] else 0
    elif is_shift:
        eval_w = max(a_w, lhs_w)
        expr_signed = a_signed
        rule_name = "Context-Determined Left Operand Shift"
        rule_detail = (
            f"For `{op}`, the right operand (`b`) is self-determined; only `a` determines signedness! "
            + ("`a` is signed and `>>>` sign-extends MSB." if (op == ">>>" and a_signed) else (
                "TRAP: `>>>` on an UNSIGNED operand behaves identically to logical `>>` (fills with 0s)!" if op == ">>>" else "Logical shift fills vacated bits with 0."
            ))
        )
        sh = b_u
        a_ext = a_s if (op == ">>>" and a_signed) else a_u
        b_ext = b_u
        if op == "<<":
            eval_raw = (a_u << sh) & ((1 << eval_w) - 1)
        elif op == ">>":
            eval_raw = (a_u & ((1 << eval_w) - 1)) >> sh
        else:  # >>>
            if a_signed:
                eval_raw = (a_s >> sh) & ((1 << eval_w) - 1)
            else:
                eval_raw = (a_u & ((1 << eval_w) - 1)) >> sh
    else:
        # Arithmetic / bitwise: context-determined by max(lhs_w, a_w, b_w)
        eval_w = max(lhs_w, a_w, b_w)
        expr_signed = a_signed and b_signed
        rule_name = "Context-Determined Expression"
        rule_detail = (
            f"Evaluation width = `max(LHS={lhs_w}, A={a_w}, B={b_w}) = {eval_w}` bits. "
            + ("Both A & B are signed → operands are **sign-extended** to eval width." if expr_signed else "Mixed/unsigned operands → operands are **ZERO-EXTENDED** to eval width (even if one operand was signed!).")
        )
        a_ext = a_s if expr_signed else a_u
        b_ext = b_s if expr_signed else b_u
        if op == "+":
            eval_raw = a_ext + b_ext
        elif op == "-":
            eval_raw = a_ext - b_ext
        elif op == "*":
            eval_raw = a_ext * b_ext
        elif op == "&":
            eval_raw = a_ext & b_ext
        elif op == "|":
            eval_raw = a_ext | b_ext
        elif op == "^":
            eval_raw = a_ext ^ b_ext
        else:
            eval_raw = 0

    eval_mask = (1 << eval_w) - 1
    eval_u = eval_raw & eval_mask
    lhs_mask = (1 << lhs_w) - 1
    lhs_u = eval_u & lhs_mask
    lhs_s = _to_signed(lhs_u, lhs_w)

    overflow = False
    if op == "+" and not expr_signed and (a_u + b_u) > lhs_mask:
        overflow = True
    elif op == "*" and not expr_signed and (a_u * b_u) > lhs_mask:
        overflow = True
    elif is_concat and eval_w > lhs_w:
        overflow = True

    traps: List[str] = []
    if (a_signed != b_signed) and not is_shift and not is_concat:
        traps.append("MIXED SIGNEDNESS TRAP: Mixing one signed and one unsigned operand forces SystemVerilog to treat the ENTIRE expression as unsigned!")
    if op == ">>>" and not a_signed:
        traps.append("ARITHMETIC SHIFT TRAP: `>>>` only sign-extends when the left operand is declared `signed` or wrapped in `$signed(a)`.")
    if overflow:
        traps.append(f"SILENT TRUNCATION: Result overflows {lhs_w}-bit LHS; upper bits are silently dropped (Verilator flags this as WIDTHTRUNC/WIDTHEXPAND).")
    if op == "+" and lhs_w > max(a_w, b_w):
        traps.append(f"GOOD PATTERN: Because LHS is {lhs_w} bits (> {max(a_w, b_w)}), context-determined sizing promotes operands to {eval_w} bits so the carry-out bit is preserved (just like RS5 ADD8S 9-bit lane sums!).")

    return {
        "op": op,
        "ruleName": rule_name,
        "ruleDetail": rule_detail,
        "evalWidth": eval_w,
        "exprSigned": expr_signed,
        "a": {"width": a_w, "signed": a_signed, "unsignedVal": a_u, "signedVal": a_s, "bits": _fmt_bits(a_u, a_w), "extBits": _fmt_bits(a_ext, eval_w)},
        "b": {"width": b_w, "signed": b_signed, "unsignedVal": b_u, "signedVal": b_s, "bits": _fmt_bits(b_u, b_w), "extBits": _fmt_bits(b_ext, eval_w)},
        "eval": {"width": eval_w, "unsignedVal": eval_u, "signedVal": _to_signed(eval_u, eval_w), "bits": _fmt_bits(eval_u, eval_w), "hex": f"{eval_w}'h{eval_u:X}"},
        "lhs": {"width": lhs_w, "unsignedVal": lhs_u, "signedVal": lhs_s, "bits": _fmt_bits(lhs_u, lhs_w), "hex": f"{lhs_w}'h{lhs_u:X}"},
        "overflow": overflow,
        "traps": traps,
    }
