const mazeDfs = document.getElementById("maze-dfs");
const mazeBfs = document.getElementById("maze-bfs");
const statsDfs = document.getElementById("stats-dfs");
const statsBfs = document.getElementById("stats-bfs");
const runButton = document.getElementById("runSolver");
const runStatus = document.getElementById("runStatus");
const tabs = document.querySelectorAll(".tab");
const dfsView = document.getElementById("dfs-view");
const bfsView = document.getElementById("bfs-view");

function loadData() {
  return fetch(`maze-data.json?ts=${Date.now()}`)
    .then((response) => {
      if (!response.ok) {
        throw new Error("Run the Python script first to generate maze-data.json");
      }
      return response.json();
    })
    .then((data) => {
  renderMazeSplit(data);
  renderStatsSplit(data);
    })
    .catch((error) => {
      statsContainer.textContent = error.message;
      throw error;
    });
}

loadData();

tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    tabs.forEach((t) => t.classList.remove("active"));
    tab.classList.add("active");
    if (tab.dataset.tab === "dfs") {
      dfsView.classList.remove("hidden");
      bfsView.classList.add("hidden");
    } else {
      bfsView.classList.remove("hidden");
      dfsView.classList.add("hidden");
    }
  });
});


// Handle custom cell input visibility
const startCellSelect = document.getElementById("startCell");
const endCellSelect = document.getElementById("endCell");
const startCustomInput = document.getElementById("startCustom");
const endCustomInput = document.getElementById("endCustom");

if (startCellSelect) {
  startCellSelect.addEventListener("change", () => {
    startCustomInput.style.display = startCellSelect.value === "custom" ? "block" : "none";
  });
}

if (endCellSelect) {
  endCellSelect.addEventListener("change", () => {
    endCustomInput.style.display = endCellSelect.value === "custom" ? "block" : "none";
  });
}

if (runButton) {
  runButton.addEventListener("click", () => {
    runButton.disabled = true;
    runStatus.textContent = "Running solver...";
    
    // Get configuration values
    const rows = document.getElementById("rows").value;
    const cols = document.getElementById("cols").value;
    const wallProb = document.getElementById("wallProb").value;
    const startCell = startCellSelect.value === "custom" ? startCustomInput.value : startCellSelect.value;
    const endCell = endCellSelect.value === "custom" ? endCustomInput.value : endCellSelect.value;
    
    // Build query string
    const params = new URLSearchParams({
      rows: rows,
      cols: cols,
      wall_prob: wallProb,
      start: startCell,
      end: endCell
    });
    
    fetch(`/run-solver?${params}`, { method: "POST" })
      .then((response) => {
        if (!response.ok) {
          return response.json().then(data => {
            throw new Error(data.error || "Server couldn't run the solver");
          });
        }
        return response.json();
      })
      .then((payload) => loadData().then(() => payload))
      .then((payload) => {
        const time = payload.generatedAt
          ? new Date(payload.generatedAt).toLocaleTimeString()
          : "now";
        runStatus.textContent = `Maze updated at ${time}. DFS steps: ${payload.dfsPathLength}, BFS steps: ${payload.bfsPathLength}.`;
      })
      .catch((error) => {
        runStatus.textContent = error.message + " (start serve.py?)";
      })
      .finally(() => {
        runButton.disabled = false;
      });
  });
}

function renderMazeSplit(data) {
  renderSingleMaze(mazeDfs, data, new Set((data.dfsPath || []).map((c) => `${c.row}:${c.col}`)), "dfs");
  renderSingleMaze(mazeBfs, data, new Set(((data.bfsResult || {}).path || []).map((c) => `${c.row}:${c.col}`)), "bfs");
}

function renderSingleMaze(container, data, pathSet, pathClass) {
  const rows = data.grid.length;
  const cols = data.grid[0].length;
  container.style.gridTemplateColumns = `repeat(${cols}, 32px)`;
  container.innerHTML = "";
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const div = document.createElement("div");
      div.classList.add("cell");
      const key = `${r}:${c}`;
      const cellValue = data.grid[r][c];
      if (cellValue === 1) {
        div.classList.add("wall");
      } else if (cellValue === 2) {
        div.classList.add("start");
      } else if (cellValue === 3) {
        div.classList.add("end");
      } else if (pathSet.has(key)) {
        div.classList.add(pathClass);
      } else {
        div.classList.add("open");
      }
      container.appendChild(div);
    }
  }
}

function renderStatsSplit(data) {
  const dfsLength = data.dfsPath ? data.dfsPath.length : 0;
  const bfs = data.bfsResult || { pathLength: 0, visitedCells: 0 };
  const updated = data.generatedAt ? new Date(data.generatedAt).toLocaleString() : "unknown";
  statsDfs.innerHTML = `
    <p><strong>DFS path length:</strong> ${dfsLength}</p>
    <p><strong>Last generated:</strong> ${updated}</p>
  `;
  statsBfs.innerHTML = `
    <p><strong>BFS path length:</strong> ${bfs.pathLength}</p>
    <p><strong>BFS visited cells:</strong> ${bfs.visitedCells}</p>
    <p><strong>Last generated:</strong> ${updated}</p>
  `;
}
