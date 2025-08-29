from pydantic import BaseModel, Field
from typing import List
from datetime import datetime


class ReportData(BaseModel):
	created_at: datetime = Field(default_factory=datetime.utcnow)
	equipment_type: str
	serial_number: str
	wh_code: str
	notes: str = ""
	image_paths: List[str] = []
