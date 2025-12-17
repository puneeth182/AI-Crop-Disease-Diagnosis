"""
Disease Prediction Module

This module provides disease prediction services for crop leaf images.

SOLID Principles Applied:
- SRP: Single responsibility - disease prediction from images
- OCP: Extensible through model and transform configuration
- DIP: Can be injected into UI layer as a dependency

Note: This module can be further refactored to extract model loading
into a separate ModelLoader class for even better SRP compliance.
"""
from dataclasses import dataclass
from typing import Tuple, Any, Dict
import torch
import torch.nn as nn
import torchvision.transforms as T
from PIL import Image

from .errors import PredictionError, log_error
from .model import CropDiseaseClassifier


@dataclass
class DiagnosisResult:
    disease_name: str
    confidence: float  # in [0,1]


class DiseasePredictor:
    def __init__(self, model_path: str, class_mapping: Dict[int, str]):
        self.model_path = model_path
        self.class_mapping = class_mapping
        self.device = torch.device("cpu")  # Streamlit env: CPU only
        self.model = self._load_model()
        self.transform = self._build_transform()

    def _build_transform(self):
        # Adjust to match training transforms (224x224 as per config)
        return T.Compose(
            [
                T.Resize((224, 224)),
                T.ToTensor(),
                T.Normalize(mean=[0.485, 0.456, 0.406],
                            std=[0.229, 0.224, 0.225]),
            ]
        )

    def _load_model(self) -> nn.Module:
        try:
            # Use the actual CropDiseaseClassifier model
            model = CropDiseaseClassifier(num_classes=len(self.class_mapping))
            state = torch.load(self.model_path, map_location=self.device)
            # Use strict=False to allow partial loading if there are minor mismatches
            model.load_state_dict(state, strict=False)
            model.to(self.device)
            model.eval()
            return model
        except Exception as exc:
            log_error(exc)
            raise PredictionError("Failed to load model.") from exc

    def predict(self, image: Image.Image) -> DiagnosisResult:
        try:
            tensor = self.transform(image).unsqueeze(0).to(self.device)
            with torch.no_grad():
                logits = self.model(tensor)
                probs = torch.softmax(logits, dim=1)[0]
                conf, idx = torch.max(probs, dim=0)
                disease_name = self.class_mapping[int(idx)]
                return DiagnosisResult(disease_name=disease_name, confidence=float(conf))
        except Exception as exc:
            log_error(exc)
            raise PredictionError("Failed to run prediction.") from exc
