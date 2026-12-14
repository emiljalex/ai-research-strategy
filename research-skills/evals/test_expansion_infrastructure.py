"""Exercise graph, scoped retrieval and resumable handoff failure modes."""

from copy import deepcopy
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from research_skills.infrastructure import hybrid_search, knowledge_graph, orchestrate
from research_skills.media import inspect_screenshots
from research_skills.registry import ROOT, read_json

GRAPH = ROOT / "skills/rs-057-research-knowledge-graph-architect/assets/example.json"
ORCHESTRATION = ROOT / "skills/rs-070-research-agent-orchestrator/assets/example.json"


class ExpansionInfrastructureTest(TestCase):
    def test_withdrawal_closes_relationship_and_derived_retrieval(self):
        data = read_json(GRAPH)
        data["sources"][0]["withdrawn"] = True
        data["query"] = "rolls up"
        self.assertEqual(hybrid_search(data)["hits"], [])
        visible = knowledge_graph(data)["graph"]
        self.assertNotIn("summary", {row["id"] for row in visible["nodes"]})
        self.assertNotIn("study-a", {row["id"] for row in visible["nodes"]})
        self.assertEqual(visible["edges"], [])

    def test_retention_requires_effective_date_before_search(self):
        data = read_json(GRAPH)
        data["sources"][1]["policy"]["retain_through"] = "2026-12-01"
        data["query"] = "walkthrough observations"
        self.assertFalse(hybrid_search(data)["hits"])
        self.assertFalse(hybrid_search(data | {"as_of": "2026-12-13"})["hits"])
        self.assertEqual(hybrid_search(data | {"as_of": "2026-11-01"})["hits"][0]["source_id"], "b")

    def test_denied_edge_does_not_expose_relationship(self):
        data = read_json(GRAPH)
        data["edges"][3]["policy"]["purposes"] = ["unavailable"]
        result = knowledge_graph(data)
        self.assertEqual(result["queries"][0]["edges"], [])
        self.assertNotIn("basis", {edge["id"] for edge in result["graph"]["edges"]})

    def test_correction_walk_stops_at_permission_boundary(self):
        data = read_json(GRAPH)
        data["corrections"] = [{"id": "finding"}]
        self.assertEqual(knowledge_graph(data)["correction_review"], ["decision", "finding"])
        data["edges"][3]["policy"]["purposes"] = ["unavailable"]
        self.assertEqual(knowledge_graph(data)["correction_review"], ["finding"])

    def test_inferred_edge_remains_in_graph_but_cannot_raise_search_rank(self):
        data = read_json(GRAPH)
        data["edges"][4]["assertion"] = "inferred"
        data["query"] = "local authority"
        self.assertEqual([(hit["source_id"], hit["graph_edges"]) for hit in hybrid_search(data)["hits"]], [("b", [])])
        self.assertEqual(knowledge_graph(data)["graph"]["edges"][-1]["assertion"], "inferred")

    def test_resume_checks_revoked_sources_before_replaying(self):
        data = read_json(ORCHESTRATION)
        first = orchestrate(data)
        self.assertEqual(first["status"], "complete")
        retry = orchestrate(data | {"checkpoint": first["checkpoint"]})
        self.assertEqual(retry["stages"]["extract"]["execution"], "replayed_verified")
        data["sources"][0]["withdrawn"] = True
        retry = orchestrate(data | {"checkpoint": first["checkpoint"]})
        self.assertEqual(retry["stages"]["extract"]["reason"], "required_source_unavailable")
        self.assertEqual(retry["checkpoint"]["receipts"], {})

    def test_invalid_checkpoint_or_restricted_stage_fails_closed(self):
        data = read_json(ORCHESTRATION)
        first = orchestrate(data)
        with self.assertRaisesRegex(ValueError, "checkpoint"):
            orchestrate(data | {"request": "Another request", "checkpoint": first["checkpoint"]})
        data["stages"][0]["policy"]["principals"] = ["never"]
        self.assertEqual(orchestrate(data)["stages"]["extract"]["reason"], "stage_scope_not_authorized")

    def test_partial_budget_and_undeclared_handoff(self):
        data = read_json(ORCHESTRATION)
        self.assertEqual(orchestrate(data | {"context_limit": 1})["stages"]["extract"]["reason"], "context_budget")
        stage = deepcopy(data["stages"][0])
        stage.update(id="two", artifact="new", handoffs=[{"stage": "extract", "field": "query", "into": "query"}])
        with self.assertRaisesRegex(ValueError, "declared dependency"):
            orchestrate(data | {"stages": [*data["stages"], stage]})

    def test_denied_screenshot_is_never_read(self):
        manifest = {"purpose":"research","principal":"pilot","images":[{"id":"forbidden","version":"1",
                    "file":"../secret.png","policy":{"purposes":["other"],"principals":["pilot"]}}]}
        with patch("research_skills.media._read_file", side_effect=AssertionError("unauthorized file read")):
            result = inspect_screenshots(manifest, Path("/"))
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["excluded_count"], 1)
        manifest["images"][0]["policy"] = {"purposes":["research"],"principals":["pilot"],
                                         "audiences":["partner"],"retain_through":"2025-01-01"}
        with patch("research_skills.media._read_file", side_effect=AssertionError("expired media read")):
            result = inspect_screenshots(manifest | {"audience":"partner","as_of":"2026-12-13"}, Path("/"))
        self.assertEqual(result["excluded_count"], 1)

    def test_child_cannot_expand_audience_or_change_retention_date(self):
        for field, value in (("audience", "partner"), ("as_of", "2026-01-01")):
            with self.subTest(field=field):
                data = read_json(ORCHESTRATION)
                data["stages"][0]["input"][field] = value
                self.assertEqual(orchestrate(data)["stages"]["extract"]["reason"], "unresolved_handoff")

    def test_prepared_evidence_cannot_expand_stage_permission(self):
        data = read_json(ORCHESTRATION)
        data["stages"][0]["input"]["evidence"] = [{"policy":{"purposes":["evaluation"],
            "principals":["reviewer"],"retain_through":"2025-01-01"},"text":"restricted text"}]
        result = orchestrate(data | {"as_of":"2026-12-13"})
        self.assertEqual(result["stages"]["extract"]["reason"], "embedded_evidence_not_authorized")
        self.assertNotIn("restricted text", str(result))

    def test_derived_report_needs_stage_scoped_parents_and_counts_roots(self):
        data = read_json(ORCHESTRATION)
        stage = data["stages"][0]
        stage["input"]["query"] = "rolls up"
        stage["source_refs"] = [{"source_id":"c","source_version":"1"}]
        self.assertEqual(orchestrate(data)["stages"]["extract"]["reason"], "stage_source_ancestry_incomplete")
        stage["source_refs"] += [{"source_id":"a","source_version":"1"},{"source_id":"b","source_version":"1"}]
        result = orchestrate(data)
        self.assertEqual(result["status"],"complete")
        self.assertEqual(result["evidence_origins"],["cohort"])

    def test_method_clarification_cannot_complete_stage(self):
        data = read_json(ORCHESTRATION)
        data["stages"][0].update(skill_id="R001", input={"brief":"Study the delays"},
                                 requires_output=["decision_contract"])
        result = orchestrate(data)
        self.assertEqual(result["stages"]["extract"]["status"],"partial")
        self.assertEqual(result["stages"]["extract"]["reason"],"clarification_required")

    def test_changed_evidence_invalidates_human_review_receipt(self):
        demo = read_json(ROOT / "demonstrations/expansion/results/d-orchestration.json")
        packet = deepcopy(demo["stages"][-1]["input"])
        self.assertEqual(orchestrate(packet)["status"],"complete")
        packet["sources"][0]["text"] += " A new observation changes the case."
        result = orchestrate(packet)
        self.assertEqual(result["stages"]["decision_review"]["reason"],"human_review_required")

    def test_empty_red_team_output_cannot_unlock_review(self):
        demo = read_json(ROOT / "demonstrations/expansion/results/d-orchestration.json")
        packet = deepcopy(demo["stages"][1]["input"])
        critique = next(stage for stage in packet["stages"] if stage["skill_id"] == "R063")
        critique["input"] = {"decision":"Decide the policy","coverage":{}}
        result = orchestrate(packet)
        self.assertEqual(result["stages"]["challenge"]["reason"],"methodological_challenge_incomplete")
        self.assertEqual(result["stages"]["decision_review"]["reason"],"upstream_incomplete")
