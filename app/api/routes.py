
from fastapi import APIRouter, HTTPException, Query

from app.core.config import settings
from app.events.event_reader import EventReader


router = APIRouter()


@router.get("/health", tags=["System"])
def health_check():
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version
    }


@router.get("/system/status", tags=["System"])
def system_status():
    return {
        "service": settings.app_name,
        "status": "operational",
        "version": settings.app_version,
        "components": {
            "video_stream": "available",
            "object_detection": "available",
            "object_tracking": "available",
            "zone_detection": "available"
        }
    }



@router.get("/events", tags=["Security Events"])
def get_events(
    limit: int = Query(default=100, ge=1, le=1000),
    skip: int = Query(default=0, ge=0),
    event_type: str | None = Query(default=None),
    track_id: int | None = Query(default=None, ge=1)
):
    reader = EventReader()

    try:
        result = reader.get_events_page(
            limit=limit,
            skip=skip,
            event_type=event_type,
            track_id=track_id
        )
    except ValueError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    return {
        "total": result["total"],
        "skip": skip,
        "limit": limit,
        "events": result["events"]
    }
