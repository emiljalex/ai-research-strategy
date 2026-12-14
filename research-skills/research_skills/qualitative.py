"""Evidence-linked checks for four distinct qualitative analysis workflows."""

from collections import Counter, defaultdict
from copy import deepcopy
from graphlib import CycleError, TopologicalSorter
from math import isfinite
import re

from .evidence import can_use, validate_bundle
from .synthesis import _enum, _rows, _text, _unique


def _refs(row, field, known):
    ids = row.get(field, [])
    if (not isinstance(ids, list)
            or any(not isinstance(key, str) or key not in known for key in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError(f"{field} contains invalid, duplicate or unresolved identifiers")
    return ids


def _texts(row, field):
    items = row.get(field, [])
    if not isinstance(items, list) or any(not isinstance(item, str) or not item.strip() for item in items):
        raise ValueError(f"{field} must be a list of nonempty strings")
    return items


def _evidence(data):
    if "bundle" in data:
        if "evidence" in data:
            raise ValueError("supply one evidence representation")
        bundle = data["bundle"]
        validate_bundle(bundle, data.get("purpose"), data.get("principal"))
        sessions = {row["id"]: row for row in bundle.get("sessions", [])}
        records = {}
        for row in bundle.get("evidence", []):
            session = sessions.get(row.get("session_id"), {})
            records[row["id"]] = dict(row, case_id=row.get("case_id") or session.get("case_id"),
                                      locator=row.get("locator") or {"start": row["start"], "end": row["end"]},
                                      context=row.get("context") or session.get("context"))
    else:
        records = _unique(_rows(data, "evidence"))
        # Reject the entire analysis before deriving anything from unauthorized rows.
        # This also prevents derivative claims from retaining text attached to denied references.
        if any(not can_use(row, data.get("purpose"), data.get("principal")) for row in records.values()):
            raise ValueError("evidence unavailable for requested use")
    for row in records.values():
        for key in ("case_id", "source_id", "source_version", "text"):
            _text(row, key)
        if not row.get("locator"):
            raise ValueError("each evidence unit requires a source locator")
    return records


def _lineage(records, ids):
    return [
        {key: records[ident][key] for key in ("id", "case_id", "source_id", "source_version", "locator")}
        for ident in ids
    ]


def _handoff(records, ids, transform, layer="interpretation", **details):
    return dict(layer=layer, status="researcher_review_pending", evidence_ids=list(ids),
                source_refs=_lineage(records, ids), transformations=[transform], **details)


def _codebook(book):
    if not isinstance(book, dict):
        raise ValueError("codebook must be an object")
    version = _text(book, "version")
    if type(book.get("approved")) is not bool:
        raise ValueError("codebook.approved must be a boolean")
    codes = _unique(_rows(book, "codes"))
    graph = {}
    for code_id, code in codes.items():
        _text(code, "definition")
        _text(code, "includes")
        _text(code, "excludes")
        for field in ("examples", "include_terms", "exclude_terms"):
            _texts(code, field)
        parent = code.get("parent")
        if parent is not None and (not isinstance(parent, str) or parent not in codes):
            raise ValueError("unknown parent code")
        graph[code_id] = [parent] if parent else []
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as error:
        raise ValueError("cyclic codebook hierarchy") from error
    return version, codes


def _matches(term, text):
    return re.search(r"(?<!\w)" + re.escape(term.casefold()) + r"(?!\w)", text.casefold()) is not None


def _coding_history(data, book, codes, record_ids, unit):
    history, affected = [], set()
    current_version = book["version"]
    seen = {current_version}
    for prior in _rows(data, "previous_runs"):
        previous_book = prior.get("codebook")
        version, previous_codes = _codebook(previous_book)
        if version in seen:
            raise ValueError("a prior codebook version duplicates a current or historical version")
        seen.add(version)
        previous_unit = _text(prior, "unit")
        assignments = _rows(prior, "coded_evidence")
        if any(row.get("codebook_version") != version for row in assignments):
            raise ValueError("prior assignment does not match its codebook version")
        if any(row.get("evidence_id") not in record_ids for row in assignments):
            raise ValueError("prior assignment references evidence outside the current authorized set")
        # Definitions may begin to admit previously uncoded material. When the
        # relevant set cannot be inferred safely, the whole authorized corpus
        # is an impact set, including material that previously had no code.
        changed = sorted(key for key in codes.keys() | previous_codes.keys()
                         if codes.get(key) != previous_codes.get(key))
        unit_changed = previous_unit != unit
        if changed or unit_changed:
            affected.update(record_ids)
        history.append({"codebook": deepcopy(previous_book), "unit": previous_unit,
                        "coded_evidence": deepcopy(assignments), "changed_code_ids": changed,
                        "unit_changed": unit_changed})
    return history, sorted(affected)


def qualitative_coding(data):
    method = _enum(data, "method", ("codebook", "framework", "content_analysis", "reflexive"))
    if method == "reflexive":
        return {"status": "method_mismatch", "coded_evidence": [],
                "review_process": ["Reflect on analyst position and assumptions.",
                                   "Revisit whole accounts and competing readings.",
                                   "Discuss coherence and scope with the interpretive owner."],
                "related_skill": "R014"}
    unit = _text(data, "unit")
    records = _evidence(data)
    book = data.get("codebook")
    if book is None:
        return {"status": "codebook_development_required", "coded_evidence": [], "uncoded": list(records),
                "next_step": "Develop tentative codes from contrasting units, then calibrate and seek approval."}
    version, codes = _codebook(book)
    past, reprocess = _coding_history(data, book, codes, records, unit)
    overlap = data.get("allow_overlap", False)
    if type(overlap) is not bool:
        raise ValueError("allow_overlap must be a boolean")
    assignments = defaultdict(list)
    for item in _rows(data, "assignments"):
        evidence_id = _text(item, "evidence_id")
        code_id = _text(item, "code_id")
        if evidence_id not in records or code_id not in codes:
            raise ValueError("unresolved coding assignment")
        _text(item, "rationale")
        excerpt = item.get("excerpt")
        if excerpt is not None:
            start, end = item.get("start"), item.get("end")
            text = records[evidence_id]["text"]
            if (type(start) is not int or type(end) is not int
                    or not 0 <= start < end <= len(text) or text[start:end] != excerpt):
                raise ValueError("assignment excerpt does not match evidence span")
        assignments[evidence_id].append(item)
    calibration = []
    seen_calibration = set()
    for item in _rows(data, "calibration"):
        evidence_id = _text(item, "evidence_id")
        if evidence_id not in records or evidence_id in seen_calibration:
            raise ValueError("calibration must reference a set of distinct known units")
        seen_calibration.add(evidence_id)
        proposed = set(_refs(item, "proposed_codes", codes))
        reviewer = set(_refs(item, "reviewer_codes", codes))
        if (not overlap and max(len(proposed), len(reviewer)) > 1
                or "proposed_codes" not in item or "reviewer_codes" not in item):
            raise ValueError("calibration requires explicit coding decisions under the prescribed overlap rule")
        calibration.append({"evidence_id": evidence_id, "proposed_only": sorted(proposed - reviewer),
                            "reviewer_only": sorted(reviewer - proposed),
                            "shared_codes": sorted(proposed & reviewer),
                            "context": records[evidence_id].get("context")})
    calibration_by_code = {}
    for code_id in codes:
        calibration_by_code[code_id] = {
            role: sum(code_id in row[role] for row in calibration)
            for role in ("proposed_only", "reviewer_only", "shared_codes")
        }
    rule_hints = data.get("rule_hints", False)
    if type(rule_hints) is not bool:
        raise ValueError("rule_hints must be a boolean")
    coded, uncoded = [], []
    boundary_reviews = []
    rules_with_identical_terms = defaultdict(list)
    for code_id, code in codes.items():
        for term in code.get("include_terms", []):
            rules_with_identical_terms[term.casefold()].append(code_id)
    for term, ids in rules_with_identical_terms.items():
        if len(set(ids)) > 1:
            boundary_reviews.append({"term": term, "code_ids": list(dict.fromkeys(ids))})
    for ident, row in records.items():
        supplied = assignments[ident]
        candidate_codes = {}
        reason = "no_code_supported"
        if not book["approved"] and ident not in seen_calibration:
            reason = "codebook_unapproved_for_corpus"
        elif not row.get("context"):
            reason = "context_missing"
        elif supplied:
            for proposal in supplied:
                code_id = proposal["code_id"]
                if code_id in candidate_codes:
                    raise ValueError("assignment repeats the same evidence and code")
                candidate_codes[code_id] = (proposal["rationale"], proposal, "reviewer_pending")
        elif rule_hints:
            for code_id, code in codes.items():
                if any(_matches(term, row["text"]) for term in code.get("exclude_terms", [])):
                    continue
                included = next((term for term in code.get("include_terms", []) if _matches(term, row["text"])), None)
                if included is not None:
                    candidate_codes[code_id] = (f"Draft lexical rule matched {included!r}.", {}, "lexical_candidate")
        if not overlap and len(candidate_codes) > 1:
            reason = "overlap_requires_review"
        if not candidate_codes or reason == "overlap_requires_review":
            uncoded.append({"evidence_id": ident, "reason": reason, "candidates": list(candidate_codes)})
            continue
        for code_id, (rationale, proposal, status) in candidate_codes.items():
            coded.append({"evidence_id": ident, "case_id": row["case_id"], "code_id": code_id,
                          "source_locator": row["locator"], "codebook_version": version,
                          "rationale": rationale, "status": status, "reviewer_decision": None,
                          "model_run_id": proposal.get("model_run_id"),
                          "handoff": _handoff(records, [ident], "codebook_assignment", "classification")})
    return {"status": "review_pending" if book["approved"] else "calibration_only",
            "coded_evidence": coded, "codebook": deepcopy(book), "unit": unit,
            "uncoded": uncoded, "previous_runs": past,
            "coding_review": {"calibration": calibration, "by_code": calibration_by_code,
                              "reprocess_evidence_ids": reprocess, "boundary_reviews": boundary_reviews,
                              "calibration_scope": "Paired coding decisions in these units only.",
                              "drift": "Compare revision cohorts and boundary cases with equivalent units and protocols."}}


def reflexive_themes(data):
    question = _text(data, "question")
    records = _evidence(data)
    if data.get("request_reliability"):
        method_note = "Use reflexive dialogue, contextual engagement, and theme coherence review instead of a reliability threshold."
    else:
        method_note = "Review the role of the researcher and theoretical frame in constructing patterned meaning."
    summaries = set(ident for ident, row in records.items()
                    if row.get("account_access") != "full" or not row.get("context"))
    memos = []
    for item in _rows(data, "memos"):
        origin = _enum(item, "origin", ("assistant", "researcher"))
        memo_status = _enum(item, "status", ("proposed", "adopted", "discarded", "open"))
        if origin == "assistant" and memo_status == "adopted":
            raise ValueError("record adoption as a distinct researcher memo")
        memo = _text(item, "memo")
        memos.append({"origin": origin, "status": memo_status, "memo": memo,
                      "version": _text(item, "version"), "evidence_ids": _refs(item, "evidence_ids", records)})
    themes = []
    for ident, item in _unique(_rows(data, "themes")).items():
        name = _text(item, "name")
        concept = item.get("concept")
        if concept is not None:
            concept = _text(item, "concept")
        supports = _refs(item, "supports", records)
        complicates = _refs(item, "complicates", records)
        alternatives = []
        for alternative in _rows(item, "alternatives"):
            alternatives.append({key: _text(alternative, key) for key in ("reading", "assumption", "implication")}
                                | {"evidence_ids": _refs(alternative, "evidence_ids", records)})
        all_refs = list(dict.fromkeys(supports + complicates
                                     + [key for reading in alternatives for key in reading["evidence_ids"]]))
        questions = []
        if not concept or concept.casefold() == name.casefold():
            questions.append("What central organizing concept connects these passages beyond their shared topic?")
        if not item.get("scope"):
            questions.append("Where does the proposed account apply, including context and exceptions?")
        if not supports:
            questions.append("Which contextualized passages support this interpretation?")
        if not complicates:
            questions.append("Which tension, divergent account or counterexample changes the interpretation?")
        if not alternatives:
            questions.append("What alternative reading changes which aspects of the passage seem important?")
        if set(all_refs) & summaries:
            questions.append("Which whole accounts are needed before extending these readings?")
        themes.append({"id": ident, "name": name, "concept": concept, "scope": item.get("scope"),
                       "version": item.get("version"), "supports": supports, "complicates": complicates,
                       "alternatives": alternatives, "status": "topic_requires_concept" if not concept or
                       concept.casefold() == name.casefold() else "candidate",
                       "review_questions": questions,
                       "handoff": _handoff(records, all_refs, "reflexive_theme", support_ids=supports,
                                           challenge_ids=complicates)})
    sections = []
    for theme in themes:
        if theme["status"] == "candidate":
            sections.append({"theme_id": theme["id"], "argument": theme["concept"], "scope": theme["scope"],
                             "passages": [{"id": ident, "text": records[ident]["text"],
                                           "evidence_kind": records[ident].get("kind", "unspecified"),
                                           "case_context": records[ident].get("context"),
                                           "locator": records[ident]["locator"],
                                           "role": role, "access": "limited" if ident in summaries else "full_account"}
                                          for role in ("supports", "complicates") for ident in theme[role]],
                             "review_questions": theme["review_questions"]})
    return {"status": "researcher_interpretation_pending", "question": question, "method_note": method_note,
            "reliability_applied": False, "candidate_themes": themes, "analytic_memos": memos,
            "position_questions": [] if data.get("position") else
            ["What prior relationship to the work shapes what stands out?",
             "Which theoretical lens guides interpretation, and how might another lens change it?"],
            "limited_account_ids": sorted(summaries), "alterations": _texts(data, "alterations"),
            "narrative_draft": {"themes": [section["theme_id"] for section in sections], "sections": sections,
                                "interpretive_owner": "researcher", "adoption_pending": True}}


CELL_STATES = ("present", "absent_with_evidence", "not_asked", "unclear", "not_applicable", "unavailable")


def _case_evidence(records, ids, case_id):
    if any(records[ident]["case_id"] != case_id for ident in ids):
        raise ValueError("an evidence reference belongs to a different case")


def _cell_value(cell):
    return cell["value"] if cell["status"] in ("present", "absent_with_evidence") else None


def _case_contrast(rows, levels):
    groups = {level: [] for level in levels}
    for row in rows:
        groups[row["factor"]].append(row)
    if any(not group for group in groups.values()):
        return {"classification": "insufficient_overlap", "groups": groups}
    rates = [(sum(row["matches_outcome"] for row in group), len(group)) for group in groups.values()]
    left, right = rates[0][0] * rates[1][1], rates[1][0] * rates[0][1]
    direction = "same" if left == right else "first_higher" if left > right else "second_higher"
    return {"classification": direction, "groups": groups}


def _conditioned_comparison(spec, cases, dimensions, matrix, records):
    factor = _text(spec, "factor")
    outcome = _text(spec, "outcome")
    if factor == outcome or outcome not in dimensions:
        raise ValueError("comparison requires a distinct outcome dimension")
    levels = _texts(spec, "levels")
    if len(levels) != 2 or len(set(levels)) != 2:
        raise ValueError("comparison requires two distinct factor levels")
    outcome_value = _text(spec, "outcome_value")
    condition = _text(spec, "condition")

    def value(case_id, name):
        if name in dimensions:
            cell = matrix[(case_id, name)]
            return _cell_value(cell) if cell["comparable"] else None
        return cases[case_id].get(name)

    eligible, exclusions = [], []
    partitions = defaultdict(list)
    for case_id in cases:
        value_factor, value_outcome, value_condition = (value(case_id, field)
                                                       for field in (factor, outcome, condition))
        if value_factor not in levels or value_outcome is None:
            exclusions.append({"case_id": case_id, "reason": "unknown_noncomparable_or_outside_levels"})
            continue
        result = {"case_id": case_id, "factor": value_factor,
                  "matches_outcome": value_outcome == outcome_value}
        if isinstance(value_condition, str) and value_condition.strip():
            eligible.append(result)
            partitions[value_condition].append(result)
        else:
            exclusions.append({"case_id": case_id, "reason": "conditioning_context_missing"})
    headline = _case_contrast(eligible, levels)
    strata = {level: _case_contrast(rows, levels) for level, rows in partitions.items()}
    classifications = {group["classification"] for group in strata.values()}
    if headline["classification"] in {"first_higher", "second_higher"} and classifications == {"same"}:
        conclusion = "aggregate_contrast_disappears_within_condition"
    elif "insufficient_overlap" in classifications or not classifications:
        conclusion = "condition_not_resolved_with_available_cases"
    elif classifications == {headline["classification"]}:
        conclusion = "same_descriptive_direction_within_observed_conditions"
    else:
        conclusion = "review_condition_specific_contrasts"
    keys = list(dict.fromkeys(ident for row in eligible for field in (factor, outcome, condition)
                              if field in dimensions
                              for ident in matrix[(row["case_id"], field)]["evidence_ids"]))
    return {"conclusion": conclusion, "headline": headline, "strata": strata, "exclusions": exclusions,
            "scope": "Descriptive contrast within these cases. Clustering, different collection, and unavailable cells limit inference.",
            "competing_explanations": _texts(spec, "competing_explanations"),
            "follow_up": spec.get("follow_up") or "Collect equivalent outcome observations within the same condition and across organizations.",
            "handoff": _handoff(records, keys, "conditioned_case_contrast")}


def cross_case_analysis(data):
    unit = _text(data, "case_unit")
    records = _evidence(data)
    cases = _unique(_rows(data, "cases"))
    dimensions = _unique(_rows(data, "dimensions"))
    organizations = defaultdict(list)
    for ident, case in cases.items():
        organizations[_text(case, "organization")].append(ident)
        _text(case, "context")
    for dimension in dimensions.values():
        _text(dimension, "question")
        _text(dimension, "meaning")
    cells = {}
    allowed_cells = {(case, dimension) for case in cases for dimension in dimensions}
    for row in _rows(data, "cells"):
        key = (_text(row, "case_id"), _text(row, "dimension_id"))
        if key not in allowed_cells or key in cells:
            raise ValueError("unknown or duplicate case dimension cell")
        status = _enum(row, "status", CELL_STATES)
        ids = _refs(row, "evidence_ids", records)
        _case_evidence(records, ids, key[0])
        value = row.get("value")
        if status in ("present", "absent_with_evidence"):
            if not ids or not isinstance(value, str) or not value.strip():
                raise ValueError("substantive cells require a value and linked case evidence")
        elif value is not None:
            raise ValueError("missing or unavailable cells cannot carry substantive values")
        meaning = row.get("meaning")
        protocol = row.get("protocol")
        expected = dimensions[key[1]]
        notes = []
        if not meaning or meaning != expected["meaning"]:
            notes.append("meaning_not_established_or_not_equivalent")
        if expected.get("protocol") and protocol != expected["protocol"]:
            notes.append("collection_protocol_differs")
        if any(not records[ident].get("context") for ident in ids):
            notes.append("source_context_missing")
        cells[key] = {"case_id": key[0], "dimension_id": key[1], "status": status, "value": value,
                      "meaning": meaning, "protocol": protocol, "evidence_ids": list(ids),
                      "comparable": not notes and status in ("present", "absent_with_evidence"),
                      "comparability_notes": notes, "context_qualifier": row.get("qualifier"),
                      "source_refs": _lineage(records, ids)}
    matrix = {}
    for case in cases:
        for dimension in dimensions:
            key = (case, dimension)
            matrix[key] = cells.get(key, {"case_id": case, "dimension_id": dimension, "status": "unclear",
                                         "value": None, "comparable": False, "evidence_ids": [],
                                         "comparability_notes": ["insufficient_case_coverage"], "source_refs": []})
    profiles = []
    for case_id, case in cases.items():
        ids = [ident for ident, row in records.items() if row["case_id"] == case_id]
        tensions = _refs(case, "tension_ids", records)
        _case_evidence(records, tensions, case_id)
        profiles.append({"id": case_id, "organization": case["organization"], "context": case["context"],
                         "goals": case.get("goals"), "constraints": case.get("constraints"),
                         "sequence": _texts(case, "sequence"), "tension_ids": tensions,
                         "evidence_ids": ids, "source_refs": _lineage(records, ids),
                         "coverage": dict(Counter(matrix[(case_id, key)]["status"] for key in dimensions))})
    findings = [_conditioned_comparison(item, cases, dimensions, matrix, records)
                for item in _rows(data, "comparisons")]
    return {"status": "comparison_review_pending", "case_unit": unit, "case_profiles": profiles,
            "comparison_matrix": list(matrix.values()), "comparative_findings": findings,
            "organization_clusters": dict(organizations), "distinct_organizations": len(organizations),
            "independent_replications": None}


def _group_membership(episode, conditions):
    values = episode["dimensions"]
    missing = False
    for key, expected in conditions.items():
        actual = values.get(key)
        if actual is None:
            missing = True
        elif type(actual) is not type(expected) or actual != expected:
            return "nonmatch"
    return "missing" if missing else "match"


def _scalar(value):
    return (type(value) in (bool, int)
            or type(value) is str and bool(value.strip())
            or type(value) is float and isfinite(value))


def _behavioral_validation(data, membership, groups, baseline):
    examples = _unique(_rows(data, "validation_examples"), "episode_id")
    if not examples:
        return None
    if baseline is None:
        raise ValueError("behavioral validation requires a baseline dimension")
    baseline_responses = data.get("baseline_responses")
    if not isinstance(baseline_responses, dict) or any(
            not isinstance(key, str) or not isinstance(value, str) for key, value in baseline_responses.items()):
        raise ValueError("baseline_responses must map baseline levels to response descriptions")
    counts = {"grouping": Counter(matched=0, differed=0, abstained=0),
              "baseline": Counter(matched=0, differed=0, abstained=0)}
    cases, comparisons = set(), []
    for ident, item in examples.items():
        if ident not in membership:
            raise ValueError("validation must use known episodes")
        row = membership[ident]
        expected = _text(item, "expected_response")
        cases.add(row["case_id"])
        alternatives = {groups[group]["design_response"] for group in row["groups"]}
        candidate = next(iter(alternatives)) if len(alternatives) == 1 and not row["unresolved_groups"] else None
        value = row["dimensions"].get(baseline)
        reference = baseline_responses.get(value) if isinstance(value, str) else None
        result = {"episode_id": ident}
        for key, response in (("grouping", candidate), ("baseline", reference)):
            comparison = "abstained" if response is None else "matched" if response == expected else "differed"
            counts[key][comparison] += 1
            result[key] = comparison
        comparisons.append(result)
    return {"episode_count": len(examples), "case_count": len(cases), "outcomes": counts,
            "episode_comparisons": comparisons,
            "scope": "Agreement with analyst-supplied response criteria. Generalization and independence require separate review."}


def behavioral_segmentation(data):
    decision = _text(data, "decision")
    population = _text(data, "population")
    approach = _enum(data, "approach", ("archetypes", "states", "segments", "clusters"))
    records = _evidence(data)
    dims = _unique(_rows(data, "dimensions"))
    groups = _unique(_rows(data, "groups"))
    for dim in dims.values():
        _enum(dim, "kind", ("observed", "reported", "inferred", "unmeasured"))
    for group in groups.values():
        _text(group, "label")
        _text(group, "design_response")
        conditions = group.get("conditions")
        if (not isinstance(conditions, dict) or not conditions
                or any(key not in dims or not _scalar(value) for key, value in conditions.items())):
            raise ValueError("groups require conditions over known dimensions and scalar values")
        if any(dims[key]["kind"] == "unmeasured" or dims[key].get("sensitive") is True for key in conditions):
            raise ValueError("an unavailable or sensitive dimension cannot establish group membership")
    episodes = _unique(_rows(data, "episodes"))
    by_case, group_episodes, uncertain = defaultdict(list), defaultdict(list), defaultdict(list)
    membership = []
    for ident, episode in episodes.items():
        case = _text(episode, "case_id")
        _text(episode, "context")
        links = _refs(episode, "evidence_ids", records)
        if not links:
            raise ValueError("episode requires evidence")
        _case_evidence(records, links, case)
        values = episode.get("dimensions")
        if not isinstance(values, dict):
            raise ValueError("episode requires a dimensions object")
        for key, value in values.items():
            if key not in dims or (value is not None and not _scalar(value)):
                raise ValueError("episode contains unknown or invalid dimension values")
            if value is not None and (dims[key].get("sensitive") is True or dims[key]["kind"] == "unmeasured"):
                raise ValueError("episode supplied a sensitive or unmeasured attribute")
        by_case[case].append(ident)
        context_available = all(records[key].get("context") for key in links)
        matching, missing = [], []
        for group_id, group in groups.items():
            status = _group_membership(episode, group["conditions"])
            if status == "match" and context_available:
                matching.append(group_id)
                group_episodes[group_id].append(ident)
            elif status in ("match", "missing"):
                missing.append(group_id)
                uncertain[group_id].append(ident)
        classification = ("mixed" if len(matching) > 1 else "provisional" if matching and not missing
                          else "incomplete" if missing else "unclassified")
        membership.append({"episode_id": ident, "case_id": case, "context": episode["context"],
                           "dimensions": dict(values), "status": classification,
                           "groups": matching, "unresolved_groups": missing, "evidence_ids": links,
                           "observed_context_available": context_available})
    profiles = []
    for ident, group in groups.items():
        keys = group_episodes[ident]
        evidence_ids = list(dict.fromkeys(key for episode_id in keys
                                          for key in episodes[episode_id]["evidence_ids"]))
        profiles.append({"id": ident, "label": group["label"], "conditions": dict(group["conditions"]),
                         "design_response": group["design_response"], "episode_ids": keys,
                         "uncertain_episode_ids": uncertain[ident],
                         "observed_groups": len({episodes[key]["case_id"] for key in keys}),
                         "handoff": _handoff(records, evidence_ids, "candidate_behavioral_group")})
    by_episode = {row["episode_id"]: row for row in membership}
    changing_cases = []
    for key, episode_ids in by_case.items():
        contexts = {episodes[ident]["context"] for ident in episode_ids}
        observed_memberships = {tuple(by_episode[ident]["groups"]) for ident in episode_ids
                                if by_episode[ident]["groups"] and not by_episode[ident]["unresolved_groups"]}
        if len(contexts) > 1 and len(observed_memberships) > 1:
            changing_cases.append(key)
    dimensions_used = {key for group in groups.values() for key in group["conditions"]}
    baseline = data.get("baseline_dimension", "organization_size" if "organization_size" in dims else None)
    if baseline is not None and (not isinstance(baseline, str) or baseline not in dims):
        raise ValueError("baseline_dimension must name a declared dimension")
    proxy_only = baseline is not None and bool(dimensions_used) and all(
        key == baseline or dims[key].get("proxy_for") == baseline for key in dimensions_used)
    cluster_audit = data.get("cluster_audit", {})
    if not isinstance(cluster_audit, dict):
        raise ValueError("cluster_audit must be an object")
    required_cluster_evidence = ("features_and_scaling", "missingness_handling", "seeds",
                                 "stability_results", "external_decision_validation")
    missing_cluster_evidence = [key for key in required_cluster_evidence if not cluster_audit.get(key)]
    share_request = bool(data.get("request_population_shares"))
    warning = "Population inference requires a design aligned to the target frame, with weights and validation where applicable."
    return {"status": "candidate_grouping_review_pending", "decision": decision, "population": population,
            "approach": "states" if changing_cases and approach == "archetypes" else approach,
            "behavioral_profiles": profiles, "membership_matrix": membership, "population_shares": None,
            "segmentation_validation": {"changing_cases": changing_cases,
                                        "incremental_utility": "no_added_behavior_beyond_baseline"
                                        if proxy_only else "requires_decision_validation",
                                        "baseline_dimension": baseline, "sample_type": data.get("sample_type", "unknown"),
                                        "response_comparison": _behavioral_validation(data, by_episode, groups, baseline),
                                        "cluster_evidence_missing": missing_cluster_evidence if approach == "clusters" else [],
                                        "population_share_request": "declined" if share_request else "not_requested",
                                        "population_scope": warning,
                                        "validation_plan": [
                                            "Compare competing rules on unseen decisions, including single-variable baselines.",
                                            "Collect repeated episodes across permission, role, time and consequence.",
                                            "Track organizational clustering, recruitment coverage and unresolved membership."
                                        ]}}


HANDLERS = {
    "R013": qualitative_coding,
    "R014": reflexive_themes,
    "R015": cross_case_analysis,
    "R018": behavioral_segmentation,
}
