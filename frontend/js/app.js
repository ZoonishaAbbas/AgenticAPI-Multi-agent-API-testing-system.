
const API = "/api";

async function fetchData(endpoint) {
    const response = await fetch(`${API}${endpoint}`);

    if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
    }

    return response.json();
}

function createElement(tag, className, text) {
    const element = document.createElement(tag);

    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;

    return element;
}

// Load dashboard
async function loadDashboard() {
    const projectList = document.getElementById("project-list");
    const historyList = document.getElementById("test-history");

    try {
        const [projects, runs] = await Promise.all([
            fetchData("/projects/"),
            fetchData("/test-runs/")
        ]);

        document.getElementById("total-projects").textContent =
            projects.length;

        document.getElementById("total-runs").textContent =
            runs.length;

        document.getElementById("total-passed").textContent =
            runs.reduce((sum, run) => sum + (run.passed_tests || 0), 0);

        document.getElementById("total-failed").textContent =
            runs.reduce((sum, run) => sum + (run.failed_tests || 0), 0);

        document.getElementById("total-unverified").textContent =
            runs.reduce((sum, run) => sum + (run.unverified_tests || 0), 0);

        // Render projects
        projectList.replaceChildren();

        if (projects.length === 0) {
            projectList.textContent = "No API projects registered yet.";
        } else {
            projects.forEach(project => {
                const card = createElement("div", "project-item");

                const name = createElement("h3", "", project.name);
                const url = createElement("p", "", project.base_url);
                const id = createElement(
                    "small",
                    "",
                    `Project ID: ${project.id}`
                );

                const runButton = createElement(
                    "button",
                    "run-test-button",
                    "Run Tests"
                );

                runButton.type = "button";

                runButton.addEventListener("click", () => {
                    startTestRun(project.id, runButton);
                });

                card.append(name, url, id, runButton);
                projectList.appendChild(card);
            });
        }

        // Render history
        historyList.replaceChildren();

        if (runs.length === 0) {
            historyList.textContent = "No test runs available yet.";
        } else {
            runs.slice(0, 10).forEach(run => {
                const card = createElement("div", "history-item");

                card.append(
                    createElement("h3", "", `Test Run #${run.id}`),
                    createElement(
                        "p",
                        "",
                        `Status: ${run.status} | Total: ${run.total_tests} | Passed: ${run.passed_tests} | Failed: ${run.failed_tests} | Unverified: ${run.unverified_tests || 0}`
                    )
                );

                historyList.appendChild(card);
            });
        }

    } catch (error) {
        projectList.textContent = "Unable to load projects.";
        historyList.textContent = "Unable to load test history.";

        console.error("Dashboard error:", error);
    }
}

// Start testing workflow
async function startTestRun(projectId, button) {
    const originalText = button.textContent;

    button.disabled = true;
    button.textContent = "Running...";

    try {
        const response = await fetch(
            `${API}/test-runs/${projectId}`,
            {
                method: "POST"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Test execution failed.");
        }

        alert(`Testing completed!\nTest Run ID: ${data.test_run_id}`);

        await loadDashboard();

    } catch (error) {
        alert(`Testing failed: ${error.message}`);
    } finally {
        button.disabled = false;
        button.textContent = originalText;
    }
}

// Create project
document.getElementById("project-form").addEventListener(
    "submit",
    async (event) => {
        event.preventDefault();

        const message = document.getElementById("form-message");
        const submitButton = event.target.querySelector(
            "button[type='submit']"
        );

        const name = document.getElementById("project-name").value.trim();
        const baseUrl = document.getElementById("base-url").value.trim();
        const specText = document.getElementById("openapi-spec").value.trim();

        let openapiSpec;

        try {
            openapiSpec = JSON.parse(specText);
        } catch {
            message.textContent = "Invalid JSON specification.";
            return;
        }

        if (
            !openapiSpec ||
            typeof openapiSpec !== "object" ||
            Array.isArray(openapiSpec)
        ) {
            message.textContent = "OpenAPI specification must be a JSON object.";
            return;
        }

        submitButton.disabled = true;
        message.textContent = "Creating project...";

        try {
            const response = await fetch(`${API}/projects/`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    name,
                    base_url: baseUrl,
                    openapi_spec: openapiSpec
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Project creation failed.");
            }

            message.textContent = "Project created successfully!";
            event.target.reset();

            await loadDashboard();

        } catch (error) {
            message.textContent = error.message;
        } finally {
            submitButton.disabled = false;
        }
    }
);

loadDashboard();

