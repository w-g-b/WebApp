from pydantic import BaseModel
from typing import Optional, Dict, Any, List


class FetchedPage(BaseModel):
    url: str
    status_code: int
    content_type: Optional[str] = None
    content: Optional[bytes] = None
    headers: Optional[Dict[str, Any]] = None
    encoding: Optional[str] = None
    redirect_chain: List[str] = []

    @property
    def content_size(self) -> int:
        return len(self.content) if self.content else 0

    @property
    def is_too_large(self) -> bool:
        return self.content_size > 10 * 1024 * 1024

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "url": "https://example.com",
                    "status_code": 200,
                    "content_type": "text/html",
                    "encoding": "utf-8",
                }
            ]
        }
    }
