from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime

class DefectOut(BaseModel):
    id: int
    defect_type: str
    confidence: float
    latitude: float
    longitude: float
    bbox: list
    image_url: Optional[str] = None
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)

class AnalyzeResponse(BaseModel):
    status: str
    detections: int
    saved_defects: List[DefectOut]
