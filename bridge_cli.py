#!/usr/bin/env python3
"""
Antigravity Live In-Lab Chat Bridge CLI & State Manager (bridge_cli.py)
Connects the browser chat drawer in the SystemVerilog RTL Engineering Workbench
(http://localhost:8095) directly to the active LLM / Antigravity IDE conversation.
"""

import argparse
import fcntl
import json
import os
import sys
import time
from datetime import datetime
from typing import Any, Dict

DIR = os.path.dirname(os.path.abspath(__file__))
BRIDGE_FILE = os.path.join(DIR, "chat_bridge.json")
LOCK_FILE = os.path.join(DIR, ".chat_bridge.lock")


def _now_iso() -> str:
    return datetime.now().strftime("%H:%M:%S")


def default_state() -> Dict[str, Any]:
    return {
        "activeAgent": {
            "name": "No Agent Connected (Run bridge_cli.py claim)",
            "conversationId": "",
            "status": "idle",
            "claimedAt": _now_iso(),
            "lastHeartbeat": 0,
        },
        "liveContext": {
            "moduleId": 1,
            "exerciseId": "M1.1",
            "activeView": "view-study",
            "engineMode": "real",
            "code": "",
        },
        "nextSeq": 2,
        "messages": [
            {
                "id": 1,
                "role": "agent",
                "sender": "Antigravity IDE (SV RTL Tutor)",
                "text": (
                    "👋 **Live Bridge Ready for the SystemVerilog RTL Workbench!**\n\n"
                    "Ask anything about SystemVerilog syntax, 4-state semantics, Verilator lint warnings, "
                    "Yosys synthesis, VCD waveforms, the 5-Stage Debug Triage Loop, or RS5 RTL. "
                    "Your active module, exercise, and editor buffer are synced automatically."
                ),
                "timestamp": _now_iso(),
                "status": "answered",
            }
        ],
    }


class BridgeLock:
    def __enter__(self):
        self.fp = open(LOCK_FILE, "w")
        fcntl.flock(self.fp.fileno(), fcntl.LOCK_EX)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            fcntl.flock(self.fp.fileno(), fcntl.LOCK_UN)
            self.fp.close()
        except Exception:
            pass


def read_state() -> Dict[str, Any]:
    if not os.path.exists(BRIDGE_FILE):
        st = default_state()
        write_state_unlocked(st)
        return st
    try:
        with open(BRIDGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        st = default_state()
        write_state_unlocked(st)
        return st


def write_state_unlocked(state: Dict[str, Any]) -> None:
    tmp_path = BRIDGE_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, BRIDGE_FILE)


def add_user_message(text: str, context: Dict[str, Any]) -> Dict[str, Any]:
    with BridgeLock():
        st = read_state()
        seq = st.get("nextSeq", len(st["messages"]) + 1)
        st["nextSeq"] = seq + 1
        if context:
            st.setdefault("liveContext", {}).update(context)
        msg = {
            "id": seq,
            "role": "user",
            "sender": "Lab Student (Browser)",
            "text": text.strip(),
            "context": st.get("liveContext", {}).copy(),
            "timestamp": _now_iso(),
            "status": "pending",
        }
        st["messages"].append(msg)
        write_state_unlocked(st)
        return st


def add_agent_reply(text: str, sender: str = "") -> Dict[str, Any]:
    with BridgeLock():
        st = read_state()
        for m in st["messages"]:
            if m.get("role") == "user" and m.get("status") in ("pending", "processing"):
                m["status"] = "answered"
        seq = st.get("nextSeq", len(st["messages"]) + 1)
        st["nextSeq"] = seq + 1
        agent_name = sender or st.get("activeAgent", {}).get("name", "Antigravity IDE")
        msg = {
            "id": seq,
            "role": "agent",
            "sender": agent_name,
            "text": text.strip(),
            "timestamp": _now_iso(),
            "status": "answered",
        }
        st["messages"].append(msg)
        st.setdefault("activeAgent", {})["status"] = "listening"
        st["activeAgent"]["lastHeartbeat"] = time.time()
        write_state_unlocked(st)
        return st


def update_live_context(context: Dict[str, Any]) -> Dict[str, Any]:
    with BridgeLock():
        st = read_state()
        st.setdefault("liveContext", {}).update(context)
        write_state_unlocked(st)
        return st


def clear_messages() -> Dict[str, Any]:
    with BridgeLock():
        st = read_state()
        st["messages"] = default_state()["messages"]
        st["nextSeq"] = 2
        write_state_unlocked(st)
        return st


def cmd_claim(args) -> None:
    with BridgeLock():
        st = read_state()
        st["activeAgent"] = {
            "name": args.agent,
            "conversationId": args.conv_id,
            "status": "listening",
            "claimedAt": _now_iso(),
            "lastHeartbeat": time.time(),
        }
        if args.announce:
            seq = st.get("nextSeq", len(st["messages"]) + 1)
            st["nextSeq"] = seq + 1
            st["messages"].append({
                "id": seq,
                "role": "agent",
                "sender": args.agent,
                "text": f"🔌 **Bridge Handshake Complete:** `{args.agent}` (session `{args.conv_id}`) is live for the SV RTL Workbench.",
                "timestamp": _now_iso(),
                "status": "answered",
            })
        write_state_unlocked(st)
    print(f"Claimed SV RTL bridge as: {args.agent} ({args.conv_id})")


def cmd_wait(args) -> None:
    with BridgeLock():
        st = read_state()
        st.setdefault("activeAgent", {})["status"] = "listening"
        st["activeAgent"]["lastHeartbeat"] = time.time()
        write_state_unlocked(st)

    print("[SV-RTL BRIDGE LISTENER ARMED] Waiting for incoming message from http://localhost:8095 ...")
    sys.stdout.flush()

    last_hb = time.time()
    while True:
        with BridgeLock():
            st = read_state()
            pending = [m for m in st.get("messages", []) if m.get("role") == "user" and m.get("status") == "pending"]
            if pending:
                for m in pending:
                    m["status"] = "processing"
                st.setdefault("activeAgent", {})["status"] = "processing"
                st["activeAgent"]["lastHeartbeat"] = time.time()
                write_state_unlocked(st)

                latest = pending[-1]
                ctx = latest.get("context") or st.get("liveContext", {})
                print("\n" + "=" * 76)
                print(" 🚨 [SV-RTL LAB CHAT BRIDGE WAKEUP] NEW MESSAGE FROM SV RTL WORKBENCH")
                print("=" * 76)
                print(f" Message ID   : #{latest['id']} ({latest['timestamp']})")
                print(f" Active Module: Module {ctx.get('moduleId')} | Exercise: {ctx.get('exerciseId')} | View: {ctx.get('activeView')} | Mode: {ctx.get('engineMode')}")
                if ctx.get("lastVerificationSummary"):
                    print(f" Last Run     : {ctx.get('lastVerificationSummary')}")
                if ctx.get("code"):
                    print("-" * 76)
                    print(" Current Code in Student Editor:")
                    print(ctx.get("code"))
                print("-" * 76)
                for pm in pending:
                    print(f" Student Question (#{pm['id']}): {pm['text']}")
                print("=" * 76)
                print(" REQUIRED AGENT ACTION:")
                print(f" 1. python3 {os.path.abspath(__file__)} reply \"<markdown response>\"")
                print(f" 2. Re-arm: python3 {os.path.abspath(__file__)} wait")
                print("=" * 76 + "\n")
                sys.stdout.flush()
                return

            now = time.time()
            if now - last_hb >= 5.0:
                st.setdefault("activeAgent", {})["status"] = "listening"
                st["activeAgent"]["lastHeartbeat"] = now
                write_state_unlocked(st)
                last_hb = now

        time.sleep(0.25)


def cmd_reply(args) -> None:
    text = args.message
    if text == "-":
        text = sys.stdin.read()
    st = add_agent_reply(text, sender=args.sender)
    print(f"Reply delivered to chat_bridge.json (total messages: {len(st['messages'])}).")


def cmd_status(args) -> None:
    print(json.dumps(read_state(), indent=2, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="SV RTL Workbench Live Agent Chat Bridge CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_claim = sub.add_parser("claim", help="Claim the active bridge responder position")
    p_claim.add_argument("--agent", default="Antigravity IDE", help="Agent display name")
    p_claim.add_argument("--conv-id", default="local-session", help="Conversation ID")
    p_claim.add_argument("--announce", action="store_true", help="Post handshake message in chat")
    p_claim.set_defaults(func=cmd_claim)

    p_wait = sub.add_parser("wait", help="Wait for pending user message and exit 0 to wake agent")
    p_wait.set_defaults(func=cmd_wait)

    p_reply = sub.add_parser("reply", help="Send agent reply to browser chat drawer")
    p_reply.add_argument("message", help="Markdown reply text (or '-' for stdin)")
    p_reply.add_argument("--sender", default="", help="Optional sender override")
    p_reply.set_defaults(func=cmd_reply)

    p_status = sub.add_parser("status", help="Show current bridge state JSON")
    p_status.set_defaults(func=cmd_status)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
