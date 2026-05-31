from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean


from app.database import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=False)
    type = Column(String(50), default="info")
    title = Column(String(255), default="")
    message = Column(Text, default="")
    link = Column(String(500), default="")
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
