async function fetchJSON(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed: ${response.status}`);
  }
  return response.json();
}

function renderStatus(status) {
  const el = document.getElementById("status");
  el.textContent = `${status.note_count || 0} notes indexed · LLM ${status.llm_enabled ? "on" : "off"}`;
}

function renderEvidence(items) {
  const root = document.getElementById("evidence");
  root.innerHTML = "";
  if (!items.length) {
    root.innerHTML = `<p class="muted">No supporting notes found.</p>`;
    return;
  }
  for (const item of items) {
    const tags = item.tags.map((tag) => `<span class="pill">#${tag}</span>`).join("");
    const node = document.createElement("section");
    node.className = "evidence-item";
    node.innerHTML = `
      <h3>${item.title}</h3>
      <p class="scoreline">${item.path}</p>
      <p class="scoreline">hybrid ${item.score} · keyword ${item.keyword_score} · semantic ${item.semantic_score} · structure ${item.structure_score}</p>
      <p>${item.snippet || "No snippet available."}</p>
      <div>${tags}</div>
    `;
    root.appendChild(node);
  }
}

function renderGenerated(result) {
  const root = document.getElementById("generated");
  if (!result) {
    root.innerHTML = `<p class="muted">LLM synthesis disabled. Inspect the retrieved evidence directly.</p>`;
    return;
  }
  const followUps = (result.follow_up_questions || []).map((item) => `<span class="pill">${item}</span>`).join("");
  root.innerHTML = `
    <p>${result.grounded_answer || "No answer."}</p>
    <p class="muted">${result.reasoning_summary || ""}</p>
    <div>${followUps}</div>
  `;
}

function renderSimpleList(id, items, formatter) {
  const root = document.getElementById(id);
  root.innerHTML = "";
  if (!items.length) {
    root.innerHTML = `<p class="muted">No suggestions.</p>`;
    return;
  }
  for (const item of items) {
    const node = document.createElement("div");
    node.className = "evidence-item";
    node.innerHTML = formatter(item);
    root.appendChild(node);
  }
}

async function refreshStatus() {
  renderStatus(await fetchJSON("/api/status"));
}

async function reindex() {
  const status = document.getElementById("status");
  status.textContent = "Rebuilding index...";
  const result = await fetchJSON("/api/reindex", { method: "POST" });
  status.textContent = `${result.note_count} notes indexed`;
}

async function submitQuery() {
  const query = document.getElementById("query").value.trim();
  if (!query) {
    return;
  }
  const result = await fetchJSON(`/api/query?q=${encodeURIComponent(query)}`);
  document.getElementById("retrieved-summary").textContent = result.retrieved_summary;
  renderEvidence(result.evidence || []);
  renderGenerated(result.generated);
  renderSimpleList("related", result.related_notes || [], (item) => `<strong>${item.note_id}</strong><p class="muted">Connection strength ${item.strength}</p>`);
  renderSimpleList("missing", result.missing_links || [], (item) => `<strong>${item.from} → ${item.to}</strong><p class="muted">${item.reason}</p>`);
}

document.getElementById("reindex").addEventListener("click", () => reindex().catch((error) => alert(error.message)));
document.getElementById("submit").addEventListener("click", () => submitQuery().catch((error) => alert(error.message)));
refreshStatus().catch((error) => {
  document.getElementById("status").textContent = error.message;
});
