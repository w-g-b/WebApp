from pydantic import BaseModel
from typing import Optional
from enum import Enum


class ResourceType(str, Enum):
    IMAGE = "image"
    STYLESHEET = "stylesheet"
    SCRIPT = "script"
    FONT = "font"
    OTHER = "other"


class ResourceReference(BaseModel):
    original_url: str
    rewritten_url: str
    resource_type: ResourceType
    base_url: str

    @property
    def is_data_url(self) -> bool:
        return self.original_url.startswith("data:")

    @property
    def is_anchor_link(self) -> bool:
        return "#" in self.original_url

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "original_url": "https://example.com/image.png",
                    "rewritten_url": "/proxy/https://example.com/image.png",
                    "resource_type": "image",
                    "base_url": "https://example.com",
                }
            ]
        }
    }
