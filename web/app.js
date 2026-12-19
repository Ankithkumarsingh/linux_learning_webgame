(() => {
  const state = {
    levelsData: null,
    currentLevelId: 1,
    currentDetail: null,
    activeFile: null,
    history: [],
    historyIdx: -1,
    openStages: new Set([1]),
  };

  const els = {
    nav: document.getElementById("level-nav"),
    progressLabel: document.getElementById("progress-label"),
    unlockedLabel: document.getElementById("unlocked-label"),
    progressFill: document.getElementById("progress-fill"),
    btnJumpCurrent: document.getElementById("btn-jump-current"),
    btnResetAll: document.getElementById("btn-reset-all"),
    badgeStage: document.getElementById("badge-stage"),
    badgeMode: document.getElementById("badge-mode"),
    badgeStatus: document.getElementById("badge-status"),
    levelTitle: document.getElementById("level-title"),
    bookRef: document.getElementById("book-ref"),
    btnResetLevel: document.getElementById("btn-reset-level"),
    levelGoal: document.getElementById("level-goal"),
    btnToggleHint: document.getElementById("btn-toggle-hint"),
    levelHint: document.getElementById("level-hint"),
    levelCommands: document.getElementById("level-commands"),
    cwdPill: document.getElementById("cwd-pill"),
    btnClearTerm: document.getElementById("btn-clear-term"),
    termOut: document.getElementById("terminal-output"),
    termForm: document.getElementById("terminal-form"),
    termPrompt: document.getElementById("terminal-prompt"),
    termInput: document.getElementById("terminal-input"),
    fileList: document.getElementById("file-list"),
    btnNewFile: document.getElementById("btn-new-file"),
    btnSaveFile: document.getElementById("btn-save-file"),
    editorFilename: document.getElementById("editor-filename"),
    codeEditor: document.getElementById("code-editor"),
    verifyWrap: document.getElementById("verify-wrap"),
    btnVerify: document.getElementById("btn-verify"),
    verifyStatus: document.getElementById("verify-status"),
    flagForm: document.getElementById("flag-form"),
    flagInput: document.getElementById("flag-input"),
    flagFeedback: document.getElementById("flag-feedback"),
  };

  async function api(url, opts = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...opts,
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || `HTTP ${res.status}`);
    }
    return data;
  }

  function appendTerm(text, cls = "term-out") {
    if (!text) return;
    const span = document.createElement("span");
    span.className = cls;
    span.textContent = text;
    els.termOut.appendChild(span);
    els.termOut.scrollTop = els.termOut.scrollHeight;
  }

  function renderSidebar() {
    const { levels, total, unlocked_max, solved_count } = state.levelsData;
    els.progressLabel.textContent = `${solved_count} / ${total} Solved`;
    els.unlockedLabel.textContent = `Unlocked: L${unlocked_max}`;
    els.progressFill.style.width = `${Math.round((solved_count / total) * 100)}%`;

    const stages = new Map();
    for (const lvl of levels) {
      if (!stages.has(lvl.stage)) {
        stages.set(lvl.stage, { title: lvl.stage_title, items: [] });
      }
      stages.get(lvl.stage).items.push(lvl);
    }

    els.nav.innerHTML = "";
    for (const [stageNum, grp] of stages.entries()) {
      const groupEl = document.createElement("div");
      groupEl.className = "stage-group";

      const solvedInStage = grp.items.filter((i) => i.solved).length;
      const headBtn = document.createElement("button");
      headBtn.className = "stage-header";
      headBtn.innerHTML = `<span>Stage ${stageNum}: ${grp.title}</span><span class="stage-count">${solvedInStage}/${grp.items.length}</span>`;
      headBtn.addEventListener("click", () => {
        if (state.openStages.has(stageNum)) state.openStages.delete(stageNum);
        else state.openStages.add(stageNum);
        renderSidebar();
      });
      groupEl.appendChild(headBtn);

      if (state.openStages.has(stageNum)) {
        const listEl = document.createElement("div");
        listEl.className = "stage-levels";
        for (const lvl of grp.items) {
          const btn = document.createElement("button");
          btn.className = "level-btn";
          if (lvl.id === state.currentLevelId) btn.classList.add("active");
          if (lvl.solved) btn.classList.add("solved");
          btn.disabled = !lvl.unlocked;
          const icon = lvl.solved ? "✅" : lvl.unlocked ? "🔓" : "🔒";
          btn.innerHTML = `<span class="lvl-icon">${icon}</span><span class="lvl-num">L${lvl.id}</span><span class="lvl-name">${escapeHtml(lvl.title)}</span>`;
          if (lvl.unlocked) {
            btn.addEventListener("click", () => loadLevel(lvl.id));
          }
          listEl.appendChild(btn);
        }
        groupEl.appendChild(listEl);
      }
      els.nav.appendChild(groupEl);
    }
  }

  function escapeHtml(str) {
    return str.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function renderFiles(files) {
    els.fileList.innerHTML = "";
    for (const f of files) {
      const btn = document.createElement("button");
      btn.className = "file-item";
      if (f.is_dir) btn.classList.add("dir");
      if (f.is_exec) btn.classList.add("exec");
      if (f.path === state.activeFile) btn.classList.add("active");
      const label = f.is_dir ? `📁 ${f.path}/` : f.is_exec ? `⚡ ${f.path}` : f.path;
      const meta = f.is_dir ? "" : `${f.size}B`;
      btn.innerHTML = `<span>${escapeHtml(label)}</span><span>${meta}</span>`;
      if (!f.is_dir) {
        btn.addEventListener("click", () => openFile(f.path));
      }
      els.fileList.appendChild(btn);
    }
  }

  async function openFile(relPath) {
    try {
      const res = await api(`/api/level/${state.currentLevelId}/file?path=${encodeURIComponent(relPath)}`);
      state.activeFile = relPath;
      els.editorFilename.textContent = relPath + (res.binary ? " (read-only binary)" : "");
      els.codeEditor.value = res.content;
      els.codeEditor.disabled = res.binary;
      els.btnSaveFile.disabled = res.binary;
      renderFiles(state.currentDetail.files);
    } catch (err) {
      appendTerm(`Error opening file: ${err.message}\n`, "term-err");
    }
  }

  async function saveActiveFile() {
    if (!state.activeFile || els.codeEditor.disabled) return;
    try {
      const res = await api(`/api/level/${state.currentLevelId}/write_file`, {
        method: "POST",
        body: JSON.stringify({ path: state.activeFile, content: els.codeEditor.value }),
      });
      state.currentDetail.files = res.files;
      renderFiles(res.files);
      appendTerm(`[saved ${state.activeFile}]\n`, "term-sys");
    } catch (err) {
      appendTerm(`Save error: ${err.message}\n`, "term-err");
    }
  }

  async function loadLevel(levelId) {
    try {
      const detail = await api(`/api/level/${levelId}`);
      state.currentLevelId = levelId;
      state.currentDetail = detail;
      state.openStages.add(detail.stage);
      state.activeFile = null;
      els.codeEditor.value = "";
      els.codeEditor.disabled = true;
      els.btnSaveFile.disabled = true;
      els.editorFilename.textContent = "Select a file to view or edit";

      els.badgeStage.textContent = `Stage ${detail.stage}: ${detail.stage_title}`;
      els.badgeMode.textContent = detail.mode.toUpperCase();
      els.badgeStatus.textContent = detail.solved ? "SOLVED" : "UNLOCKED";
      els.levelTitle.textContent = `Level ${detail.id} — ${detail.title}`;
      els.bookRef.textContent = `Book Reference: ${detail.book_ref}`;
      els.levelGoal.textContent = detail.goal;
      els.levelHint.textContent = detail.hint;
      els.levelHint.classList.add("hidden");
      els.btnToggleHint.textContent = "Show Hint";

      els.levelCommands.innerHTML = "";
      for (const cmd of detail.commands) {
        const chip = document.createElement("span");
        chip.className = "cmd-chip";
        chip.textContent = cmd;
        els.levelCommands.appendChild(chip);
      }

      updatePrompt(detail.cwd);
      renderFiles(detail.files);

      els.verifyWrap.classList.toggle("hidden", !detail.has_verify);
      els.verifyStatus.textContent = "";
      els.flagInput.value = "";
      els.flagFeedback.textContent = "";
      els.flagFeedback.className = "flag-feedback";

      els.termOut.innerHTML = "";
      appendTerm(`--- Connected to Level ${detail.id}: ${detail.title} ---\n`, "term-sys");

      const firstStarter = detail.starter_files && detail.starter_files[0];
      if (firstStarter) {
        await openFile(firstStarter);
      }
      renderSidebar();
      els.termInput.focus();
    } catch (err) {
      appendTerm(`Failed to load level: ${err.message}\n`, "term-err");
    }
  }

  function updatePrompt(cwd) {
    const pad = String(state.currentLevelId).padStart(3, "0");
    els.cwdPill.textContent = cwd;
    els.termPrompt.textContent = `ch01_L${pad}@blp:${cwd}$`;
  }

  async function refreshLevels(selectLevelId = null) {
    state.levelsData = await api("/api/levels");
    const target = selectLevelId ?? state.levelsData.unlocked_max;
    await loadLevel(target);
  }

  // Event bindings
  els.btnToggleHint.addEventListener("click", () => {
    const hidden = els.levelHint.classList.toggle("hidden");
    els.btnToggleHint.textContent = hidden ? "Show Hint" : "Hide Hint";
  });

  els.btnClearTerm.addEventListener("click", () => {
    els.termOut.innerHTML = "";
  });

  els.termForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const cmd = els.termInput.value;
    if (!cmd.trim()) return;
    state.history.push(cmd);
    state.historyIdx = state.history.length;
    els.termInput.value = "";

    if (cmd.trim() === "clear") {
      els.termOut.innerHTML = "";
      return;
    }

    appendTerm(`${els.termPrompt.textContent} ${cmd}\n`, "term-cmd");
    try {
      const res = await api(`/api/level/${state.currentLevelId}/exec`, {
        method: "POST",
        body: JSON.stringify({ command: cmd }),
      });
      if (res.stdout) appendTerm(res.stdout, "term-out");
      if (res.stderr) appendTerm(res.stderr, "term-err");
      updatePrompt(res.cwd);
      state.currentDetail.files = res.files;
      renderFiles(res.files);
    } catch (err) {
      appendTerm(`${err.message}\n`, "term-err");
    }
  });

  els.termInput.addEventListener("keydown", (e) => {
    if (e.key === "ArrowUp") {
      e.preventDefault();
      if (state.historyIdx > 0) {
        state.historyIdx -= 1;
        els.termInput.value = state.history[state.historyIdx];
      }
    } else if (e.key === "ArrowDown") {
      e.preventDefault();
      if (state.historyIdx < state.history.length - 1) {
        state.historyIdx += 1;
        els.termInput.value = state.history[state.historyIdx];
      } else {
        state.historyIdx = state.history.length;
        els.termInput.value = "";
      }
    } else if (e.ctrlKey && e.key.toLowerCase() === "l") {
      e.preventDefault();
      els.termOut.innerHTML = "";
    }
  });

  els.btnNewFile.addEventListener("click", async () => {
    const name = prompt("New filename (e.g. hello.c, lib.h, Makefile):");
    if (!name || !name.trim()) return;
    const clean = name.trim();
    try {
      const res = await api(`/api/level/${state.currentLevelId}/write_file`, {
        method: "POST",
        body: JSON.stringify({ path: clean, content: "" }),
      });
      state.currentDetail.files = res.files;
      renderFiles(res.files);
      await openFile(clean);
      els.codeEditor.focus();
    } catch (err) {
      appendTerm(`Could not create file: ${err.message}\n`, "term-err");
    }
  });

  els.btnSaveFile.addEventListener("click", saveActiveFile);
  els.codeEditor.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
      e.preventDefault();
      saveActiveFile();
    }
  });

  els.btnVerify.addEventListener("click", async () => {
    els.verifyStatus.textContent = "Running Gatekeeper...";
    try {
      const res = await api(`/api/level/${state.currentLevelId}/verify`, {
        method: "POST",
        body: "{}",
      });
      if (res.passed) {
        els.verifyStatus.textContent = `PASSED! Flag: ${res.flag}`;
        els.flagInput.value = res.flag;
        appendTerm(`[Gatekeeper PASSED]\n${res.message}\nFlag: ${res.flag}\n`, "term-sys");
      } else {
        els.verifyStatus.textContent = "Not yet passing — check terminal output.";
        appendTerm(`[Gatekeeper FAILED]\n${res.message}\n`, "term-err");
      }
    } catch (err) {
      els.verifyStatus.textContent = err.message;
    }
  });

  els.flagForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const flag = els.flagInput.value.trim();
    if (!flag) return;
    try {
      const res = await api(`/api/level/${state.currentLevelId}/submit_flag`, {
        method: "POST",
        body: JSON.stringify({ flag }),
      });
      els.flagFeedback.textContent = res.message;
      els.flagFeedback.className = `flag-feedback ${res.correct ? "ok" : "err"}`;
      if (res.correct) {
        state.levelsData = await api("/api/levels");
        if (res.next_level) {
          setTimeout(() => loadLevel(res.next_level), 500);
        } else {
          renderSidebar();
        }
      }
    } catch (err) {
      els.flagFeedback.textContent = err.message;
      els.flagFeedback.className = "flag-feedback err";
    }
  });

  els.btnResetLevel.addEventListener("click", async () => {
    await api(`/api/level/${state.currentLevelId}/reset`, { method: "POST", body: "{}" });
    await loadLevel(state.currentLevelId);
  });

  els.btnJumpCurrent.addEventListener("click", () => {
    if (state.levelsData) loadLevel(state.levelsData.unlocked_max);
  });

  els.btnResetAll.addEventListener("click", async () => {
    if (!confirm("Reset ALL Chapter 1 progress back to Level 1?")) return;
    state.levelsData = await api("/api/reset_progress", { method: "POST", body: "{}" });
    await loadLevel(1);
  });

  refreshLevels(1);
})();
