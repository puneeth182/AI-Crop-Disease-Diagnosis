"""
Prediction Interfaces Module

This module defines abstract interfaces for ML model loading and prediction,
following SOLID principles.

SOLID Principles Applied:
- ISP: Interface Segregation - separate focused interfaces
- DIP: Dependency Inversion - abstractions for high-level modules
- SRP: Single Responsibility - each interface has one clear purpose
- OCP: Open/Closed - extensible through new implementations
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
from PIL import Image
import torch.nn as nn


class IModelLoader(ABC):
    """
    Interface for loading machine learning models.
    
    This interface separates the concern of model loading from prediction,
    following the Single Responsibility Principle. Different model loading
    strategies can be implemented (e.g., from file, from cloud, lazy loading).
    
    SOLID Principles:
    - SRP: Single responsibility - model loading only
    - ISP: Focused interface with minimal methods
    - OCP: Extensible with new loader implementations
    - DIP: Abstraction for model loading dependency
    """
    
    @abstractmethod
    def load_model(self) -> nn.Module:
        """
        Load and return a PyTorch model.
        
        Returns:
            nn.Module: Loaded PyTorch model ready for inference
            
        Raises:
            ModelLoadError: If model cannot be loaded
        """
        pass
    
    @abstractmethod
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get metadata about the loaded model.
        
        Returns:
            Dict containing model information (e.g., path, num_classes, device)
        """
        pass


class IPredictor(ABC):
    """
    Interface for making disease predictions from images.
    
    This interface defines the contract for prediction services, allowing
    different prediction implementations to be used interchangeably.
    
    SOLID Principles:
    - SRP: Single responsibility - prediction only
    - ISP: Minimal, focused interface
    - LSP: Implementations must be substitutable
    - DIP: Abstraction for prediction dependency
    """
    
    @abstractmethod
    def predict(self, image: Image.Image) -> 'DiagnosisResult':
        """
        Predict disease from crop leaf image.
        
        Args:
            image: PIL Image object to analyze
            
        Returns:
            DiagnosisResult: Prediction result with disease name and confidence
            
        Raises:
            PredictionError: If prediction fails
        """
        pass
    
    @abstractmethod
    def get_class_mapping(self) -> Dict[int, str]:
        """
        Get the class index to disease name mapping.
        
        Returns:
            Dict mapping class indices to disease names
        """
        pass


# Example implementations demonstrating OCP:
# 
# class CloudModelLoader(IModelLoader):
#     """Load models from cloud storage (e.g., S3, GCS)"""
#     pass
#
# class EnsemblePredictor(IPredictor):
#     """Combine predictions from multiple models"""
#     pass
#
# class RemotePredictor(IPredictor):
#     """Make predictions via remote API"""
#     pass
