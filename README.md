# AgenticAPI

An intelligent API testing platform that uses multiple AI agents to discover API endpoints, plan test scenarios, generate test cases, execute API requests, and analyze results.

![AgenticAPI Dashboard](screenshots/dashboard.png)


## Features

- OpenAPI / Swagger specification support.
- AI-powered API endpoint discovery.
- Automated test planning and generation.
- Positive, negative, and boundary test scenarios.
- HTTP request execution using HTTPX.
- Automated test result analysis.
- Detection of potential API issues.
- Interactive web dashboard.
- Test history and result tracking.
- SQLite database storage.
- SSRF protection and request validation.
- Human confirmation required for DELETE requests.

## AI Agent Architecture

The platform contains five specialized agents:

1. **API Discovery Agent** – Extracts endpoints and API information.
2. **Test Planning Agent** – Plans relevant API test scenarios.
3. **Test Generation Agent** – Generates structured test cases.
4. **Test Execution Agent** – Executes HTTP requests and records results.
5. **Result Analysis Agent** – Analyzes test results and summarizes findings.

LangGraph coordinates the workflow between the agents.

## Technology Stack

| Category | Technology |
|---|---|
| Language | Python |
| Backend | FastAPI |
| AI Models | Groq |
| AI Framework | LangChain |
| Agent Orchestration | LangGraph |
| Database | SQLite |
| ORM | SQLAlchemy |
| API Requests | HTTPX |
| Frontend | HTML, CSS, JavaScript |
| Testing | Pytest |
| API Documentation | OpenAPI / Swagger |

## Project Structure

```text
api_testing_agent/
├── app/
│   ├── agents/
│   ├── api/
│   │   └── routes/
│   ├── core/
│   ├── database/
│   ├── graph/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── frontend/
│   ├── css/
│   ├── js/
│   └── index.html
├── tests/
│   ├── integration/
│   └── unit/
├── .env
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/ZoonishaAbbas/AgenticAPI-Multi-agent-API-testing-system..git
cd api_testing_agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file:

```env
APP_NAME=AgenticAPI
DEBUG=True
DATABASE_URL=sqlite+aiosqlite:///./api_testing_agent.db
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
ALLOW_LOCAL_TESTING=True
```

Use your own Groq API key.

## Running the Application

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

Open the dashboard:

```text
http://127.0.0.1:8000/
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## Running Tests

Run the complete test suite:

```bash
pytest -q
```

The current verified test result is:

**29 tests passed.**

## Test Results

The platform categorizes test results into:

- **PASSED:** Actual HTTP status matches the expected status.
- **FAILED:** Actual HTTP status differs from the expected status or execution fails.
- **UNVERIFIED:** No documented expected status is available for comparison.

## Security

The application includes URL validation, restrictions on private and reserved IP addresses, request timeouts, response-size limits, disabled automatic redirects, and protection against custom Host headers.

Local API testing can be enabled through configuration.

## Project Status

The application has completed its current development and verification stage, with 29 automated tests passing and a successful dashboard test run.

Further security hardening and production-readiness testing remain necessary.

## License

For educational and development purposes.

