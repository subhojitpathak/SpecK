"""Team Standard: tests for manifest.yml presence and keys"""
import yaml
import os

def test_manifest_exists_and_has_required_keys():
    path = os.path.join(os.path.dirname(__file__), "..", "manifest.yml")
    assert os.path.exists(path), "manifest.yml must exist"
    with open(path, "r") as f:
        data = yaml.safe_load(f)
    assert "command" in data or "Command" in data or "command" in data
    assert "resources" in data
    # check postgres resource present
    resources = data.get("resources", [])
    names = [r.get("name") for r in resources]
    assert "postgres" in names
    # check warehouse id placeholder exists in the yaml text
    with open(path, "r") as f:
        text = f.read()
    assert "DATABRICKS_WAREHOUSE_ID" in text or "ee1abbe5e98cb5e7" in text
