from sqlalchemy import Column, Integer, String, Text, ForeignKey , DateTime
from db import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String(100), unique=True)
    password = Column(String(255))
    reset_token_hash = Column(String(64))
    reset_expires = Column(DateTime)


class Reports(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    goal=Column(String(200))
    score=Column(Integer)
    resume_text = Column(Text)
    result = Column(Text)
