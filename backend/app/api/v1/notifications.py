from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.v1.auth import get_current_user_id
from app.schemas.notification import NotificationResponse, UnreadCountResponse
from app.services.notification_service import get_notifications, get_unread_count, mark_as_read, mark_all_read

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("", response_model=list[NotificationResponse])
def list_notifications(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    return get_notifications(db, user_id)


@router.get("/unread-count", response_model=UnreadCountResponse)
def unread_count(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    count = get_unread_count(db, user_id)
    return UnreadCountResponse(count=count)


@router.put("/{notification_id}/read")
def read_notification(
    notification_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    notif = mark_as_read(db, notification_id, user_id)
    if not notif:
        raise HTTPException(404, "Notification not found")
    return {"ok": True}


@router.put("/read-all")
def read_all(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    mark_all_read(db, user_id)
    return {"ok": True}
