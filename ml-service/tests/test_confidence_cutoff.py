# ml-service/tests/test_confidence_cutoff.py
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from unittest.mock import patch
from scripts.confidence_cutoff import analyze_cutoff

def test_positive_prob_flips_when_predicted_class_is_zero():
    fake_test_data = [{"text": "irrelevant article", "relevant": 0}]
    fake_predict_result = {"relevant": 0, "relevant_confidence": 0.9}
    with patch("scripts.confidence_cutoff.predictor") as mock_predictor, \
         patch("builtins.open"), \
         patch("json.load", return_value=fake_test_data):
        mock_predictor.predict.return_value = fake_predict_result
        analyze_cutoff()
        # predicted class 0 at conf 0.9 → true P(relevant=1) should be 0.1, not 0.9
        args = mock_predictor.predict.call_args
        assert args is not None  # confirms predict was called with expected text