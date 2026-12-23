"""Team Standard: Validators for agent/gateway/scorer YAML configs.

Simple local validators that ensure required keys exist and no secret-like keys
are embedded in the configs. These are intentionally lightweight and do not
perform any network calls.
"""
import yaml
import re

# detect secret-like keys only (e.g., 'token:' at the start of a line)
SECRET_KEY_RE = re.compile(r"^\s*(token|secret|api[_-]?key)\s*:\s*", re.IGNORECASE)


def _load_yaml(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def _check_no_secrets(data, path):
    # Only flag secret-like keys (e.g., 'token: value'), not every occurrence of the word
    with open(path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f, start=1):
            if SECRET_KEY_RE.search(line):
                raise ValueError(f"Secret-like key found in {path} on line {i}: {line.strip()}")


def validate_agent_bricks_spec(path: str) -> None:
    data = _load_yaml(path)
    if not isinstance(data, dict):
        raise ValueError("Agent bricks spec must be a YAML mapping")
    if "display_name" not in data:
        raise ValueError("agent_bricks_spec missing 'display_name'")
    if "knowledge_assistants" not in data:
        raise ValueError("agent_bricks_spec missing 'knowledge_assistants' list")
    # basic shape check
    kas = data.get("knowledge_assistants")
    if not isinstance(kas, list) or len(kas) == 0:
        raise ValueError("'knowledge_assistants' must be a non-empty list")
    # check for UC reference shape in the first KA
    first = kas[0]
    if "knowledge_sources" not in first:
        raise ValueError("first knowledge_assistant missing 'knowledge_sources'")
    _check_no_secrets(data, path)


def validate_gateway_config(path: str) -> None:
    data = _load_yaml(path)
    if not isinstance(data, dict):
        raise ValueError("gateway_config must be a YAML mapping")
    # ensure top-level route entry and keys
    if "routes" not in data:
        raise ValueError("gateway_config missing 'routes' list")
    routes = data.get("routes")
    if not isinstance(routes, list) or len(routes) == 0:
        raise ValueError("'routes' must be a non-empty list")
    # check each route for rate_limit and telemetry keys
    for r in routes:
        if "rate_limit" not in r:
            raise ValueError("Each route must include a 'rate_limit' block")
        if "telemetry" not in r:
            raise ValueError("Each route must include a 'telemetry' block")
    # fallback_policy and telemetry at top-level
    if "fallback_policy" not in data:
        raise ValueError("gateway_config missing 'fallback_policy'")
    if "telemetry" not in data:
        raise ValueError("gateway_config missing top-level 'telemetry' block")
    _check_no_secrets(data, path)


def validate_scorer_config(path: str) -> None:
    data = _load_yaml(path)
    if not isinstance(data, dict):
        raise ValueError("scorer_config must be a YAML mapping")
    if "scorers" not in data:
        raise ValueError("scorer_config missing 'scorers' list")
    scorers = data.get("scorers")
    if not isinstance(scorers, list) or len(scorers) == 0:
        raise ValueError("'scorers' must be a non-empty list")
    for s in scorers:
        if "name" not in s or "type" not in s or "thresholds" not in s:
            raise ValueError("Each scorer must include 'name', 'type', and 'thresholds'")
    _check_no_secrets(data, path)
