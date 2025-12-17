# tests/test_integration.py
import os
import pytest
from PIL import Image
import io

from src.prediction import DiseasePredictor, DiagnosisResult, CLASS_MAPPING  # adjust import if needed


@pytest.mark.skip(reason="Requires actual model and path to be valid")
def test_end_to_end_prediction():
    # Adjust path to your real model if running this test
    model_path = (
        r"C:\Users\nakka\Documents\puneeth folder\PUNEETH WORK\AI & DS\all in one notes"
        r"\final all in one\internships\infosys\project\experiments\cnn"
        r"\cnn-pytorch-me\models\best_model.pth"
    )
    assert os.path.exists(model_path)

    predictor = DiseasePredictor(model_path=model_path, class_mapping=CLASS_MAPPING)

    img = Image.new("RGB", (256, 256), color="green")
    result = predictor.predict(img)
    assert isinstance(result, DiagnosisResult)
    assert 0.0 <= result.confidence <= 1.0
    assert isinstance(result.disease_name, str)
