
import json
import re

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

from app.core.config import settings


class TestGenerationAgent:

    def __init__(self):
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing from .env")

        self.llm = ChatGroq(
            model=settings.GROQ_MODEL,
            groq_api_key=settings.GROQ_API_KEY,
            temperature=0,
            max_tokens=2500
        )

    def parse_response(self, content: str) -> dict:
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Generation Agent returned an empty response")

        cleaned = re.sub(
            r"```(?:json)?\s*",
            "",
            content,
            flags=re.IGNORECASE
        ).replace("```", "").strip()

        try:
            generated = json.loads(cleaned)
        except json.JSONDecodeError:
            generated = None

        if generated is None:
            decoder = json.JSONDecoder()

            for index, character in enumerate(cleaned):
                if character == "{":
                    try:
                        generated, _ = decoder.raw_decode(cleaned[index:])
                        break
                    except json.JSONDecodeError:
                        continue

        if not isinstance(generated, dict):
            raise ValueError("Agent returned invalid JSON")

        if not isinstance(generated.get("test_cases"), list):
            raise ValueError("Generated JSON must contain a test_cases list")

        for case in generated["test_cases"]:
            if not isinstance(case, dict):
                raise ValueError("Each test case must be a JSON object")

            if not isinstance(case.get("method"), str):
                raise ValueError("Test case is missing a valid HTTP method")

            if not isinstance(case.get("path"), str):
                raise ValueError("Test case is missing a valid API path")

        return generated

    async def generate_tests(self, planning_result: dict) -> dict:
        test_plan = planning_result.get("test_plan")

        if not test_plan:
            raise ValueError("No test plan provided")

        if isinstance(test_plan, str):
            try:
                test_plan = json.loads(test_plan)
            except json.JSONDecodeError:
                pass

        messages = [
            SystemMessage(content="""
You are a professional API test generation agent.

Convert the supplied test plan into executable HTTP test cases.

Return ONLY valid JSON:
{
  "test_cases": [
    {
      "name": "Test name",
      "method": "GET",
      "path": "/posts",
      "headers": {},
      "params": {},
      "body": null,
      "expected_status": 200,
      "category": "positive",
      "priority": "high"
    }
  ]
}

Rules:
- Use only supplied endpoints and scenarios.
- Do not invent credentials or request fields.
- Use null when a request body is not applicable.
- Generate at most 3 test cases per endpoint.
- Never execute requests.
"""),
            HumanMessage(content=json.dumps(test_plan))
        ]

        response = await self.llm.ainvoke(messages)

        return self.parse_response(response.content)
