/* ============================================================================
   sv-rtl-lab Frontend — Unified RTL Engineering Workbench & VCD Waveform Viewer
   ============================================================================ */

(() => {
  "use strict";

  const state = {
    curriculum: null,
    health: null,
    engineMode: "auto", // "real" | "standalone"
    currentModuleId: 0,
    currentExerciseId: "M1.0",
    activeView: "view-intro",
    activeFileTab: "dut", // "dut" | "tb"
    completed: new Set(),
    buffers: {}, // exId -> { dut: "...", tb: "..." }
    conceptAnswers: {}, // exId -> { q1: ..., q2: ..., q3: ... }
    lastRun: null,
    wave: {
      data: null,
      diff: null,
      radix: "hex",
      zoom: 1.0,
      cursorTime: 0,
      dragging: false,
    },
    bridgeTimer: null,
    activeRefTab: "playbook",
    layout: {
      preset: "balanced", // "balanced" | "code" | "debug" | "stack" | "custom"
      leftPct: 48,
      waveH: 260,
      diagH: 260,
      expanded: null, // null | "editor" | "wave" | "diag"
      solo: null,     // null | "editor" | "wave" | "diag"
      railCollapsed: false,
      briefCollapsed: false,
      focusedTile: "editor",
    },
    timer: {
      mode: "stopwatch", // "stopwatch" | "module" | "pomodoro"
      running: false,
      intervalId: null,
      sessionSeconds: 0,
      countdownSeconds: 25 * 60,
      countdownInitial: 25 * 60,
      pomoPhase: "focus", // "focus" | "break"
      muted: false,
      timeSpentByModule: {}, // modId -> seconds
      totalStudySeconds: 0,
      ticksSinceSave: 0,
    },
  };

  // ---------- Helpers ----------
  const $ = (id) => document.getElementById(id);

  function escHtml(s) {
    return String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderRichText(text) {
    let h = escHtml(text);
    // Inline code
    h = h.replace(/`([^`]+)`/g, "<code>$1</code>");
    // Bold
    h = h.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    // Italic
    h = h.replace(/\*([^*]+)\*/g, "<em>$1</em>");
    return h;
  }

  async function apiGet(url) {
    const r = await fetch(url);
    if (!r.ok) throw new Error(`GET ${url} -> ${r.status}`);
    return r.json();
  }

  async function apiPost(url, body) {
    const r = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await r.json();
    if (!r.ok) throw new Error(data.error || `POST ${url} -> ${r.status}`);
    return data;
  }

  function getModule(id) {
    return state.curriculum.modules.find((m) => m.id === id);
  }

  function getExercise(id) {
    return state.curriculum.exercises.find((e) => e.id === id);
  }

  function ensureBuffers(ex) {
    if (!state.buffers[ex.id]) {
      state.buffers[ex.id] = {
        dut: ex.starterDut || "",
        tb: ex.starterTb || ex.gradeTb || "",
      };
    }
    return state.buffers[ex.id];
  }

  // ---------- Engine Mode & Toolchain Status ----------
  function renderEngineUI() {
    const tc = state.health.toolchain;
    const isReal = state.engineMode === "real" && tc.realEdaAvailable;
    const dot = $("engine-dot");
    const lbl = $("engine-label");
    dot.className = "engine-dot" + (isReal ? "" : " standalone");
    lbl.textContent = isReal ? "Real EDA" : "Standalone";
    $("engine-pill").title = isReal
      ? "Real EDA Mode active (Verilator + Icarus Verilog + Yosys) — click Switch for Standalone Mode"
      : "Zero-Dependency Standalone Mode — click Switch for Real EDA";

    const badges = $("tsc-badges");
    const names = ["verilator", "iverilog", "vvp", "yosys"];
    badges.innerHTML = names
      .map((n) => {
        const info = tc.tools[n] || {};
        const ok = !!info.available;
        return `<span class="tsc-chip ${ok ? "on" : "off"}" title="${escHtml(info.version || "Not installed")}">${ok ? "✓" : "✕"} ${n}</span>`;
      })
      .join("");
  }

  function updateMastery() {
    const total = state.curriculum.exercises.length;
    const done = state.completed.size;
    $("mastery-count").textContent = `${done} / ${total}`;
    $("mastery-fill").style.width = `${total ? Math.round((done / total) * 100) : 0}%`;
  }

  // ---------- Left Syllabus Rail ----------
  function renderRail(filterText = "") {
    const q = filterText.trim().toLowerCase();
    const nav = $("rail-modules");
    nav.innerHTML = "";

    // Pinned Introduction & Syllabus entry at top of rail
    if (!q || "introduction start here overview syllabus roadmap".includes(q)) {
      const introBtn = document.createElement("button");
      introBtn.type = "button";
      introBtn.className = "rail-intro-btn" + (state.currentModuleId === 0 ? " active" : "");
      introBtn.innerHTML = `
        <span class="rail-intro-kicker">START HERE · LAB OVERVIEW</span>
        <span class="rail-intro-title">🏠 Introduction &amp; 5-Part Roadmap</span>
      `;
      introBtn.addEventListener("click", () => selectIntro());
      nav.appendChild(introBtn);
    }

    for (const part of state.curriculum.parts) {
      const mods = part.moduleIds
        .map((id) => getModule(id))
        .filter((m) => {
          if (!m) return false;
          if (!q) return true;
          return (
            m.title.toLowerCase().includes(q) ||
            (m.subtitle || "").toLowerCase().includes(q) ||
            m.code.toLowerCase().includes(q)
          );
        });
      if (!mods.length) continue;

      const group = document.createElement("div");
      group.className = "part-group";
      group.innerHTML = `
        <div class="part-head">
          <span>${escHtml(part.code)}</span>
          <span class="part-pill ${part.status}">${part.status === "ready" ? "Active" : "Roadmap"}</span>
        </div>
      `;

      for (const m of mods) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className =
          "rail-mod" +
          (m.id === state.currentModuleId ? " active" : "") +
          (m.status !== "ready" ? " planned" : "");
        const dots = (m.exercises || [])
          .map((eid) => `<span class="rm-dot ${state.completed.has(eid) ? "done" : ""}" title="${eid}"></span>`)
          .join("");
        const estStr = m.estimatedMinutes ? fmtMinutes(m.estimatedMinutes) : "";
        const dayStr = m.recommendedDay ? `D${m.recommendedDay}` : "";
        btn.innerHTML = `
          <div class="rm-top">
            <span>${escHtml(m.code)}</span>
            <span class="rm-time-tag">${m.status === "ready" ? `${dayStr} · ${estStr}` : "Coming"}</span>
          </div>
          <div class="rm-title">${renderRichText(m.title)}</div>
          ${dots ? `<div class="rm-dots">${dots}</div>` : ""}
        `;
        if (m.status === "ready") {
          btn.addEventListener("click", () => selectModule(m.id));
        }
        group.appendChild(btn);
      }
      nav.appendChild(group);
    }
  }

  // ---------- Introduction / Landing Page ----------
  function selectIntro() {
    state.currentModuleId = 0;
    $("module-bar").classList.add("hidden");
    renderRail($("rail-search").value);
    renderIntroView();
    switchView("view-intro");
    $("stage-main").scrollTop = 0;
  }

  function renderIntroView() {
    const slot = $("view-intro");
    const parts = state.curriculum.parts || [];
    const mods = state.curriculum.modules || [];
    const exs = state.curriculum.exercises || [];
    const totalEx = exs.length;
    const doneEx = state.completed.size;
    const tc = state.health.toolchain;
    const isReal = state.engineMode === "real" && tc.realEdaAvailable;

    // Find next unfinished exercise to power Resume CTA
    const nextEx = exs.find((e) => !state.completed.has(e.id)) || exs[0];
    const nextMod = nextEx ? getModule(nextEx.moduleId) : mods[0];
    const ctaLabel =
      doneEx === 0
        ? "▶ Start Module 1 (Modules, logic & 4-State)"
        : doneEx >= totalEx
        ? "🏆 Review Module 16 Capstone"
        : `▶ Resume ${nextMod.code} (${nextEx.code})`;

    const conceptCount = exs.filter((e) => e.kind === "concept").length;
    const hdlCount = totalEx - conceptCount;
    const studyPlan = state.curriculum.studyPlan || { days: [], totalMinutes: 1290, dailyRangeLabel: "~3h/day" };
    const remainingMins = calcRemainingMinutes();
    const vizLabels = {
      "v1-scheduler": "V1",
      "v2-bitwidth": "V2",
      "v3-rs5-pipeline": "V3",
    };

    slot.innerHTML = `
      <div class="intro-wrap">
        <section class="intro-hero">
          <div class="intro-overline">IEEE 1800-2017 SYSTEMVERILOG · SUTHERLAND · CUMMINGS · HDLBITS · GAPH-PUCRS RS5</div>
          <h2>Welcome to the SystemVerilog RTL Engineering Workbench</h2>
          <p>
            Master idiomatic, synthesizable SystemVerilog from first principles — balancing <strong>dedicated language semantics</strong>
            (4-state logic, silent bit-width rules, event scheduling, packages, interfaces) with <strong>canonical hardware building blocks</strong>
            (muxes, adders, ALUs, shift registers, counters, register files, RAMs, FSMs, buses), culminating in extending the real
            <strong>gaph-pucrs/RS5 RISC-V processor &amp; SoC</strong>.
          </p>
          <div class="intro-stats">
            <span class="intro-stat-pill">5 Parts · 16 Modules · ${totalEx} Exercises (${conceptCount} Concept + ${hdlCount} HDL)</span>
            <span class="intro-stat-pill">⏱ 5-Day Pace: ${fmtMinutes(studyPlan.totalMinutes)} (${fmtMinutes(remainingMins)} left · ${escHtml(studyPlan.dailyRangeLabel)})</span>
            <span class="intro-stat-pill">3 Visualizers (V1 · V2 · V3) · 29 Videos</span>
            <span class="intro-stat-pill ${isReal ? "ok" : ""}">
              ${isReal ? "● Real EDA Ready (Verilator + Icarus + Yosys)" : "● Standalone Mode (Zero-Dep)"}
            </span>
            <span class="intro-stat-pill">Mastery: ${doneEx} / ${totalEx}</span>
          </div>
          <div class="intro-cta-row">
            <button type="button" class="btn-primary-lg" id="intro-btn-start">${escHtml(ctaLabel)}</button>
            <button type="button" class="btn-secondary-lg" id="intro-btn-playbook">🔬 5-Stage Debug Playbook (M2)</button>
            <button type="button" class="btn-secondary-lg" id="intro-btn-ref">📐 Open Reference Drawer</button>
          </div>
        </section>

        <section>
          <div class="intro-section-head">
            <h3>How This Workbench Works</h3>
            <span class="muted">Every module pairs concise theory, real RS5 twins, lecture videos, 1 Concept Check warm-up, and 4 hands-on RTL/TB labs.</span>
          </div>
          <div class="intro-grid-4">
            <article class="intro-card">
              <div class="intro-card-ico">⚙️</div>
              <h4>Dual-Engine Real EDA</h4>
              <p>Run real <strong>Verilator</strong> (<code>-Wall</code> lint), <strong>Icarus Verilog</strong> (4-state sim + VCD + TB mutation tests), and <strong>Yosys + slang</strong> synthesis — or switch to zero-dependency Standalone Mode anytime.</p>
            </article>
            <article class="intro-card">
              <div class="intro-card-ico">🔬</div>
              <h4>5-Stage Debug Triage Loop</h4>
              <p>Taught explicitly in <strong>M2</strong> and embedded in every lab: Static Lint → Directed Test &amp; <code>t_fail</code> → VCD Golden Diff → 4-State X/Z &amp; Region Audit → Yosys Latch/FF Sign-Off.</p>
            </article>
            <article class="intro-card">
              <div class="intro-card-ico">🔗</div>
              <h4>Side-by-Side RS5 Twins</h4>
              <p>Every concept connects to real <code>gaph-pucrs/RS5</code> files (<code>rtl/decode.sv</code>, <code>rtl/alu.sv</code>, <code>rtl/regbank.sv</code>, <code>rtl/plic.sv</code>) and the official <code>RS5_2</code> &amp; <code>RS5_3</code> tutorial tracks.</p>
            </article>
            <article class="intro-card">
              <div class="intro-card-ico">📈</div>
              <h4>Visualizers, VCD &amp; Videos</h4>
              <p>Inspect interactive 4-state VCD waveforms with Golden Diff overlays, explore 3 Concept Visualizers, watch 29 curated lectures inline, and ask questions via the Live IDE Bridge.</p>
            </article>
          </div>
        </section>

        <section>
          <div class="intro-section-head">
            <h3>Interactive Concept Visualizers — Jump Right In</h3>
            <span class="muted">Play with the three trickiest topics in SystemVerilog &amp; RS5 hardware before or during coding.</span>
          </div>
          <div class="intro-quick-grid">
            <button type="button" class="intro-quick-btn" data-intro-mod="4">
              <strong>🧮 V2 · Bit-Width &amp; Signedness Evaluator (M4)</strong>
              <span>Explore IEEE 1800 Table 11-21 silent sizing, mixed signed/unsigned traps, and <code>&gt;&gt;&gt;</code> arithmetic shift pitfalls.</span>
            </button>
            <button type="button" class="intro-quick-btn" data-intro-mod="5">
              <strong>⏱️ V1 · Stratified Event-Scheduler Stepper (M5)</strong>
              <span>Step through Active vs. NBA queues side-by-side to see why blocking <code>=</code> breaks pipelines &amp; RS5 chip-enables.</span>
            </button>
            <button type="button" class="intro-quick-btn" data-intro-mod="14">
              <strong>🖥️ V3 · RS5 4-Stage Pipeline &amp; 6-Event IRQ Explorer (M14)</strong>
              <span>Trace <code>IF → ID → XU → WB</code> load-use stalls, forwarding, branch flushes, and the <code>RS5_3.pdf</code> PLIC handshake.</span>
            </button>
          </div>
        </section>

        <section>
          <div class="intro-section-head">
            <h3>🗓️ Suggested 5-Day Study Plan (~4h 10m–4h 30m/day full · ~3h 15m/day fast-track)</h3>
            <span class="muted">Balanced 5-day pace (${fmtMinutes(studyPlan.totalMinutes)} full, or ~${fmtMinutes(studyPlan.fastTrackTotalMinutes || 990)} watching videos only when needed). Track each module with the topbar ⏱ timer.</span>
          </div>
          <div class="plan-grid">
            ${(studyPlan.days || [])
              .map((d) => {
                const dMods = d.moduleIds.map((id) => getModule(id)).filter(Boolean);
                const allDone = dMods.every((m) => (m.exercises || []).every((eid) => state.completed.has(eid)));
                return `
                  <article class="plan-day-card ${allDone ? "day-done" : ""}">
                    <div class="plan-day-top">
                      <span class="plan-day-num">${escHtml(d.label.toUpperCase())}${allDone ? " ✓" : ""}</span>
                      <span class="plan-day-hrs" title="Full completion time (Fast-track skipping optional videos: ~${fmtMinutes(d.fastTrackMinutes || d.totalMinutes)})">⏱ ${fmtMinutes(d.totalMinutes)}${d.fastTrackMinutes ? ` · ⚡${fmtMinutes(d.fastTrackMinutes)}` : ""}</span>
                    </div>
                    <div class="plan-day-theme">${escHtml(d.theme)}</div>
                    <div class="plan-day-mods">
                      ${dMods
                        .map((m) => {
                          const mDone = (m.exercises || []).every((eid) => state.completed.has(eid));
                          return `<button type="button" class="plan-mod-pill ${mDone ? "done" : ""}" data-intro-mod="${m.id}" title="${escHtml(m.timeBreakdown || "")}">M${m.id} · ${fmtMinutes(m.estimatedMinutes)}</button>`;
                        })
                        .join("")}
                    </div>
                    <div class="plan-day-tip">${renderRichText(d.tip)}</div>
                  </article>
                `;
              })
              .join("")}
          </div>
        </section>

        <section>
          <div class="intro-section-head">
            <h3>Complete 5-Part · 16-Module Curriculum Map</h3>
            <span class="muted">Click any module to open its Theory, Visualizers, Videos, Concept Check warm-up, and 4 HDL Labs.</span>
          </div>
          <div class="intro-parts-grid">
            ${parts
              .map((part) => {
                const pMods = part.moduleIds.map((id) => getModule(id)).filter(Boolean);
                const pExIds = pMods.flatMap((m) => m.exercises || []);
                const pDone = pExIds.filter((eid) => state.completed.has(eid)).length;
                return `
                  <article class="intro-part-card">
                    <div class="intro-part-top">
                      <span class="intro-part-code">${escHtml(part.code)}</span>
                      <span class="intro-part-prog">${pDone} / ${pExIds.length} mastered</span>
                    </div>
                    <h4 class="intro-part-title">${escHtml(part.title)}</h4>
                    <div class="intro-mod-list">
                      ${pMods
                        .map((m) => {
                          const mEx = m.exercises || [];
                          const mDone = mEx.filter((eid) => state.completed.has(eid)).length;
                          const vTag = m.visualizerId ? vizLabels[m.visualizerId] : "";
                          return `
                            <button type="button" class="intro-mod-chip" data-intro-mod="${m.id}">
                              <span class="intro-mod-chip-title">M${m.id} · ${renderRichText(m.title)}</span>
                              <span class="intro-mod-chip-meta">
                                ${vTag ? `<span class="intro-viz-tag">${vTag}</span>` : ""}
                                <span>D${m.recommendedDay || 1} · ${fmtMinutes(m.estimatedMinutes || 75)}</span>
                                <span>${mDone}/${mEx.length}</span>
                              </span>
                            </button>
                          `;
                        })
                        .join("")}
                    </div>
                  </article>
                `;
              })
              .join("")}
          </div>
        </section>

        <section class="intro-vhdl-bar">
          <div style="font-family:var(--font-head); font-weight:800; font-size:14.5px;">
            🧭 Coming from <em>Free Range VHDL</em>? Four Instant Anchors
          </div>
          <div class="muted" style="font-size:12.8px; margin-top:2px;">
            SystemVerilog is taught natively throughout this lab, with targeted VHDL bridges where they save time:
          </div>
          <div class="intro-vhdl-grid">
            <div class="intro-vhdl-item"><strong>Design Unit:</strong> <code>entity + arch</code> → single <code>module (...)</code> with ANSI ports.</div>
            <div class="intro-vhdl-item"><strong>4-State Signal:</strong> <code>std_logic</code> → <code>logic</code> (single-driver checked, fills <code>'0</code>/<code>'1</code>).</div>
            <div class="intro-vhdl-item"><strong>Combinational:</strong> <code>process(all)</code> → <code>always_comb</code> using blocking <code>=</code> + top defaults.</div>
            <div class="intro-vhdl-item"><strong>Sequential:</strong> <code>rising_edge(clk)</code> → <code>always_ff @(posedge clk)</code> using nonblocking <code>&lt;=</code>.</div>
          </div>
        </section>
      </div>
    `;

    $("intro-btn-start").addEventListener("click", () => {
      if (nextMod) {
        selectModule(nextMod.id, "view-study");
      }
    });
    $("intro-btn-playbook").addEventListener("click", () => selectModule(2, "view-study"));
    $("intro-btn-ref").addEventListener("click", () => {
      $("ref-backdrop").classList.remove("hidden");
      renderReferenceTab("playbook");
    });
    slot.querySelectorAll("[data-intro-mod]").forEach((btn) => {
      btn.addEventListener("click", () => {
        selectModule(parseInt(btn.dataset.introMod, 10), "view-study");
      });
    });
  }

  // ---------- Module Selection & Study View ----------
  function selectModule(modId, targetView = null) {
    const m = getModule(modId);
    if (!m || m.status !== "ready") return;
    const wasIntro = state.currentModuleId === 0 || state.activeView === "view-intro";
    state.currentModuleId = modId;
    $("module-bar").classList.remove("hidden");

    $("mcb-code").textContent = m.code;
    $("mcb-pillar").textContent = m.pillar || "Core Module";
    $("mcb-sources").textContent = m.sources || "";
    $("mcb-title").innerHTML = renderRichText(m.title);
    $("mcb-subtitle").innerHTML = renderRichText(m.subtitle || "");
    $("mcb-ex-count").textContent = String((m.exercises || []).length);
    updateModuleTimeBadge();
    renderTimerUI();

    renderRail($("rail-search").value);
    renderStudyView(m);

    if (m.exercises && m.exercises.length) {
      if (!m.exercises.includes(state.currentExerciseId)) {
        state.currentExerciseId = m.exercises[0];
      }
      renderExerciseStrip(m);
      loadExercise(state.currentExerciseId);
    }

    if (targetView) {
      switchView(targetView);
    } else if (wasIntro) {
      switchView("view-study");
    }
    $("stage-main").scrollTop = 0;
  }

  function switchView(viewId) {
    state.activeView = viewId;
    document.querySelectorAll(".mb-tab").forEach((b) => {
      b.classList.toggle("active", b.dataset.view === viewId);
    });
    document.querySelectorAll(".stage-view").forEach((s) => {
      s.classList.toggle("active", s.id === viewId);
    });
    if (viewId === "view-workbench" && state.wave.data) {
      requestAnimationFrame(() => drawWaveform());
    }
  }

  function renderStudyView(m) {
    const banner = $("study-banner");
    if (m.id === 2) {
      const steps = state.curriculum.reference.debugPlaybook;
      banner.innerHTML = `
        <div class="playbook-banner">
          <h3>🔬 Core Engineering Skill — The 5-Stage Hardware Debug Triage Loop</h3>
          <div style="font-size:13.5px;">Never debug RTL by randomly tweaking lines. Follow these 5 ordered stages on every bug — built directly into the Workbench right pane:</div>
          <div class="playbook-flow">
            ${steps
              .map(
                (s) => `
              <div class="pf-step">
                <div class="pf-num">STAGE ${s.stage}</div>
                <div class="pf-name">${escHtml(s.title)}</div>
                <div class="pf-desc">${renderRichText(s.goal)}</div>
              </div>
            `
              )
              .join("")}
          </div>
        </div>
      `;
    } else {
      banner.innerHTML = "";
    }

    const container = $("theory-container");
    container.innerHTML = (m.theoryBlocks || [])
      .map(
        (tb) => `
        <article class="theory-card">
          <div class="tc-tag">${escHtml(tb.tag)}</div>
          <h3>${renderRichText(tb.title)}</h3>
          <div class="tc-body">${renderRichText(tb.body)}</div>
          ${tb.code ? `<pre class="tc-code">${escHtml(tb.code)}</pre>` : ""}
          ${
            tb.highlights && tb.highlights.length
              ? `<ul class="tc-highlights">${tb.highlights.map((h) => `<li>${renderRichText(h)}</li>`).join("")}</ul>`
              : ""
          }
          ${
            tb.rs5Twin
              ? `<div class="rs5-twin-card">
                  <div class="rs5-twin-head">
                    <span class="rs5-twin-title">🔗 ${renderRichText(tb.rs5Twin.title)}</span>
                    <span class="rs5-twin-file">${escHtml(tb.rs5Twin.file)}</span>
                  </div>
                  <pre class="tc-code" style="margin:2px 0;">${escHtml(tb.rs5Twin.code)}</pre>
                  ${tb.rs5Twin.note ? `<div class="rs5-twin-note">${renderRichText(tb.rs5Twin.note)}</div>` : ""}
                </div>`
              : ""
          }
          ${
            tb.vhdlBridge
              ? `<div class="vhdl-callout"><strong>VHDL Bridge (Free Range VHDL):</strong> ${renderRichText(tb.vhdlBridge)}</div>`
              : ""
          }
        </article>
      `
      )
      .join("");

    const vSlot = $("visualizer-slot");
    if (m.visualizerId === "v1-scheduler") {
      renderV1Visualizer(vSlot);
    } else if (m.visualizerId === "v2-bitwidth") {
      renderV2Visualizer(vSlot);
    } else if (m.visualizerId === "v3-rs5-pipeline") {
      renderV3Visualizer(vSlot);
    } else {
      vSlot.innerHTML = "";
    }

    renderVideosSection($("videos-slot"), m.videos || []);
  }

  function renderVideosSection(slot, videos) {
    if (!videos || !videos.length) {
      slot.innerHTML = "";
      return;
    }
    slot.innerHTML = `
      <section class="videos-section">
        <div class="videos-head">
          <div>
            <div class="tc-tag">CURATED LECTURE VIDEOS · VERIFIED SOURCES</div>
            <h3>🎬 Watch Alongside This Module (${videos.length})</h3>
          </div>
          <span class="muted">Click any thumbnail to load the embedded player inline, or open directly on YouTube.</span>
        </div>
        <div class="video-grid">
          ${videos
            .map(
              (v) => `
            <article class="video-card">
              <div class="video-player-box" data-ytid="${escHtml(v.youtubeId)}" title="Click to play inline">
                <img src="https://i.ytimg.com/vi/${encodeURIComponent(v.youtubeId)}/hqdefault.jpg" alt="${escHtml(v.title)}" loading="lazy" />
                <button type="button" class="video-play-btn" aria-label="Play ${escHtml(v.title)}">▶</button>
              </div>
              <div class="video-body">
                <div class="video-meta-row">
                  <span>${escHtml(v.author)}</span>
                  <span class="video-dur">${escHtml(v.duration || "Video")}</span>
                </div>
                <div class="video-title">${escHtml(v.title)}</div>
                <div class="video-why">${renderRichText(v.whyWatch || "")}</div>
                <a class="video-link" href="${escHtml(v.url)}" target="_blank" rel="noopener noreferrer">Open on YouTube ↗</a>
              </div>
            </article>
          `
            )
            .join("")}
        </div>
      </section>
    `;
    slot.querySelectorAll(".video-player-box").forEach((box) => {
      box.addEventListener("click", () => {
        const ytid = box.dataset.ytid;
        box.innerHTML = `<iframe src="https://www.youtube.com/embed/${encodeURIComponent(ytid)}?autoplay=1&rel=0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>`;
      });
    });
  }

  // ---------- V2 Bit-Width & Signedness Evaluator (M3) ----------
  function renderV2Visualizer(slot) {
    const presets = state.curriculum.reference.v2Presets || [];
    slot.innerHTML = `
      <div class="v2-card">
        <div class="v2-head">
          <div>
            <div class="tc-tag">CONCEPT VISUALIZER V2 · IEEE 1800 TABLE 11-21</div>
            <h3 style="margin:2px 0 0; font-family:var(--font-head);">Interactive Bit-Width &amp; Signedness Evaluator</h3>
            <p class="muted" style="margin:2px 0 0;">Test how SystemVerilog silently resizes and coerces operands — click a famous trap preset or customize your own expression.</p>
          </div>
          <div class="v2-presets" id="v2-presets">
            ${presets.map((p, idx) => `<button type="button" class="v2-preset-btn" data-idx="${idx}">${escHtml(p.label)}</button>`).join("")}
          </div>
        </div>
        <div class="v2-controls">
          <label class="v2-field">A Width (bits)<input type="number" id="v2-aw" min="1" max="32" value="8" /></label>
          <label class="v2-field">A Signed?<select id="v2-as"><option value="true">signed</option><option value="false">unsigned</option></select></label>
          <label class="v2-field">A Value (dec / 0x)<input type="text" id="v2-av" value="-5" /></label>
          <label class="v2-field">Operator
            <select id="v2-op">
              <option value="<">&lt; (compare)</option>
              <option value="+">+ (add)</option>
              <option value="-">- (sub)</option>
              <option value="*">* (mul)</option>
              <option value=">>>">&gt;&gt;&gt; (arith shift)</option>
              <option value=">>">&gt;&gt; (logic shift)</option>
              <option value="<<">&lt;&lt; (left shift)</option>
              <option value="{a,b}">{a, b} (concat)</option>
            </select>
          </label>
          <label class="v2-field">B Width (bits)<input type="number" id="v2-bw" min="1" max="32" value="8" /></label>
          <label class="v2-field">B Signed?<select id="v2-bs"><option value="false">unsigned</option><option value="true">signed</option></select></label>
          <label class="v2-field">B Value (dec / 0x)<input type="text" id="v2-bv" value="0" /></label>
          <label class="v2-field">LHS Target Width<input type="number" id="v2-lw" min="1" max="32" value="1" /></label>
        </div>
        <div id="v2-output"></div>
      </div>
    `;

    const evalNow = async () => {
      try {
        const res = await apiPost("/api/v2_eval", {
          aWidth: parseInt($("v2-aw").value, 10) || 8,
          aSigned: $("v2-as").value === "true",
          aVal: $("v2-av").value,
          op: $("v2-op").value,
          bWidth: parseInt($("v2-bw").value, 10) || 8,
          bSigned: $("v2-bs").value === "true",
          bVal: $("v2-bv").value,
          lhsWidth: parseInt($("v2-lw").value, 10) || 8,
        });
        $("v2-output").innerHTML = `
          <div style="margin-bottom:8px; font-size:13.5px;">
            <strong>${escHtml(res.ruleName)}:</strong> ${renderRichText(res.ruleDetail)}
          </div>
          <div class="v2-result-grid">
            <div class="v2-box">
              <div><strong>Operand A (${res.a.width}-bit ${res.a.signed ? "signed" : "unsigned"}):</strong></div>
              <div>Raw bits : ${res.a.bits} (u=${res.a.unsignedVal}, s=${res.a.signedVal})</div>
              <div>Promoted : ${res.a.extBits} (${res.evalWidth}b ${res.exprSigned ? "signed" : "unsigned"})</div>
              <div style="margin-top:6px;"><strong>Operand B (${res.b.width}-bit ${res.b.signed ? "signed" : "unsigned"}):</strong></div>
              <div>Raw bits : ${res.b.bits} (u=${res.b.unsignedVal}, s=${res.b.signedVal})</div>
              <div>Promoted : ${res.b.extBits} (${res.evalWidth}b)</div>
            </div>
            <div class="v2-box">
              <div><strong>Evaluated (${res.eval.width}-bit ${res.exprSigned ? "SIGNED" : "UNSIGNED"}):</strong></div>
              <div>Bits : ${res.eval.bits}</div>
              <div>Hex  : ${res.eval.hex} (u=${res.eval.unsignedVal}, s=${res.eval.signedVal})</div>
              <div style="margin-top:6px;"><strong>Assigned to LHS (${res.lhs.width}-bit target):</strong></div>
              <div>Bits : ${res.lhs.bits} → <strong>${res.lhs.hex}</strong> (u=${res.lhs.unsignedVal}, s=${res.lhs.signedVal})</div>
            </div>
          </div>
          ${(res.traps || [])
            .map((t) => `<div class="v2-trap ${t.startsWith("GOOD") ? "good" : ""}">${escHtml(t)}</div>`)
            .join("")}
        `;
      } catch (e) {
        $("v2-output").innerHTML = `<div class="v2-trap">Input error: ${escHtml(e.message)}</div>`;
      }
    };

    slot.querySelectorAll(".v2-preset-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const p = presets[parseInt(btn.dataset.idx, 10)];
        $("v2-aw").value = p.aWidth;
        $("v2-as").value = String(p.aSigned);
        $("v2-av").value = p.aVal;
        $("v2-op").value = p.op;
        $("v2-bw").value = p.bWidth;
        $("v2-bs").value = String(p.bSigned);
        $("v2-bv").value = p.bVal;
        $("v2-lw").value = p.lhsWidth;
        evalNow();
      });
    });

    ["v2-aw", "v2-as", "v2-av", "v2-op", "v2-bw", "v2-bs", "v2-bv", "v2-lw"].forEach((id) => {
      $(id).addEventListener("input", evalNow);
      $(id).addEventListener("change", evalNow);
    });

    evalNow();
  }

  // ---------- V1 Stratified Event-Scheduler Stepper (M5) ----------
  function renderV1Visualizer(slot) {
    const scenarios = [
      {
        id: "shift2",
        label: "1. 2-Stage Shift Register",
        bugTitle: "Buggy Blocking (=) — Collapses to 1 FF!",
        bugCode: "always_ff @(posedge clk) begin\n  q1 = d;   // executes & updates IMMEDIATELY\n  q2 = q1;  // reads NEW q1 (0xA5)!\nend",
        goodTitle: "Correct Nonblocking (<=) — True 2-Stage Pipeline",
        goodCode: "always_ff @(posedge clk) begin\n  q1 <= d;  // RHS evaluated now, commit in NBA\n  q2 <= q1; // reads OLD q1 (0x11)!\nend",
        steps: [
          {
            region: "0 · Pre-Clock",
            summary: "Steady state right before `posedge clk`. Input `d = 0xA5`, while flip-flops hold `q1 = 0x11` and `q2 = 0x00`.",
            bugRegs: [{ n: "d", v: "0xA5" }, { n: "q1", v: "0x11" }, { n: "q2", v: "0x00" }],
            goodRegs: [{ n: "d", v: "0xA5" }, { n: "q1", v: "0x11" }, { n: "q2", v: "0x00" }],
            bugActive: "Waiting for posedge clk...",
            bugNba: "(empty)",
            goodActive: "Waiting for posedge clk...",
            goodNba: "(empty)",
          },
          {
            region: "1 · Active Region",
            summary: "At `posedge clk`, the IEEE 1800 Active region runs! Blocking `=` evaluates RHS AND overwrites LHS immediately (`q1` becomes `0xA5`, so `q2 = q1` reads `0xA5`!). Nonblocking `<=` ONLY evaluates RHS (`d=0xA5`, old `q1=0x11`) and pushes updates to the NBA queue.",
            bugRegs: [{ n: "d", v: "0xA5" }, { n: "q1", v: "0xA5", cls: "changed" }, { n: "q2", v: "0xA5", cls: "corrupt" }],
            goodRegs: [{ n: "d", v: "0xA5" }, { n: "q1", v: "0x11" }, { n: "q2", v: "0x00" }],
            bugActive: "1) q1 = d (0xA5)  -> q1 updated NOW!\n2) q2 = q1 (0xA5) -> reads NEW q1!",
            bugNba: "(empty — blocking '=' never uses NBA)",
            goodActive: "1) eval RHS(d)  = 0xA5 -> enqueue NBA\n2) eval RHS(q1) = 0x11 -> enqueue NBA",
            goodNba: "[ q1 <= 0xA5,  q2 <= 0x11 ]",
          },
          {
            region: "2 · NBA Region",
            summary: "Active queue is empty, so the simulator advances to the Nonblocking Assignment (NBA) region. Every queued `<=` LHS commits atomically without interfering with any Active reads.",
            bugRegs: [{ n: "d", v: "0xA5" }, { n: "q1", v: "0xA5", cls: "changed" }, { n: "q2", v: "0xA5", cls: "corrupt" }],
            goodRegs: [{ n: "d", v: "0xA5" }, { n: "q1", v: "0xA5", cls: "ok" }, { n: "q2", v: "0x11", cls: "ok" }],
            bugActive: "(drained)",
            bugNba: "(nothing to commit)",
            goodActive: "(drained)",
            goodNba: "COMMIT: q1 := 0xA5,  q2 := 0x11",
          },
          {
            region: "3 · Post-Clock Verdict",
            summary: "Verdict: Blocking `=` collapsed two pipeline stages into ONE (`q2 == 0xA5`, losing `0x11`!). Nonblocking `<=` matches real edge-triggered silicon (`q1 == 0xA5, q2 == 0x11`). Follow Cummings' Rule #1: ALWAYS use `<=` in `always_ff`!",
            bugRegs: [{ n: "q1", v: "0xA5" }, { n: "q2", v: "0xA5 (WRONG!)", cls: "corrupt" }],
            goodRegs: [{ n: "q1", v: "0xA5 (OK)", cls: "ok" }, { n: "q2", v: "0x11 (OK)", cls: "ok" }],
            bugActive: "Synthesizer builds 1 FF feeding both q1 & q2!",
            bugNba: "FAIL — Pipeline delay destroyed",
            goodActive: "Synthesizer builds 2 FFs in series (D->q1->q2).",
            goodNba: "PASS — Exact 2-cycle shift register",
          },
        ],
      },
      {
        id: "swap",
        label: "2. Cross-Block Race (a↔b Swap)",
        bugTitle: "Buggy Blocking (=) — Simulator-Dependent Race!",
        bugCode: "always_ff @(posedge clk) a = b; // Block 1\nalways_ff @(posedge clk) b = a; // Block 2 (RACE!)",
        goodTitle: "Correct Nonblocking (<=) — Race-Free Atomic Swap",
        goodCode: "always_ff @(posedge clk) a <= b; // Block 1\nalways_ff @(posedge clk) b <= a; // Block 2 (SAFE)",
        steps: [
          {
            region: "0 · Pre-Clock",
            summary: "Two separate `always_ff` blocks intend to swap `a = 0x11` and `b = 0x22` on the same rising clock edge.",
            bugRegs: [{ n: "a", v: "0x11" }, { n: "b", v: "0x22" }],
            goodRegs: [{ n: "a", v: "0x11" }, { n: "b", v: "0x22" }],
            bugActive: "Both blocks wake up in arbitrary order...",
            bugNba: "(empty)",
            goodActive: "Both blocks wake up in arbitrary order...",
            goodNba: "(empty)",
          },
          {
            region: "1 · Active Region",
            summary: "IEEE 1800 lets simulators schedule Block 1 or Block 2 first! With `=`, if Block 1 runs first, `a` becomes `0x22` BEFORE Block 2 reads `a` — destroying `0x11`! With `<=`, BOTH blocks read the pre-clock values (`0x22` and `0x11`) regardless of execution order!",
            bugRegs: [{ n: "a", v: "0x22", cls: "changed" }, { n: "b", v: "0x22", cls: "corrupt" }],
            goodRegs: [{ n: "a", v: "0x11" }, { n: "b", v: "0x22" }],
            bugActive: "Block 1 runs first: a = b (0x22)\nBlock 2 runs next : b = a (0x22!) -> 0x11 LOST!",
            bugNba: "(empty)",
            goodActive: "Block 1: RHS(b)=0x22 -> NBA\nBlock 2: RHS(a)=0x11 -> NBA (order-independent!)",
            goodNba: "[ a <= 0x22,  b <= 0x11 ]",
          },
          {
            region: "2 · NBA Region",
            summary: "In the NBA region, `a` and `b` commit simultaneously to `0x22` and `0x11`. Meanwhile, the blocking version already lost `0x11` (or `0x22` on another simulator!).",
            bugRegs: [{ n: "a", v: "0x22", cls: "corrupt" }, { n: "b", v: "0x22", cls: "corrupt" }],
            goodRegs: [{ n: "a", v: "0x22", cls: "ok" }, { n: "b", v: "0x11", cls: "ok" }],
            bugActive: "(drained)",
            bugNba: "(nothing to commit)",
            goodActive: "(drained)",
            goodNba: "COMMIT: a := 0x22,  b := 0x11",
          },
          {
            region: "3 · Post-Clock Verdict",
            summary: "Verdict: Blocking `=` across clocked blocks creates a **simulation–synthesis mismatch** (Verilator, Icarus, and VCS can even produce different results, while silicon swaps cleanly!). Nonblocking `<=` guarantees deterministic, race-free hardware modeling.",
            bugRegs: [{ n: "a", v: "0x22" }, { n: "b", v: "0x22 (RACE BUG!)", cls: "corrupt" }],
            goodRegs: [{ n: "a", v: "0x22 (OK)", cls: "ok" }, { n: "b", v: "0x11 (OK)", cls: "ok" }],
            bugActive: "Non-deterministic across simulators!",
            bugNba: "FAIL — Classic IEEE 1800 race condition",
            goodActive: "100% deterministic across all EDA tools.",
            goodNba: "PASS — Atomic register exchange",
          },
        ],
      },
      {
        id: "rs5_ce",
        label: "3. RS5 Registered Chip-Enable (RS5_3.pdf)",
        bugTitle: "Buggy Combinational Mux Select (1-Cycle Early!)",
        bugCode: "// Cycle N: addr=0x9000_0000 -> enable_periph=1\n// Cycle N+1: addr=0x0000_0004 -> enable_periph=0!\nassign data_i = enable_periph ? periph_q : ram_q;",
        goodTitle: "RS5 Fix: Registered enable_periph_r (Aligned!)",
        goodCode: "always_ff @(posedge clk) enable_periph_r <= enable_periph;\n// Cycle N+1: enable_periph_r==1 aligns with periph_q!\nassign data_i = enable_periph_r ? periph_q : ram_q;",
        steps: [
          {
            region: "0 · Pre-Clock (End of Cycle N)",
            summary: "CPU issues a Load from `0x9000_0008`. Combinational `enable_periph` is `1`, telling `periph.sv` to capture its read result on the upcoming clock edge.",
            bugRegs: [{ n: "enable_periph", v: "1" }, { n: "periph_q", v: "0x0000" }, { n: "data_i", v: "0x0000" }],
            goodRegs: [{ n: "enable_periph", v: "1" }, { n: "enable_periph_r", v: "0" }, { n: "periph_q", v: "0x0000" }],
            bugActive: "Address = 0x9000_0008 (peripheral read request)",
            bugNba: "(periph_q <= 0xBEEF pending at edge)",
            goodActive: "Address = 0x9000_0008 (peripheral read request)",
            goodNba: "(enable_periph_r <= 1, periph_q <= 0xBEEF pending)",
          },
          {
            region: "1 · Active Region (Cycle N+1 Edge)",
            summary: "At `posedge clk`, CPU advances its address to the next RAM fetch (`0x0000_0004`), so combinational `enable_periph` immediately drops to `0`! Meanwhile `periph_q` and `enable_periph_r` are queued in NBA.",
            bugRegs: [{ n: "enable_periph", v: "0 (DROPPED!)", cls: "corrupt" }, { n: "periph_q", v: "0x0000" }, { n: "data_i", v: "ram_q" }],
            goodRegs: [{ n: "enable_periph", v: "0" }, { n: "enable_periph_r", v: "0 -> NBA" }, { n: "periph_q", v: "0x0000 -> NBA" }],
            bugActive: "New addr=0x0000_0004 -> enable_periph := 0",
            bugNba: "[ periph_q <= 0xBEEF ]",
            goodActive: "New addr=0x0000_0004 -> enable_periph := 0",
            goodNba: "[ enable_periph_r <= 1,  periph_q <= 0xBEEF ]",
          },
          {
            region: "2 · NBA Region (Cycle N+1 Commit)",
            summary: "NBA commits `periph_q := 0xBEEF` AND `enable_periph_r := 1` together! Now the combinational read-data mux re-evaluates in the Active feedback loop.",
            bugRegs: [{ n: "enable_periph", v: "0", cls: "corrupt" }, { n: "periph_q", v: "0xBEEF" }, { n: "data_i", v: "ram_q (WRONG!)", cls: "corrupt" }],
            goodRegs: [{ n: "enable_periph_r", v: "1", cls: "ok" }, { n: "periph_q", v: "0xBEEF", cls: "ok" }, { n: "data_i", v: "0xBEEF", cls: "ok" }],
            bugActive: "Mux sees enable_periph==0 -> picks stale ram_q!",
            bugNba: "periph_q := 0xBEEF (ignored by mux!)",
            goodActive: "Mux sees enable_periph_r==1 -> selects periph_q!",
            goodNba: "COMMIT: enable_periph_r := 1, periph_q := 0xBEEF",
          },
          {
            region: "3 · Post-Clock Verdict (RS5_3.pdf Slide 27)",
            summary: "Verdict: Every synchronous memory/peripheral in `RS5` (`RAM_mem`, `rtc`, `plic`, `periph`) returns read data 1 cycle after its address phase — so the read-data mux MUST select on the **registered** chip-enable (`enable_*_r`)!",
            bugRegs: [{ n: "CPU receives", v: "ram_q (CORRUPTED)", cls: "corrupt" }],
            goodRegs: [{ n: "CPU receives", v: "0xBEEF (EXACT!)", cls: "ok" }],
            bugActive: "Classic off-by-one bus timing bug.",
            bugNba: "FAIL — Read-data mux misaligned by 1 cycle",
            goodActive: "Exact pattern used in sim/testbench.sv!",
            goodNba: "PASS — Synchronous read-mux alignment verified",
          },
        ],
      },
    ];

    let scenIdx = 0;
    let stepIdx = 0;

    const draw = () => {
      const sc = scenarios[scenIdx];
      const st = sc.steps[stepIdx];
      slot.innerHTML = `
        <div class="v2-card">
          <div class="v2-head">
            <div>
              <div class="tc-tag">CONCEPT VISUALIZER V1 · IEEE 1800 CLAUSE 4.4 STRATIFIED EVENT SCHEDULER</div>
              <h3 style="margin:2px 0 0; font-family:var(--font-head);">Interactive Blocking (=) vs. Nonblocking (&lt;=) Event-Queue Stepper</h3>
              <p class="muted" style="margin:2px 0 0;">Step through Active and NBA simulation regions side-by-side to see exactly why Cummings' Rule #1 prevents race conditions and pipeline collapse.</p>
            </div>
            <div class="viz-pill-row">
              ${scenarios.map((s, i) => `<button type="button" class="viz-pill ${i === scenIdx ? "active" : ""}" data-v1-scen="${i}">${escHtml(s.label)}</button>`).join("")}
            </div>
          </div>

          <div class="viz-toolbar">
            <div class="viz-step-strip" style="flex:1; margin-bottom:0;">
              ${sc.steps.map((s, i) => `<button type="button" class="viz-step-btn ${i === stepIdx ? "active" : i < stepIdx ? "done" : ""}" data-v1-step="${i}">${escHtml(s.region)}</button>`).join("")}
            </div>
            <div class="viz-pill-row">
              <button type="button" class="btn-ghost-sm" id="v1-reset">⏮ Reset</button>
              <button type="button" class="btn-ghost-sm" id="v1-prev" ${stepIdx === 0 ? "disabled" : ""}>← Prev</button>
              <button type="button" class="btn-ghost-sm" id="v1-next" ${stepIdx === sc.steps.length - 1 ? "disabled" : ""}>Next →</button>
            </div>
          </div>

          <div class="v2-trap ${stepIdx === sc.steps.length - 1 ? "good" : ""}" style="margin:0 0 12px;">
            ${renderRichText(st.summary)}
          </div>

          <div class="v1-compare-grid">
            <div class="v1-pane bug">
              <div class="v1-pane-head"><span>❌ ${escHtml(sc.bugTitle)}</span></div>
              <pre class="tc-code" style="margin:0 0 8px;">${escHtml(sc.bugCode)}</pre>
              <div class="v1-reg-row">
                ${st.bugRegs.map((r) => `<span class="v1-reg-chip ${r.cls || ""}">${escHtml(r.n)} = ${escHtml(r.v)}</span>`).join("")}
              </div>
              <div class="v1-queue-box"><strong>Active Region:</strong><br/>${escHtml(st.bugActive).replace(/\n/g, "<br/>")}</div>
              <div class="v1-queue-box"><strong>NBA Queue:</strong> ${escHtml(st.bugNba)}</div>
            </div>
            <div class="v1-pane good">
              <div class="v1-pane-head"><span>✅ ${escHtml(sc.goodTitle)}</span></div>
              <pre class="tc-code" style="margin:0 0 8px;">${escHtml(sc.goodCode)}</pre>
              <div class="v1-reg-row">
                ${st.goodRegs.map((r) => `<span class="v1-reg-chip ${r.cls || ""}">${escHtml(r.n)} = ${escHtml(r.v)}</span>`).join("")}
              </div>
              <div class="v1-queue-box"><strong>Active Region:</strong><br/>${escHtml(st.goodActive).replace(/\n/g, "<br/>")}</div>
              <div class="v1-queue-box"><strong>NBA Queue:</strong> ${escHtml(st.goodNba)}</div>
            </div>
          </div>
        </div>
      `;

      slot.querySelectorAll("[data-v1-scen]").forEach((b) => {
        b.addEventListener("click", () => { scenIdx = parseInt(b.dataset.v1Scen, 10); stepIdx = 0; draw(); });
      });
      slot.querySelectorAll("[data-v1-step]").forEach((b) => {
        b.addEventListener("click", () => { stepIdx = parseInt(b.dataset.v1Step, 10); draw(); });
      });
      $("v1-reset").addEventListener("click", () => { stepIdx = 0; draw(); });
      $("v1-prev").addEventListener("click", () => { if (stepIdx > 0) { stepIdx--; draw(); } });
      $("v1-next").addEventListener("click", () => { if (stepIdx < sc.steps.length - 1) { stepIdx++; draw(); } });
    };

    draw();
  }

  // ---------- V3 RS5 4-Stage Pipeline & 6-Event Interrupt Explorer (M14) ----------
  function renderV3Visualizer(slot) {
    const insts = [
      { id: "I0", asm: "LW    x5, 0(x10)", stages: ["IF", "ID", "XU", "WB", "", "", "", "", ""] },
      { id: "I1", asm: "ADD   x6, x5, x2", stages: ["", "IF", "STALL", "ID", "XU", "WB", "", "", ""] },
      { id: "I2", asm: "NOR   x7, x6, x3", stages: ["", "", "", "IF", "ID", "XU", "WB", "", ""] },
      { id: "I3", asm: "BEQ   x7, x0, +8", stages: ["", "", "", "", "IF", "ID", "XU", "WB", ""] },
      { id: "I4", asm: "ADDI  x9, x0, 99", stages: ["", "", "", "", "", "IF", "FLUSH", "", ""] },
      { id: "I5", asm: "ADD8S x8, x6, x7", stages: ["", "", "", "", "", "", "IF", "ID", "XU"] },
    ];
    const pipeNotes = [
      { c: 1, title: "Cycle 1 — Fetch LW", sigs: "stall=0 | jump_o=0 | rd_we=0", desc: "`fetch.sv` fetches `I0: LW x5, 0(x10)` from instruction RAM (`instruction_address_o = PC`)." },
      { c: 2, title: "Cycle 2 — Decode LW, Fetch ADD", sigs: "stall=0 | rs1=x10 | rd_id=x5", desc: "`decode.sv` decodes `LW` and reads `x10` from `regbank.sv`; `fetch.sv` pulls `I1: ADD x6, x5, x2`." },
      { c: 3, title: "Cycle 3 — LOAD-USE STALL BUBBLE!", sigs: "stall=1 (load_hazard) | hold_o=1 | XU=LW", desc: "Hazard! `I0 (LW)` is only computing address `x10+0` in `XU` (RAM data arrives in `WB`), while `I1 (ADD)` needs `x5` in `ID`. RS5 asserts `stall` for 1 cycle, holding `IF`/`ID`!" },
      { c: 4, title: "Cycle 4 — LW Retires + WB→ID/XU Bypass", sigs: "stall=0 | wb_we=1 (x5) | fwd_rs1=WB", desc: "`I0 (LW)` returns RAM data in `WB` and writes `x5`; `I1 (ADD)` un-stalls through `ID` with fresh `x5`, while custom `I2: NOR x7, x6, x3` enters `IF`!" },
      { c: 5, title: "Cycle 5 — ADD Executes, NOR Decodes", sigs: "XU=ADD (x6) | ID=NOR (rs1=x6) | IF=BEQ", desc: "`I1 (ADD)` computes `x5 + x2` in `execute.sv`; `I2 (NOR)` enters `decode.sv` (producing `RS5_pkg::NOR`); `I3 (BEQ)` enters `IF`." },
      { c: 6, title: "Cycle 6 — Custom NOR Executes (Forward x6!)", sigs: "fwd_rs1=WB->XU | XU=NOR (~(x6|x3)==0)", desc: "`I2 (NOR)` receives forwarded `x6` and executes `~(op1 | op2)` in `execute.sv`, producing `x7 = 0`. `I3 (BEQ)` decodes while `I4 (ADDI)` is speculatively fetched." },
      { c: 7, title: "Cycle 7 — TAKEN BRANCH FLUSHES I4!", sigs: "jump_o=1 | flush_id=1 | PC<=target(I5)", desc: "`I3 (BEQ x7, x0, +8)` evaluates `x7 == 0` as TAKEN in `execute.sv`! `jump_o` redirects `fetch.sv` to branch target `I5: ADD8S` and **flushes** speculative `I4 (ADDI)` into a `NOP`!" },
      { c: 8, title: "Cycle 8 — Branch Target ADD8S Decodes", sigs: "jump_o=0 | ID=ADD8S (RS5_2.pdf SIMD)", desc: "Flushed `I4` never reaches `XU`/`WB` (architectural `x9` untouched!). Custom `I5: ADD8S x8, x6, x7` decodes 4 packed 8-bit saturating lanes." },
      { c: 9, title: "Cycle 9 — Custom ADD8S Executes in XU", sigs: "XU=ADD8S (4x8b saturating) | clean flow", desc: "`execute.sv` computes 4 independent unsigned 8-bit saturating additions in parallel (`RS5_2.pdf` custom instruction) — full pipeline throughput restored!" },
    ];

    const irqEvents = [
      {
        ev: "Event 1 · MMIO Write",
        activeBlocks: ["cpu", "bus", "periph"],
        cpu: "Executes `SW` to `0x9000_0000` (operand A) & `0x9000_0004` (operand B).",
        bus: "`addr[31:28]==4'h9` → `enable_periph=1`, `we=4'b1111`.",
        periph: "FSM `IDLE → BUSY`: latches `a_reg`, `b_reg`, starts computation.",
        plic: "`IP = 0`, `irq_o = 0` (idle).",
        summary: "**Event 1 (`RS5_3.pdf` Slide 30):** CPU writes operands to MMIO region `0x9xxx_xxxx`. Combinational upper-nibble decode asserts `enable_periph`, kicking `periph.sv` from `IDLE` to `BUSY`.",
      },
      {
        ev: "Event 2 · Parallel Compute",
        activeBlocks: ["cpu", "periph"],
        cpu: "Continues running main firmware (non-blocking accelerator!).",
        bus: "Decodes `enable_ram=1` for normal instructions/data.",
        periph: "FSM `BUSY`: iterates multi-cycle datapath (e.g., dot-product MAC).",
        plic: "`IP = 0`, `irq_o = 0`.",
        summary: "**Event 2 (`RS5_3.pdf` Slide 31):** Because `periph.sv` is an autonomous FSMD, the RS5 core does not stall — it runs other work while the hardware accelerator crunches numbers.",
      },
      {
        ev: "Event 3 · IRQ Raised",
        activeBlocks: ["periph", "plic"],
        cpu: "Still running main loop (unaware until PLIC propagates).",
        bus: "Idle / normal RAM fetches.",
        periph: "FSM `BUSY → DONE`: latches `result_reg` and asserts `periph_irq_o = 1`!",
        plic: "Latches interrupt pending bit `IP[1] <= 1`.",
        summary: "**Event 3 (`RS5_3.pdf` Slide 32):** `periph.sv` finishes, transitions to `DONE`, and raises `periph_irq_o`. `plic.sv` captures the rising request into its Pending register (`IP`).",
      },
      {
        ev: "Event 4 · CPU Traps to ISR",
        activeBlocks: ["cpu", "plic"],
        cpu: "CSR traps: `MEPC <= PC`, `MCAUSE <= 0x8000_000B`, jumps to `MTVEC`!",
        bus: "Fetches first instruction of ISR handler.",
        periph: "Holds `DONE` state & `periph_irq_o = 1` waiting for acknowledge.",
        plic: "Evaluates `(IP & IE) != 0` → asserts `irq_o = 1` to RS5!",
        summary: "**Event 4 (`RS5_3.pdf` Slide 33):** With `IE[1] == 1` and `MSTATUS.MIE == 1`, `plic.sv` drives `irq_o = 1`. RS5's `csr_bank.sv` saves `MEPC` and vectors cleanly to the interrupt service routine.",
      },
      {
        ev: "Event 5 · Claim & MMIO Read",
        activeBlocks: ["cpu", "bus", "periph", "plic"],
        cpu: "ISR reads PLIC `CLAIM` (`0x4000_0004`), then `LW` result at `0x9000_0008`.",
        bus: "Registered `enable_periph_r == 1` aligns `periph_data_out` onto `data_i`!",
        periph: "Drives `result_reg` onto `data_o` during synchronous read.",
        plic: "Returns winning IRQ ID `1` on `CLAIM` read.",
        summary: "**Event 5 (`RS5_3.pdf` Slide 34):** The ISR claims IRQ 1 from PLIC and loads the accelerator's computed result via `0x9000_0008` — relying on registered `enable_periph_r` for exact read-mux timing!",
      },
      {
        ev: "Event 6 · Complete, iack & MRET",
        activeBlocks: ["cpu", "periph", "plic"],
        cpu: "Writes `1` to PLIC `COMPLETE` (`0x4000_0004`), then executes `MRET` → resumes `MEPC`!",
        bus: "`enable_plic=1` during write, then returns to RAM.",
        periph: "Sees `iack_i == 1` → clears `periph_irq_o <= 0`, FSM `DONE → IDLE`!",
        plic: "Clears `IP[1] <= 0`, pulses `iack_o[1] = 1` to `periph.sv`!",
        summary: "**Event 6 (`RS5_3.pdf` Slide 35):** Writing PLIC `COMPLETE` pulses `iack_o` back to `periph.sv`, cleanly resetting the peripheral to `IDLE` so no duplicate phantom interrupt ever fires after `MRET`!",
      },
    ];

    let mode = "pipe"; // "pipe" | "irq"
    let cyc = 0; // 0..8
    let evIdx = 0; // 0..5

    const draw = () => {
      if (mode === "pipe") {
        const cur = pipeNotes[cyc];
        const stageMap = { IF: null, ID: null, XU: null, WB: null };
        let special = { IF: "", ID: "", XU: "", WB: "" };
        insts.forEach((ins) => {
          const st = ins.stages[cyc];
          if (st === "IF" || st === "ID" || st === "XU" || st === "WB") {
            stageMap[st] = ins;
          } else if (st === "STALL") {
            stageMap.ID = ins;
            special.ID = "stall";
          } else if (st === "FLUSH") {
            stageMap.ID = ins;
            special.ID = "flush";
          }
        });

        slot.innerHTML = `
          <div class="v2-card">
            <div class="v2-head">
              <div>
                <div class="tc-tag">CONCEPT VISUALIZER V3 · GAPH-PUCRS RS5 PROCESSOR &amp; SOC</div>
                <h3 style="margin:2px 0 0; font-family:var(--font-head);">Interactive RS5 4-Stage Pipeline &amp; 6-Event Interrupt Explorer</h3>
                <p class="muted" style="margin:2px 0 0;">Step cycle-by-cycle through <code>IF → ID → XU → WB</code> hazards (load-use stall, forwarding, branch flush) or switch to the <code>RS5_3.pdf</code> 6-Event PLIC/MMIO sequence.</p>
              </div>
              <div class="viz-pill-row">
                <button type="button" class="viz-pill active" data-v3-mode="pipe">A. 4-Stage Pipeline (IF→ID→XU→WB)</button>
                <button type="button" class="viz-pill" data-v3-mode="irq">B. 6-Event MMIO &amp; PLIC Interrupt Flow</button>
              </div>
            </div>

            <div class="viz-toolbar">
              <div class="viz-pill-row">
                ${pipeNotes.map((p, i) => `<button type="button" class="viz-pill ${i === cyc ? "active" : ""}" data-v3-cyc="${i}">C${p.c}</button>`).join("")}
              </div>
              <div class="viz-pill-row">
                <button type="button" class="btn-ghost-sm" id="v3-reset">⏮ Reset</button>
                <button type="button" class="btn-ghost-sm" id="v3-prev" ${cyc === 0 ? "disabled" : ""}>← Prev</button>
                <button type="button" class="btn-ghost-sm" id="v3-next" ${cyc === pipeNotes.length - 1 ? "disabled" : ""}>Next →</button>
              </div>
            </div>

            <div class="v2-trap good" style="margin:0 0 12px;">
              <strong>${escHtml(cur.title)}</strong> · <code>${escHtml(cur.sigs)}</code><br/>
              ${renderRichText(cur.desc)}
            </div>

            <div class="v3-stage-grid">
              ${[
                { k: "IF", lbl: "IF · fetch.sv" },
                { k: "ID", lbl: "ID · decode.sv" },
                { k: "XU", lbl: "XU · execute.sv" },
                { k: "WB", lbl: "WB · retire.sv" },
              ].map((s) => {
                const ins = stageMap[s.k];
                const sp = special[s.k];
                const badge = sp === "stall" ? " ⏸ STALL" : sp === "flush" ? " ✕ FLUSHED" : "";
                return `
                  <div class="v3-stage-card ${sp}">
                    <div class="v3-stage-title">${escHtml(s.lbl)}${badge}</div>
                    <div class="v3-stage-inst">${ins ? escHtml(ins.id + ": " + ins.asm) : "— bubble / idle —"}</div>
                  </div>
                `;
              }).join("")}
            </div>

            <div class="v3-matrix-wrap">
              <table class="v3-matrix">
                <thead>
                  <tr>
                    <th class="inst-col">Instruction</th>
                    ${pipeNotes.map((p, i) => `<th class="${i === cyc ? "cur-col" : ""}">C${p.c}</th>`).join("")}
                  </tr>
                </thead>
                <tbody>
                  ${insts.map((ins) => `
                    <tr>
                      <td class="inst-col">${escHtml(ins.id + ": " + ins.asm)}</td>
                      ${ins.stages.map((st, i) => `<td class="${st ? "v3-cell-" + st : ""} ${i === cyc ? "cur-col" : ""}">${escHtml(st || "·")}</td>`).join("")}
                    </tr>
                  `).join("")}
                </tbody>
              </table>
            </div>
          </div>
        `;

        slot.querySelectorAll("[data-v3-mode]").forEach((b) => b.addEventListener("click", () => { mode = b.dataset.v3Mode; draw(); }));
        slot.querySelectorAll("[data-v3-cyc]").forEach((b) => b.addEventListener("click", () => { cyc = parseInt(b.dataset.v3Cyc, 10); draw(); }));
        $("v3-reset").addEventListener("click", () => { cyc = 0; draw(); });
        $("v3-prev").addEventListener("click", () => { if (cyc > 0) { cyc--; draw(); } });
        $("v3-next").addEventListener("click", () => { if (cyc < pipeNotes.length - 1) { cyc++; draw(); } });
      } else {
        const cur = irqEvents[evIdx];
        const isAct = (b) => cur.activeBlocks.includes(b) ? "active-blk" : "";
        slot.innerHTML = `
          <div class="v2-card">
            <div class="v2-head">
              <div>
                <div class="tc-tag">CONCEPT VISUALIZER V3 · RS5_3.PDF 6-EVENT MMIO &amp; PLIC INTERRUPT TRACE</div>
                <h3 style="margin:2px 0 0; font-family:var(--font-head);">Interactive RS5 4-Stage Pipeline &amp; 6-Event Interrupt Explorer</h3>
                <p class="muted" style="margin:2px 0 0;">Trace the exact 6-event hardware handshake between RS5 CPU, MMIO Bus Decode, <code>periph.sv</code> FSMD, and <code>plic.sv</code> from <code>RS5_3.pdf</code>.</p>
              </div>
              <div class="viz-pill-row">
                <button type="button" class="viz-pill" data-v3-mode="pipe">A. 4-Stage Pipeline (IF→ID→XU→WB)</button>
                <button type="button" class="viz-pill active" data-v3-mode="irq">B. 6-Event MMIO &amp; PLIC Interrupt Flow</button>
              </div>
            </div>

            <div class="viz-toolbar">
              <div class="viz-step-strip" style="flex:1; margin-bottom:0;">
                ${irqEvents.map((e, i) => `<button type="button" class="viz-step-btn ${i === evIdx ? "active" : i < evIdx ? "done" : ""}" data-v3-ev="${i}">${escHtml(e.ev)}</button>`).join("")}
              </div>
              <div class="viz-pill-row">
                <button type="button" class="btn-ghost-sm" id="v3-ev-reset">⏮ Reset</button>
                <button type="button" class="btn-ghost-sm" id="v3-ev-prev" ${evIdx === 0 ? "disabled" : ""}>← Prev</button>
                <button type="button" class="btn-ghost-sm" id="v3-ev-next" ${evIdx === irqEvents.length - 1 ? "disabled" : ""}>Next →</button>
              </div>
            </div>

            <div class="v2-trap good" style="margin:0 0 12px;">
              ${renderRichText(cur.summary)}
            </div>

            <div class="v3-stage-grid">
              <div class="v3-stage-card ${isAct("cpu")}">
                <div class="v3-stage-title">1. RS5 CPU · rtl/RS5.sv</div>
                <div class="v3-stage-inst">Core &amp; CSRs</div>
                <div class="v3-stage-note">${renderRichText(cur.cpu)}</div>
              </div>
              <div class="v3-stage-card ${isAct("bus")}">
                <div class="v3-stage-title">2. SoC Bus · testbench.sv</div>
                <div class="v3-stage-inst">Decode &amp; enable_*_r</div>
                <div class="v3-stage-note">${renderRichText(cur.bus)}</div>
              </div>
              <div class="v3-stage-card ${isAct("periph")}">
                <div class="v3-stage-title">3. Peripheral · periph.sv</div>
                <div class="v3-stage-inst">FSMD Accelerator</div>
                <div class="v3-stage-note">${renderRichText(cur.periph)}</div>
              </div>
              <div class="v3-stage-card ${isAct("plic")}">
                <div class="v3-stage-title">4. PLIC · rtl/plic.sv</div>
                <div class="v3-stage-inst">IRQ / iack Controller</div>
                <div class="v3-stage-note">${renderRichText(cur.plic)}</div>
              </div>
            </div>
          </div>
        `;

        slot.querySelectorAll("[data-v3-mode]").forEach((b) => b.addEventListener("click", () => { mode = b.dataset.v3Mode; draw(); }));
        slot.querySelectorAll("[data-v3-ev]").forEach((b) => b.addEventListener("click", () => { evIdx = parseInt(b.dataset.v3Ev, 10); draw(); }));
        $("v3-ev-reset").addEventListener("click", () => { evIdx = 0; draw(); });
        $("v3-ev-prev").addEventListener("click", () => { if (evIdx > 0) { evIdx--; draw(); } });
        $("v3-ev-next").addEventListener("click", () => { if (evIdx < irqEvents.length - 1) { evIdx++; draw(); } });
      }
    };

    draw();
  }

  // ---------- Workbench & Exercises ----------
  function renderExerciseStrip(m) {
    const strip = $("exercise-strip");
    strip.innerHTML = (m.exercises || [])
      .map((eid) => {
        const ex = getExercise(eid);
        const done = state.completed.has(eid);
        return `
          <button type="button" class="ex-pill kind-${ex.kind} ${eid === state.currentExerciseId ? "active" : ""}" data-eid="${eid}">
            ${done ? '<span class="ex-check">✓</span>' : ""}
            <span>${escHtml(ex.code)}</span>
            <span class="ex-kind">${escHtml(ex.badge)}</span>
          </button>
        `;
      })
      .join("");

    strip.querySelectorAll(".ex-pill").forEach((btn) => {
      btn.addEventListener("click", () => loadExercise(btn.dataset.eid));
    });
  }

  function renderConceptWorkbench(ex, lastResult = null) {
    const slot = $("concept-workbench");
    if (!state.conceptAnswers[ex.id]) state.conceptAnswers[ex.id] = {};
    const saved = state.conceptAnswers[ex.id];
    const resMap = {};
    if (lastResult && Array.isArray(lastResult.results)) {
      lastResult.results.forEach((r) => { resMap[r.id] = r; });
    }
    const mod = getModule(ex.moduleId);
    const nextHdlId = mod && mod.exercises && mod.exercises.length > 1 ? mod.exercises[1] : null;

    slot.innerHTML = `
      <div class="concept-header-card">
        <div class="concept-header-top">
          <h3>📝 ${escHtml(ex.code)} · ${renderRichText(ex.title)}</h3>
          <span class="mb-code">${escHtml(ex.badge)} · ${escHtml(ex.difficulty)} · ${(ex.questions || []).length} Questions</span>
        </div>
        <div class="concept-sources">Sources: ${escHtml(ex.sources || "")}</div>
        <div class="ex-stmt">${renderRichText(ex.statement)}</div>
        <details class="ex-details">
          <summary>💡 Engineering Intuition &amp; Progressive Hints (${(ex.hints || []).length})</summary>
          <p style="margin:6px 0;">${renderRichText(ex.intuition || "")}</p>
          <ul>${(ex.hints || []).map((h) => `<li>${renderRichText(h)}</li>`).join("")}</ul>
        </details>
      </div>

      ${
        lastResult
          ? `<div class="run-status-banner ${lastResult.passed ? "pass" : "fail"}" style="margin-bottom:0;">
              <span>${lastResult.passed ? "✅" : "❌"} ${escHtml(lastResult.summary)}</span>
              ${nextHdlId && lastResult.passed ? `<button type="button" class="btn-ghost-sm" id="cc-btn-next-hdl">Continue to ${escHtml(nextHdlId)} HDL Lab →</button>` : ""}
            </div>`
          : ""
      }

      <div class="cq-list">
        ${(ex.questions || [])
          .map((q, idx) => {
            const qr = resMap[q.id];
            const cardCls = qr ? (qr.correct ? "pass" : "fail") : "";
            const val = saved[q.id];
            let inputHtml = "";
            if (q.type === "mcq") {
              inputHtml = `<div class="cq-options">
                ${q.options
                  .map((opt, oi) => {
                    const checked = String(val) === String(oi);
                    return `
                      <label class="cq-option ${checked ? "selected" : ""}">
                        <input type="radio" name="cq_${escHtml(ex.id)}_${escHtml(q.id)}" value="${oi}" data-cq-id="${escHtml(q.id)}" ${checked ? "checked" : ""} />
                        <span>${renderRichText(opt)}</span>
                      </label>
                    `;
                  })
                  .join("")}
              </div>`;
            } else {
              inputHtml = `
                <input type="text" class="cq-input" data-cq-text="${escHtml(q.id)}" value="${escHtml(val ?? "")}" placeholder="${escHtml(q.placeholder || "Enter your answer...")}" autocomplete="off" spellcheck="false" />
              `;
            }
            return `
              <article class="cq-card ${cardCls}">
                <div class="cq-head">
                  <span class="cq-num">QUESTION ${idx + 1} OF ${(ex.questions || []).length}</span>
                  <span class="cq-src">${escHtml(q.source || "")}</span>
                </div>
                <div class="cq-prompt">${renderRichText(q.prompt)}</div>
                ${q.code ? `<pre class="tc-code" style="margin:0 0 10px;">${escHtml(q.code)}</pre>` : ""}
                ${inputHtml}
                ${
                  qr
                    ? `<div class="cq-feedback ${qr.correct ? "pass" : "fail"}">
                        <strong>${qr.correct ? "✓ Correct!" : "✕ Not quite — Expected: " + escHtml(qr.expected)}</strong><br/>
                        ${renderRichText(qr.explanation)}
                      </div>`
                    : ""
                }
              </article>
            `;
          })
          .join("")}
      </div>

      <div class="concept-actions">
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
          <button type="button" class="btn-primary-lg" id="cc-btn-check">▶ Check Concept Answers</button>
          <button type="button" class="btn-secondary-lg" id="cc-btn-reset">↺ Reset</button>
          <button type="button" class="btn-secondary-lg" id="cc-btn-reveal">💡 Reveal Answers</button>
        </div>
        ${nextHdlId ? `<button type="button" class="btn-secondary-lg" id="cc-btn-skip-hdl">Skip to ${escHtml(nextHdlId)} HDL Lab →</button>` : ""}
      </div>
    `;

    slot.querySelectorAll("input[type='radio'][data-cq-id]").forEach((inp) => {
      inp.addEventListener("change", () => {
        saved[inp.dataset.cqId] = parseInt(inp.value, 10);
        inp.closest(".cq-options").querySelectorAll(".cq-option").forEach((lbl) => {
          lbl.classList.toggle("selected", lbl.querySelector("input").checked);
        });
      });
    });

    slot.querySelectorAll("input[data-cq-text]").forEach((inp) => {
      inp.addEventListener("input", () => {
        saved[inp.dataset.cqText] = inp.value;
      });
    });

    $("cc-btn-check").addEventListener("click", async () => {
      try {
        const res = await apiPost("/api/check_concept", {
          exerciseId: ex.id,
          answers: saved,
        });
        if (res.completed) {
          state.completed = new Set(res.completed);
          updateMastery();
          renderRail($("rail-search").value);
          if (mod) renderExerciseStrip(mod);
        }
        renderConceptWorkbench(ex, res);
      } catch (e) {
        alert("Concept check error: " + e.message);
      }
    });

    $("cc-btn-reset").addEventListener("click", () => {
      state.conceptAnswers[ex.id] = {};
      renderConceptWorkbench(ex, null);
    });

    $("cc-btn-reveal").addEventListener("click", () => {
      (ex.questions || []).forEach((q) => {
        if (q.type === "mcq") {
          saved[q.id] = q.answerIndex;
        } else {
          saved[q.id] = (q.acceptedAnswers && q.acceptedAnswers[0]) || "";
        }
      });
      renderConceptWorkbench(ex, null);
    });

    const nextBtn = $("cc-btn-next-hdl");
    if (nextBtn && nextHdlId) nextBtn.addEventListener("click", () => loadExercise(nextHdlId));
    const skipBtn = $("cc-btn-skip-hdl");
    if (skipBtn && nextHdlId) skipBtn.addEventListener("click", () => loadExercise(nextHdlId));
  }

  function loadExercise(exId) {
    const ex = getExercise(exId);
    if (!ex) return;
    state.currentExerciseId = exId;

    // Update strip active class
    document.querySelectorAll(".ex-pill").forEach((b) => {
      b.classList.toggle("active", b.dataset.eid === exId);
    });

    if (ex.kind === "concept") {
      $("wb-tiling-bar").classList.add("hidden");
      $("hdl-workbench").classList.add("hidden");
      $("concept-workbench").classList.remove("hidden");
      renderConceptWorkbench(ex, null);
      return;
    }

    $("wb-tiling-bar").classList.remove("hidden");
    $("concept-workbench").classList.add("hidden");
    $("hdl-workbench").classList.remove("hidden");
    const buf = ensureBuffers(ex);

    // Render brief card
    const card = $("ex-brief-card");
    const editLabel = ex.editTarget === "tb" ? "Edit `tb.sv`" : "Edit `dut.sv`";
    card.innerHTML = `
      <div class="ex-brief-head">
        <h3>${escHtml(ex.code)} · ${renderRichText(ex.title)}</h3>
        <div style="display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
          <span class="mb-code">${escHtml(ex.badge)} · ${escHtml(ex.difficulty)} · ${renderRichText(editLabel)}</span>
          <button type="button" class="btn-brief-fold" id="btn-toggle-brief" title="Fold or expand exercise brief to give Code Editor more height">${state.layout.briefCollapsed ? "▸ Brief" : "▾ Fold"}</button>
        </div>
      </div>
      <div class="ex-stmt">${renderRichText(ex.statement)}</div>
      ${
        ex.vhdlBridge
          ? `<div class="vhdl-callout" style="margin-bottom:8px;"><strong>VHDL Bridge:</strong> ${renderRichText(ex.vhdlBridge)}</div>`
          : ""
      }
      <details class="ex-details">
        <summary>💡 Engineering Intuition &amp; Progressive Hints (${(ex.hints || []).length})</summary>
        <p style="margin:6px 0;">${renderRichText(ex.intuition || "")}</p>
        <ul>${(ex.hints || []).map((h) => `<li>${renderRichText(h)}</li>`).join("")}</ul>
      </details>
      ${
        ex.triageNotes && ex.triageNotes.length
          ? `<details class="ex-details">
              <summary>🔬 5-Stage Debug Triage Checklist for ${escHtml(ex.code)}</summary>
              <ul>${ex.triageNotes.map((n) => `<li>${renderRichText(n)}</li>`).join("")}</ul>
            </details>`
          : ""
      }
    `;
    $("btn-toggle-brief").addEventListener("click", () => {
      state.layout.briefCollapsed = !state.layout.briefCollapsed;
      applyWorkbenchLayout();
    });
    applyWorkbenchLayout(false);

    // Setup editor tabs
    const tabs = $("editor-tabs");
    const dutTag = ex.editTarget === "dut" ? '<span class="edit-tag">EDIT</span>' : '<span class="edit-tag" style="background:#475569">REF</span>';
    const tbTag = ex.editTarget === "tb" ? '<span class="edit-tag">EDIT</span>' : '<span class="edit-tag" style="background:#475569">TB</span>';
    tabs.innerHTML = `
      <button class="ed-tab" data-file="dut" type="button">dut.sv ${dutTag}</button>
      <button class="ed-tab" data-file="tb" type="button">tb.sv ${tbTag}</button>
    `;
    tabs.querySelectorAll(".ed-tab").forEach((t) => {
      t.addEventListener("click", () => switchEditorTab(t.dataset.file));
    });

    state.activeFileTab = ex.editTarget === "tb" ? "tb" : "dut";
    switchEditorTab(state.activeFileTab);

    // Reset output banners & render idle triage strip
    $("run-status-banner").classList.add("hidden");
    renderTriageStrip([
      { stage: 1, name: "Static Lint & Elaboration", status: "pending", summary: "Click Lint or Grade" },
      { stage: 2, name: "Directed Test & t_fail", status: "pending", summary: "Click Simulate or Grade" },
      { stage: 3, name: "Waveform & Golden Diff", status: "pending", summary: "Awaiting VCD trace" },
      { stage: 4, name: "4-State (X/Z) & Timing Audit", status: "pending", summary: "Awaiting 4-state trace" },
      { stage: 5, name: "Synthesis & Latch Sign-Off", status: "pending", summary: "Click Synthesize or Grade" },
    ]);
    state.wave.data = null;
    state.wave.diff = null;
    $("wave-canvas").classList.add("hidden");
    $("wave-empty").classList.remove("hidden");
    $("btn-wave-jump-diff").classList.add("hidden");
    $("wave-meta").textContent = "Run Simulate or Grade to inspect VCD traces";
    $("pane-lint").innerHTML = '<p class="muted">Run Lint or Grade to inspect Verilator / AST diagnostics.</p>';
    $("pane-console").innerHTML = '<p class="muted">Run Simulate or Grade to inspect `$display` and assertion logs.</p>';
    $("pane-diff").innerHTML = '<p class="muted">Run Simulate or Grade to inspect Golden Diff mismatches and 4-state X/Z signals.</p>';
    $("pane-synth").innerHTML = '<p class="muted">Run Synthesize or Grade to inspect Yosys inferred cells and `$dlatch` counts.</p>';
    ["badge-lint", "badge-console", "badge-diff", "badge-synth"].forEach((id) => ($(id).textContent = "–"));
  }

  function switchEditorTab(fileKey, skipSave = false) {
    const ex = getExercise(state.currentExerciseId);
    const buf = ensureBuffers(ex);
    // Save current editor content first (unless intentionally replacing buffer)
    const ed = $("code-editor");
    if (!skipSave && ed.dataset.loadedEx === ex.id && ed.dataset.loadedTab) {
      buf[ed.dataset.loadedTab] = ed.value;
    }
    state.activeFileTab = fileKey;
    ed.value = buf[fileKey] || "";
    ed.dataset.loadedEx = ex.id;
    ed.dataset.loadedTab = fileKey;
    ed.readOnly = (ex.editTarget === "tb" && fileKey === "dut");
    document.querySelectorAll(".ed-tab").forEach((t) => {
      t.classList.toggle("active", t.dataset.file === fileKey);
    });
    updateLineNumbers();
  }

  function updateLineNumbers() {
    const ed = $("code-editor");
    const count = Math.max(1, ed.value.split("\n").length);
    let out = "";
    for (let i = 1; i <= count; i++) out += i + "\n";
    $("editor-lines").textContent = out;
  }

  // ---------- Execute Lint / Sim / Synth / Grade ----------
  async function runAction(action) {
    const ex = getExercise(state.currentExerciseId);
    const buf = ensureBuffers(ex);
    buf[state.activeFileTab] = $("code-editor").value;

    document.querySelectorAll(".run-btn").forEach((b) => (b.disabled = true));
    try {
      const res = await apiPost("/api/run", {
        exerciseId: ex.id,
        action,
        dutCode: buf.dut,
        tbCode: buf.tb,
        mode: state.engineMode,
      });
      state.lastRun = res;
      renderRunResult(res);

      if (res.completed) {
        state.completed = new Set(res.completed);
        updateMastery();
        renderRail($("rail-search").value);
        renderExerciseStrip(getModule(state.currentModuleId));
      }
    } catch (err) {
      const b = $("run-status-banner");
      b.className = "run-status-banner fail";
      b.textContent = `Execution Error: ${err.message}`;
    } finally {
      document.querySelectorAll(".run-btn").forEach((b) => (b.disabled = false));
    }
  }

  function renderTriageStrip(stages) {
    const strip = $("triage-strip");
    strip.innerHTML = (stages || [])
      .map(
        (s) => `
        <button type="button" class="triage-card ${s.status}" data-stage="${s.stage}">
          <div class="tc-snum">STAGE ${s.stage} · ${s.status.toUpperCase()}</div>
          <div class="tc-sname">${escHtml(s.name)}</div>
          <div class="tc-ssum">${escHtml(s.summary)}</div>
        </button>
      `
      )
      .join("");
    strip.querySelectorAll(".triage-card").forEach((c) => {
      c.addEventListener("click", () => {
        const st = parseInt(c.dataset.stage, 10);
        if (st === 1) selectDiagPane("pane-lint");
        else if (st === 2) selectDiagPane("pane-console");
        else if (st === 3 || st === 4) selectDiagPane("pane-diff");
        else selectDiagPane("pane-synth");
      });
    });
  }

  function selectDiagPane(paneId) {
    document.querySelectorAll(".diag-tab").forEach((t) => t.classList.toggle("active", t.dataset.pane === paneId));
    document.querySelectorAll(".diag-pane").forEach((p) => p.classList.toggle("active", p.id === paneId));
  }

  function renderRunResult(res) {
    // Banner
    const b = $("run-status-banner");
    const engineLabel = res.mode === "real" ? "Real EDA" : "Standalone Mode";
    b.className = `run-status-banner ${res.passed ? "pass" : "fail"}`;
    b.innerHTML = `
      <span>${res.passed ? "✅" : "⚠️"} ${res.action.toUpperCase()} ${res.passed ? "PASSED" : "NEEDS FIX"} (${engineLabel})</span>
      <span style="font-size:12px; font-weight:600;">${escHtml(res.fallbackNote || "")}</span>
    `;

    // 5-Stage Triage Strip
    renderTriageStrip(res.stages);

    // Stage 1: Lint Pane
    if (res.lint) {
      const cnt = (res.lint.issues || []).length;
      $("badge-lint").textContent = cnt === 0 ? "0" : `${cnt}`;
      if (cnt === 0) {
        $("pane-lint").innerHTML = `
          <div class="cell-pills"><span class="cell-pill ok">✓ Clean (${escHtml(res.lint.tool)} · ${res.lint.elapsedMs || 0} ms)</span></div>
          <pre class="console-pre">${escHtml(res.lint.raw)}</pre>
        `;
      } else {
        $("pane-lint").innerHTML =
          res.lint.issues
            .map(
              (iss) => `
              <div class="lint-issue ${iss.severity.toLowerCase()}">
                <div class="lint-issue-head">%${escHtml(iss.severity)}-${escHtml(iss.code)} (${escHtml(iss.file)}:${iss.line})</div>
                <div>${escHtml(iss.message)}</div>
                ${iss.guidance ? `<div class="lint-guidance"><strong>Fix Guidance:</strong> ${escHtml(iss.guidance)}</div>` : ""}
              </div>
            `
            )
            .join("") + `<pre class="console-pre">${escHtml(res.lint.raw)}</pre>`;
      }
    }

    // Stage 2: Console Pane
    if (res.sim) {
      const fcnt = (res.sim.failures || []).length;
      $("badge-console").textContent = res.sim.ok ? "PASS" : `${fcnt || "ERR"}`;
      const combined = [res.sim.compileLog, res.sim.stdout, res.sim.stderr].filter(Boolean).join("\n");
      $("pane-console").innerHTML = `
        <div class="cell-pills">
          <span class="cell-pill ${res.sim.ok ? "ok" : "latch"}">${res.sim.ok ? "✓ Simulation Passed" : "✕ Simulation Failed"}</span>
          <span class="cell-pill">${escHtml(res.sim.tool)} · ${res.sim.elapsedMs || 0} ms</span>
        </div>
        <pre class="console-pre">${escHtml(combined || "(no output)")}</pre>
      `;
    }

    // Stage 3 & 4: Waveform + Golden Diff + 4-State X/Z
    if (res.sim && res.sim.waveform && res.sim.waveform.signals.length) {
      state.wave.data = res.sim.waveform;
      state.wave.diff = res.diff || { hasDiff: false, mismatches: {}, summary: [] };
      state.wave.cursorTime =
        state.wave.diff.firstFailTime !== null && state.wave.diff.firstFailTime !== undefined
          ? state.wave.diff.firstFailTime
          : 0;
      $("wave-empty").classList.add("hidden");
      $("wave-canvas").classList.remove("hidden");
      $("wave-meta").textContent = `${state.wave.data.signals.length} signals · 0..${state.wave.data.endTime} (${state.wave.data.timescale})`;
      const jumpBtn = $("btn-wave-jump-diff");
      if (state.wave.diff.hasDiff && state.wave.diff.firstFailTime !== null) {
        jumpBtn.classList.remove("hidden");
        jumpBtn.textContent = `Jump to t_fail (${state.wave.diff.firstFailTime})`;
      } else {
        jumpBtn.classList.add("hidden");
      }
      drawWaveform();

      const diffSum = state.wave.diff.summary || [];
      const xSigs = state.wave.data.xSignals || [];
      $("badge-diff").textContent = diffSum.length + xSigs.length === 0 ? "0" : `${diffSum.length}d/${xSigs.length}X`;
      let diffHtml = "";
      if (xSigs.length) {
        diffHtml += `<div class="lint-issue"><div class="lint-issue-head">Stage 4 — 4-State X Detected</div><div>Unknown (<code>X</code>) transitions observed on: <code>${escHtml(xSigs.join(", "))}</code>. Check for undriven signals or missing resets!</div></div>`;
      } else {
        diffHtml += `<div class="cell-pills"><span class="cell-pill ok">✓ Stage 4: Zero X/Z contention on captured signals</span></div>`;
      }
      if (diffSum.length) {
        diffHtml += `
          <table class="diff-table">
            <thead><tr><th>Signal</th><th>First t_fail</th><th>Actual</th><th>Golden Expected</th><th>Intervals</th></tr></thead>
            <tbody>
              ${diffSum
                .map(
                  (d) => `
                  <tr class="clickable" data-t="${d.firstFailTime}">
                    <td><strong>${escHtml(d.signal)}</strong></td>
                    <td>t=${d.firstFailTime}</td>
                    <td style="color:var(--crimson)">${escHtml(formatVal(d.actual, state.wave.radix))}</td>
                    <td style="color:var(--ok)">${escHtml(formatVal(d.expected, state.wave.radix))}</td>
                    <td>${d.mismatchCount}</td>
                  </tr>
                `
                )
                .join("")}
            </tbody>
          </table>
        `;
      } else {
        diffHtml += `<p class="muted">✓ Zero mismatches against golden VCD reference.</p>`;
      }
      $("pane-diff").innerHTML = diffHtml;
      $("pane-diff")
        .querySelectorAll("tr.clickable")
        .forEach((tr) => {
          tr.addEventListener("click", () => {
            state.wave.cursorTime = parseInt(tr.dataset.t, 10) || 0;
            drawWaveform();
          });
        });
    }

    // Stage 5: Synthesis Pane
    if (res.synth) {
      $("badge-synth").textContent = res.synth.latches > 0 ? `${res.synth.latches} LATCH` : `${res.synth.totalCells}c`;
      const cells = res.synth.cells || {};
      const pills = [
        `<span class="cell-pill ${res.synth.latches > 0 ? "latch" : "ok"}">${res.synth.latches > 0 ? `⚠ ${res.synth.latches} LATCH(ES)!` : "✓ 0 Latches"}</span>`,
        `<span class="cell-pill">${res.synth.ffs || 0} FFs</span>`,
        `<span class="cell-pill">${res.synth.totalCells || 0} Total Cells</span>`,
        ...Object.entries(cells).map(([k, v]) => `<span class="cell-pill ${k.includes("latch") ? "latch" : ""}">${escHtml(k)}: ${v}</span>`),
      ].join("");
      $("pane-synth").innerHTML = `
        <div class="cell-pills">${pills}</div>
        <pre class="console-pre">${escHtml(res.synth.raw || "")}</pre>
      `;
    }

    // Auto-select most informative diagnostic pane
    if (res.action === "lint" || (res.lint && !res.lint.ok)) selectDiagPane("pane-lint");
    else if (res.action === "synth" || (res.synth && res.synth.latches > 0)) selectDiagPane("pane-synth");
    else if (res.diff && res.diff.hasDiff) selectDiagPane("pane-diff");
    else selectDiagPane("pane-console");
  }

  // ---------- Interactive Canvas VCD Waveform Viewer ----------
  function formatVal(bits, radix) {
    if (!bits) return "x";
    if (bits.length === 1) return bits;
    if (bits.includes("x") || bits.includes("z")) return bits.length <= 8 ? bits : "X/Z";
    if (radix === "bin") return bits;
    const u = BigInt("0b" + bits);
    if (radix === "hex") {
      const hexDigits = Math.ceil(bits.length / 4);
      return "0x" + u.toString(16).toUpperCase().padStart(hexDigits, "0");
    }
    if (radix === "dec") return u.toString(10);
    if (radix === "signed") {
      const signBit = 1n << BigInt(bits.length - 1);
      const s = u >= signBit ? u - (signBit << 1n) : u;
      return s.toString(10);
    }
    return "0x" + u.toString(16).toUpperCase();
  }

  function valAt(changes, t) {
    let v = "x";
    for (const [ts, val] of changes) {
      if (ts <= t) v = val;
      else break;
    }
    return v;
  }

  function drawWaveform() {
    const wave = state.wave.data;
    if (!wave || !wave.signals.length) return;

    const canvas = $("wave-canvas");
    const viewport = $("wave-viewport");
    const dpr = window.devicePixelRatio || 1;
    const labelW = 205;
    const rowH = 30;
    const headerH = 24;
    const basePlotW = Math.max(460, (viewport.clientWidth || 640) - labelW - 14);
    const plotW = Math.round(basePlotW * state.wave.zoom);
    const totalW = labelW + plotW + 14;
    const totalH = headerH + wave.signals.length * rowH + 10;

    canvas.width = totalW * dpr;
    canvas.height = totalH * dpr;
    canvas.style.width = `${totalW}px`;
    canvas.style.height = `${totalH}px`;

    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // Background
    ctx.fillStyle = "#0d131d";
    ctx.fillRect(0, 0, totalW, totalH);

    const endT = Math.max(wave.endTime, 1);
    const tToX = (t) => labelW + (t / endT) * plotW;

    // Time grid & ruler
    ctx.fillStyle = "#161f2e";
    ctx.fillRect(0, 0, totalW, headerH);
    ctx.strokeStyle = "#263447";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(0, headerH);
    ctx.lineTo(totalW, headerH);
    ctx.stroke();

    const tickCount = Math.max(4, Math.min(16, Math.round(plotW / 75)));
    ctx.font = "600 10.5px 'JetBrains Mono', monospace";
    for (let i = 0; i <= tickCount; i++) {
      const t = Math.round((endT * i) / tickCount);
      const x = tToX(t);
      ctx.strokeStyle = "rgba(148,163,184,0.14)";
      ctx.beginPath();
      ctx.moveTo(x, headerH);
      ctx.lineTo(x, totalH);
      ctx.stroke();

      ctx.fillStyle = "#94a3b8";
      ctx.fillText(`${t}`, x + 3, 15);
    }

    const diffs = (state.wave.diff && state.wave.diff.mismatches) || {};

    // Draw each signal row
    wave.signals.forEach((sig, idx) => {
      const yTop = headerH + idx * rowH;
      const yMid = yTop + rowH / 2;
      const yHigh = yTop + 6;
      const yLow = yTop + rowH - 6;

      // Alternating row band
      if (idx % 2 === 1) {
        ctx.fillStyle = "rgba(255,255,255,0.025)";
        ctx.fillRect(0, yTop, totalW, rowH);
      }

      // Golden diff crimson highlight bands
      const sigDiffs = diffs[sig.name] || diffs[sig.shortName] || [];
      for (const d of sigDiffs) {
        const x0 = tToX(d.start);
        const x1 = tToX(Math.min(d.end, endT));
        ctx.fillStyle = "rgba(244, 63, 94, 0.28)";
        ctx.fillRect(x0, yTop + 1, Math.max(4, x1 - x0), rowH - 2);
        ctx.strokeStyle = "#fb7185";
        ctx.strokeRect(x0, yTop + 1, Math.max(4, x1 - x0), rowH - 2);
      }

      // Label gutter
      ctx.fillStyle = "#111926";
      ctx.fillRect(0, yTop, labelW, rowH);
      ctx.strokeStyle = "#1e293b";
      ctx.beginPath();
      ctx.moveTo(0, yTop + rowH);
      ctx.lineTo(totalW, yTop + rowH);
      ctx.stroke();

      const curVal = valAt(sig.changes, state.wave.cursorTime);
      const isDiffSig = sigDiffs.length > 0;
      ctx.fillStyle = isDiffSig ? "#fda4af" : sig.hasX ? "#fbbf24" : "#e2e8f0";
      ctx.font = "600 11.5px 'JetBrains Mono', monospace";
      const labelTxt = sig.width > 1 ? `${sig.name}[${sig.width - 1}:0]` : sig.name;
      ctx.fillText(labelTxt.slice(0, 16), 8, yMid + 4);

      // Signal trace
      const ch = sig.changes;
      for (let k = 0; k < ch.length; k++) {
        const t0 = ch[k][0];
        const v = ch[k][1];
        const t1 = k + 1 < ch.length ? ch[k + 1][0] : endT;
        const x0 = tToX(t0);
        const x1 = tToX(Math.max(t1, t0));
        const hasX = v.includes("x");
        const hasZ = v.includes("z");

        if (sig.width === 1) {
          ctx.lineWidth = 1.8;
          if (hasX) {
            ctx.fillStyle = "rgba(239, 68, 68, 0.35)";
            ctx.fillRect(x0, yHigh, Math.max(2, x1 - x0), yLow - yHigh);
            ctx.strokeStyle = "#f87171";
            ctx.strokeRect(x0, yHigh, Math.max(2, x1 - x0), yLow - yHigh);
          } else if (hasZ) {
            ctx.strokeStyle = "#60a5fa";
            ctx.setLineDash([4, 3]);
            ctx.beginPath();
            ctx.moveTo(x0, yMid);
            ctx.lineTo(x1, yMid);
            ctx.stroke();
            ctx.setLineDash([]);
          } else {
            const y = v === "1" ? yHigh : yLow;
            ctx.strokeStyle = isDiffSig ? "#fb7185" : "#34d399";
            ctx.beginPath();
            if (k > 0) {
              const prevV = ch[k - 1][1];
              if (prevV === "0" || prevV === "1") {
                ctx.moveTo(x0, prevV === "1" ? yHigh : yLow);
                ctx.lineTo(x0, y);
              } else {
                ctx.moveTo(x0, y);
              }
            } else {
              ctx.moveTo(x0, y);
            }
            ctx.lineTo(x1, y);
            ctx.stroke();
          }
        } else {
          // Multi-bit bus hexagon
          const w = Math.max(4, x1 - x0);
          const slope = Math.min(4, w / 3);
          ctx.fillStyle = hasX ? "rgba(239, 68, 68, 0.25)" : isDiffSig ? "rgba(251, 113, 133, 0.14)" : "rgba(45, 212, 191, 0.12)";
          ctx.strokeStyle = hasX ? "#f87171" : hasZ ? "#60a5fa" : isDiffSig ? "#fb7185" : "#2dd4bf";
          ctx.lineWidth = 1.4;
          ctx.beginPath();
          ctx.moveTo(x0, yMid);
          ctx.lineTo(x0 + slope, yHigh);
          ctx.lineTo(x1 - slope, yHigh);
          ctx.lineTo(x1, yMid);
          ctx.lineTo(x1 - slope, yLow);
          ctx.lineTo(x0 + slope, yLow);
          ctx.closePath();
          ctx.fill();
          ctx.stroke();

          const txt = formatVal(v, state.wave.radix);
          if (w > 30) {
            ctx.fillStyle = hasX ? "#fecaca" : "#f1f5f9";
            ctx.font = "500 10.5px 'JetBrains Mono', monospace";
            const maxChars = Math.max(2, Math.floor((w - 10) / 6.5));
            ctx.fillText(txt.length > maxChars ? txt.slice(0, maxChars - 1) + "…" : txt, x0 + slope + 3, yMid + 3.5);
          }
        }
      }

      // Draw right-aligned cursor value pill in gutter edge
      ctx.fillStyle = "#38bdf8";
      ctx.font = "600 10px 'JetBrains Mono', monospace";
      const valShort = formatVal(curVal, state.wave.radix);
      if (valShort.length <= 10) {
        ctx.fillText(valShort, labelW - Math.min(72, valShort.length * 6.4 + 4), yMid + 3.5);
      }
    });

    // Vertical gutter separator
    ctx.strokeStyle = "#334155";
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(labelW, 0);
    ctx.lineTo(labelW, totalH);
    ctx.stroke();

    // Vertical time cursor
    const cx = tToX(state.wave.cursorTime);
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(cx, 0);
    ctx.lineTo(cx, totalH);
    ctx.stroke();

    // Cursor summary bar
    const vals = wave.signals
      .slice(0, 6)
      .map((s) => `${s.name}=${formatVal(valAt(s.changes, state.wave.cursorTime), state.wave.radix)}`)
      .join("  |  ");
    $("wave-cursor-bar").innerHTML = `Cursor <strong>t = ${state.wave.cursorTime}</strong> (${escHtml(wave.timescale)}): ${escHtml(vals)}`;
  }

  function setupWaveEvents() {
    const canvas = $("wave-canvas");
    const updateCursorFromEvent = (ev) => {
      if (!state.wave.data) return;
      const rect = canvas.getBoundingClientRect();
      const x = ev.clientX - rect.left;
      const labelW = 205;
      const plotW = Math.max(1, rect.width - labelW - 14);
      const frac = Math.max(0, Math.min(1, (x - labelW) / plotW));
      state.wave.cursorTime = Math.round(frac * state.wave.data.endTime);
      drawWaveform();
    };
    canvas.addEventListener("mousedown", (e) => {
      state.wave.dragging = true;
      updateCursorFromEvent(e);
    });
    window.addEventListener("mousemove", (e) => {
      if (state.wave.dragging) updateCursorFromEvent(e);
    });
    window.addEventListener("mouseup", () => {
      state.wave.dragging = false;
    });

    $("wave-radix").addEventListener("change", (e) => {
      state.wave.radix = e.target.value;
      drawWaveform();
    });
    $("btn-wave-zoom-in").addEventListener("click", () => {
      state.wave.zoom = Math.min(5, state.wave.zoom * 1.4);
      drawWaveform();
    });
    $("btn-wave-zoom-out").addEventListener("click", () => {
      state.wave.zoom = Math.max(1, state.wave.zoom / 1.4);
      drawWaveform();
    });
    $("btn-wave-fit").addEventListener("click", () => {
      state.wave.zoom = 1.0;
      drawWaveform();
    });
    $("btn-wave-jump-diff").addEventListener("click", () => {
      if (state.wave.diff && state.wave.diff.firstFailTime !== null) {
        state.wave.cursorTime = state.wave.diff.firstFailTime;
        drawWaveform();
      }
    });
  }

  // ---------- Reference Drawer ----------
  function renderReferenceTab(tabName) {
    state.activeRefTab = tabName;
    document.querySelectorAll(".ref-tab").forEach((b) => b.classList.toggle("active", b.dataset.ref === tabName));
    const ref = state.curriculum.reference;
    const body = $("ref-body");

    if (tabName === "playbook") {
      body.innerHTML = `
        <p class="muted">Follow this ordered 5-Stage Hardware Debug Triage Loop on every bug before guessing:</p>
        <table class="ref-table">
          <thead><tr><th>Stage</th><th>Primary Tool</th><th>Goal &amp; Key Signals</th></tr></thead>
          <tbody>
            ${ref.debugPlaybook
              .map(
                (s) => `
              <tr>
                <td><strong>Stage ${s.stage}</strong><br>${escHtml(s.title)}</td>
                <td><code>${escHtml(s.tool)}</code></td>
                <td>${renderRichText(s.goal)}<div class="muted" style="margin-top:4px;">Watch: ${escHtml(s.signals)}</div></td>
              </tr>
            `
              )
              .join("")}
          </tbody>
        </table>
      `;
    } else if (tabName === "cummings") {
      body.innerHTML = `
        <p class="muted">Clifford Cummings' Sunburst Design SNUG Golden Coding Guidelines for synthesizable RTL:</p>
        <table class="ref-table">
          <thead><tr><th>#</th><th>Guideline</th></tr></thead>
          <tbody>
            ${ref.cummingsRules.map((r) => `<tr><td><strong>Rule ${r.num}</strong></td><td>${renderRichText(r.rule)}</td></tr>`).join("")}
          </tbody>
        </table>
      `;
    } else if (tabName === "vhdl") {
      body.innerHTML = `
        <p class="muted">Targeted transition guide from <em>Free Range VHDL</em> to IEEE 1800 SystemVerilog:</p>
        <table class="ref-table">
          <thead><tr><th>Free Range VHDL</th><th>SystemVerilog</th><th>Critical Watch-Out</th></tr></thead>
          <tbody>
            ${ref.vhdlBridgeTable.map((r) => `<tr><td>${renderRichText(r.vhdl)}</td><td>${renderRichText(r.sv)}</td><td>${renderRichText(r.note)}</td></tr>`).join("")}
          </tbody>
        </table>
      `;
    } else if (tabName === "rs5") {
      body.innerHTML = `
        <p class="muted"><code>gaph-pucrs/RS5</code> SoC Memory Map (<code>sim/testbench.sv</code> &amp; <code>RS5_3.pdf</code>):</p>
        <table class="ref-table">
          <thead><tr><th>Nibble [31:28]</th><th>Address Range</th><th>Enable</th><th>Target Block</th></tr></thead>
          <tbody>
            ${ref.rs5MemoryMap
              .map(
                (r) => `<tr><td>${renderRichText(r.nibble)}</td><td>${renderRichText(r.range)}</td><td>${renderRichText(r.signal)}</td><td>${renderRichText(r.target)}</td></tr>`
              )
              .join("")}
          </tbody>
        </table>
      `;
    } else {
      const tc = state.health.toolchain;
      body.innerHTML = `
        <h4>Isolated Toolchain &amp; Dependency Status</h4>
        <p class="muted">Full manifest &amp; Agent Consent Protocol live in <code>SETUP_AND_DEPS.md</code>. Tools are isolated in <code>.toolchain/oss-cad-suite/</code> and <code>.venv/</code> (zero system pollution).</p>
        <table class="ref-table">
          <thead><tr><th>Tool</th><th>Status</th><th>Detected Version</th></tr></thead>
          <tbody>
            ${Object.entries(tc.tools)
              .map(
                ([k, v]) => `<tr><td><code>${escHtml(k)}</code></td><td>${v.available ? "✅ Ready" : "○ Missing"}</td><td><code>${escHtml(v.version || "Standalone fallback active")}</code></td></tr>`
              )
              .join("")}
          </tbody>
        </table>
        <pre class="tc-code" style="margin-top:12px;"># Install isolated zero-sudo toolchain:\n./setup.sh\n\n# Or launch containerized:\ndocker compose up --build\n\n# Or run Standalone Mode immediately:\npython3 web_server.py</pre>
      `;
    }
  }

  // ---------- Live IDE Chat Bridge ----------
  async function refreshBridge() {
    try {
      const st = await apiGet("/api/bridge/state");
      const ag = st.activeAgent || {};
      $("bridge-agent-status").textContent = `${ag.name || "IDE Agent"} · ${ag.status || "ready"}`;
      const box = $("bridge-messages");
      box.innerHTML = (st.messages || [])
        .map(
          (m) => `
          <div class="bm-item ${m.role === "user" ? "user" : "agent"}">
            <div class="bm-meta">${escHtml(m.sender)} · ${escHtml(m.timestamp || "")}</div>
            <div>${renderRichText(m.text)}</div>
          </div>
        `
        )
        .join("");
      box.scrollTop = box.scrollHeight;
    } catch (_) {}
  }

  // ---------- Hyprland-Style Dynamic Tiling & Split Resizers ----------
  const LAYOUT_STORAGE_KEY = "sv_rtl_lab_layout_v1";

  function loadSavedLayout() {
    try {
      const raw = localStorage.getItem(LAYOUT_STORAGE_KEY);
      if (!raw) return;
      const saved = JSON.parse(raw);
      if (typeof saved.leftPct === "number") state.layout.leftPct = Math.min(78, Math.max(22, saved.leftPct));
      if (typeof saved.waveH === "number") state.layout.waveH = Math.min(620, Math.max(140, saved.waveH));
      if (typeof saved.diagH === "number") state.layout.diagH = Math.min(620, Math.max(140, saved.diagH));
      if (typeof saved.preset === "string") state.layout.preset = saved.preset;
      if (typeof saved.railCollapsed === "boolean") state.layout.railCollapsed = saved.railCollapsed;
      if (typeof saved.briefCollapsed === "boolean") state.layout.briefCollapsed = saved.briefCollapsed;
    } catch (_) {
      // Ignore malformed storage
    }
  }

  function applyWorkbenchLayout(save = true) {
    const lay = state.layout;
    const shell = document.querySelector(".lab-shell");
    const grid = $("hdl-workbench");
    const brief = $("ex-brief-card");

    if (shell) {
      shell.classList.toggle("rail-collapsed", !!lay.railCollapsed);
      const rlbl = $("rail-toggle-label");
      if (rlbl) rlbl.textContent = lay.railCollapsed ? "Show Rail" : "Rail";
    }

    if (grid) {
      grid.classList.remove("layout-stack", "expand-editor", "expand-wave", "expand-diag", "solo-editor", "solo-wave", "solo-diag");

      if (lay.solo) {
        grid.classList.add("solo-" + lay.solo);
        grid.style.removeProperty("--wb-left-pct");
        grid.style.removeProperty("--wb-wave-h");
        grid.style.removeProperty("--wb-diag-h");
      } else if (lay.expanded) {
        grid.classList.add("expand-" + lay.expanded);
        grid.style.removeProperty("--wb-left-pct");
        grid.style.removeProperty("--wb-wave-h");
        grid.style.removeProperty("--wb-diag-h");
      } else {
        if (lay.preset === "stack") {
          grid.classList.add("layout-stack");
        }
        grid.style.setProperty("--wb-left-pct", `${lay.leftPct}%`);
        grid.style.setProperty("--wb-wave-h", `${lay.waveH}px`);
        grid.style.setProperty("--wb-diag-h", `${lay.diagH}px`);
      }
    }

    // Brief fold (auto-folded during editor expand/solo, or manual fold)
    const shouldFoldBrief = lay.briefCollapsed || lay.expanded === "editor" || lay.solo === "editor";
    if (brief) brief.classList.toggle("brief-collapsed", shouldFoldBrief);
    const foldBtn = $("btn-toggle-brief");
    if (foldBtn) foldBtn.textContent = shouldFoldBrief ? "▸ Brief" : "▾ Fold";

    // Sync active button states
    document.querySelectorAll("[data-wb-preset]").forEach((b) => {
      b.classList.toggle("active", !lay.solo && !lay.expanded && b.dataset.wbPreset === lay.preset);
    });
    document.querySelectorAll("[data-tile-expand]").forEach((b) => {
      const on = lay.expanded === b.dataset.tileExpand;
      b.classList.toggle("active", on);
      b.textContent = on ? "⤡" : "⤢";
    });
    document.querySelectorAll("[data-tile-solo]").forEach((b) => {
      const on = lay.solo === b.dataset.tileSolo;
      b.classList.toggle("active", on);
      b.textContent = on ? "✕" : "⛶";
    });
    document.querySelectorAll(".wb-tile").forEach((t) => {
      t.classList.toggle("tile-focused", t.dataset.tile === lay.focusedTile);
    });

    if (save) {
      try {
        localStorage.setItem(LAYOUT_STORAGE_KEY, JSON.stringify({
          leftPct: lay.leftPct,
          waveH: lay.waveH,
          diagH: lay.diagH,
          preset: lay.preset,
          railCollapsed: lay.railCollapsed,
          briefCollapsed: lay.briefCollapsed,
        }));
      } catch (_) {}
    }

    // Keep VCD Canvas crisp after layout change & after CSS Bezier transition
    if (state.wave.data && state.activeView === "view-workbench") {
      requestAnimationFrame(() => drawWaveform());
      setTimeout(() => drawWaveform(), 240);
    }
  }

  function setupTilingControls() {
    loadSavedLayout();

    // Sidebar Rail Toggle
    $("btn-toggle-rail").addEventListener("click", () => {
      state.layout.railCollapsed = !state.layout.railCollapsed;
      applyWorkbenchLayout();
    });

    // Tiling Preset Buttons
    document.querySelectorAll("[data-wb-preset]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const p = btn.dataset.wbPreset;
        state.layout.expanded = null;
        state.layout.solo = null;
        state.layout.preset = p;
        if (p === "balanced") {
          state.layout.leftPct = 48;
          state.layout.waveH = 260;
          state.layout.diagH = 260;
        } else if (p === "code") {
          state.layout.leftPct = 72;
        } else if (p === "debug") {
          state.layout.leftPct = 28;
        }
        applyWorkbenchLayout();
      });
    });

    // Reset All Splits
    $("btn-wb-reset-layout").addEventListener("click", () => {
      state.layout.preset = "balanced";
      state.layout.leftPct = 48;
      state.layout.waveH = 260;
      state.layout.diagH = 260;
      state.layout.expanded = null;
      state.layout.solo = null;
      state.layout.briefCollapsed = false;
      applyWorkbenchLayout();
    });

    // Per-Tile Adaptive Expand (⤢) — sibling panes stay visible and adapt!
    document.querySelectorAll("[data-tile-expand]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const tile = btn.dataset.tileExpand;
        state.layout.focusedTile = tile;
        state.layout.solo = null;
        state.layout.expanded = state.layout.expanded === tile ? null : tile;
        applyWorkbenchLayout();
      });
    });

    // Per-Tile Solo / Full-Workbench Monocle (⛶)
    document.querySelectorAll("[data-tile-solo]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const tile = btn.dataset.tileSolo;
        state.layout.focusedTile = tile;
        state.layout.expanded = null;
        state.layout.solo = state.layout.solo === tile ? null : tile;
        applyWorkbenchLayout();
      });
    });

    // Active-Tile Focus Border (Hyprland active_border)
    document.querySelectorAll(".wb-tile").forEach((tileEl) => {
      const setFocus = () => {
        if (state.layout.focusedTile !== tileEl.dataset.tile) {
          state.layout.focusedTile = tileEl.dataset.tile;
          document.querySelectorAll(".wb-tile").forEach((t) => {
            t.classList.toggle("tile-focused", t.dataset.tile === state.layout.focusedTile);
          });
        }
      };
      tileEl.addEventListener("pointerdown", setFocus);
      tileEl.addEventListener("focusin", setFocus);
    });

    // Draggable Horizontal Split Divider (Code <-> Debug)
    const splitH = $("wb-split-h");
    const grid = $("hdl-workbench");
    splitH.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      state.layout.expanded = null;
      state.layout.solo = null;
      state.layout.preset = "custom";
      splitH.classList.add("dragging");
      grid.classList.add("is-dragging");
      const rect = grid.getBoundingClientRect();

      const onMove = (ev) => {
        const pct = ((ev.clientX - rect.left) / Math.max(rect.width, 1)) * 100;
        state.layout.leftPct = Math.round(Math.min(78, Math.max(22, pct)) * 10) / 10;
        grid.style.setProperty("--wb-left-pct", `${state.layout.leftPct}%`);
        if (state.wave.data) drawWaveform();
      };
      const onUp = () => {
        splitH.classList.remove("dragging");
        grid.classList.remove("is-dragging");
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerup", onUp);
        applyWorkbenchLayout();
      };
      window.addEventListener("pointermove", onMove);
      window.addEventListener("pointerup", onUp);
    });
    splitH.addEventListener("dblclick", () => {
      state.layout.expanded = null;
      state.layout.solo = null;
      state.layout.preset = "balanced";
      state.layout.leftPct = 48;
      applyWorkbenchLayout();
    });

    // Draggable Vertical Split Divider (Waveform <-> Diagnostics)
    const splitV = $("wb-split-v");
    splitV.addEventListener("pointerdown", (e) => {
      e.preventDefault();
      const startY = e.clientY;
      const startWave = $("wave-viewport").getBoundingClientRect().height || state.layout.waveH;
      const startDiag = document.querySelector("#diag-panel .diag-body").getBoundingClientRect().height || state.layout.diagH;
      const totalH = Math.max(320, startWave + startDiag);

      state.layout.expanded = null;
      state.layout.solo = null;
      splitV.classList.add("dragging");
      grid.classList.add("is-dragging");

      const onMove = (ev) => {
        const dy = ev.clientY - startY;
        const newWave = Math.round(Math.min(totalH - 140, Math.max(140, startWave + dy)));
        const newDiag = Math.round(Math.max(140, totalH - newWave));
        state.layout.waveH = newWave;
        state.layout.diagH = newDiag;
        grid.style.setProperty("--wb-wave-h", `${newWave}px`);
        grid.style.setProperty("--wb-diag-h", `${newDiag}px`);
      };
      const onUp = () => {
        splitV.classList.remove("dragging");
        grid.classList.remove("is-dragging");
        window.removeEventListener("pointermove", onMove);
        window.removeEventListener("pointerup", onUp);
        applyWorkbenchLayout();
      };
      window.addEventListener("pointermove", onMove);
      window.addEventListener("pointerup", onUp);
    });
    splitV.addEventListener("dblclick", () => {
      state.layout.expanded = null;
      state.layout.solo = null;
      state.layout.waveH = 260;
      state.layout.diagH = 260;
      applyWorkbenchLayout();
    });

    // Keyboard shortcuts: Esc restores Solo/Expand; Ctrl+Enter grades current HDL exercise
    window.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        if (!$("ref-backdrop").classList.contains("hidden")) {
          $("ref-backdrop").classList.add("hidden");
          return;
        }
        if (state.layout.solo || state.layout.expanded) {
          state.layout.solo = null;
          state.layout.expanded = null;
          applyWorkbenchLayout();
        }
      } else if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        if (state.activeView === "view-workbench" && !$("hdl-workbench").classList.contains("hidden")) {
          e.preventDefault();
          runAction("grade");
        }
      }
    });

    // ResizeObserver keeps Canvas VCD Waveform crisp across every resize/tile change
    if (typeof ResizeObserver !== "undefined") {
      const vp = $("wave-viewport");
      let rafId = null;
      const ro = new ResizeObserver(() => {
        if (!state.wave.data || state.activeView !== "view-workbench") return;
        if (rafId) cancelAnimationFrame(rafId);
        rafId = requestAnimationFrame(() => drawWaveform());
      });
      ro.observe(vp);
    }

    applyWorkbenchLayout(false);
  }

  // ---------- Integrated Study Timer & 7-Day Pace Engine ----------
  const TIMER_STORAGE_KEY = "sv_rtl_lab_timer_v1";

  function fmtMinutes(mins) {
    const m = Math.max(0, Math.round(mins || 0));
    const h = Math.floor(m / 60);
    const rem = m % 60;
    if (h === 0) return `${rem}m`;
    return rem === 0 ? `${h}h` : `${h}h ${rem}m`;
  }

  function fmtClock(totalSecs) {
    const s = Math.max(0, Math.floor(totalSecs || 0));
    const h = Math.floor(s / 3600);
    const m = Math.floor((s % 3600) / 60);
    const sec = s % 60;
    const pad = (n) => String(n).padStart(2, "0");
    return h > 0 ? `${h}:${pad(m)}:${pad(sec)}` : `${pad(m)}:${pad(sec)}`;
  }

  function calcRemainingMinutes() {
    let rem = 0;
    for (const m of (state.curriculum && state.curriculum.modules) || []) {
      const est = m.estimatedMinutes || 75;
      const exs = m.exercises || [];
      if (!exs.length) continue;
      const done = exs.filter((eid) => state.completed.has(eid)).length;
      rem += est * ((exs.length - done) / exs.length);
    }
    return Math.round(rem);
  }

  function getModuleLoggedSeconds(modId) {
    return state.timer.timeSpentByModule[String(modId)] || 0;
  }

  function playTimerChime() {
    if (state.timer.muted) return;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      const ctx = new AC();
      [523.25, 659.25, 783.99].forEach((freq, idx) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.value = freq;
        gain.gain.setValueAtTime(0.08, ctx.currentTime + idx * 0.14);
        gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + idx * 0.14 + 0.35);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(ctx.currentTime + idx * 0.14);
        osc.stop(ctx.currentTime + idx * 0.14 + 0.36);
      });
    } catch (_) {}
  }

  function persistTimerState(syncServer = false) {
    const t = state.timer;
    try {
      localStorage.setItem(TIMER_STORAGE_KEY, JSON.stringify({
        mode: t.mode,
        muted: t.muted,
        timeSpentByModule: t.timeSpentByModule,
        totalStudySeconds: t.totalStudySeconds,
      }));
    } catch (_) {}
    if (syncServer) {
      apiPost("/api/progress", {
        timeSpentByModule: t.timeSpentByModule,
        totalStudySeconds: t.totalStudySeconds,
      }).catch(() => {});
    }
  }

  function updateModuleTimeBadge() {
    const m = getModule(state.currentModuleId);
    const pill = $("mcb-time-pill");
    if (!m || !pill) return;
    const est = m.estimatedMinutes || 75;
    const loggedMin = Math.floor(getModuleLoggedSeconds(m.id) / 60);
    pill.textContent = `⏱ Est. ${fmtMinutes(est)} · Day ${m.recommendedDay || 1}` + (loggedMin > 0 ? ` · Logged ${fmtMinutes(loggedMin)}` : "");
    pill.title = m.timeBreakdown || `Estimated ${fmtMinutes(est)} on a 7-day part-time schedule`;
  }

  function renderTimerUI() {
    const t = state.timer;
    const m = getModule(state.currentModuleId);
    const estSecs = ((m && m.estimatedMinutes) || 75) * 60;
    const modLogged = m ? getModuleLoggedSeconds(m.id) : t.sessionSeconds;

    let displaySecs = t.sessionSeconds;
    let phaseLabel = m ? `Module M${m.id} Stopwatch` : "Active Study Stopwatch";
    let modeTag = "⏱";
    let pct = 0;

    if (t.mode === "stopwatch") {
      displaySecs = m ? modLogged : t.sessionSeconds;
      pct = m ? Math.min(100, Math.round((modLogged / Math.max(estSecs, 1)) * 100)) : 0;
    } else if (t.mode === "module") {
      displaySecs = t.countdownSeconds;
      modeTag = "⏳";
      phaseLabel = `Countdown (${fmtMinutes(Math.round(t.countdownInitial / 60))} goal)`;
      pct = Math.min(100, Math.round(((t.countdownInitial - t.countdownSeconds) / Math.max(t.countdownInitial, 1)) * 100));
    } else if (t.mode === "pomodoro") {
      displaySecs = t.countdownSeconds;
      modeTag = t.pomoPhase === "focus" ? "🍅" : "☕";
      phaseLabel = t.pomoPhase === "focus" ? "Pomodoro Focus (25m)" : "Pomodoro Short Break (5m)";
      pct = Math.min(100, Math.round(((t.countdownInitial - t.countdownSeconds) / Math.max(t.countdownInitial, 1)) * 100));
    }

    const clockTxt = fmtClock(displaySecs);
    $("timer-display").textContent = clockTxt;
    $("timer-mode-tag").textContent = modeTag;
    $("timer-pill").classList.toggle("running", t.running);
    $("btn-timer-playpause").textContent = t.running ? "⏸" : "▶";
    $("tp-big-time").textContent = clockTxt;
    $("tp-phase-label").textContent = phaseLabel;
    $("tp-bar-fill").style.width = `${pct}%`;
    $("tp-btn-start").textContent = t.running ? "⏸ Pause" : "▶ Start";
    $("tp-btn-mute").textContent = t.muted ? "🔕" : "🔔";
    $("tp-total-logged").textContent = fmtMinutes(Math.floor(t.totalStudySeconds / 60));
    $("tp-total-remaining").textContent = fmtMinutes(calcRemainingMinutes());

    const mcbStart = $("btn-mcb-start-timer");
    if (mcbStart) mcbStart.textContent = t.running ? "⏸ Pause Timer" : "▶ Time Module";

    if (m) {
      $("tp-context-label").textContent = `M${m.id} (Day ${m.recommendedDay || 1}) · ${m.timeBreakdown || ""}`;
      $("tp-bar-meta").textContent = `Logged on M${m.id}: ${fmtMinutes(Math.floor(modLogged / 60))} / Est. ${fmtMinutes(m.estimatedMinutes)} (${pct}%)`;
    } else {
      const plan = (state.curriculum && state.curriculum.studyPlan) || { totalMinutes: 1290, fastTrackTotalMinutes: 990 };
      $("tp-context-label").textContent = `5-Day Plan · ${fmtMinutes(plan.totalMinutes)} full (~${fmtMinutes(plan.fastTrackTotalMinutes || 990)} fast-track)`;
      $("tp-bar-meta").textContent = `Select any module to track its budget directly`;
    }

    document.querySelectorAll("[data-tmode]").forEach((b) => {
      b.classList.toggle("active", b.dataset.tmode === t.mode);
    });
    updateModuleTimeBadge();
  }

  function setTimerMode(mode, customMinutes = null) {
    const t = state.timer;
    t.mode = mode;
    if (mode === "pomodoro") {
      t.pomoPhase = "focus";
      t.countdownInitial = 25 * 60;
      t.countdownSeconds = 25 * 60;
    } else if (mode === "module") {
      const m = getModule(state.currentModuleId);
      const mins = customMinutes || (m && m.estimatedMinutes) || 25;
      t.countdownInitial = mins * 60;
      t.countdownSeconds = mins * 60;
    }
    persistTimerState(false);
    renderTimerUI();
  }

  function toggleTimerRunning(forceStart = false) {
    const t = state.timer;
    if (forceStart && t.running) return;
    if (t.running) {
      clearInterval(t.intervalId);
      t.intervalId = null;
      t.running = false;
      persistTimerState(true);
    } else {
      t.running = true;
      $("timer-pill").classList.remove("done-flash");
      t.intervalId = setInterval(() => {
        t.sessionSeconds += 1;
        t.totalStudySeconds += 1;
        if (state.currentModuleId > 0) {
          const k = String(state.currentModuleId);
          t.timeSpentByModule[k] = (t.timeSpentByModule[k] || 0) + 1;
        }
        if (t.mode === "module" || t.mode === "pomodoro") {
          if (t.countdownSeconds > 0) {
            t.countdownSeconds -= 1;
          }
          if (t.countdownSeconds === 0) {
            playTimerChime();
            $("timer-pill").classList.add("done-flash");
            if (t.mode === "pomodoro") {
              t.pomoPhase = t.pomoPhase === "focus" ? "break" : "focus";
              const nextSec = (t.pomoPhase === "focus" ? 25 : 5) * 60;
              t.countdownInitial = nextSec;
              t.countdownSeconds = nextSec;
            } else {
              toggleTimerRunning(false);
            }
          }
        }
        t.ticksSinceSave += 1;
        if (t.ticksSinceSave >= 30) {
          t.ticksSinceSave = 0;
          persistTimerState(true);
        }
        renderTimerUI();
      }, 1000);
    }
    renderTimerUI();
  }

  function setupStudyTimer(serverProgress) {
    const t = state.timer;
    // Merge persisted time from server + localStorage (take max per module so no time is lost)
    try {
      const raw = localStorage.getItem(TIMER_STORAGE_KEY);
      if (raw) {
        const s = JSON.parse(raw);
        if (s.mode) t.mode = s.mode;
        if (typeof s.muted === "boolean") t.muted = s.muted;
        if (s.timeSpentByModule) Object.assign(t.timeSpentByModule, s.timeSpentByModule);
        if (typeof s.totalStudySeconds === "number") t.totalStudySeconds = Math.max(t.totalStudySeconds, s.totalStudySeconds);
      }
    } catch (_) {}
    if (serverProgress && serverProgress.timeSpentByModule) {
      for (const [k, v] of Object.entries(serverProgress.timeSpentByModule)) {
        t.timeSpentByModule[k] = Math.max(t.timeSpentByModule[k] || 0, Number(v) || 0);
      }
    }
    if (serverProgress && typeof serverProgress.totalStudySeconds === "number") {
      t.totalStudySeconds = Math.max(t.totalStudySeconds, serverProgress.totalStudySeconds);
    }

    $("btn-timer-playpause").addEventListener("click", () => toggleTimerRunning());
    $("tp-btn-start").addEventListener("click", () => toggleTimerRunning());
    $("btn-timer-popover").addEventListener("click", () => {
      $("timer-popover").classList.toggle("hidden");
      renderTimerUI();
    });
    $("btn-timer-close").addEventListener("click", () => $("timer-popover").classList.add("hidden"));
    $("btn-mcb-start-timer").addEventListener("click", () => toggleTimerRunning());

    document.querySelectorAll("[data-tmode]").forEach((b) => {
      b.addEventListener("click", () => setTimerMode(b.dataset.tmode));
    });
    document.querySelectorAll("[data-tpreset]").forEach((b) => {
      b.addEventListener("click", () => {
        const p = b.dataset.tpreset;
        if (p === "module") {
          setTimerMode("module");
        } else {
          setTimerMode("module", parseInt(p, 10) || 25);
        }
      });
    });

    $("tp-btn-reset").addEventListener("click", () => {
      if (t.running) toggleTimerRunning();
      t.sessionSeconds = 0;
      if (t.mode === "stopwatch" && state.currentModuleId > 0) {
        t.timeSpentByModule[String(state.currentModuleId)] = 0;
      } else {
        t.countdownSeconds = t.countdownInitial;
      }
      $("timer-pill").classList.remove("done-flash");
      persistTimerState(true);
      renderTimerUI();
    });

    $("tp-btn-mute").addEventListener("click", () => {
      t.muted = !t.muted;
      persistTimerState(false);
      renderTimerUI();
    });

    // Close popover on outside click
    document.addEventListener("click", (e) => {
      const pop = $("timer-popover");
      const pill = $("timer-pill");
      if (!pop.classList.contains("hidden") && !pop.contains(e.target) && !pill.contains(e.target)) {
        pop.classList.add("hidden");
      }
    });

    renderTimerUI();
  }

  // ---------- Bootstrap ----------
  async function init() {
    const [health, curriculum, progress] = await Promise.all([
      apiGet("/api/health"),
      apiGet("/api/curriculum"),
      apiGet("/api/progress"),
    ]);

    state.health = health;
    state.curriculum = curriculum;
    state.completed = new Set(progress.completed || []);
    if (progress.savedCode) {
      for (const [eid, obj] of Object.entries(progress.savedCode)) {
        state.buffers[eid] = { dut: obj.dut || "", tb: obj.tb || "" };
      }
    }
    state.engineMode =
      progress.preferredMode && progress.preferredMode !== "auto"
        ? progress.preferredMode
        : health.toolchain.defaultMode;
    if (state.engineMode === "real" && !health.toolchain.realEdaAvailable) {
      state.engineMode = "standalone";
    }

    renderEngineUI();
    updateMastery();
    renderRail();
    selectIntro();
    setupWaveEvents();
    setupTilingControls();
    setupStudyTimer(progress);

    // Wire topbar & tabs
    $("brand-home-btn").addEventListener("click", () => selectIntro());
    $("btn-toggle-engine").addEventListener("click", () => {
      if (state.engineMode === "real") {
        state.engineMode = "standalone";
      } else if (state.health.toolchain.realEdaAvailable) {
        state.engineMode = "real";
      } else {
        alert("Real EDA tools are not installed locally. Run ./setup.sh (see SETUP_AND_DEPS.md) to enable Verilator, Icarus Verilog & Yosys.");
        return;
      }
      renderEngineUI();
      if (state.activeView === "view-intro") renderIntroView();
      apiPost("/api/progress", { preferredMode: state.engineMode }).catch(() => {});
    });

    $("btn-toggle-theme").addEventListener("click", () => {
      const dark = document.body.classList.toggle("theme-wafer");
      $("theme-icon").textContent = dark ? "☀️" : "🌙";
      $("theme-label").textContent = dark ? "Light" : "Dark";
    });

    $("rail-search").addEventListener("input", (e) => renderRail(e.target.value));

    document.querySelectorAll(".mb-tab").forEach((b) => {
      b.addEventListener("click", () => switchView(b.dataset.view));
    });
    $("btn-go-workbench").addEventListener("click", () => switchView("view-workbench"));

    // Editor events
    const ed = $("code-editor");
    ed.addEventListener("input", () => {
      updateLineNumbers();
      const ex = getExercise(state.currentExerciseId);
      if (ex) ensureBuffers(ex)[state.activeFileTab] = ed.value;
    });
    ed.addEventListener("scroll", () => {
      $("editor-lines").scrollTop = ed.scrollTop;
    });
    ed.addEventListener("keydown", (e) => {
      if (e.key === "Tab") {
        e.preventDefault();
        const start = ed.selectionStart;
        const end = ed.selectionEnd;
        ed.value = ed.value.substring(0, start) + "    " + ed.value.substring(end);
        ed.selectionStart = ed.selectionEnd = start + 4;
        updateLineNumbers();
      }
    });

    $("btn-reset-code").addEventListener("click", () => {
      const ex = getExercise(state.currentExerciseId);
      const buf = ensureBuffers(ex);
      buf.dut = ex.starterDut || "";
      buf.tb = ex.starterTb || ex.gradeTb || "";
      ed.value = buf[state.activeFileTab];
      updateLineNumbers();
    });

    $("btn-load-solution").addEventListener("click", () => {
      const ex = getExercise(state.currentExerciseId);
      const buf = ensureBuffers(ex);
      if (ex.editTarget === "tb") {
        buf.tb = ex.solutionTb || "";
        switchEditorTab("tb", true);
      } else {
        buf.dut = ex.solutionDut || "";
        switchEditorTab("dut", true);
      }
    });

    // Run buttons
    document.querySelectorAll(".run-btn").forEach((b) => {
      b.addEventListener("click", () => runAction(b.dataset.action));
    });

    // Diagnostic tabs
    document.querySelectorAll(".diag-tab").forEach((t) => {
      t.addEventListener("click", () => selectDiagPane(t.dataset.pane));
    });

    // Reference Drawer
    $("btn-open-reference").addEventListener("click", () => {
      $("ref-backdrop").classList.remove("hidden");
      renderReferenceTab(state.activeRefTab);
    });
    $("btn-close-ref").addEventListener("click", () => $("ref-backdrop").classList.add("hidden"));
    $("ref-backdrop").addEventListener("click", (e) => {
      if (e.target === $("ref-backdrop")) $("ref-backdrop").classList.add("hidden");
    });
    document.querySelectorAll(".ref-tab").forEach((t) => {
      t.addEventListener("click", () => renderReferenceTab(t.dataset.ref));
    });

    // Bridge modal
    $("btn-toggle-bridge").addEventListener("click", () => {
      const m = $("bridge-modal");
      m.classList.toggle("hidden");
      if (!m.classList.contains("hidden")) {
        refreshBridge();
        if (!state.bridgeTimer) state.bridgeTimer = setInterval(refreshBridge, 2500);
      }
    });
    $("btn-bridge-close").addEventListener("click", () => $("bridge-modal").classList.add("hidden"));
    $("btn-bridge-clear").addEventListener("click", async () => {
      await apiPost("/api/bridge/clear", {});
      refreshBridge();
    });
    $("bridge-form").addEventListener("submit", async (e) => {
      e.preventDefault();
      const inp = $("bridge-input");
      const text = inp.value.trim();
      if (!text) return;
      inp.value = "";
      await apiPost("/api/bridge/send", {
        text,
        context: {
          moduleId: state.currentModuleId,
          exerciseId: state.currentExerciseId,
          activeView: state.activeView,
          engineMode: state.engineMode,
          code: $("code-editor").value,
        },
      });
      refreshBridge();
    });
  }

  init().catch((err) => {
    console.error("Failed to boot sv-rtl-lab:", err);
    $("mcb-title").textContent = "Failed to load curriculum: " + err.message;
  });
})();
