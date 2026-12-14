"""Registry, loading and conservative natural-language routing."""

import importlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
WAVE_MODULES = {1: "foundation", 2: "synthesis", 3: "enterprise", 4: "enterprise",
                5: "strategy", 6: "qualitative", 7: "strategic_ux", 8: "infrastructure"}


def read_json(path):
    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key {key!r}")
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError(f"JSON contains an invalid number {value}")

    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=unique_keys, parse_constant=reject_constant)


def plan():
    return read_json(ROOT / "catalog/release-plan.json")


def wave_for(skill_id):
    return next((index for index, wave in enumerate(plan()["waves"], 1) if skill_id in wave), None)


def skill(skill_id):
    wave = wave_for(skill_id)
    if wave is None:
        raise ValueError(f"{skill_id} is outside the implementation scope")
    module_name = "strategy" if skill_id == "R063" else WAVE_MODULES[wave]
    module = importlib.import_module(f".{module_name}", __package__)
    try:
        return module.HANDLERS[skill_id]
    except KeyError as error:
        raise ValueError(f"{skill_id} has no registered implementation") from error


def normalize(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def route(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("route requires request text")
    config = plan()
    routes = config["routes"]
    requested = list(dict.fromkeys(re.findall(r"\bR\d{3}\b", text.upper())))
    explicit = [code for code in requested if code in routes]
    if requested:
        return {"status": "explicit" if explicit else "unavailable", "skills": explicit,
                "unavailable": [code for code in requested if code not in routes]}
    text = f" {normalize(text)} "
    matches = [code for code, triggers in routes.items()
               if any(f" {normalize(trigger)} " in text for trigger in triggers)]
    if len(matches) == 1:
        return {"status": "matched", "skills": matches}
    if matches:
        return {"status": "ambiguous", "skills": [], "candidates": matches}
    return {"status": "no-match", "skills": []}
