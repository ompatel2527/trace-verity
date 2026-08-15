from pydantic import BaseModel


class ProgressEvent(BaseModel):
    step: str
    status: str
    message: str
