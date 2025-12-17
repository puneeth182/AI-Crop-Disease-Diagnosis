# src/errors.py
from dataclasses import dataclass
from typing import Optional
import logging
import sys


# ----- Logging Setup -----
def setup_logging():
    logger = logging.getLogger("crop_disease_app")
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "[%(asctime)s] [%(levelname)s] %(name)s - %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger


LOGGER = setup_logging()


# ----- Custom Exceptions -----
class AppError(Exception):
    """Base exception for application errors."""


class AuthError(AppError):
    """Authentication related errors."""


class UploadError(AppError):
    """File upload related errors."""


class PredictionError(AppError):
    """Model prediction related errors."""


@dataclass
class UserFriendlyError:
    title: str
    message: str
    suggestion: Optional[str] = None


# ----- Error Message Mapping -----
def map_error_to_user_message(exc: Exception) -> UserFriendlyError:
    if isinstance(exc, AuthError):
        return UserFriendlyError(
            title="Authentication Error",
            message="We could not verify your credentials.",
            suggestion="Please check your username and password and try again.",
        )
    if isinstance(exc, UploadError):
        return UserFriendlyError(
            title="Upload Error",
            message="There was a problem with the uploaded file.",
            suggestion="Please upload a valid leaf image file (JPEG or PNG).",
        )
    if isinstance(exc, PredictionError):
        return UserFriendlyError(
            title="Prediction Error",
            message="We were unable to analyze the image.",
            suggestion="Please try re-uploading the image or contact support.",
        )

    # Fallback
    return UserFriendlyError(
        title="Unexpected Error",
        message="An unexpected error occurred.",
        suggestion="Please try again. If the problem persists, contact support.",
    )


def log_error(exc: Exception):
    LOGGER.exception("Error occurred: %s", exc)
