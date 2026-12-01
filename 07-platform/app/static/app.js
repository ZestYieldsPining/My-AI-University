const $ = (sel) => document.querySelector(sel);

// Tab 切换
document.querySelectorAll(".tab").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab").forEach((t) => t.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    $(`#tab-${btn.dataset.tab}`).classList.add("active");
  });
});

async function fetchJson(url, options = {}) {
  const resp = await fetch(url, options);
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({ detail: resp.statusText }));
    throw new Error(err.detail || "请求失败");
  }
  return resp.json();
}

async function loadHealth() {
  const data = await fetchJson("/api/health");
  const modeLabel = data.agent_mode === "llm" ? "Agent 模式：在线 LLM" : "Agent 模式：local-tools（离线可用）";
  $("#agent-mode-badge").textContent = modeLabel;
}

async function loadOverview() {
  const data = await fetchJson("/api/overview");
  $("#kpi-rate").textContent = `${data.summary.completion_rate}%`;
  $("#kpi-counts").textContent = `已完成 ${data.summary.done} / 总任务 ${data.summary.total}`;
  $("#kpi-cards").textContent = `${data.assets.knowledge_cards} 篇`;
  $("#kpi-assistants").textContent = `${data.assets.assistants} / 6`;
  $("#kpi-modules").textContent = `${data.assets.learning_modules} 个`;

  $("#daily-date-title").textContent = `今日核心任务（${data.daily.date_label}）`;
  const listEl = $("#daily-task-list");
  listEl.innerHTML = "";
  data.daily.items.forEach((item) => {
    const li = document.createElement("li");
    li.className = `task-item ${item.done ? "done" : ""}`;
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = item.done;
    checkbox.id = `task-${item.line_number}`;
    checkbox.addEventListener("change", async () => {
      await fetchJson("/api/tasks/toggle", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ line_number: item.line_number }),
      });
      await loadOverview();
    });
    const label = document.createElement("label");
    label.htmlFor = checkbox.id;
    label.textContent = item.text;
    li.append(checkbox, label);
    listEl.appendChild(li);
  });

  const progEl = $("#file-progress-list");
  progEl.innerHTML = "";
  data.files.forEach((f) => {
    const row = document.createElement("div");
    row.className = "progress-row";
    row.innerHTML = `
      <div class="progress-meta">
        <span>${f.path}</span>
        <span>${f.done}/${f.total} (${f.completion_rate}%)</span>
      </div>
      <div class="bar-bg"><div class="bar-fill" style="width:${f.completion_rate}%"></div></div>
    `;
    progEl.appendChild(row);
  });
}

async function openDocument(relPath) {
  const doc = await fetchJson(`/api/document?path=${encodeURIComponent(relPath)}`);
  $("#doc-title").textContent = doc.title;
  $("#doc-path").textContent = doc.path;
  $("#doc-content").textContent = doc.content;
  document.querySelectorAll(".doc-link").forEach((el) => {
    el.classList.toggle("active", el.dataset.path === relPath);
  });
}

async function loadDocuments() {
  const data = await fetchJson("/api/documents");
  const groups = {};
  data.documents.forEach((doc) => {
    if (!groups[doc.group]) groups[doc.group] = [];
    groups[doc.group].push(doc);
  });

  const treeEl = $("#doc-tree");
  treeEl.innerHTML = "";
  Object.entries(groups).forEach(([groupName, docs]) => {
    const h = document.createElement("div");
    h.className = "doc-group-title";
    h.textContent = groupName;
    treeEl.appendChild(h);
    docs.forEach((doc) => {
      const btn = document.createElement("button");
      btn.className = "doc-link";
      btn.dataset.path = doc.path;
      btn.textContent = doc.title;
      btn.addEventListener("click", () => openDocument(doc.path));
      treeEl.appendChild(btn);
    });
  });
  if (data.documents.length > 0) {
    openDocument(data.documents[0].path);
  }
}

async function runSearch() {
  const q = $("#search-input").value.trim();
  const box = $("#search-results");
  if (!q) {
    box.classList.add("hidden");
    return;
  }
  const data = await fetchJson(`/api/search?q=${encodeURIComponent(q)}`);
  box.classList.remove("hidden");
  if (data.count === 0) {
    box.innerHTML = `未找到包含「${q}」的记录。`;
    return;
  }
  box.innerHTML = `<strong>命中 ${data.count} 条（点击跳转）：</strong>`;
  data.hits.forEach((hit) => {
    const div = document.createElement("div");
    div.className = "hit-item";
    div.textContent = `${hit.path}:${hit.line_number} — ${hit.snippet}`;
    div.addEventListener("click", () => openDocument(hit.path));
    box.appendChild(div);
  });
}

async function loadAssistants() {
  const data = await fetchJson("/api/assistants");
  const grid = $("#assistants-grid");
  grid.innerHTML = "";
  data.assistants.forEach((item) => {
    const card = document.createElement("div");
    card.className = "assistant-card";
    card.innerHTML = `
      <h3>${item.title}</h3>
      <div class="assistant-meta">推荐平台：${item.platform}</div>
      <div class="assistant-meta">${item.boundary}</div>
      <pre class="prompt-preview"></pre>
      <button class="btn-primary copy-btn">一键复制：System Prompt + 最新 PROFILE</button>
    `;
    card.querySelector(".prompt-preview").textContent = item.system_prompt;
    const btn = card.querySelector(".copy-btn");
    btn.addEventListener("click", async () => {
      await navigator.clipboard.writeText(item.combined_prompt);
      const old = btn.textContent;
      btn.textContent = "✅ 已复制完整上下文 + 指令";
      setTimeout(() => { btn.textContent = old; }, 1800);
    });
    grid.appendChild(card);
  });
}

function appendChatMessage(role, text) {
  const box = $("#chat-messages");
  const div = document.createElement("div");
  div.className = `msg ${role}`;
  div.textContent = text;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

async function sendAgentMessage(message) {
  appendChatMessage("user", message);
  const data = await fetchJson("/api/agent/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message }),
  });
  appendChatMessage("bot", data.reply);

  const traceEl = $("#tool-trace");
  if (!data.tool_calls || data.tool_calls.length === 0) {
    traceEl.textContent = "本次回答未调用外部工具。";
    return;
  }
  traceEl.innerHTML = "";
  data.tool_calls.forEach((tc, idx) => {
    const item = document.createElement("div");
    item.className = "trace-item";
    const summary = JSON.stringify({ arguments: tc.arguments, result: tc.result }, null, 2);
    item.innerHTML = `<strong>#${idx + 1} ${tc.tool}</strong><pre></pre>`;
    item.querySelector("pre").textContent = summary;
    traceEl.appendChild(item);
  });
}

$("#refresh-overview").addEventListener("click", loadOverview);
$("#search-btn").addEventListener("click", runSearch);
$("#search-input").addEventListener("keydown", (e) => { if (e.key === "Enter") runSearch(); });
$("#chat-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const input = $("#chat-input");
  const msg = input.value.trim();
  if (!msg) return;
  input.value = "";
  await sendAgentMessage(msg);
});
document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => sendAgentMessage(chip.dataset.q));
});

Promise.all([loadHealth(), loadOverview(), loadDocuments(), loadAssistants()]);
