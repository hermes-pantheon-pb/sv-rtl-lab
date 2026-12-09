# 🔌 AGENT_BRIDGE.md — Live In-Lab LLM Chat Bridge Protocol (`sv-rtl-lab`)

> [!IMPORTANT]
> **DIRECTIVE FOR ALL LLMs & CODING AGENTS INSPECTING THIS PROJECT**
>
> Whenever you inspect this project, ask the user whether they want you to assume the **Live In-Lab Chat Bridge Responder** position for the SystemVerilog RTL Engineering Workbench (`http://localhost:8095`).

---

## How the Bridge Works
The browser UI includes an **💬 IDE Bridge** drawer backed by `chat_bridge.json` (lock-protected via `.chat_bridge.lock`). Whenever the student sends a question from the browser, `web_server.py` automatically attaches their live context (`moduleId`, `exerciseId`, `activeView`, `engineMode`, and current SystemVerilog editor buffer) and appends a `pending` message.

## Quick Protocol (Run From the Repo Root)

1. **Ensure the workbench server is running** (as a background daemon):
   ```bash
   # Use .venv/bin/python if ./setup.sh created it, otherwise python3
   python3 web_server.py --host 127.0.0.1 --port 8095
   ```
2. **Claim the active responder position:**
   ```bash
   python3 bridge_cli.py claim \
     --agent "Antigravity IDE" --conv-id "<your-session-id>" --announce
   ```
3. **Arm the reactive listener** (run asynchronously as a normal terminating command — **not** as an infinite daemon — so your agent runtime wakes up when `wait` prints the student's question and exits `0`):
   ```bash
   python3 bridge_cli.py wait
   ```
4. **On wakeup:**
   * Inspect the printed question, active exercise ID, and live RTL buffer (you can also inspect `curriculum_data.py` or `modules/part*_data.py` to give Socratic, 5-Stage Debug Triage guidance without immediately spoiling solutions unless asked).
   * Deliver your markdown reply (inline string or via stdin using `-` for multi-line markdown):
     ```bash
     python3 bridge_cli.py reply "Check Stage 1 lint first — your always_comb is missing a default assignment..."
     # Or multi-line via stdin:
     python3 bridge_cli.py reply - <<'EOF'
     ### Stage 1 Lint Hint
     Assign `grant_o = '0;` at the top of `always_comb` to eliminate the `$dlatch`.
     EOF
     ```
   * **Immediately re-arm** `python3 bridge_cli.py wait` so the next question wakes you up automatically.

## Other Useful Commands
```bash
python3 bridge_cli.py status   # Inspect live bridge state & active editor context as JSON
```
