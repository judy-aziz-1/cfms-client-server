# ═══════════════════════════════════════════════════
#  models/file.py
#  File & ActivityLog table definitions
# ═══════════════════════════════════════════════════

from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class File(Base):
    __tablename__ = "files"

    id          = Column(Integer,  primary_key=True, index=True)
    name        = Column(String,   nullable=False)
    stored_name = Column(String,   nullable=False)   # actual filename on disk
    file_type   = Column(String,   nullable=False)   # pdf, image, doc, etc.
    size        = Column(Integer,  default=0)        # bytes — Integer works fine in SQLite
    is_shared   = Column(Boolean,  default=False)
    share_token = Column(String,   nullable=True, unique=True)  # added unique constraint
    owner_id    = Column(Integer,  ForeignKey("users.id", ondelete="CASCADE"))
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="files")


class ActivityLog(Base):
    __tablename__ = "activity_log"

    id         = Column(Integer, primary_key=True, index=True)
    action     = Column(String,  nullable=False)  # upload|download|delete|share|login
    detail     = Column(String,  nullable=False)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="activity")