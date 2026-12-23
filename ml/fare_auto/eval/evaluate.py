"""Team Standard: EvaluationDriver computes correctness and groundedness for QA examples.
"""
import json
import os
from typing import Dict, Any

from ..qa.assistant import QAAssistant, MockLLMClient
from ..similarity import EmbeddingIndex
from ..utils.pii import mask_pii


class EvaluationDriver:
    def __init__(self, index: EmbeddingIndex, llm_client: MockLLMClient):
        self.index = index
        self.llm = llm_client
        self.assistant = QAAssistant(index, llm_client)

    def run(self, qa_dataset_path: str, output_dir: str) -> Dict[str, Any]:
        os.makedirs(output_dir, exist_ok=True)
        with open(qa_dataset_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        examples = data.get("examples", [])
        records = []
        correct = 0
        grounded_count = 0
        for ex in examples:
            q = ex["question"]
            expected = ex.get("answer")
            result = self.assistant.answer(q)
            pred = result.get("answer", "")
            is_correct = str(pred).strip().lower() == str(expected).strip().lower()
            if is_correct:
                correct += 1
            if result.get("groundedness", 0.0) > 0:
                grounded_count += 1
            rec = {"question": q, "expected": expected, "pred": pred, "groundedness": result.get("groundedness", 0.0), "evidence": result.get("evidence", [])}
            rec = mask_pii(rec)
            records.append(rec)
        metrics = {"accuracy": correct / max(1, len(examples)), "grounded_fraction": grounded_count / max(1, len(examples)), "n_examples": len(examples)}
        out = {"metrics": metrics, "records": records}
        out_path = os.path.join(output_dir, "evaluation.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)
        return out
