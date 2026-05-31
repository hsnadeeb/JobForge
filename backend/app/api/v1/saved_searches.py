from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.api.v1.auth import get_current_user_id
from app.models.job import SavedSearch

router = APIRouter(prefix="/saved-searches", tags=["saved-searches"])


@router.get("")
def list_searches(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    searches = db.query(SavedSearch).filter(SavedSearch.user_id == user_id).order_by(SavedSearch.created_at.desc()).all()
    return searches


@router.post("")
def create_search(
    body: dict,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    search = SavedSearch(
        user_id=user_id,
        name=body.get("name", "Untitled Search"),
        search_term=body.get("search_term", ""),
        location=body.get("location", ""),
        is_remote=body.get("is_remote", False),
        sites=",".join(body.get("sites", ["linkedin", "indeed", "google"])),
        results_wanted=body.get("results_wanted", 50),
        hours_old=body.get("hours_old", 72),
        frequency_hours=body.get("frequency_hours", 24),
    )
    db.add(search)
    db.commit()
    db.refresh(search)
    return search


@router.delete("/{search_id}")
def delete_search(
    search_id: int,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db),
):
    search = db.query(SavedSearch).filter(SavedSearch.id == search_id, SavedSearch.user_id == user_id).first()
    if not search:
        raise HTTPException(404, "Search not found")
    db.delete(search)
    db.commit()
    return {"ok": True}
