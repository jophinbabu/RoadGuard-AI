from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from starlette.requests import Request
import json
from backend.database import get_db
from backend.models import Defect
from backend.schemas import AnalyzeResponse, DefectOut
from backend.config import settings
from backend.services.detection import run_inference

router = APIRouter(prefix="/api/v1", tags=["defects"])

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_image(
    request: Request,
    image: UploadFile = File(...),
    gps_data: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    try:
        gps = json.loads(gps_data)
        latitude = float(gps["latitude"])
        longitude = float(gps["longitude"])
    except (ValueError, KeyError, json.JSONDecodeError):
        raise HTTPException(status_code=400, detail="Invalid GPS data format. Expected JSON string with latitude and longitude.")

    image_bytes = await image.read()
    model = request.app.state.yolo_model
    
    detections = run_inference(model, image_bytes, settings.CONFIDENCE_THRESHOLD)
    
    saved_defects = []
    for det in detections:
        defect = Defect(
            defect_type=det["defect_type"],
            confidence=det["confidence"],
            latitude=latitude,
            longitude=longitude,
            location=f"SRID=4326;POINT({longitude} {latitude})",
            bbox=det["bbox"]
        )
        db.add(defect)
        await db.flush()
        await db.refresh(defect)
        saved_defects.append(defect)
        
    await db.commit()
    
    return AnalyzeResponse(
        status="success",
        detections=len(saved_defects),
        saved_defects=saved_defects
    )

@router.get("/defects")
async def get_defects(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Defect))
    defects = result.scalars().all()
    
    features = []
    for defect in defects:
        features.append({
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [defect.longitude, defect.latitude]
            },
            "properties": {
                "id": defect.id,
                "defect_type": defect.defect_type,
                "confidence": defect.confidence,
                "bbox": defect.bbox,
                "timestamp": defect.timestamp.isoformat() if defect.timestamp else None,
                "image_url": defect.image_url
            }
        })
        
    return {
        "type": "FeatureCollection",
        "features": features
    }
