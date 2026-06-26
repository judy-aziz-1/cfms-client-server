# ═══════════════════════════════════════════════════
#  models/user.py
#  User table definition
# ═══════════════════════════════════════════════════

from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String,  nullable=False)
    email      = Column(String,  unique=True, index=True, nullable=False)
    password   = Column(String,  nullable=False)   # bcrypt hash
    role       = Column(String,  default="user")   # "user" | "admin"
    is_active  = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships — use back_populates (modern SQLAlchemy 2.0 style)
    files    = relationship("File",        back_populates="owner",   cascade="all, delete-orphan")
    activity = relationship("ActivityLog", back_populates="user")