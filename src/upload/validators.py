"""
File Validation Module

This module provides file validation interfaces and implementations
following the Interface Segregation Principle (ISP) and Open/Closed Principle (OCP).

SOLID Principles Applied:
- SRP: Each validator has a single validation concern
- OCP: New validators can be added without modifying existing code
- ISP: Focused interfaces - clients only depend on validators they need
- LSP: All validators properly implement the IFileValidator interface
"""

from abc import ABC, abstractmethod
from typing import BinaryIO
from PIL import Image
import io

from ..errors import UploadError, log_error


class IFileValidator(ABC):
    """
    Interface for file validation operations.
    
    This interface defines the contract for file validators,
    allowing different validation strategies to be composed together.
    
    SOLID Principles:
    - ISP: Focused interface with single validation method
    - OCP: New validators can be added without modification
    - DIP: Abstraction that upload handlers depend on
    """
    
    @abstractmethod
    def validate(self, file_bytes: bytes, filename: str) -> None:
        """
        Validate a file.
        
        Args:
            file_bytes: File content as bytes
            filename: Original filename
            
        Raises:
            UploadError: If validation fails
        """
        pass


class FileFormatValidator(IFileValidator):
    """
    Validates file format based on extension.
    
    This validator checks if the file extension is in the list
    of supported formats.
    
    SOLID Principles:
    - SRP: Single responsibility - format validation
    - LSP: Properly implements IFileValidator
    - OCP: Supported formats configurable via constructor
    """
    
    def __init__(self, supported_formats: set = None):
        """
        Initialize format validator.
        
        Args:
            supported_formats: Set of supported file extensions (lowercase)
                             Defaults to {'jpeg', 'jpg', 'png'}
        """
        self.supported_formats = supported_formats or {'jpeg', 'jpg', 'png'}
    
    def validate(self, file_bytes: bytes, filename: str) -> None:
        """
        Validate file format based on extension.
        
        Args:
            file_bytes: File content as bytes (unused for format check)
            filename: Original filename
            
        Raises:
            UploadError: If file format is not supported
        """
        if '.' not in filename:
            raise UploadError("File has no extension")
        
        ext = filename.rsplit('.', 1)[1].lower()
        if ext not in self.supported_formats:
            raise UploadError(
                f"Unsupported file format: {ext}. "
                f"Supported formats: {', '.join(self.supported_formats)}"
            )


class FileSizeValidator(IFileValidator):
    """
    Validates file size against a maximum limit.
    
    This validator ensures that uploaded files don't exceed
    a specified size limit.
    
    SOLID Principles:
    - SRP: Single responsibility - size validation
    - LSP: Properly implements IFileValidator
    - OCP: Maximum size configurable via constructor
    """
    
    def __init__(self, max_size_mb: float = 5.0):
        """
        Initialize size validator.
        
        Args:
            max_size_mb: Maximum allowed file size in megabytes
                        Defaults to 5 MB
        """
        self.max_size_mb = max_size_mb
        self.max_size_bytes = int(max_size_mb * 1024 * 1024)
    
    def validate(self, file_bytes: bytes, filename: str) -> None:
        """
        Validate file size.
        
        Args:
            file_bytes: File content as bytes
            filename: Original filename (unused for size check)
            
        Raises:
            UploadError: If file size exceeds limit
        """
        size_bytes = len(file_bytes)
        if size_bytes > self.max_size_bytes:
            size_mb = size_bytes / (1024 * 1024)
            raise UploadError(
                f"File size ({size_mb:.2f} MB) exceeds maximum limit "
                f"of {self.max_size_mb} MB"
            )


class ImageIntegrityValidator(IFileValidator):
    """
    Validates image file integrity.
    
    This validator ensures that the file is a valid image that
    can be opened and processed by PIL.
    
    SOLID Principles:
    - SRP: Single responsibility - image integrity validation
    - LSP: Properly implements IFileValidator
    """
    
    def validate(self, file_bytes: bytes, filename: str) -> None:
        """
        Validate image file integrity.
        
        Args:
            file_bytes: File content as bytes
            filename: Original filename
            
        Raises:
            UploadError: If file is not a valid image
        """
        try:
            # Try to open and verify the image
            image = Image.open(io.BytesIO(file_bytes))
            image.verify()
            
            # Re-open because verify() closes the file
            image = Image.open(io.BytesIO(file_bytes))
            
            # Try to load the image data to ensure it's valid
            image.load()
            
        except Exception as exc:
            log_error(exc)
            raise UploadError(
                "Invalid or corrupted image file. "
                "Please upload a valid JPEG or PNG image."
            ) from exc


class CompositeValidator(IFileValidator):
    """
    Composite validator that chains multiple validators.
    
    This class implements the Composite Design Pattern, allowing
    multiple validators to be combined and executed in sequence.
    
    SOLID Principles:
    - SRP: Single responsibility - coordinating multiple validators
    - OCP: New validators can be added to the chain without modification
    - LSP: Properly implements IFileValidator
    """
    
    def __init__(self, validators: list[IFileValidator]):
        """
        Initialize composite validator.
        
        Args:
            validators: List of validators to execute in sequence
        """
        self.validators = validators
    
    def validate(self, file_bytes: bytes, filename: str) -> None:
        """
        Execute all validators in sequence.
        
        Args:
            file_bytes: File content as bytes
            filename: Original filename
            
        Raises:
            UploadError: If any validator fails
        """
        for validator in self.validators:
            validator.validate(file_bytes, filename)
    
    def add_validator(self, validator: IFileValidator) -> None:
        """
        Add a new validator to the chain.
        
        This demonstrates OCP - behavior can be extended without
        modifying existing code.
        
        Args:
            validator: Validator to add to the chain
        """
        self.validators.append(validator)


# Example of OCP: Adding a new validator doesn't require modifying existing code
#
# class ImageDimensionValidator(IFileValidator):
#     """Validates image dimensions are within acceptable range."""
#     
#     def __init__(self, min_width: int = 100, min_height: int = 100):
#         self.min_width = min_width
#         self.min_height = min_height
#     
#     def validate(self, file_bytes: bytes, filename: str) -> None:
#         image = Image.open(io.BytesIO(file_bytes))
#         width, height = image.size
#         if width < self.min_width or height < self.min_height:
#             raise UploadError(f"Image too small: {width}x{height}")
#
# # Now you can add it to the composite without changing other code:
# validators = [
#     FileFormatValidator(),
#     FileSizeValidator(),
#     ImageIntegrityValidator(),
#     ImageDimensionValidator()  # New validator added!
# ]
