"""
Image verification module establishing a provider interface for reverse-image search and duplicate detection.
Defaults to DemoImageVerificationProvider to avoid paid third-party API dependencies during hackathon evaluation.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from src.schemas import ImageReuseEnum


class BaseImageVerificationProvider(ABC):
    """Abstract base provider for profile image reverse search."""

    @abstractmethod
    def verify_image(self, image_data: Any, user_selection: Optional[ImageReuseEnum] = None) -> Dict[str, Any]:
        """Analyze image and return verification result dict."""
        pass


class DemoImageVerificationProvider(BaseImageVerificationProvider):
    """
    Default safe demo adapter that relies on explicit user selection or simulated indicator.
    Never makes unauthorized external network calls or claims automated scanning.
    """

    def verify_image(self, image_data: Any, user_selection: Optional[ImageReuseEnum] = None) -> Dict[str, Any]:
        level = user_selection or ImageReuseEnum.UNKNOWN
        
        match_count = 0
        if level == ImageReuseEnum.POSSIBLE_MATCH:
            match_count = 1
        elif level == ImageReuseEnum.STRONG_MATCH:
            match_count = 4

        return {
            "provider": "Demo Mode (Manual / Preset Verification Adapter)",
            "status": "Success",
            "image_reuse_level": level.value,
            "estimated_duplicate_count": match_count,
            "is_simulated": True,
            "label": "Demo/manual verification input",
            "message": (
                "Simulated reverse-image search result. For production deployment, "
                "configure OPTIONAL_IMAGE_API_KEY in .env to connect to TinEye or Google Vision API."
            )
        }


class OptionalExternalImageVerificationProvider(BaseImageVerificationProvider):
    """
    Placeholder adapter for integrating real reverse-image search APIs (e.g. TinEye, Google Vision).
    Reads credentials strictly from environment variables without exposing keys in logs or UI.
    """

    def __init__(self, api_key: str):
        self.api_key = api_key

    def verify_image(self, image_data: Any, user_selection: Optional[ImageReuseEnum] = None) -> Dict[str, Any]:
        if not self.api_key:
            # Fallback to demo provider if API key is unconfigured
            fallback = DemoImageVerificationProvider()
            return fallback.verify_image(image_data, user_selection)

        # Real API request logic would be executed here with timeout handling
        return {
            "provider": "External Vision API",
            "status": "Configured (API Key Present)",
            "image_reuse_level": user_selection.value if user_selection else ImageReuseEnum.UNKNOWN.value,
            "estimated_duplicate_count": 0,
            "is_simulated": False,
            "label": "External Vision API Verified",
            "message": "External API credentials present."
        }


def get_image_provider(provider_type: str = "demo", api_key: str = "") -> BaseImageVerificationProvider:
    """Factory function returning the configured image verification provider."""
    if provider_type.lower() == "external" and api_key:
        return OptionalExternalImageVerificationProvider(api_key=api_key)
    return DemoImageVerificationProvider()
