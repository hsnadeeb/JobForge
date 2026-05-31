from sqlalchemy.orm import Session

from app.models.user import UserProfile


def get_profile(db: Session) -> UserProfile | None:
    return db.query(UserProfile).order_by(UserProfile.id.desc()).first()


def create_profile(db: Session, data: dict) -> UserProfile:
    profile = UserProfile(**data)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


def update_profile(db: Session, profile_id: int, data: dict) -> UserProfile | None:
    profile = db.query(UserProfile).filter(UserProfile.id == profile_id).first()
    if not profile:
        return None
    for key, value in data.items():
        setattr(profile, key, value)
    db.commit()
    db.refresh(profile)
    return profile
