"""
Upload Module - Backward Compatibility Layer

This module maintains backward compatibility with existing code
while delegating to the new SOLID-compliant upload module.

SOLID Principles Applied:
- All actual logic moved to upload.upload_handler module
- This file simply re-exports for backward compatibility
"""

# Re-export from new structured module for backward compatibility
from .upload.upload_handler import (
    UploadedImage,
    load_and_validate_image
)

# Legacy constants (kept for compatibility)
SUPPORTED_FORMATS = {"jpeg", "jpg", "png"}
MAX_FILE_SIZE_MB = 5

__all__ = [
    'UploadedImage',
    'load_and_validate_image',
    'SUPPORTED_FORMATS',
    'MAX_FILE_SIZE_MB'
]
