"""Small synchronous, read-only MCP Streamable HTTP client for fixed services.

No SDK download, background agent, local file access, or OpenAI calls. Only the
2025 initialize/tools subset is supported; unsupported protocols fail closed.
"""

from __future__ import annotations

import json
import os
import re
import time
from typing import Callable

import requests

from research_models import make_paper
from safety import clean_text, safe_url
from tracing import NullTrace
from research_models import normalize_doi, normalize_arxiv, same_paper
from scientific_evidence import rank_scientific_papers

ENDPOINTS = {
    "exa": "https://mcp.exa.ai/mcp?tools=web_search_advanced_exa",
    "asta": "https://asta-tools.allen.ai/mcp/v1",
    "paper_finder": "https://papers.openkrill.app/mcp",
}
TOOLS = {"exa": "web_search_advanced_exa", "asta": "search_papers_by_relevance", "paper_finder": "search_papers"}
PROTOCOLS = {"2025-03-26", "2025-06-18", "2025-11-25"}
MAX_BYTES = 1_000_000


class MCPError(RuntimeError):
    """A safe fixed error code; never retain a provider's raw message."""

    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


class MCPClient:
    """Bounded sessions; academic transient reads retry once, Exa behavior is unchanged."""

    def __init__(self, post: Callable | None = None, *, trace=None, use_keys: bool = True, sleep=time.sleep):
        self.post = post
        self.trace = trace or NullTrace()
        self.use_keys = use_keys
        self.requests = 0
        self.bytes_received = 0
        self.searches = 0
        self._id = 0
        self.sleep = sleep
        self.operations = 0
        self.diagnostics: list[str] = []

    @property
    def asta_available(self) -> bool:
        return True  # Anonymous access is attempted; presence is not connectivity proof.

    def _response(self, response, request_id: int | None) -> dict:
        """Read bounded JSON or SSE, ignoring notifications, never executing them."""
        status = response.status_code
        if status in {401, 403}:
            raise MCPError("access_denied")
        if status == 429:
            raise MCPError("rate_limited")
        if status >= 500:
            raise MCPError("service_unavailable")
        if not 200 <= status < 300:
            raise MCPError("http_error")
        if request_id is None and status in {200, 202, 204}:
            return {}
        media = response.headers.get("Content-Type", "").split(";", 1)[0].lower()
        if media not in {"application/json", "text/event-stream"}:
            raise MCPError("unsupported_content_type")
        total, buffer, data = 0, b"", []
        started = time.monotonic()

        def match(raw):
            try:
                messages = json.loads(raw)
            except (ValueError, UnicodeError):
                raise MCPError("invalid_response") from None
            for message in messages if isinstance(messages, list) else [messages]:
                if not isinstance(message, dict) or message.get("jsonrpc") != "2.0":
                    raise MCPError("invalid_response")
                if "method" in message:
                    if "id" in message:
                        raise MCPError("server_request_denied")
                    continue
                if message.get("id") != request_id:
                    raise MCPError("response_id_mismatch")
                if "error" in message:
                    raise MCPError("rpc_error")
                result = message.get("result")
                if not isinstance(result, dict):
                    raise MCPError("invalid_response")
                return result
            return None

        for chunk in response.iter_content(chunk_size=1024):
            total += len(chunk)
            self.bytes_received += len(chunk)
            if total > MAX_BYTES:
                raise MCPError("response_too_large")
            if time.monotonic() - started > 25:
                raise MCPError("timeout")
            buffer += chunk
            if media == "text/event-stream":
                while b"\n" in buffer:
                    line, buffer = buffer.split(b"\n", 1)
                    line = line.rstrip(b"\r")
                    if line.startswith(b"data:"):
                        data.append(line[5:].lstrip(b" "))
                    elif not line and data:
                        found = match(b"\n".join(data))
                        data = []
                        if found is not None:
                            return found
        if media == "application/json":
            found = match(buffer)
            if found is not None:
                return found
        raise MCPError("incomplete_response")

    def call(self, provider: str, arguments: dict, *, tool_name: str | None = None) -> dict:
        if provider not in ENDPOINTS:
            raise MCPError("provider_denied")
        selected_tool = tool_name or TOOLS[provider]
        allowed = {TOOLS[provider]} | ({"get_paper"} if provider == "paper_finder" else set())
        if selected_tool not in allowed:
            raise MCPError("tool_denied")
        if self.operations >= 30 or (selected_tool != "get_paper" and self.searches >= 10):
            raise MCPError("mcp_search_limit")
        self.operations += 1
        if selected_tool != "get_paper":
            self.searches += 1
        headers = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}
        if provider == "asta" and self.use_keys and os.environ.get("ASTA_TOOL_KEY"):
            headers["x-api-key"] = os.environ["ASTA_TOOL_KEY"]
        # Exa is deliberately anonymous: never use an account/key or paid agent.
        with requests.Session() as session:
            # No implicit .netrc credentials, cookies from browsers, or env proxies.
            session.trust_env = False
            send = self.post or session.post

            def rpc(method, params=None, *, notification=False):
                self._id += 1
                payload = {"jsonrpc": "2.0", "method": method}
                if not notification:
                    payload["id"] = self._id
                if params is not None:
                    payload["params"] = params
                response = None
                self.requests += 1
                try:
                    for attempt in range(1 if provider == "exa" else 2):
                        response = send(ENDPOINTS[provider], json=payload, headers=dict(headers),
                                        timeout=(5, 15), stream=True, allow_redirects=False)
                        delay = bounded_retry_delay(response)
                        if attempt == 0 and provider != "exa" and delay is not None:
                            response.close()
                            self.trace.emit("tool_retry", tool=provider, error_code="rate_limited" if response.status_code == 429 else "service_unavailable")
                            self.sleep(delay)
                            self.requests += 1
                            continue
                        break
                    result = self._response(response, payload.get("id"))
                    sid = response.headers.get("Mcp-Session-Id")
                    if sid:
                        if len(sid) > 512 or not re.fullmatch(r"[\x21-\x7e]+", sid):
                            raise MCPError("invalid_session")
                        headers["Mcp-Session-Id"] = sid
                    return result
                finally:
                    if response is not None:
                        response.close()

            try:
                result = rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                    "clientInfo": {"name": "LLM4YemenResearchAssistant", "version": "0.5"}})
                version = result.get("protocolVersion")
                if not isinstance(version, str) or version not in PROTOCOLS:
                    raise MCPError("unsupported_protocol")
                headers["MCP-Protocol-Version"] = version
                rpc("notifications/initialized", notification=True)
                discovery = rpc("tools/list", {})
                listed = discovery.get("tools")
                if not isinstance(listed, list) or not any(
                        isinstance(tool, dict) and tool.get("name") == selected_tool for tool in listed):
                    raise MCPError("required_tool_missing")
                if provider == "paper_finder":
                    schema = next(t for t in listed if isinstance(t, dict) and t.get("name") == selected_tool).get("inputSchema", {})
                    if not isinstance(schema, dict):
                        raise MCPError("unsupported_tool_schema")
                    properties = schema.get("properties", {})
                    required = schema.get("required", [])
                    if not isinstance(properties, dict) or not isinstance(required, list) or any(k not in properties for k in arguments) or any(k not in arguments for k in required):
                        raise MCPError("unsupported_tool_schema")
                self.trace.emit("mcp_connected", tool=provider, status="ok", public_requests=self.requests)
                result = rpc("tools/call", {"name": selected_tool, "arguments": arguments})
                if result.get("isError"):
                    raise MCPError("remote_tool_error")
                return result
            except requests.Timeout:
                raise MCPError("timeout") from None
            except requests.RequestException:
                raise MCPError("connection_failed") from None
            finally:
                self.trace.emit("mcp_usage", tool=provider, public_requests=self.requests,
                                bytes_received=self.bytes_received)

    def exa_search(self, query: str) -> list[dict]:
        query = checked_query(query)
        result = self.call("exa", {"query": query, "numResults": 5,
                                   "enableHighlights": True, "enableSummary": False})
        structured = result.get("structuredContent")
        rows = structured.get("results") if isinstance(structured, dict) else None
        if rows is None:
            # Advanced search returns JSON inside MCP text content. Never infer
            # source records from Title/URL-like lines inside untrusted prose.
            rows = []
            for block in text_blocks(result):
                try:
                    value = json.loads(block)
                except ValueError:
                    raise MCPError("invalid_response") from None
                if not isinstance(value, dict) or not isinstance(value.get("results"), list):
                    raise MCPError("invalid_response")
                rows.extend(value["results"][:5])
        if not isinstance(rows, list):
            raise MCPError("invalid_response")
        output = []
        for row in rows[:5]:
            if not isinstance(row, dict):
                continue
            url = safe_url(row.get("url", ""))
            highlights = row.get("highlights")
            text = "\n".join(item for item in highlights[:5] if isinstance(item, str)) if isinstance(highlights, list) else row.get("text")
            if url and isinstance(text, str) and text.strip():
                output.append({"title": clean_text(str(row.get("title", "")), 250),
                               "href": url, "body": clean_text(text, 2500)})
        return output

    def asta_search(self, query: str) -> list:
        result = self.call("asta", {"keyword": checked_query(query), "limit": 5,
            "fields": "title,authors,year,abstract,url,publicationDate,venue,externalIds"})
        structured = result.get("structuredContent")
        values = [structured] if structured is not None else []
        if not values:
            for block in text_blocks(result):
                try:
                    values.append(json.loads(block))
                except ValueError:
                    raise MCPError("invalid_response") from None
        rows = []
        for value in values:
            if isinstance(value, dict) and "result" in value:
                value = value["result"]
            if isinstance(value, dict) and "data" in value:
                value = value["data"]
            if isinstance(value, dict) and "papers" in value:
                value = value["papers"]
            rows.extend(value if isinstance(value, list) else [value])
        papers = []
        for row in rows[:5]:
            if not isinstance(row, dict):
                continue
            try:
                ids = row.get("externalIds") or {}
                papers.append(make_paper(title=row.get("title"),
                    authors=[author.get("name", "") for author in (row.get("authors") or [])],
                    year=row.get("year"), abstract=row.get("abstract"), url=row.get("url"),
                    database="asta", doi=ids.get("DOI"), arxiv_id=ids.get("ArXiv"),
                    publication_type="unknown; peer review not verified"))
            except (ValueError, TypeError, AttributeError):
                continue
        return papers

    def paper_finder_search(self, query: str) -> list:
        """Primary metadata search plus at most three missing-abstract lookups; no full text."""
        query = checked_query(query)
        if not 2 <= len(query) <= 200:
            raise MCPError("invalid_query")
        value = structured_object(self.call("paper_finder", {"query": query, "limit": 5}))
        if value.get("status") == "unavailable":
            raise MCPError("service_unavailable")
        if value.get("status") not in {"ok", "no_results"} or not isinstance(value.get("results"), list):
            raise MCPError("invalid_response")
        if value.get("notes"):
            self.diagnostics.append("partial_response")
        candidates = []
        for row in value["results"][:5]:
            try:
                candidates.append(paper_finder_record(row, value.get("as_of")))
            except (ValueError, TypeError, AttributeError):
                self.diagnostics.append("invalid_record")
        papers = rank_scientific_papers(candidates, query)
        details = 0
        for paper in papers:
            if paper.abstract or details >= 3:
                continue
            identity = {"doi": paper.doi} if paper.doi else ({"arxiv_id": paper.arxiv_id} if paper.arxiv_id else None)
            if identity is None:
                continue
            details += 1
            try:
                detail = structured_object(self.call("paper_finder", identity, tool_name="get_paper"))
                if detail.get("status") == "ok" and isinstance(detail.get("paper"), dict):
                    enriched = paper_finder_record(detail["paper"], detail.get("as_of"))
                    if not same_paper(paper, enriched):
                        raise MCPError("detail_identity_mismatch")
                    paper.abstract = enriched.abstract
                    paper.abstract_truncated = bool(enriched.abstract)
                elif detail.get("status") not in {"not_found", "ok"}:
                    raise MCPError("service_unavailable")
            except MCPError as error:
                self.diagnostics.append(error.code)
                if error.code in {"rate_limited", "access_denied", "timeout", "connection_failed", "service_unavailable"}:
                    break
            except (ValueError, TypeError, AttributeError):
                self.diagnostics.append("invalid_record")
        return papers


def bounded_retry_delay(response) -> float | None:
    """Retry a transient read once; never shorten a long/unknown Retry-After."""
    if response.status_code not in {429, 500, 502, 503, 504}:
        return None
    raw = response.headers.get("Retry-After")
    if raw is None:
        return None if response.status_code == 429 else 0.5
    try:
        delay = float(raw)
    except (ValueError, TypeError):
        return None
    return delay if 0 <= delay <= 2 else None


def structured_object(result: dict) -> dict:
    value = result.get("structuredContent")
    if value is None:
        blocks = text_blocks(result)
        try:
            value = json.loads(blocks[0]) if len(blocks) == 1 else None
        except ValueError:
            raise MCPError("invalid_response") from None
    if not isinstance(value, dict):
        raise MCPError("invalid_response")
    return value


def paper_finder_record(row: dict, retrieved_at=None):
    if not isinstance(row, dict) or not isinstance(row.get("title"), str) or not isinstance(row.get("authors", []), list):
        raise ValueError("Invalid paper")
    if any(not isinstance(a, str) for a in row.get("authors", [])):
        raise ValueError("Invalid authors")
    if row.get("abstract") is not None and not isinstance(row["abstract"], str):
        raise ValueError("Invalid abstract")
    source = row.get("source")
    if source not in {"Crossref", "Europe PMC", "arXiv"}:
        raise ValueError("Unknown index")
    return make_paper(title=row["title"], authors=row.get("authors", []), year=row.get("year"),
        abstract=row.get("abstract"), url=row.get("url"), doi=normalize_doi(row.get("doi")),
        arxiv_id=normalize_arxiv(row.get("arxiv_id") or row.get("url")), database="paper_finder",
        provenance=["paper_finder:" + source], retrieved_at=clean_text(retrieved_at, 80) if isinstance(retrieved_at, str) else None,
        publication_type="preprint; peer review not verified" if source == "arXiv" else "unknown; peer review not verified")


def checked_query(query: str) -> str:
    if not isinstance(query, str) or not query.strip() or len(query) > 500:
        raise MCPError("invalid_query")
    return clean_text(query, 500).strip()


def text_blocks(result: dict) -> list[str]:
    content = result.get("content", [])
    if not isinstance(content, list):
        raise MCPError("invalid_response")
    return [item["text"] for item in content[:10] if isinstance(item, dict)
            and item.get("type") == "text" and isinstance(item.get("text"), str)]
