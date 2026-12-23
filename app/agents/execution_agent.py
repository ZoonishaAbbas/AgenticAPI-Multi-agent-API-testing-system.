
import asyncio
import ipaddress
import socket
import time
from urllib.parse import urlsplit

import httpx

from app.core.config import settings


class PinnedAsyncHTTPTransport(httpx.AsyncHTTPTransport):
    """Connect to a previously validated IP without resolving DNS again."""

    def __init__(self, hostname: str, resolved_ip: str):
        super().__init__(trust_env=False)
        self.hostname = hostname.lower()
        self.resolved_ip = resolved_ip

    async def handle_async_request(self, request: httpx.Request):
        request_hostname = request.url.host.lower()

        if request_hostname != self.hostname:
            raise httpx.RequestError(
                "Request hostname does not match validated hostname",
                request=request
            )

        if self.resolved_ip != self.hostname:
            if request.url.scheme == "https":
                request.extensions["sni_hostname"] = self.hostname

            request.url = request.url.copy_with(host=self.resolved_ip)

        return await super().handle_async_request(request)


class TestExecutionAgent:

    def __init__(self):
        self.timeout = settings.REQUEST_TIMEOUT
        self.max_response_size = settings.MAX_RESPONSE_SIZE

    async def validate_url(self, url: str) -> tuple[str, str]:
        try:
            if not isinstance(url, str) or not url.strip():
                raise ValueError("API URL is required")

            parsed = urlsplit(url)

            if parsed.scheme not in {"http", "https"}:
                raise ValueError("Only HTTP and HTTPS URLs are allowed")

            if not parsed.hostname or parsed.username or parsed.password:
                raise ValueError("Invalid API URL")

            if parsed.query or parsed.fragment:
                raise ValueError("Base URL cannot contain query or fragment")

            if parsed.port is not None and not 1 <= parsed.port <= 65535:
                raise ValueError("Invalid API port")

            hostname = parsed.hostname.lower().rstrip(".")

            allowed_local_hosts = {
                host.strip().lower()
                for host in settings.LOCAL_TEST_ALLOWED_HOSTS.split(",")
                if host.strip()
            }

            local_allowed = (
                settings.ALLOW_LOCAL_TESTING
                and hostname in allowed_local_hosts
            )

            try:
                ip = ipaddress.ip_address(hostname)
                addresses = [ip]

            except ValueError:
                loop = asyncio.get_running_loop()

                records = await loop.getaddrinfo(
                    hostname,
                    parsed.port or (
                        443 if parsed.scheme == "https" else 80
                    ),
                    type=socket.SOCK_STREAM
                )

                addresses = list({
                    ipaddress.ip_address(record[4][0])
                    for record in records
                })

            if not addresses:
                raise ValueError("Hostname did not resolve")

            for address in addresses:
                if local_allowed:
                    if not address.is_loopback:
                        raise ValueError(
                            "Allowed local hosts must resolve only to loopback IPs"
                        )
                elif not address.is_global:
                    raise ValueError(
                        "Private, reserved, and internal IPs are blocked"
                    )

            # Pin one validated address for the actual HTTP connection.
            selected_ip = str(addresses[0])

            return hostname, selected_ip

        except (socket.gaierror, ValueError) as exc:
            raise ValueError(f"URL validation failed: {exc}") from exc

    async def execute_test(
        self,
        base_url: str,
        test_case: dict,
        allow_destructive: bool = False
    ) -> dict:

        if not isinstance(test_case, dict):
            raise ValueError("Test case must be a JSON object")

        method = test_case.get("method", "GET")

        if not isinstance(method, str):
            raise ValueError("Invalid HTTP method")

        method = method.upper()
        path = test_case.get("path", "/")

        allowed_methods = {"GET", "POST", "PUT", "PATCH", "DELETE"}

        if method not in allowed_methods:
            raise ValueError(f"Unsupported HTTP method: {method}")

        if method == "DELETE" and not allow_destructive:
            raise ValueError("DELETE requires explicit confirmation")

        if (
            not isinstance(path, str)
            or not path.startswith("/")
            or path.startswith("//")
            or "\\" in path
            or "://" in path
            or any(ord(char) < 32 for char in path)
        ):
            raise ValueError("Invalid API path")

        if not isinstance(base_url, str):
            raise ValueError("Invalid API base URL")

        hostname, resolved_ip = await self.validate_url(base_url)

        parsed = urlsplit(base_url)
        url = base_url.rstrip("/") + path
        final_url = urlsplit(url)

        if (
            final_url.scheme != parsed.scheme
            or final_url.hostname != parsed.hostname
            or final_url.port != parsed.port
        ):
            raise ValueError("API path changed the target URL")

        headers = test_case.get("headers") or {}
        params = test_case.get("params") or {}

        if not isinstance(headers, dict) or not isinstance(params, dict):
            raise ValueError("Headers and parameters must be objects")

        if any(str(key).lower() == "host" for key in headers):
            raise ValueError("Custom Host headers are not allowed")

        expected_status = test_case.get("expected_status")

        if expected_status is not None and (
            isinstance(expected_status, bool)
            or not isinstance(expected_status, int)
            or not 100 <= expected_status <= 599
        ):
            raise ValueError(
                "expected_status must be a valid HTTP status or null"
            )

        result = {
            "name": test_case.get("name", "Unnamed test"),
            "method": method,
            "path": path,
            "expected_status": expected_status,
            "status_code": None,
            "passed": False,
            "status": "UNVERIFIED",
            "response_time_ms": None,
            "response_body": None,
            "error": None
        }

        transport = PinnedAsyncHTTPTransport(
            hostname=hostname,
            resolved_ip=resolved_ip
        )

        try:
            start_time = time.perf_counter()

            async with httpx.AsyncClient(
                transport=transport,
                timeout=self.timeout,
                follow_redirects=False,
                trust_env=False
            ) as client:

                async with client.stream(
                    method=method,
                    url=url,
                    headers=headers,
                    params=params,
                    json=test_case.get("body")
                ) as response:

                    body = bytearray()

                    async for chunk in response.aiter_bytes():
                        body.extend(chunk)

                        if len(body) > self.max_response_size:
                            raise ValueError(
                                "API response exceeds size limit"
                            )

                    result["status_code"] = response.status_code
                    result["response_body"] = body.decode(
                        response.encoding or "utf-8",
                        errors="replace"
                    )

                    result["response_time_ms"] = round(
                        (time.perf_counter() - start_time) * 1000,
                        2
                    )

                    if expected_status is None:
                        result["status"] = "UNVERIFIED"

                    elif response.status_code == expected_status:
                        result["status"] = "PASSED"
                        result["passed"] = True

                    else:
                        result["status"] = "FAILED"

                    return result

        except httpx.TimeoutException:
            result["status"] = "FAILED"
            result["error"] = "Request timed out"
            return result

        except httpx.RequestError as exc:
            result["status"] = "FAILED"
            result["error"] = str(exc)
            return result

        except ValueError as exc:
            result["status"] = "FAILED"
            result["error"] = str(exc)
            return result
