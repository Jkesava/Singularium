const tasks = [];
let nextId = 1;

const form = document.getElementById("task-form");
const jsonInput = document.getElementById("json-input");
const loadJsonBtn = document.getElementById("load-json");
const analyzeBtn = document.getElementById("analyze-btn");
const strategySelect = document.getElementById("strategy-select");
const tasksContainer = document.getElementById("tasks-container");
const statusEl = document.getElementById("status");

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const title = document.getElementById("title").value.trim();
  const dueDate = document.getElementById("due_date").value || null;
  const hours = parseFloat(document.getElementById("hours").value || "0");
  const importance = parseInt(
    document.getElementById("importance").value || "0",
    10
  );
  const depsRaw = document.getElementById("dependencies").value.trim();

  if (!title) {
    alert("Title is required");
    return;
  }

  const deps = depsRaw
    ? depsRaw
        .split(",")
        .map((x) => parseInt(x.trim(), 10))
        .filter((x) => !isNaN(x))
    : [];

  tasks.push({
    id: nextId++,
    title,
    due_date: dueDate,
    estimated_hours: hours,
    importance,
    dependencies: deps,
  });

  form.reset();
  renderLocalTasks();
});

loadJsonBtn.addEventListener("click", () => {
  try {
    const data = JSON.parse(jsonInput.value);
    if (!Array.isArray(data)) {
      alert("JSON must be an array of tasks.");
      return;
    }
    data.forEach((t) => {
      tasks.push({
        id: t.id || nextId++,
        title: t.title || `Task ${nextId}`,
        due_date: t.due_date || null,
        estimated_hours: t.estimated_hours || 0,
        importance: t.importance || 0,
        dependencies: t.dependencies || [],
      });
    });
    renderLocalTasks();
  } catch (err) {
    alert("Invalid JSON: " + err.message);
  }
});

function renderLocalTasks() {
  statusEl.textContent = `Loaded ${tasks.length} task(s).`;
}

analyzeBtn.addEventListener("click", async () => {
  if (!tasks.length) {
    alert("Please add at least one task.");
    return;
  }
  statusEl.textContent = "Analyzing...";
  try {
    const strategy = strategySelect.value;
    const res = await fetch(
      "http://127.0.0.1:8000/api/tasks/analyze/?strategy=" + strategy,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(tasks),
      }
    );
    const data = await res.json();
    if (!res.ok) {
      statusEl.textContent = data.error || "Error from API";
      return;
    }
    renderAnalyzedTasks(data);
    statusEl.textContent = `Received ${data.length} scored task(s). Top 3 are your suggestions.`;
  } catch (err) {
    statusEl.textContent = "Request failed: " + err.message;
  }
});

function renderAnalyzedTasks(data) {
  tasksContainer.innerHTML = "";
  data.forEach((t, index) => {
    const div = document.createElement("div");
    div.className = "task-card";

    const badge = document.createElement("span");
    badge.classList.add("badge");
    if (index < 3) {
      badge.classList.add("high");
      badge.textContent = "HIGH";
    } else if (index < 6) {
      badge.classList.add("medium");
      badge.textContent = "MEDIUM";
    } else {
      badge.classList.add("low");
      badge.textContent = "LOW";
    }

    const header = document.createElement("div");
    header.className = "task-header";
    const title = document.createElement("h3");
    title.textContent = t.title;
    const score = document.createElement("span");
    score.textContent = "Score: " + t.score.toFixed(2);
    header.appendChild(title);
    header.appendChild(score);

    const meta = document.createElement("p");
    meta.textContent =
      `Due: ${t.due_date || "N/A"} · Hours: ${t.estimated_hours} · ` +
      `Importance: ${t.importance} · Depends on: ${
        t.dependencies.join(", ") || "None"
      }`;

    const expl = document.createElement("p");
    expl.textContent = "Why: " + t.explanation;

    div.appendChild(header);
    div.appendChild(badge);
    div.appendChild(meta);
    div.appendChild(expl);
    tasksContainer.appendChild(div);
  });
}
