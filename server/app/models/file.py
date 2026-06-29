# ═══════════════════════════════════════════════════
#  models/file.py
#  File & ActivityLog table definitions
# ═══════════════════════════════════════════════════

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship, backref
from app.database import Base

class File(Base):
    __tablename__ = "files"

    id          = Column(Integer,  primary_key=True, index=True)
    name        = Column(String,   nullable=False)
    stored_name = Column(String,   nullable=False)
    file_type   = Column(String,   nullable=False)
    size        = Column(Integer,  default=0)
    is_shared   = Column(Boolean,  default=False)
    share_token = Column(String,   nullable=True, unique=True)
    expires_at  = Column(DateTime(timezone=True), nullable=True)
    owner_id    = Column(Integer,  ForeignKey("users.id", ondelete="CASCADE"))
    parent_id   = Column(Integer,  ForeignKey("files.id", ondelete="SET NULL"), nullable=True)  # ← NEW
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    owner    = relationship("User", back_populates="files")
    children = relationship("File", backref=backref("parent", remote_side="File.id"))  # ← NEW

class ActivityLog(Base):
    __tablename__ = "activity_log"

    id         = Column(Integer, primary_key=True, index=True)
    action     = Column(String,  nullable=False)  # upload|download|delete|share|login
    detail     = Column(String,  nullable=False)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="activity")