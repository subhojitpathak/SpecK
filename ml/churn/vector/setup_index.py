import yaml


def load_index_config(path: str) -> dict:
    with open(path, "r") as f:
        cfg = yaml.safe_load(f)
    return cfg


def create_vector_endpoint(endpoint_name: str, endpoint_type: str = "STANDARD", client=None):
    if client is not None and hasattr(client, "create_endpoint"):
        return client.create_endpoint(name=endpoint_name, endpoint_type=endpoint_type)
    return {"name": endpoint_name, "endpoint_type": endpoint_type}


def create_delta_sync_index(index_config: dict, client=None):
    # validate that columns_to_sync does not contain PII like 'email'
    cols = index_config.get("delta_sync_index_spec", {}).get("columns_to_sync", [])
    if any(c.lower() == "email" for c in cols):
        raise ValueError("columns_to_sync must not include PII columns like email")
    if client is not None and hasattr(client, "create_index"):
        return client.create_index(index_config)
    return index_config


def sync_index(index_name: str, client=None):
    if client is not None and hasattr(client, "sync_index"):
        return client.sync_index(index_name)
    return {"index_name": index_name, "synced": True}
