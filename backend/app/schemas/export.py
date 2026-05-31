from pydantic import BaseModel


class ExportResponse(BaseModel):
    data: str
    format: str
    filename: str
