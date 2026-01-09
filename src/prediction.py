"""
Disease Prediction Module (Refactored for SOLID Principles)

This module provides disease prediction services with separated concerns
for model loading and prediction.

SOLID Principles Applied:
- SRP: Separate model loading from prediction
- OCP: Extensible through model and transform configuration
- DIP: Depends on IModelLoader abstraction
- ISP: Implements focused IPredictor interface
- LSP: Proper implementation substitution
"""
from dataclasses import dataclass
from typing import Dict, Any
import torch
import torch.nn as nn
import torchvision.transforms as T
from PIL import Image

from .errors import PredictionError, log_error
from .model import CropDiseaseClassifier
from .prediction_interfaces import IModelLoader, IPredictor


@dataclass
class DiagnosisResult:
    """
    Result of disease prediction.
    
    Attributes:
        disease_name: Name of predicted disease
        confidence: Confidence score in range [0, 1]
    """
    disease_name: str
    confidence: float  # in [0,1]


class TorchModelLoader(IModelLoader):
    """
    PyTorch model loader implementation.
    
    This class is responsible ONLY for loading PyTorch models from disk,
    following the Single Responsibility Principle. It can be easily
    replaced with other implementations (e.g., cloud-based loader).
    
    SOLID Principles:
    - SRP: Single responsibility - model loading only
    - LSP: Properly implements IModelLoader interface
    - OCP: Can be extended with caching, validation, etc.
    """
    
    def __init__(
        self, 
        model_path: str, 
        num_classes: int,
        device: torch.device = None
    ):
        """
        Initialize model loader.
        
        Args:
            model_path: Path to saved model weights
            num_classes: Number of output classes
            device: Device to load model on (defaults to CPU)
        """
        self.model_path = model_path
        self.num_classes = num_classes
        self.device = device or torch.device("cpu")
        self._model = None
    
    def load_model(self) -> nn.Module:
        """
        Load PyTorch model from disk.
        
        Returns:
            nn.Module: Loaded model ready for inference
            
        Raises:
            PredictionError: If model loading fails
        """
        if self._model is not None:
            return self._model
            
        try:
            from torchvision import models
            
            # Create ResNet18 model (matching training architecture)
            model = models.resnet18(weights=None)
            
            # Replace the final fully connected layer
            num_features = model.fc.in_features
            model.fc = nn.Linear(num_features, self.num_classes)
            
            # Load state dict
            state = torch.load(self.model_path, map_location=self.device)
            model.load_state_dict(state)
            
            # Move to device and set to eval mode
            model.to(self.device)
            model.eval()
            
            # Cache loaded model
            self._model = model
            
            return model
            
        except Exception as exc:
            log_error(exc)
            raise PredictionError(f"Failed to load model from {self.model_path}") from exc
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get metadata about the model.
        
        Returns:
            Dict containing model information
        """
        return {
            "model_path": self.model_path,
            "num_classes": self.num_classes,
            "device": str(self.device),
            "model_type": "CropDiseaseClassifier",
            "loaded": self._model is not None
        }


class DiseasePredictor(IPredictor):
    """
    Disease predictor implementation using PyTorch models.
    
    This class is responsible ONLY for making predictions using a loaded model,
    following the Single Responsibility Principle. Model loading is delegated
    to an IModelLoader implementation (Dependency Inversion Principle).
    
    SOLID Principles:
    - SRP: Single responsibility - prediction only
    - DIP: Depends on IModelLoader abstraction
    - LSP: Properly implements IPredictor interface
    - OCP: Extensible through different model loaders and transforms
    """
    
    def __init__(
        self, 
        model_loader: IModelLoader,
        class_mapping: Dict[int, str],
        device: torch.device = None
    ):
        """
        Initialize disease predictor.
        
        Demonstrates Dependency Injection - the model loader is provided
        from outside rather than created internally (DIP).
        
        Args:
            model_loader: Model loader implementation
            class_mapping: Mapping from class indices to disease names
            device: Device for inference (defaults to CPU)
        """
        self.model_loader = model_loader
        self.class_mapping = class_mapping
        self.device = device or torch.device("cpu")
        
        # Load model through injected loader (DIP)
        self.model = self.model_loader.load_model()
        
        # Build image transform pipeline
        self.transform = self._build_transform()
    
    def _build_transform(self) -> T.Compose:
        """
        Build image preprocessing pipeline.
        
        Returns:
            Composed transform for image preprocessing
        """
        # Match training transforms (224x224 as per config)
        return T.Compose([
            T.Resize((224, 224)),
            T.ToTensor(),
            T.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            ),
        ])
    
    def predict(self, image: Image.Image) -> DiagnosisResult:
        """
        Predict disease from crop leaf image.
        
        Args:
            image: PIL Image object to analyze
            
        Returns:
            DiagnosisResult: Prediction with disease name and confidence
            
        Raises:
            PredictionError: If prediction fails
        """
        try:
            # Preprocess image
            tensor = self.transform(image).unsqueeze(0).to(self.device)
            
            # Run inference
            with torch.no_grad():
                logits = self.model(tensor)
                probs = torch.softmax(logits, dim=1)[0]
                conf, idx = torch.max(probs, dim=0)
            
            # Map index to disease name
            disease_name = self.class_mapping[int(idx)]
            
            return DiagnosisResult(
                disease_name=disease_name,
                confidence=float(conf)
            )
            
        except Exception as exc:
            log_error(exc)
            raise PredictionError("Failed to run prediction") from exc
    
    def get_class_mapping(self) -> Dict[int, str]:
        """
        Get the class index to disease name mapping.
        
        Returns:
            Dict mapping class indices to disease names
        """
        return self.class_mapping.copy()


# Factory function for backward compatibility
def create_predictor(
    model_path: str,
    class_mapping: Dict[int, str]
) -> IPredictor:
    """
    Factory function to create a disease predictor.
    
    This demonstrates the Factory Pattern combined with Dependency Injection.
    The predictor is created with all its dependencies properly wired.
    
    Args:
        model_path: Path to model file
        class_mapping: Class index to disease name mapping
        
    Returns:
        IPredictor: Configured disease predictor
    """
    device = torch.device("cpu")
    
    # Create model loader
    model_loader = TorchModelLoader(
        model_path=model_path,
        num_classes=len(class_mapping),
        device=device
    )
    
    # Create predictor with injected loader
    predictor = DiseasePredictor(
        model_loader=model_loader,
        class_mapping=class_mapping,
        device=device
    )
    
    return predictor
