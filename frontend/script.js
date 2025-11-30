let tasks = [];
let counter = 1;

const form = document.getElementById("task-form");
const taskList = document.getElementById("task-list");
const jsonInput = document.getElementById("json-input");
const strategySelect = document.getElementById("strategy");
const analyzeBtn = document.getElementById("analyze-btn");
const resultsEl = document.getElementById("results");
const loadingEl = document.getElementById("loading");
const errorEl = document.getElementById("error");

form.addEventListener("submit", (e) => {
  e.preventDefault();

  const task = {
    id: String(counter++),
    title: document.getElementById("title").value,
    due_date: document.getElementById("due_date").value || null,
    estimated_hours: parseFloat(document.getElementById("estimated_hours").value) || null,
    importance: parseInt(document.getElementById("importance").value) || null,
    dependencies: document.getElementById("dependencies").value
      .split(",")
      .map(x => x.trim())
      .filter(x => x !== "")
  };

  tasks.push(task);
  renderTaskList();
  form.reset();
});

function renderTaskList() {
  taskList.innerHTML = "";
  tasks.forEach(t => {
    const li = document.createElement("li");
    li.textContent = `${t.id}: ${t.title}`;
    taskList.appendChild(li);
  });
}

analyzeBtn.addEventListener("click", async () => {
  errorEl.classList.add("hidden");
  resultsEl.innerHTML = "";

  let payload = tasks;
  const jsonText = jsonInput.value.trim();

  if (jsonText) {
    try {
      payload = JSON.parse(jsonText);
    } catch {
      errorEl.textContent = "Invalid JSON";
      errorEl.classList.remove("hidden");
      return;
    }
  }

  if (payload.length === 0) {
    errorEl.textContent = "Add at least one task";
    errorEl.classList.remove("hidden");
    return;
  }

  loadingEl.classList.remove("hidden");

  try {
  const response = await fetch("http://127.0.0.1:8000/api/tasks/analyze/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      strategy: strategySelect.value,
      tasks: payload
    })
  });

  if (!response.ok) {
    const text = await response.text();
    console.error("SERVER ERROR:", response.status, text);
    errorEl.textContent = `Server error: ${response.status}`;
    errorEl.classList.remove("hidden");
    return;
  }

  const data = await response.json();
  renderResults(data.tasks);

} catch (e) {
  console.error("FETCH ERROR:", e);
  errorEl.textContent = "Error: " + e.message;
  errorEl.classList.remove("hidden");
}



  loadingEl.classList.add("hidden");
});

function renderResults(tasks) {
  const scores = tasks.map(t => t.score);
  const max = Math.max(...scores);
  const min = Math.min(...scores);
  const range = max - min || 1;

  tasks.forEach(t => {
    const li = document.createElement("li");
    li.classList.add("task-card");

    const norm = (t.score - min) / range;
    if (norm > 0.66) li.classList.add("priority-high");
    else if (norm > 0.33) li.classList.add("priority-medium");
    else li.classList.add("priority-low");

    li.innerHTML = `
      <strong>${t.title}</strong> (Score: ${t.score})<br/>
      Due: ${t.due_date || "n/a"}, 
      Effort: ${t.estimated_hours || "n/a"}h, 
      Importance: ${t.importance || "n/a"}<br/>
      <em>${t.explanation}</em>
    `;

    resultsEl.appendChild(li);
  });
}
