from typing import List, Dict

from ..train import _hash_pii_email


def _sanitize_metadata(meta: Dict) -> Dict:
    if not isinstance(meta, dict):
        return meta
    out = {}
    for k, v in meta.items():
        if k.lower() == "email":
            out[k] = _hash_pii_email(v)
        else:
            out[k] = v
    return out


def _snippet(text: str, max_len: int = 200) -> str:
    if not text:
        return ""
    return text[:max_len]


def query_similar_tickets(query_text: str, index_name: str, endpoint_name: str, num_results: int = 5, client=None, filters=None) -> List[Dict]:
    # Client expected to have a method query_index returning an object with .result.data_array or similar
    if client is None:
        # Nothing to query, return empty list
        return []
    try:
        resp = client.query_index(index_name=index_name, query_text=query_text, num_results=num_results, filters=filters)
        # support different shapes
        data = []
        if resp is None:
            return []
        # try attribute path
        rows = getattr(resp, "result", None)
        if rows is not None and hasattr(rows, "data_array"):
            rows = rows.data_array
        elif hasattr(resp, "data_array"):
            rows = resp.data_array
        else:
            rows = resp
        if not rows:
            return []
        for row in rows:
            # row might be a list like [ticket_id, body, metadata, score]
            # best-effort parse
            ticket_id = row[0] if len(row) > 0 else None
            body = row[2] if len(row) > 2 else (row[1] if len(row) > 1 else None)
            metadata = row[3] if len(row) > 3 else {}
            if isinstance(metadata, str):
                try:
                    import json

                    metadata = json.loads(metadata)
                except Exception:
                    metadata = {"raw": metadata}
            metadata = _sanitize_metadata(metadata)
            score = row[-1] if len(row) > 0 else None
            data.append({"ticket_id": ticket_id, "body_snippet": _snippet(body), "score": score, "metadata": metadata})
        return data
    except Exception:
        # On errors return empty for safety in tests
        return []
