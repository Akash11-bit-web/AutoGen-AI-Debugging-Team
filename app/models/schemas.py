from pydantic import BaseModel
from typing import List
from enum import Enum

class Language(str, Enum):
    python = "python"
    java = "java"
    cpp = "cpp"

class DebugRequest(BaseModel):
    code: str
    language: Language

class BugDetail(BaseModel):
    line: int
    description: str
    severity: str  # "error" or "warning"

class DebugResponse(BaseModel):
    language: str
    bugs_found: List[BugDetail]
    root_causes: List[str]
    fixed_code: str
    review_status: str       # "approved" or "rejected"
    review_comments: str