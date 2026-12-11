#!/usr/bin/env python3
"""
Threaded HTTP Server for the SystemVerilog RTL Engineering Lab (sv-rtl-lab).
Default address: http://localhost:8095
Zero third-party Python dependencies (pure stdlib).
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict
from urllib.parse import urlparse

import bridge_cli
import curriculum_data
import eda_runner

LAB_DIR = os.path.dirname(os.path.abspath(__file__))
PROGRESS_FILE = os.path.join(LAB_DIR, "user_progress.json")

STATIC_ALLOWED = {
    "/": "index.html",
    "/index.html": "index.html",
    "/style.css": "style.css",
    "/app.js": "app.js",
    "/ROADMAP.md": "ROADMAP.md",
    "/SETUP_AND_DEPS.md": "SETUP_AND_DEPS.md",
}


def _load_progress() -> Dict[str, Any]:
    if not os.path.exists(PROGRESS_FILE):
        return {"completed": [], "savedCode": {}, "preferredMode": "auto"}
    try:
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"completed": [], "savedCode": {}, "preferredMode": "auto"}


def _save_progress(data: Dict[str, Any]) -> None:
    tmp = PROGRESS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, PROGRESS_FILE)


class SVLabHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        pass  # Keep daemon logs crisp

    def _send_json(self, obj: Any, status: int = 200) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return {}
        body = self.rfile.read(length)
        return json.loads(body.decode("utf-8"))

    def _serve_file(self, rel_path: str) -> None:
        full = os.path.join(LAB_DIR, rel_path)
        if not os.path.isfile(full):
            self.send_error(404, "File not found")
            return
        ctype, _ = mimetypes.guess_type(full)
        if not ctype:
            ctype = "text/plain; charset=utf-8"
        elif ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype += "; charset=utf-8"
        with open(full, "rb") as f:
            data = f.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path in STATIC_ALLOWED:
            self._serve_file(STATIC_ALLOWED[path])
            return

        if path == "/api/health":
            self._send_json({
                "status": "ok",
                "lab": "sv-rtl-lab",
                "toolchain": eda_runner.detect_toolchain(),
            })
            return

        if path == "/api/curriculum":
            self._send_json(curriculum_data.get_public_curriculum())
            return

        if path == "/api/progress":
            self._send_json(_load_progress())
            return

        if path == "/api/bridge/state":
            self._send_json(bridge_cli.read_state())
            return

        self.send_error(404, "Endpoint not found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            payload = self._read_json()
        except Exception as exc:
            self._send_json({"error": f"Invalid JSON: {exc}"}, status=400)
            return

        try:
            if path == "/api/run":
                ex_id = payload.get("exerciseId", "")
                action = payload.get("action", "grade")
                dut_code = payload.get("dutCode", "")
                tb_code = payload.get("tbCode")
                mode = payload.get("mode", "auto")

                ex = curriculum_data.EXERCISES_BY_ID.get(ex_id)
                if not ex:
                    self._send_json({"error": f"Unknown exercise: {ex_id}"}, status=404)
                    return

                result = eda_runner.run_exercise_action(
                    exercise=ex,
                    action=action,
                    dut_code=dut_code,
                    tb_code=tb_code,
                    requested_mode=mode,
                )

                # Auto-record mastery if grading passed
                if action == "grade" and result.get("passed"):
                    prog = _load_progress()
                    if ex_id not in prog["completed"]:
                        prog["completed"].append(ex_id)
                    prog.setdefault("savedCode", {})[ex_id] = {"dut": dut_code, "tb": tb_code or ""}
                    _save_progress(prog)
                    result["completed"] = prog["completed"]

                self._send_json(result)
                return

            if path == "/api/check_concept":
                ex_id = payload.get("exerciseId", "")
                answers = payload.get("answers", {})
                ex = curriculum_data.EXERCISES_BY_ID.get(ex_id)
                if not ex or ex.get("kind") != "concept":
                    self._send_json({"error": f"Unknown concept check: {ex_id}"}, status=404)
                    return
                result = curriculum_data.grade_concept_check(ex, answers if isinstance(answers, dict) else {})
                if result.get("passed"):
                    prog = _load_progress()
                    if ex_id not in prog["completed"]:
                        prog["completed"].append(ex_id)
                    _save_progress(prog)
                    result["completed"] = prog["completed"]
                self._send_json(result)
                return

            if path == "/api/v2_eval":
                res = eda_runner.evaluate_bitwidth_expr(payload)
                self._send_json(res)
                return

            if path == "/api/progress":
                prog = _load_progress()
                if "savedCode" in payload and isinstance(payload["savedCode"], dict):
                    prog.setdefault("savedCode", {}).update(payload["savedCode"])
                if "preferredMode" in payload:
                    prog["preferredMode"] = payload["preferredMode"]
                if "completed" in payload and isinstance(payload["completed"], list):
                    prog["completed"] = payload["completed"]
                if "timeSpentByModule" in payload and isinstance(payload["timeSpentByModule"], dict):
                    ts = prog.setdefault("timeSpentByModule", {})
                    for k, v in payload["timeSpentByModule"].items():
                        if isinstance(v, (int, float)) and v >= 0:
                            ts[str(k)] = int(v)
                if "totalStudySeconds" in payload and isinstance(payload["totalStudySeconds"], (int, float)):
                    prog["totalStudySeconds"] = max(0, int(payload["totalStudySeconds"]))
                _save_progress(prog)
                self._send_json(prog)
                return

            if path == "/api/bridge/send":
                text = payload.get("text", "").strip()
                ctx = payload.get("context", {})
                if not text:
                    self._send_json({"error": "Empty message"}, status=400)
                    return
                st = bridge_cli.add_user_message(text, ctx)
                self._send_json(st)
                return

            if path == "/api/bridge/context":
                st = bridge_cli.update_live_context(payload.get("context", {}))
                self._send_json(st)
                return

            if path == "/api/bridge/clear":
                st = bridge_cli.clear_messages()
                self._send_json(st)
                return

            self.send_error(404, "Endpoint not found")
        except Exception as exc:
            self._send_json({
                "error": str(exc),
                "trace": traceback.format_exc(),
            }, status=500)


def main() -> None:
    parser = argparse.ArgumentParser(description="sv-rtl-lab HTTP Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8095)
    args = parser.parse_args()

    tc = eda_runner.detect_toolchain()
    mode_label = "Real EDA (Verilator + Icarus + Yosys)" if tc["realEdaAvailable"] else "Standalone (Zero-Dep)"
    print(f"sv-rtl-lab serving on http://{args.host}:{args.port} | Default Engine: {mode_label}")
    server = ThreadingHTTPServer((args.host, args.port), SVLabHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down sv-rtl-lab server.")
        server.server_close()


if __name__ == "__main__":
    main()
