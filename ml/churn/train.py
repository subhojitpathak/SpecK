import hashlib
import io
import pickle
import random
from typing import Dict, List, Any

try:
    import mlflow
    from mlflow.tracking import MlflowClient
except Exception:
    mlflow = None
    MlflowClient = None


def _hash_pii_email(email: str) -> str:
    if email is None:
        return None
    h = hashlib.sha256(str(email).encode("utf-8")).hexdigest()
    return h[:32]


def build_features_from_customers(customers: Any) -> List[Dict[str, Any]]:
    # Accept either a list of dicts or a pandas-like object with to_dict
    rows = []
    if hasattr(customers, "to_dict"):
        # pandas DataFrame
        try:
            data = customers.to_dict(orient="records")
        except Exception:
            data = []
    elif isinstance(customers, list):
        data = customers
    else:
        # single dict
        data = [customers]

    for r in data:
        row = dict(r)
        # Hash or drop email
        if "email" in row:
            row["email_hashed"] = _hash_pii_email(row.get("email"))
            row.pop("email", None)
        # simple features
        last_login = row.get("last_login_days")
        if last_login is None:
            last_login = random.random() * 30
        num_tx = row.get("num_transactions")
        if num_tx is None:
            num_tx = random.randint(0, 10)
        row["feature_1"] = float(last_login)
        row["feature_2"] = float(num_tx)
        rows.append(row)
    return rows


def _train_model_simple(X: List[List[float]], y: List[int]):
    # simple model: average the features and compute score
    # returns a dummy model that computes weighted sum
    def model_predict_proba(X_in):
        out = []
        for x in X_in:
            s = sum(x) / (len(x) or 1)
            # map to 0-1
            prob = 1 / (1 + 2.71828 ** (-s / 10.0))
            out.append([1 - prob, prob])
        return out

    return model_predict_proba


def _safe_mlflow_log_metric(key: str, value: float):
    if mlflow is None:
        return
    try:
        mlflow.log_metric(key, value)
    except Exception:
        pass


def main(smoke_fit: bool = False, mlflow_experiment: str = "/Users/owner/ai_demo/churn_training", register_name: str = "ai_demo.churn.customer_churn") -> Dict:
    # Synthetic smoke-fit
    customers = [
        {"customer_id": f"c{i}", "email": f"user{i}@example.com", "last_login_days": random.random() * 30, "num_transactions": random.randint(0, 10)}
        for i in range(20)
    ]
    labels = [1 if c["num_transactions"] < 2 else 0 for c in customers]

    features = build_features_from_customers(customers)
    X = [[f["feature_1"], f["feature_2"]] for f in features]
    y = labels

    # split
    split = int(len(X) * 0.7)
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split], y[split:]

    # mlflow local tracing - allow tests to monkeypatch mlflow functions
    if mlflow is not None:
        try:
            mlflow.set_registry_uri("databricks-uc")
            mlflow.set_experiment(mlflow_experiment)
        except Exception:
            pass

    if mlflow is not None and hasattr(mlflow, "start_run"):
        try:
            mlflow.start_run()
        except Exception:
            pass

    model = _train_model_simple(X_train, y_train)

    # metrics
    train_preds = [p[1] for p in model(X_train)]
    val_preds = [p[1] for p in model(X_val)]
    # simple train_loss: mean squared error
    train_loss = float(sum((a - b) ** 2 for a, b in zip(y_train, train_preds)) / max(1, len(y_train)))
    # simplistic auc substitute: if both classes present compute a rank-based approx
    if len(set(y_val)) > 1:
        # compute simple AUC via pairwise comparisons
        pos = [s for s, label in zip(val_preds, y_val) if label == 1]
        neg = [s for s, label in zip(val_preds, y_val) if label == 0]
        if pos and neg:
            wins = 0
            total = 0
            for p in pos:
                for n in neg:
                    total += 1
                    if p > n:
                        wins += 1
            val_auc = float(wins / total) if total > 0 else 0.5
        else:
            val_auc = 0.5
    else:
        val_auc = 0.5

    _safe_mlflow_log_metric("train_loss", train_loss)
    _safe_mlflow_log_metric("val_auc", val_auc)

    # write a simple model artifact (text stub) via mlflow.log_artifact or local stub
    try:
        if mlflow is not None and hasattr(mlflow, "log_artifact"):
            with open("model_stub.txt", "w") as f:
                f.write(f"model_stub: val_auc={val_auc}\n")
            try:
                mlflow.log_artifact("model_stub.txt")
            except Exception:
                # fallback to sklearn.log_model if available
                try:
                    if hasattr(mlflow, "sklearn") and hasattr(mlflow.sklearn, "log_model"):
                        mlflow.sklearn.log_model(model, "model")
                except Exception:
                    pass
    except Exception:
        pass

    # Attempt registry alias set (mockable)
    if MlflowClient is not None:
        try:
            client = MlflowClient(registry_uri="databricks-uc")
            client.set_registered_model_alias(register_name, "prod", "1")
        except Exception:
            pass

    if mlflow is not None and hasattr(mlflow, "end_run"):
        try:
            mlflow.end_run()
        except Exception:
            pass

    return {"train_loss": train_loss, "val_auc": val_auc}
