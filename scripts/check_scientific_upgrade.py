"""Explicit free public-provider probe. Never loads .env or calls OpenAI."""

import json
import sys
import time
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from mcp_client import MCPClient, MCPError
from scientific_tools import ScientificClient, ResearchAPIError
from tracing import TraceWriter


def main():
    trace = TraceWriter(kind="public_tool_probe")
    trace.emit("run_started", mode="scientific")
    mcp = MCPClient(use_keys=False, trace=trace)
    rest = ScientificClient(use_keys=False, max_attempts=1)
    results = []
    for name, search in [("paper_finder", mcp.paper_finder_search), ("asta", mcp.asta_search),
                         ("openalex", rest.openalex), ("arxiv", rest.arxiv)]:
        started = time.monotonic()
        try:
            papers = search("retrieval augmented generation education")
            value = {"provider": name, "status": "ok" if papers else "empty", "result_count": len(papers),
                     "usable_abstracts": sum(bool(p.abstract) for p in papers), "error_code": None}
        except (MCPError, ResearchAPIError) as error:
            value = {"provider": name, "status": "error", "result_count": 0,
                     "usable_abstracts": 0, "error_code": error.code}
        value["latency_ms"] = round((time.monotonic()-started)*1000)
        value["openai_requests"] = 0
        value["anonymous"] = True
        results.append(value)
        trace.emit("provider_checked", tool=name, **{k:v for k,v in value.items() if k not in {"provider","openai_requests","anonymous"}})
        print(json.dumps(value), flush=True)
    trace.emit("run_finished", status="public_tools_checked", calls=0, cost_nanos=0)
    output = ROOT / ".runtime" / "probes" / ("scientific_upgrade_" + uuid4().hex + ".json")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as handle:
        json.dump({"results": results, "paper_finder_diagnostics": mcp.diagnostics,
                   "trace": str(trace.path.relative_to(ROOT))}, handle, indent=2)
    print("probe_record=" + str(output.relative_to(ROOT)), flush=True)


if __name__ == "__main__":
    main()
