from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ExportRead(BaseModel):
    id: str
    research_run_id: str
    export_type: str
    status: str
    file_path: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
