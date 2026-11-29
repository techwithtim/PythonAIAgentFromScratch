"""Offline fixtures only. Scripted LLM choices do not prove live priority adherence."""

import contextlib
import io
import json
import os
import unittest
from unittest.mock import Mock, patch

import requests

import test_task2 as baseline
from test_mcp import HTTP, PAPER, transport
from test_scientific import response, openalex_data
from main import run_research, validate_response
from mcp_client import MCPClient, MCPError, paper_finder_record, bounded_retry_delay
from research_models import make_paper
from scientific_tools import ScientificClient, ScientificResearchContext, ResearchAPIError, arxiv_query
from scientific_evidence import assess_scientific_evidence, rank_scientific_papers
from tools import build_tools, WebResearchContext
from tracing import TraceWriter, read_trace
from uuid import uuid4


def paper(number=1, abstract="Retrieval augmented generation education classroom learning evidence"):
    return make_paper(title=f"Retrieval augmented generation education {number}", year=2025,
                      url=f"https://example.org/paper-{number}", abstract=abstract,
                      doi=f"10.1234/{number}", database="fixture")


def finder_post(rows, *, details=None, detail_status=200):
    def send(url, **kwargs):
        payload = kwargs["json"]
        method = payload["method"]
        if method == "notifications/initialized":
            return HTTP(status=202)
        if method == "initialize":
            value = {"protocolVersion": "2025-03-26"}
        elif method == "tools/list":
            value = {"tools": [{"name": "search_papers", "inputSchema": {"properties": {"query": {}, "limit": {}}, "required": ["query"]}},
                               {"name": "get_paper", "inputSchema": {"properties": {"doi": {}, "arxiv_id": {}}}}]}
        elif payload["params"]["name"] == "search_papers":
            value = {"structuredContent": {"status": "ok", "results": rows, "as_of": "2026-11-29", "notes": ["Partial upstream"]}}
        else:
            if detail_status != 200:
                return HTTP(status=detail_status)
            value = {"structuredContent": {"status": "ok", "paper": details or rows[0]}}
        return HTTP({"jsonrpc": "2.0", "id": payload["id"], "result": value})
    return Mock(side_effect=send)


ROW = {"title": "Retrieval augmented generation education", "authors": ["Fixture Author"], "year": 2025,
       "doi": "10.1234/1", "url": "https://example.org/paper-1", "source": "Crossref"}


class UpgradeTests(unittest.TestCase):
    setUp = baseline.OfflineTests.setUp
    ledger = baseline.OfflineTests.ledger
    model = baseline.OfflineTests.model

    def test_paper_finder_missing_abstract_detail_and_provenance(self):
        post = finder_post([ROW], details={**ROW, "abstract": "Retrieved abstract"})
        client = MCPClient(post=post)
        papers = client.paper_finder_search("retrieval education")
        self.assertEqual(papers[0].abstract, "Retrieved abstract")
        self.assertTrue(papers[0].abstract_truncated)
        self.assertEqual(papers[0].provenance, ["paper_finder:Crossref"])
        self.assertEqual(client.searches, 1)
        self.assertEqual(client.operations, 2)
        self.assertIn("partial_response", client.diagnostics)

    def test_empty_metadata_only_partial_and_invalid_results(self):
        self.assertEqual(MCPClient(post=finder_post([])).paper_finder_search("education"), [])
        client = MCPClient(post=finder_post([{}, ROW], detail_status=429))
        papers = client.paper_finder_search("education")
        self.assertEqual(len(papers), 1)
        self.assertIsNone(papers[0].abstract)
        self.assertIn("rate_limited", client.diagnostics)
        context = ScientificResearchContext(paper_finder_backend=lambda q: papers)
        result = context.search_paper_finder("education")
        self.assertTrue(result["evidence_assessment"]["suggest_supplement"])
        self.assertEqual(context.sources, {})
        with self.assertRaises(ValueError):
            validate_response(baseline.final_message([ROW["url"]], "Finding [1]")["content"], context)

    def test_details_never_replace_another_identity(self):
        client = MCPClient(post=finder_post([ROW], details={**ROW, "doi": "10.1234/wrong", "abstract": "Wrong"}))
        self.assertIsNone(client.paper_finder_search("education")[0].abstract)
        self.assertIn("detail_identity_mismatch", client.diagnostics)

    def test_paper_finder_rate_limit_no_unauthorized_tools(self):
        client = MCPClient(post=Mock(return_value=HTTP(status=429)))
        with self.assertRaisesRegex(MCPError, "rate_limited"):
            client.paper_finder_search("education")
        self.assertEqual(client.requests, 1)
        for name in ["search_arxiv", "submit_feedback", "read_file"]:
            with self.assertRaisesRegex(MCPError, "tool_denied"):
                client.call("paper_finder", {}, tool_name=name)

    def test_anonymous_asta_actual_result_envelope_and_auth_failures(self):
        with patch.dict(os.environ, {}, clear=True):
            post = transport({"structuredContent": {"result": [PAPER]}}, provider="asta")
            self.assertEqual(len(MCPClient(post=post).asta_search("education")), 1)
            self.assertTrue(all("x-api-key" not in c.kwargs["headers"] for c in post.call_args_list))
            for status, code in [(401,"access_denied"),(403,"access_denied"),(429,"rate_limited")]:
                failed = Mock(return_value=HTTP(status=status))
                context = ScientificResearchContext(mcp=MCPClient(post=failed))
                self.assertEqual(context.search_asta("education")["error_code"], code)
                context.search_asta("changed query")
                self.assertEqual(failed.call_count, 1)

    def test_bounded_retry_respects_long_retry_after(self):
        for status in [429, 503]:
            get = Mock(side_effect=[response(status=status), response(openalex_data())])
            limited = response(status=status)
            limited.headers["Retry-After"] = "1"
            get.side_effect = [limited, response(openalex_data())]
            sleep = Mock()
            self.assertEqual(len(ScientificClient(get=get, sleep=sleep).openalex("education")), 2)
            sleep.assert_called_once_with(1)
        self.assertIsNone(bounded_retry_delay(HTTP(status=429, headers={"Retry-After":"120"})))
        self.assertIsNone(bounded_retry_delay(HTTP(status=503, headers={"Retry-After":"120"})))

    def test_mcp_retry_bounded_and_exa_unchanged(self):
        post = transport({"structuredContent": {"result": [PAPER]}}, provider="asta")
        limited = HTTP(status=429, headers={"Retry-After":"0"})
        wrapper = Mock(side_effect=lambda *a, **kw: limited if wrapper.call_count == 1 else post(*a, **kw))
        self.assertEqual(len(MCPClient(post=wrapper, sleep=lambda s: None).asta_search("education")),1)
        self.assertEqual(wrapper.call_count,5)

    def test_openalex_key_and_relevance_and_arxiv_fields(self):
        get = Mock(return_value=response(openalex_data()))
        with patch.dict(os.environ, {"OPENALEX_API_KEY":"fixture-only"}):
            ScientificClient(get=get).openalex("education")
        self.assertEqual(get.call_args.kwargs["params"]["api_key"], "fixture-only")
        self.assertEqual(get.call_args.kwargs["params"]["sort"], "relevance_score:desc")
        self.assertEqual(arxiv_query('ti:"retrieval augmented" AND cat:cs.CL'), 'ti:"retrieval augmented" AND cat:cs.CL')
        self.assertIn("abs:retrieval", arxiv_query("What research in retrieval education"))

    def test_openalex_key_survives_local_launcher_and_cloud_environment(self):
        from scripts.start_streamlit import prepare_environment
        for environment in [prepare_environment({"OPENAI_API_KEY":"fixture", "OPENALEX_API_KEY":"fixture-openalex"}, interactive=False, prompt=Mock()),
                            {"OPENALEX_API_KEY":"fixture-openalex"}]:
            get = Mock(return_value=response(openalex_data()))
            with patch.dict(os.environ, environment, clear=True):
                ScientificClient(get=get).openalex("education")
            self.assertEqual(get.call_args.kwargs["params"]["api_key"],"fixture-openalex")

    def test_openalex_auth_diagnostics_are_boolean_and_never_contain_key(self):
        for present,use_keys in [(True,True),(False,True),(True,False)]:
            with self.subTest(present=present,use_keys=use_keys):
                get = Mock(return_value=response(openalex_data()))
                trace = TraceWriter(kind="offline_test",path=self.work / (uuid4().hex + ".jsonl"))
                trace.emit("run_started",mode="scientific")
                context = ScientificResearchContext(client=ScientificClient(get=get,use_keys=use_keys),trace=trace)
                with patch.dict(os.environ,{"OPENALEX_API_KEY":"private-auth-fixture" if present else ""}):
                    context.search_openalex("education")
                event = next(e for e in read_trace(trace.path) if e["event"]=="provider_checked")
                self.assertIs(event["data"]["authentication_configured"],present and use_keys)
                self.assertEqual("api_key" in get.call_args.kwargs["params"],present and use_keys)
                self.assertNotIn("private-auth-fixture",trace.path.read_text(encoding="utf-8"))

    def test_invalid_paper_finder_schema_stops_before_execution(self):
        normal = finder_post([ROW])
        def send(url, **kwargs):
            payload = kwargs["json"]
            if payload["method"] == "tools/list":
                return HTTP({"jsonrpc":"2.0", "id":payload["id"], "result":{"tools":[{"name":"search_papers", "inputSchema":{"properties":{}}}]}})
            return normal(url, **kwargs)
        with self.assertRaisesRegex(MCPError,"unsupported_tool_schema"):
            MCPClient(post=send).paper_finder_search("education")

    def test_candidate_pool_bound_and_original_id_remains_resolvable(self):
        context = ScientificResearchContext()
        original = paper()
        context._scientific_lookup("fixture", "education", lambda q:[original])
        for batch in range(20):
            context._scientific_lookup("fixture", f"education {batch}", lambda q:[paper(10+batch*5+i) for i in range(5)])
        self.assertLessEqual(len(context.papers),75)
        self.assertEqual(context.resolve_source("P1"),original.url)

    def test_ranking_late_candidates_and_stable_ids(self):
        context = ScientificResearchContext()
        for batch in range(3):
            unrelated = [make_paper(title=f"Unrelated geology {batch}-{i}", abstract="Rocks and stones", url=f"https://example.org/g{batch}-{i}", database="fixture") for i in range(5)]
            context._scientific_lookup("fixture", f"education {batch}", lambda q: unrelated)
        previous = dict(context.source_ids)
        result = context._scientific_lookup("fixture", "retrieval augmented generation education", lambda q: [paper()])
        self.assertEqual(len(context.papers),16)
        self.assertEqual({k: context.source_ids[k] for k in previous},previous)
        self.assertEqual(context.source_ids[result["recommended_source_ids"][0]], paper().url)
        self.assertEqual(result["selected_evidence"][0]["url"], paper().url)

    def test_multilingual_uses_english_agent_query_and_count_not_proof(self):
        context = ScientificResearchContext(research_query="ما أثر الاسترجاع المعزز في التعليم؟")
        result = context._scientific_lookup("fixture", "retrieval augmented generation education", lambda q: [paper(1),paper(2)])
        self.assertEqual(result["evidence_assessment"]["lexically_related_papers"],2)
        self.assertTrue(result["evidence_assessment"]["suggest_supplement"])
        self.assertIn("no multilingual", result["evidence_assessment"]["limitations"])

    def test_dedup_preserves_ids_and_multiple_provenance(self):
        context = ScientificResearchContext(paper_finder_backend=lambda q: [paper()], asta_backend=lambda q: [paper()])
        context.search_paper_finder("education")
        old = dict(context.source_ids)
        context.search_asta("education")
        self.assertEqual(len(context.papers),1)
        self.assertEqual(old,context.source_ids)

    def test_scripted_agent_priority_recovery_and_supplement(self):
        orders = [
            ["search_openalex"],
            ["search_openalex","search_arxiv"],
            ["search_openalex","search_arxiv","search_paper_finder"],
            ["search_openalex","search_arxiv","search_paper_finder","search_semantic_scholar"],
        ]
        for order in orders:
            with self.subTest(order=order):
                context = ScientificResearchContext()
                context.asta_backend = Mock(side_effect=AssertionError("Asta must remain inactive"))
                context.trace = TraceWriter(kind="offline_test", path=self.work / (uuid4().hex + ".jsonl"))
                context.trace.emit("run_started", mode="scientific")
                for name in orders[-1]:
                    backend = Mock(return_value=[paper(1),paper(2)]) if name == order[-1] else Mock(side_effect=ResearchAPIError("rate_limited"))
                    if name == "search_paper_finder": context.paper_finder_backend = backend
                    else: setattr(context.client,name.removeprefix("search_"),backend)
                messages = [baseline.tool_call(name,{"query":"retrieval education"}) for name in order]
                messages += [baseline.final_message([paper(1).url,paper(2).url], "Fixture findings [1, 2].")]
                model, session = self.model(messages)
                session.mode = "scientific"
                with contextlib.redirect_stdout(io.StringIO()):
                    outcome = run_research("ما أثر RAG في التعليم؟",model,context)
                self.assertIsNotNone(outcome.response, outcome.reason)
                self.assertEqual(context.calls,order)
                context.asta_backend.assert_not_called()
                events = read_trace(context.trace.path)
                self.assertEqual([e["data"]["tool"] for e in events if e["event"] == "tool_started"], order)
                prompt = self.requests[-1]["messages"][0]["content"]
                self.assertIn("search_openalex FIRST",prompt)
                self.assertIn("search_arxiv as the complementary source and first fallback",prompt)
                self.assertIn("search_paper_finder with 2-200 character academic keywords",prompt)
                self.assertIn("search_semantic_scholar LAST",prompt)
                self.assertNotIn("search_asta",prompt)

    def test_arxiv_supplements_empty_or_successful_but_insufficient_openalex(self):
        for initial_papers in [[], [paper(1)]]:
            with self.subTest(initial_papers=len(initial_papers)):
                asta = Mock(side_effect=AssertionError("Asta must remain inactive"))
                context = ScientificResearchContext(asta_backend=asta)
                context.client.openalex = Mock(return_value=initial_papers)
                context.client.arxiv = Mock(return_value=[paper(2),paper(3)])
                model,session = self.model([
                    baseline.tool_call("search_openalex", {"query":"retrieval education"}),
                    baseline.tool_call("search_arxiv", {"query":"retrieval education"}),
                    baseline.final_message([paper(2).url,paper(3).url], "Fixture findings [1, 2].")])
                session.mode = "scientific"
                with contextlib.redirect_stdout(io.StringIO()):
                    outcome = run_research("Research education",model,context)
                self.assertIsNotNone(outcome.response,outcome.reason)
                self.assertEqual(context.calls,["search_openalex","search_arxiv"])
                self.assertEqual(len(context.sources),len(initial_papers)+2)
                asta.assert_not_called()

    def test_asta_is_not_advertised_or_allowed_even_with_key_configured(self):
        from budget import BudgetStop
        from langchain_core.tools import StructuredTool
        context = ScientificResearchContext(asta_backend=Mock())
        with patch.dict(os.environ,{"ASTA_TOOL_KEY":"offline-fixture-only"}):
            self.assertEqual([t.name for t in build_tools(context)],
                ["search_openalex","search_arxiv","search_paper_finder","search_semantic_scholar","save_report_to_disk"])
            model,session = self.model([])
            session.mode = "scientific"
            with self.assertRaises(BudgetStop):
                model.bind_tools([StructuredTool.from_function(context.search_asta)]).invoke("fixture")
            self.assertEqual(session.calls,0)
            self.assertEqual(self.requests,[])
            context.asta_backend.assert_not_called()

    def test_all_providers_fail_no_evidence(self):
        context = ScientificResearchContext(paper_finder_backend=Mock(side_effect=ResearchAPIError("rate_limited")),
            asta_backend=Mock(side_effect=ResearchAPIError("access_denied")),
            client=ScientificClient(get=Mock(return_value=response(status=403))))
        order=["search_openalex","search_arxiv","search_paper_finder","search_semantic_scholar"]
        model,session=self.model([baseline.tool_call(n) for n in order]+[baseline.final_message([],"No evidence")])
        session.mode="scientific"
        with contextlib.redirect_stdout(io.StringIO()):
            outcome=run_research("Research education",model,context)
        self.assertEqual(outcome.status,"no_evidence")
        self.assertIsNone(context.final_content)
        context.asta_backend.assert_not_called()


if __name__ == "__main__":
    unittest.main()
