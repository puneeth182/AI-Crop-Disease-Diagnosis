"""
Upload Handler Module (Refactored)

This module provides file upload handling using validator composition,
following SOLID principles.

SOLID Principles Applied:
- SRP: Focused on coordinating file upload and validation
- DIP: Depends on IFileValidator interface
- OCP: Behavior extensible by adding validators
"""

from dataclasses import dataclass
from typing import BinaryIO
from PIL import Image
import io

from .validators import (
    IFileValidator,
    FileFormatValidator,
    FileSizeValidator,
    ImageIntegrityValidator,
    CompositeValidator
)
from ..errors import UploadError


@dataclass
class UploadedImage:
    """
    Represents a successfully uploaded and validated image.
    
    Attributes:
        filename: Original filename
        format: File format/extension
        size_bytes: File size in bytes
        pil_image: PIL Image object
    """
    filename: str
    format: str
    size_bytes: int
    pil_image: Image.Image


class UploadHandler:
    """
    Handles file upload with validator composition.
    
    This class demonstrates the Dependency Inversion Principle by
    depending on the IFileValidator abstraction rather than concrete
    validator implementations.
    
    SOLID Principles:
    - SRP: Single responsibility - upload coordination
    - DIP: Depends on IFileValidator interface
    - OCP: Validators can be added/changed without modifying this class
    """
    
    def __init__(self, validator: IFileValidator):
        """
        Initialize upload handler with validator.
        
        Args:
            validator: Validator to use for file validation
                      Can be a single validator or a CompositeValidator
        """
        self.validator = validator
    
    def handle_upload(self, file: BinaryIO, filename: str) -> UploadedImage:
        """
        Handle file upload with validation.
        
        Args:
            file: File-like object to upload
            filename: Original filename
            
        Returns:
            UploadedImage: Validated image object
            
        Raises:
            UploadError: If validation fails or image cannot be loaded
        """
        # Read file bytes
        file_bytes = file.read()
        
        # Validate using injected validator (DIP - depends on abstraction)
        self.validator.validate(file_bytes, filename)
        
        # Extract file format
        ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'unknown'
        
        # Load image (already validated by ImageIntegrityValidator)
        try:
            image = Image.open(io.BytesIO(file_bytes)).convert('RGB')
        except Exception as exc:
            raise UploadError("Failed to load image") from exc
        
        return UploadedImage(
            filename=filename,
            format=ext,
            size_bytes=len(file_bytes),
            pil_image=image
        )


def create_default_upload_handler() -> UploadHandler:
    """
    Factory function to create upload handler with default validators.
    
    This demonstrates how to compose validators using the Composite Pattern.
    New validators can be added here without modifying the UploadHandler class.
    
    Returns:
        UploadHandler: Configured upload handler
    """
    # Create individual validators
    validators = [
        FileFormatValidator(supported_formats={'jpeg', 'jpg', 'png'}),
        FileSizeValidator(max_size_mb=5.0),
        ImageIntegrityValidator()
    ]
    
    # Compose validators
    composite_validator = CompositeValidator(validators)
    
    # Create handler with composite validator
    return UploadHandler(composite_validator)


# Backward compatibility function for existing code
def load_and_validate_image(file: BinaryIO, filename: str) -> UploadedImage:
    """
    Load and validate an uploaded image (backward compatible).
    
    This function maintains compatibility with existing code while
    using the new validator-based architecture internally.
    
    Args:
        file: File-like object to upload
        filename: Original filename
        
    Returns:
        UploadedImage: Validated image object
        
    Raises:
        UploadError: If validation fails
    """
    handler = create_default_upload_handler()
    return handler.handle_upload(file, filename)
