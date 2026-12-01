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

let currentDocPath = "";
let docRawMode = false;

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function resolveRelativeDocPath(baseDocPath, href) {
  if (!href || /^https?:\/\//i.test(href) || href.startsWith("#")) return null;
  const cleanHref = href.split("#")[0].trim();
  if (!cleanHref.toLowerCase().endsWith(".md")) return null;
  const baseParts = baseDocPath ? baseDocPath.split("/").slice(0, -1) : [];
  for (const part of cleanHref.split("/")) {
    if (!part || part === ".") continue;
    if (part === "..") {
      if (baseParts.length > 0) baseParts.pop();
    } else {
      baseParts.push(part);
    }
  }
  return baseParts.join("/");
}

function renderInlineMarkdown(escapedLine) {
  const codeTokens = [];
  let text = escapedLine.replace(/`([^`]+)`/g, (_, code) => {
    const idx = codeTokens.length;
    codeTokens.push(`<code class="md-inline">${code}</code>`);
    return `\u0000ICODE${idx}\u0000`;
  });
  text = text.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (_, label, href) => {
    const resolved = resolveRelativeDocPath(currentDocPath, href);
    if (resolved) {
      return `<a href="#" class="md-doc-link" data-doc-target="${escapeHtml(resolved)}">${label}</a>`;
    }
    if (/^https?:\/\//i.test(href)) {
      return `<a href="${href}" target="_blank" rel="noopener noreferrer">${label}</a>`;
    }
    return `<span>${label}</span>`;
  });
  text = text.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
  text = text.replace(/\*([^*]+)\*/g, "<em>$1</em>");
  return text.replace(/\u0000ICODE(\d+)\u0000/g, (_, i) => codeTokens[Number(i)]);
}

function renderMarkdownBlocks(rawText) {
  // 1. 先提取围栏代码块（避免内部语法被后续规则误解析）
  const codeBlocks = [];
  let text = rawText.replace(/\r\n/g, "\n").replace(
    /```([a-zA-Z0-9_-]*)\n([\s\S]*?)```/g,
    (_, lang, code) => {
      const idx = codeBlocks.length;
      const cls = lang ? ` data-lang="${escapeHtml(lang)}"` : "";
      codeBlocks.push(`<pre class="md-code"${cls}><code>${escapeHtml(code.replace(/\n$/, ""))}</code></pre>`);
      return `\n\u0000CBLOCK${idx}\u0000\n`;
    },
  );

  // 2. 提取折叠自测题块 <details><summary>...</summary>...</details>
  const detailsBlocks = [];
  text = text.replace(
    /<details>\s*<summary>([\s\S]*?)<\/summary>([\s\S]*?)<\/details>/gi,
    (_, sumText, bodyText) => {
      const idx = detailsBlocks.length;
      const summaryHtml = renderInlineMarkdown(escapeHtml(sumText.trim()));
      const bodyHtml = renderMarkdownBlocks(bodyText.trim());
      detailsBlocks.push(
        `<details class="md-details"><summary>${summaryHtml}</summary><div class="md-details-body">${bodyHtml}</div></details>`,
      );
      return `\n\u0000DBLOCK${idx}\u0000\n`;
    },
  );

  const lines = text.split("\n");
  const out = [];
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();

    if (!trimmed) {
      i += 1;
      continue;
    }

    const codeMatch = trimmed.match(/^\u0000CBLOCK(\d+)\u0000$/);
    if (codeMatch) {
      out.push(codeBlocks[Number(codeMatch[1])]);
      i += 1;
      continue;
    }

    const detMatch = trimmed.match(/^\u0000DBLOCK(\d+)\u0000$/);
    if (detMatch) {
      out.push(detailsBlocks[Number(detMatch[1])]);
      i += 1;
      continue;
    }

    if (/^---+$/.test(trimmed)) {
      out.push("<hr>");
      i += 1;
      continue;
    }

    const heading = trimmed.match(/^(#{1,4})\s+(.*)$/);
    if (heading) {
      const level = heading[1].length;
      out.push(`<h${level}>${renderInlineMarkdown(escapeHtml(heading[2]))}</h${level}>`);
      i += 1;
      continue;
    }

    if (trimmed.startsWith(">")) {
      const quoteLines = [];
      while (i < lines.length && lines[i].trim().startsWith(">")) {
        quoteLines.push(renderInlineMarkdown(escapeHtml(lines[i].trim().replace(/^>\s?/, ""))));
        i += 1;
      }
      out.push(`<blockquote>${quoteLines.join("<br>")}</blockquote>`);
      continue;
    }

    // Markdown 表格
    if (
      trimmed.startsWith("|")
      && i + 1 < lines.length
      && /^\|?[\s:|-]+\|[\s:|-]*$/.test(lines[i + 1].trim())
    ) {
      const parseRow = (rowLine) => rowLine
        .trim()
        .replace(/^\|/, "")
        .replace(/\|$/, "")
        .split("|")
        .map((c) => renderInlineMarkdown(escapeHtml(c.trim())));
      const headers = parseRow(trimmed);
      i += 2;
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith("|")) {
        rows.push(parseRow(lines[i]));
        i += 1;
      }
      const thead = `<thead><tr>${headers.map((h) => `<th>${h}</th>`).join("")}</tr></thead>`;
      const tbody = `<tbody>${rows.map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("")}</tbody>`;
      out.push(`<div class="md-table-wrap"><table>${thead}${tbody}</table></div>`);
      continue;
    }

    // 无序列表 / 复选框
    if (/^[-*]\s+/.test(trimmed)) {
      const items = [];
      while (i < lines.length && /^[-*]\s+/.test(lines[i].trim())) {
        let itemText = lines[i].trim().replace(/^[-*]\s+/, "");
        if (/^\[[xX]\]\s*/.test(itemText)) {
          itemText = "✅ " + itemText.replace(/^\[[xX]\]\s*/, "");
        } else if (/^\[ \]\s*/.test(itemText)) {
          itemText = "⬜ " + itemText.replace(/^\[ \]\s*/, "");
        }
        items.push(`<li>${renderInlineMarkdown(escapeHtml(itemText))}</li>`);
        i += 1;
      }
      out.push(`<ul>${items.join("")}</ul>`);
      continue;
    }

    // 有序列表
    if (/^\d+\.\s+/.test(trimmed)) {
      const items = [];
      while (i < lines.length && /^\d+\.\s+/.test(lines[i].trim())) {
        const itemText = lines[i].trim().replace(/^\d+\.\s+/, "");
        items.push(`<li>${renderInlineMarkdown(escapeHtml(itemText))}</li>`);
        i += 1;
      }
      out.push(`<ol>${items.join("")}</ol>`);
      continue;
    }

    // 普通段落
    const paraLines = [];
    while (
      i < lines.length
      && lines[i].trim()
      && !/^(#{1,4}\s+|>\s?|[-*]\s+|\d+\.\s+|---+$|\u0000)/.test(lines[i].trim())
    ) {
      paraLines.push(renderInlineMarkdown(escapeHtml(lines[i].trim())));
      i += 1;
    }
    out.push(`<p>${paraLines.join("<br>")}</p>`);
  }

  return out.join("\n");
}

function updateDocModeUI() {
  const renderedEl = $("#doc-rendered");
  const rawEl = $("#doc-content");
  const btn = $("#toggle-doc-mode");
  if (docRawMode) {
    renderedEl.classList.add("hidden");
    rawEl.classList.remove("hidden");
    btn.textContent = "切换：排版阅读";
  } else {
    renderedEl.classList.remove("hidden");
    rawEl.classList.add("hidden");
    btn.textContent = "切换：Markdown 源码";
  }
}

async function openDocument(relPath) {
  const doc = await fetchJson(`/api/document?path=${encodeURIComponent(relPath)}`);
  currentDocPath = doc.path;
  $("#doc-title").textContent = doc.title;
  $("#doc-path").textContent = doc.path;
  $("#doc-content").textContent = doc.content;
  const renderedEl = $("#doc-rendered");
  renderedEl.innerHTML = renderMarkdownBlocks(doc.content);
  renderedEl.querySelectorAll("a.md-doc-link").forEach((a) => {
    a.addEventListener("click", (e) => {
      e.preventDefault();
      if (a.dataset.docTarget) openDocument(a.dataset.docTarget);
    });
  });
  updateDocModeUI();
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
    box.textContent = `未找到包含「${q}」的记录。`;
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
$("#toggle-doc-mode").addEventListener("click", () => {
  docRawMode = !docRawMode;
  updateDocModeUI();
});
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
