
from typing import Any

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

from app.core.config import settings


class APIDiscoveryAgent:

    def __init__(self):
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is missing from .env")

        self.llm = ChatGroq(
            model=settings.GROQ_MODEL,
            groq_api_key=settings.GROQ_API_KEY,
            temperature=0,
            max_tokens=500
        )

    def extract_endpoints(self, openapi_spec: dict) -> list[dict]:
        """Extract endpoints and operations from an OpenAPI specification."""

        endpoints = []

        paths = openapi_spec.get("paths", {})

        if not isinstance(paths, dict):
            raise ValueError("OpenAPI paths must be a JSON object")

        allowed_methods = {
            "get", "post", "put", "patch",
            "delete", "options", "head"
        }

        for path, methods in paths.items():

            if not isinstance(methods, dict):
                continue

            for method, details in methods.items():

                if method.lower() not in allowed_methods:
                    continue

                if not isinstance(details, dict):
                    continue

                endpoints.append({
                    "path": path,
                    "method": method.upper(),
                    "summary": details.get("summary", ""),
                    "description": details.get("description", ""),
                    "parameters": details.get("parameters", []),
                    "request_body": details.get("requestBody", {}),
                    "responses": details.get("responses", {}),
                    "operation_id": details.get("operationId", "")
                })

        return endpoints

    async def analyze(self, openapi_spec: dict) -> dict[str, Any]:
        """Extract API information and generate a concise AI overview."""

        if not isinstance(openapi_spec, dict):
            raise ValueError(
                "OpenAPI specification must be a JSON object"
            )

        endpoints = self.extract_endpoints(openapi_spec)

        if not endpoints:
            raise ValueError(
                "No API endpoints found in OpenAPI specification"
            )

        api_name = (
            openapi_spec.get("info", {}).get("title", "Unknown API")
        )

        # Send only compact endpoint information to Groq.
        endpoint_summary = [
            {
                "method": endpoint["method"],
                "path": endpoint["path"],
                "summary": endpoint["summary"][:150]
            }
            for endpoint in endpoints
        ]

        messages = [
            SystemMessage(
                content=(
                    "You are an API discovery expert. "
                    "Briefly explain the API purpose, endpoint groups, "
                    "and testing considerations. "
                    "Use only supplied information. "
                    "Never invent API capabilities. "
                    "Keep the response under 150 words."
                )
            ),
            HumanMessage(
                content=(
                    f"API: {api_name[:150]}\n"
                    f"Total endpoints: {len(endpoints)}\n"
                    f"Endpoints: {endpoint_summary}"
                )
            )
        ]

        response = await self.llm.ainvoke(messages)

        return {
            "api_name": api_name,
            "total_endpoints": len(endpoints),
            "endpoints": endpoints,
            "ai_analysis": response.content
        }
