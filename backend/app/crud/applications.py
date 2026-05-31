from sqlalchemy.orm import Session

from app.models.job import Application


def get_application(db: Session, job_id: int) -> Application | None:
    return db.query(Application).filter(Application.job_id == job_id).first()


def create_application(db: Session, job_id: int) -> Application:
    app = Application(job_id=job_id)
    db.add(app)
    db.commit()
    db.refresh(app)
    return app


def update_application_status(db: Session, job_id: int, status: str) -> Application | None:
    app = get_application(db, job_id)
    if not app:
        app = create_application(db, job_id)
    app.status = status
    db.commit()
    db.refresh(app)
    return app


def get_applications(db: Session) -> list[Application]:
    return db.query(Application).order_by(Application.updated_at.desc()).all()


def update_application(
    db: Session,
    job_id: int,
    tailored_resume_path: str = "",
    cover_letter: str = "",
) -> Application | None:
    app = get_application(db, job_id)
    if not app:
        app = create_application(db, job_id)
    if tailored_resume_path:
        app.tailored_resume_path = tailored_resume_path
    if cover_letter:
        app.cover_letter = cover_letter
    db.commit()
    db.refresh(app)
    return app
