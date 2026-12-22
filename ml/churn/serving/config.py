import yaml


def load_serving_config(path: str) -> dict:
    with open(path, "r") as f:
        cfg = yaml.safe_load(f)
    validate_serving_schema(cfg)
    return cfg


def validate_serving_schema(cfg: dict):
    if not isinstance(cfg, dict):
        raise ValueError("serving config must be a mapping")
    required = ["endpoint_name", "served_entities", "traffic_config", "payload_logging"]
    for r in required:
        if r not in cfg:
            raise ValueError(f"missing required field {r}")
    if not isinstance(cfg["served_entities"], list) or len(cfg["served_entities"]) < 1:
        raise ValueError("served_entities must be a non-empty list")
    # traffic sum
    routes = cfg.get("traffic_config", {}).get("routes", [])
    total = sum([r.get("traffic_percentage", 0) for r in routes])
    if total != 100:
        raise ValueError("traffic_config.routes traffic_percentage must sum to 100")
    # payload_logging
    if not isinstance(cfg.get("payload_logging"), dict):
        raise ValueError("payload_logging must be a dict")


def apply_serving_config(config: dict, deploy_client=None) -> dict:
    # Build payload for databricks serving endpoints
    payload = {
        "served_entities": config["served_entities"],
        "traffic_config": config["traffic_config"],
        "payload_logging": config.get("payload_logging", {}),
    }
    if deploy_client is not None:
        # deploy_client expected to have create_endpoint or update_endpoint methods
        if hasattr(deploy_client, "create_endpoint"):
            return deploy_client.create_endpoint(name=config["endpoint_name"], config=payload)
        elif hasattr(deploy_client, "update_endpoint"):
            return deploy_client.update_endpoint(name=config["endpoint_name"], config=payload)
    return payload
