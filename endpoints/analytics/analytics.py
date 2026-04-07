from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from core.database import get_db
from core.dependencies import RoleChecker
from services.analytics import AnalyticsService

analytics_module = APIRouter(prefix="/analytics", tags=["Analytics"], dependencies=[Depends(RoleChecker(["admin"]))])

@analytics_module.get("/messages-per-room")
def messages_per_room(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    export: bool = False,
    db: Session = Depends(get_db)
):
    result = AnalyticsService.get_messages_per_room(db, start_date, end_date, export)
    if export:
        return Response(
            content=result,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=messages_per_room.csv"}
        )
    return result

@analytics_module.get("/user-activity")
def user_activity(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    export: bool = False,
    db: Session = Depends(get_db)
):
    result = AnalyticsService.get_user_activity(db, start_date, end_date, export)
    if export:
        return Response(
            content=result,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=user_activity.csv"}
        )
    return result
