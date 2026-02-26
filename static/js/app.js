/* ============================================================
   Writing Study — Client-side JS
   ============================================================ */

// ---------------------------------------------------------------------------
// Draft autosave (initial and final drafts)
// ---------------------------------------------------------------------------

let autosaveInitialEnabled = true;
let autosaveFinalEnabled = true;
let autosaveInitialTimer = null;
let autosaveFinalTimer = null;

function startAutosave(genre, draftType) {
  draftType = draftType || "initial";
  if (draftType === "final") {
    if (autosaveFinalTimer) clearInterval(autosaveFinalTimer);
    autosaveFinalTimer = setInterval(() => {
      if (autosaveFinalEnabled) saveDraft(genre, "final");
    }, 60000);
  } else {
    if (autosaveInitialTimer) clearInterval(autosaveInitialTimer);
    autosaveInitialTimer = setInterval(() => {
      if (autosaveInitialEnabled) saveDraft(genre, "initial");
    }, 60000);
  }
}

function toggleAutosave(draftType) {
  draftType = draftType || "initial";
  if (draftType === "final") {
    autosaveFinalEnabled = !autosaveFinalEnabled;
    const label = document.getElementById("autosave-label-final");
    if (label) label.textContent = autosaveFinalEnabled ? "ON" : "OFF";
  } else {
    autosaveInitialEnabled = !autosaveInitialEnabled;
    const label = document.getElementById("autosave-label-initial");
    if (label) label.textContent = autosaveInitialEnabled ? "ON" : "OFF";
  }
}

async function saveDraft(genre, draftType) {
  draftType = draftType || "initial";
  const textareaId = draftType === "final" ? "final-draft-textarea" : "initial-draft-textarea";
  const statusElId = draftType === "final" ? "save-status-final" : "save-status-initial";

  const textarea = document.getElementById(textareaId);
  if (!textarea) return;

  const text = textarea.value;
  const statusEl = document.getElementById(statusElId);

  try {
    const resp = await fetch(`/essay/${genre}/save`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, draft_type: draftType }),
    });

    if (!resp.ok) throw new Error("Server error");

    const data = await resp.json();
    if (statusEl) {
      statusEl.innerHTML =
        `Last saved: Version ${data.version} at ${data.saved_at}` +
        ` <span class="save-confirmed ms-2"><i class="bi bi-check-circle"></i> Saved</span>`;
      setTimeout(() => {
        const conf = statusEl.querySelector(".save-confirmed");
        if (conf) conf.remove();
      }, 3000);
    }
  } catch (err) {
    if (statusEl) {
      statusEl.innerHTML =
        `<span class="text-danger"><i class="bi bi-exclamation-circle"></i> Save failed. Please try again.</span>`;
    }
  }
}

// ---------------------------------------------------------------------------
// Guided writing — save outline via AJAX
// ---------------------------------------------------------------------------

async function saveGuidedWriting(genre) {
  const fields = {
    title: (document.getElementById("gw-title") || {}).value || "",
    thesis_statement: (document.getElementById("gw-thesis") || {}).value || "",
    conclusion: (document.getElementById("gw-conclusion") || {}).value || "",
    body_paragraphs: [1, 2, 3].map(function(n) {
      return {
        topic_sentence: (document.getElementById("gw-bp" + n + "-topic") || {}).value || "",
        point_a: (document.getElementById("gw-bp" + n + "-a") || {}).value || "",
        point_b: (document.getElementById("gw-bp" + n + "-b") || {}).value || "",
        point_c: (document.getElementById("gw-bp" + n + "-c") || {}).value || "",
        point_d: (document.getElementById("gw-bp" + n + "-d") || {}).value || "",
      };
    }),
  };

  const statusEl = document.getElementById("gw-save-status");
  if (statusEl) statusEl.textContent = "Saving…";

  try {
    const resp = await fetch(`/essay/${genre}/guided/save`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(fields),
    });

    if (!resp.ok) throw new Error("Server error");

    const data = await resp.json();
    if (statusEl) {
      statusEl.innerHTML =
        `<span class="save-confirmed"><i class="bi bi-check-circle"></i> Saved at ${data.last_saved}</span>`;
      setTimeout(() => { statusEl.innerHTML = ""; }, 3000);
    }
  } catch (err) {
    if (statusEl) {
      statusEl.innerHTML =
        `<span class="text-danger"><i class="bi bi-exclamation-circle"></i> Save failed.</span>`;
    }
  }
}

// ---------------------------------------------------------------------------
// Copy prompt to clipboard
// ---------------------------------------------------------------------------

function copyPrompt(key) {
  const el = document.getElementById("prompt-" + key);
  if (!el) return;
  const text = el.innerText || el.textContent;
  navigator.clipboard.writeText(text).then(function() {
    const iconEl = document.getElementById("copy-icon-" + key);
    const labelEl = document.getElementById("copy-label-" + key);
    if (iconEl) iconEl.className = "bi bi-clipboard-check";
    if (labelEl) labelEl.textContent = "Copied!";
    setTimeout(function() {
      if (iconEl) iconEl.className = "bi bi-clipboard";
      if (labelEl) labelEl.textContent = "Copy";
    }, 2000);
  }).catch(function() {
    alert("Could not copy. Please select and copy the text manually.");
  });
}

// ---------------------------------------------------------------------------
// Save both pasted AI feedback textareas
// ---------------------------------------------------------------------------

async function saveAiFeedback(genre) {
  const langEl = document.getElementById("ai-language-feedback");
  const movesEl = document.getElementById("ai-moves-feedback");
  const msgEl = document.getElementById("ai-feedback-save-msg");

  if (!langEl || !movesEl) return;
  if (msgEl) msgEl.textContent = "Saving…";

  try {
    const resp = await fetch(`/essay/${genre}/ai_feedback/save`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        language_feedback: langEl.value,
        moves_feedback: movesEl.value,
      }),
    });

    if (!resp.ok) throw new Error("Server error");

    if (msgEl) {
      msgEl.innerHTML = `<span class="save-confirmed"><i class="bi bi-check-circle"></i> Saved</span>`;
      setTimeout(function() { msgEl.innerHTML = ""; }, 3000);
    }
  } catch (err) {
    if (msgEl) {
      msgEl.innerHTML =
        `<span class="text-danger"><i class="bi bi-exclamation-circle"></i> Save failed.</span>`;
    }
  }
}

// ---------------------------------------------------------------------------
// Save a single decision entry
// ---------------------------------------------------------------------------

async function saveDecision(genre, decisionKey) {
  const decisionEl = document.getElementById("decision-" + decisionKey);
  const reasonEl = document.getElementById("reason-" + decisionKey);
  const msgEl = document.getElementById("save-msg-" + decisionKey);

  if (!decisionEl || !reasonEl) return;

  const payload = {
    decision: decisionEl.value || null,
    reason: reasonEl.value,
  };

  if (msgEl) msgEl.textContent = "Saving…";

  try {
    const resp = await fetch(`/essay/${genre}/decision/${decisionKey}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!resp.ok) throw new Error("Server error");

    if (msgEl) {
      msgEl.innerHTML = `<span class="save-confirmed"><i class="bi bi-check-circle"></i> Saved</span>`;
      setTimeout(function() { msgEl.innerHTML = ""; }, 3000);
    }

    updateDecisionBadge(decisionKey, payload.decision);
    updateProgress();

  } catch (err) {
    if (msgEl) {
      msgEl.innerHTML =
        `<span class="text-danger"><i class="bi bi-exclamation-circle"></i> Save failed.</span>`;
    }
  }
}

// ---------------------------------------------------------------------------
// Update per-decision status badge
// ---------------------------------------------------------------------------

function updateDecisionBadge(decisionKey, decision) {
  const el = document.getElementById("status-" + decisionKey);
  if (!el) return;

  if (decision === "accepted") {
    el.innerHTML = `<span class="badge bg-success"><i class="bi bi-check-lg me-1"></i>Accepted</span>`;
  } else if (decision === "rejected") {
    el.innerHTML = `<span class="badge bg-danger"><i class="bi bi-x-lg me-1"></i>Rejected</span>`;
  } else {
    el.innerHTML = `<span class="badge bg-secondary">Not completed</span>`;
  }
}

// ---------------------------------------------------------------------------
// Update overall progress bar
// ---------------------------------------------------------------------------

function updateProgress() {
  if (typeof TOTAL_DECISIONS === "undefined") return;

  let done = 0;
  document.querySelectorAll(".decision-status").forEach(function(el) {
    const badge = el.querySelector(".badge");
    if (badge && (badge.classList.contains("bg-success") || badge.classList.contains("bg-danger"))) {
      done++;
    }
  });

  completedDecisions = done;
  const pct = Math.round((done / TOTAL_DECISIONS) * 100);
  const bar = document.getElementById("progress-bar");
  const label = document.getElementById("progress-label");
  if (bar) {
    bar.style.width = pct + "%";
    bar.setAttribute("aria-valuenow", done);
  }
  if (label) {
    label.textContent = done + " / " + TOTAL_DECISIONS + " decisions completed";
  }
}
