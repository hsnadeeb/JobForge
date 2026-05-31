from sqlalchemy import Column, Integer, String, Text


from app.database import Base


class Credential(Base):
    __tablename__ = "app_credentials"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    site = Column(String(50), nullable=False)
    email = Column(Text, nullable=False)
    password = Column(Text, nullable=False)
