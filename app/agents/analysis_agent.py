
import json

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

from app.core.config import settings


class ResultAnalysisAgent:

    def __init__(self):
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing from .env")

        self.llm = ChatGroq(
            model=settings.GROQ_MODEL,
            groq_api_key=settings.GROQ_API_KEY,
            temperature=0,
            max_tokens=1000
        )

    async def analyze_results(self, execution_results: list) -> dict:

        if not execution_results:
            raise ValueError("No execution results provided")

        total = len(execution_results)

        passed = sum(
            1 for result in execution_results
            if result.get("status") == "PASSED"
            or result.get("passed") is True
        )

        unverified = sum(
            1 for result in execution_results
            if result.get("status") == "UNVERIFIED"
        )

        failed = sum(
            1 for result in execution_results
            if result.get("status") == "FAILED"
            or (
                result.get("status") not in {"PASSED", "UNVERIFIED"}
                and result.get("passed") is False
            )
        )

        compact_results = [
            {
                "name": result.get("name", ""),
                "method": result.get("method", ""),
                "path": result.get("path", ""),
                "status_code": result.get("status_code"),
                "expected_status": result.get("expected_status"),
                "status": result.get("status", "UNKNOWN"),
                "error": str(result.get("error") or "")[:200]
            }
            for result in execution_results
        ]

        messages = [
            SystemMessage(content="""
You are a professional API testing analyst.

Analyze the actual API execution results.

Identify:
- Important confirmed failures
- Potential API bugs supported by evidence
- Unverified tests and why they are unverified
- Failure patterns
- Recommendations

Rules:
- PASSED means actual status matched expected status.
- FAILED means actual status differed from expected status
  or execution encountered an error.
- UNVERIFIED means no expected status was documented.
- Never describe UNVERIFIED tests as failures or confirmed bugs.
- Never invent results.
- Do not claim a potential issue is confirmed without evidence.
- Keep the report concise and professional.
"""),
            HumanMessage(content=json.dumps(compact_results))
        ]

        response = await self.llm.ainvoke(messages)

        return {
            "total_tests": total,
            "passed_tests": passed,
            "failed_tests": failed,
            "unverified_tests": unverified,
            "pass_rate": round((passed / total) * 100, 2),
            "analysis": response.content
        }
