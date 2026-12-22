import unittest
from unittest.mock import MagicMock, patch

import ml.churn.train as train


class TestTrainingSmoke(unittest.TestCase):
    @patch("ml.churn.train.mlflow")
    @patch("ml.churn.train.MlflowClient")
    def test_smoke_fit_logs_metrics_and_artifact(self, mock_client_cls, mock_mlflow):
        # setup mocks
        mock_mlflow.set_registry_uri = MagicMock()
        mock_mlflow.set_experiment = MagicMock()
        mock_mlflow.start_run = MagicMock(return_value=MagicMock())
        mock_mlflow.log_metric = MagicMock()
        mock_mlflow.log_artifact = MagicMock()
        mock_mlflow.sklearn = MagicMock()
        mock_mlflow.sklearn.log_model = MagicMock()
        mock_client = MagicMock()
        mock_client.set_registered_model_alias = MagicMock()
        mock_client_cls.return_value = mock_client

        res = train.main(smoke_fit=True)
        # metrics logged
        mock_mlflow.log_metric.assert_any_call("train_loss", res["train_loss"])
        mock_mlflow.log_metric.assert_any_call("val_auc", res["val_auc"])
        # artifact or model logging attempted
        self.assertTrue(mock_mlflow.log_artifact.called or mock_mlflow.sklearn.log_model.called)
        # registry alias attempted
        self.assertTrue(mock_client.set_registered_model_alias.called)

        # Ensure emails are not present in built features
        customers = None
        # build small df
        # use simple list-of-dicts to avoid pandas dependency
        customers = [{"customer_id": "c1", "email": "user@example.com", "last_login_days": 1.0, "num_transactions": 0}]
        feats = train.build_features_from_customers(customers)
        self.assertIsInstance(feats, list)
        self.assertNotIn("email", feats[0])
        self.assertIn("email_hashed", feats[0])


if __name__ == "__main__":
    unittest.main()
