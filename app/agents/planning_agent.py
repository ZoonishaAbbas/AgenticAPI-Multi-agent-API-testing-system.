
import json

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

from app.core.config import settings


class TestPlanningAgent:

    def __init__(self):
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing from .env")

        self.llm = ChatGroq(
            model=settings.GROQ_MODEL,
            groq_api_key=settings.GROQ_API_KEY,
            temperature=0,
            max_tokens=1500
        )

    async def create_plan(self, discovery_result: dict) -> dict:

        endpoints = discovery_result.get("endpoints", [])

        if not endpoints:
            raise ValueError("No discovered endpoints provided")

        compact_endpoints = [
            {
                "method": endpoint["method"],
                "path": endpoint["path"],
                "summary": endpoint.get("summary", "")[:150],
                "parameters": endpoint.get("parameters", [])[:5],
                "request_body": endpoint.get("request_body", {}),
                "responses": endpoint.get("responses", {})
            }
            for endpoint in endpoints
        ]

        messages = [
            SystemMessage(content="""
You are a professional API test planning agent.

Create concise, accurate test scenarios using ONLY the supplied
OpenAPI endpoint information.

Include relevant:
1. Positive tests
2. Negative tests
3. Boundary tests
4. Authentication tests only when authentication is documented
5. Input validation tests only when parameters or schemas define
   the expected constraints.

Return valid JSON only:

{
  "test_plan": [
    {
      "endpoint": "/example",
      "method": "GET",
      "scenarios": [
        {
          "name": "Scenario name",
          "category": "positive",
          "description": "What to test",
          "expected_status": 200,
          "expected_status_source": "documented",
          "priority": "high"
        }
      ]
    }
  ]
}

STRICT RULES:
- Use only supplied endpoints.
- Never invent parameters, request fields, authentication,
  validation rules, or API behavior.
- Use expected_status only when it is explicitly supported
  by the supplied OpenAPI responses or documented behavior.
- If the expected status cannot be established, use null.
- Set expected_status_source to "documented" when supported
  by the specification.
- Set expected_status_source to "unknown" when it is not known.
- Do not assume invalid query parameters must return 400.
- Do not assume malformed path parameters must return 400.
- A documented 404 response does not automatically mean every
  malformed request should return 404.
- Mark uncertain scenarios with "assumption": true.
- Do not report assumptions as confirmed API bugs.
- Limit scenarios to 3 per endpoint.
- Keep descriptions concise.
- Return valid JSON only, without Markdown code fences.
"""),
            HumanMessage(content=json.dumps(compact_endpoints))
        ]

        response = await self.llm.ainvoke(messages)

        return {
            "api_name": discovery_result.get("api_name", "Unknown API"),
            "test_plan": response.content
        }
