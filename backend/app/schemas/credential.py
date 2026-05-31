from pydantic import BaseModel


class CredentialSaveRequest(BaseModel):
    site: str
    email: str
    password: str


class AutoApplyRequest(BaseModel):
    job_id: int
    site: str = "linkedin"


class AutoApplyResponse(BaseModel):
    success: bool
    message: str
    screenshot: str | None = None
