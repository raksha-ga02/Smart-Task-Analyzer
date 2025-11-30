/**********************************************
 * Includes:
 * ✔ Add Task
 * ✔ Analyze Tasks
 * ✔ Error Handling
 * ✔ Basic Form Validation
 * ✔ ASCII Dependency Graph
 * ✔ Eisenhower Matrix
 * ✔ Dark Mode
 * ✔ Theme Switcher
 * ✔ Mobile Slide Menu
 * ✔ Scroll Animations
 **********************************************/

let tasks = [];
let nextId = 1;   // Auto-generate unique task IDs


/**********************************************
 * 1) ADD TASK (with validation)
 **********************************************/
function addTask() {
    const title = document.getElementById("title").value.trim();
    const due_date = document.getElementById("due_date").value.trim();
    const hours = document.getElementById("hours").value.trim();
    const importance = document.getElementById("importance").value.trim();
    const depsInput = document.getElementById("dependencies").value.trim();

    // -------- Validation ----------
    if (!title || !due_date || !hours || !importance) {
        alert("Please fill all required fields.");
        return;
    }

    if (importance < 1 || importance > 10) {
        alert("Importance must be between 1 and 10.");
        return;
    }

    let depList = [];
    if (depsInput) {
        if (!/^[0-9, ]+$/.test(depsInput)) {
            alert("Dependencies must contain only numbers separated by commas.");
            return;
        }
        depList = depsInput.split(",").map(x => parseInt(x.trim()));
    }

    // Add task safely
    tasks.push({
        id: nextId++,
        title,
        due_date,
        estimated_hours: hours,
        importance,
        dependencies: depList,
    });

    alert("Task added!");
}


/**********************************************
 * 2) ANALYZE TASKS (with API error handling)
 **********************************************/
async function analyzeTasks() {
    let box = document.getElementById("results");

    // Loading state
    box.innerHTML = `<p class="loading">⏳ Analyzing tasks...</p>`;

    try {
        const strategy = document.getElementById("strategy").value;

        let response = await fetch(
            "http://127.0.0.1:8000/api/tasks/analyze/?strategy=" + strategy,
            {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ tasks })
            }
        );

        if (!response.ok) {
            let err = await response.json();
            alert("Error: " + (err.error || "Unknown Server Error"));
            box.innerHTML = "";
            return;
        }

        let data = await response.json();

        displayResults(data.tasks);
        drawDependencyGraph(data.tasks);
        updateEisenhowerMatrix(data.tasks);

    } catch (error) {
        alert("Network error: " + error);
        box.innerHTML = "";
    }
}


/**********************************************
 * 3) DISPLAY RESULTS (with color priority)
 **********************************************/
function displayResults(resultTasks) {
    let box = document.getElementById("results");
    box.innerHTML = "";

    resultTasks.forEach(t => {
        let priorityClass =
            t.score >= 15 ? "high" :
            t.score >= 8 ? "medium" :
            "low";

        let explanation = t.score_explanation || "No explanation available.";

        box.innerHTML += `
            <div class="result-card ${priorityClass} reveal-on-scroll">
                <h3>${t.title}</h3>
                <p><b>Score:</b> ${t.score}</p>

                <div class="explanation-box">
                    <span class="exp-icon">💡</span>
                    ${explanation}
                </div>

                <p><b>Importance:</b> ${t.importance}</p>
                <p><b>Effort:</b> ${t.estimated_hours}</p>
                <p><b>Due Date:</b> ${t.due_date}</p>
                <p><b>Dependencies:</b>
                    ${t.dependencies.length ? t.dependencies.join(", ") : "None"}
                </p>
                <div class="feedback-row">
                <button class="feedback-btn good" onclick="sendFeedback(${t.id}, true)">👍 Helpful</button>
                <button class="feedback-btn bad" onclick="sendFeedback(${t.id}, false)">👎 Not Helpful</button>
            </div>

            </div>
        `;
    });

    triggerScrollReveal();
}


/**********************************************
 * 4) ASCII DEPENDENCY GRAPH
 **********************************************/
function drawDependencyGraph(tasks) {
    const box = document.getElementById("dep_graph");


    let output = "";

    tasks.forEach((t, i) => {
        output += `Task ${t.id}: ${t.title}\n`;
        if (i !== tasks.length - 1) {
            output += "   ↓\n";
        }
    });

    box.innerHTML += `<pre class="ascii-graph">${output}</pre>`;
}


/**********************************************
 * 5) EISENHOWER MATRIX
 **********************************************/
function updateEisenhowerMatrix(tasks) {
    let q1 = document.getElementById("q1_tasks");
    let q2 = document.getElementById("q2_tasks");
    let q3 = document.getElementById("q3_tasks");
    let q4 = document.getElementById("q4_tasks");

    q1.innerHTML = "";
    q2.innerHTML = "";
    q3.innerHTML = "";
    q4.innerHTML = "";

    if (!tasks.length) return;

    // 1️⃣ Extract urgency score from explanation text
    tasks.forEach(t => {
        let match = t.score_explanation.match(/Urgency=([0-9.]+)/);
        t.urgency_score = match ? parseFloat(match[1]) : 0;
    });

    // 2️⃣ Calculate thresholds
    let urgencyScores = tasks.map(t => t.urgency_score).sort((a,b)=>a-b);
    let scoreValues = tasks.map(t => t.score).sort((a,b)=>a-b);

    let urgency_threshold = urgencyScores[Math.floor(tasks.length * 0.66)] || 0;
    let score_threshold = scoreValues[Math.floor(tasks.length * 0.6)] || 0;

    // 3️⃣ Classify each task
    tasks.forEach(t => {
        let urgent = t.urgency_score >= urgency_threshold;
        let important = (t.importance >= 7) || (t.score >= score_threshold);

        let targetBox = urgent && important ? q1
                        : !urgent && important ? q2
                        : urgent && !important ? q3
                        : q4;

        targetBox.innerHTML += `
            <p><span class="material-icons">task_alt</span> ${t.title}</p>
        `;
    });

    triggerScrollReveal();
}


/**********************************************
 * 6) BULK JSON IMPORT
 **********************************************/
function addBulkTasks() {
    try {
        let parsed = JSON.parse(document.getElementById("bulk_json").value);

        if (!Array.isArray(parsed)) throw "JSON must be an array.";

        parsed.forEach(t => {
            t.id = nextId++;
        });

        tasks.push(...parsed);
        alert("Tasks imported!");

    } catch (e) {
        alert("Invalid JSON: " + e);
    }
}


/**********************************************
 * 7) DARK MODE, THEME SWITCHER, MOBILE MENU,
 *    SCROLL ANIMATIONS
 **********************************************/
document.addEventListener("DOMContentLoaded", function () {
    const body = document.body;

    const themeToggle = document.getElementById("themeToggle");
    const colorTheme = document.getElementById("colorTheme");
    const menuToggle = document.getElementById("menuToggle");
    const menuClose = document.getElementById("menuClose");
    const sideMenu = document.getElementById("sideMenu");

    // Restore saved settings
    const savedDark = localStorage.getItem("darkMode") === "true";
    const savedTheme = localStorage.getItem("colorTheme") || "theme-default";

    if (savedDark) body.classList.add("dark-mode");

    body.classList.add(savedTheme);
    if (colorTheme) colorTheme.value = savedTheme;

    // Dark mode toggle
    themeToggle?.addEventListener("click", () => {
        body.classList.toggle("dark-mode");
        localStorage.setItem("darkMode", body.classList.contains("dark-mode"));
    });

    // Theme switcher
    colorTheme?.addEventListener("change", e => {
        const value = e.target.value;
        body.classList.remove("theme-default", "theme-ocean", "theme-sunset", "theme-forest");
        body.classList.add(value);
        localStorage.setItem("colorTheme", value);
    });

    // Mobile slide menu
    menuToggle?.addEventListener("click", () => sideMenu.classList.add("open"));
    menuClose?.addEventListener("click", () => sideMenu.classList.remove("open"));

    sideMenu?.querySelectorAll("a").forEach(a =>
        a.addEventListener("click", () => sideMenu.classList.remove("open"))
    );

    triggerScrollReveal();
});


/**********************************************
 * 8) Scroll Reveal Function
 **********************************************/
function triggerScrollReveal() {
    const elements = document.querySelectorAll(".reveal-on-scroll");

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add("reveal-visible");
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.15 });

    elements.forEach(el => observer.observe(el));
}

async function sendFeedback(id, helpful) {
    try {
        await fetch("http://127.0.0.1:8000/api/tasks/feedback/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ task_id: id, helpful })
        });
        alert("Thanks! The system will learn.");
    } catch (e) {
        alert("Error sending feedback");
    }
}
