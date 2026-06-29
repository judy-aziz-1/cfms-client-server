# ═══════════════════════════════════════════════════
#  schemas/__init__.py — Pydantic schemas
# ═══════════════════════════════════════════════════

from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from typing import Optional

# ════════════════════════════════════════════════════
#  AUTH SCHEMAS
# ════════════════════════════════════════════════════

class RegisterRequest(BaseModel):
    name:     str = Field(..., min_length=1,  max_length=100)
    email:    EmailStr
    password: str = Field(..., min_length=8,  max_length=128)

    @field_validator('name')
    @classmethod
    def name_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip()

class LoginRequest(BaseModel):
    email:    EmailStr
    password: str = Field(..., min_length=1, max_length=128)

class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    user:         "UserResponse"

# ════════════════════════════════════════════════════
#  USER SCHEMAS
# ════════════════════════════════════════════════════

class UserResponse(BaseModel):
    id:         int
    name:       str
    email:      str
    role:       str
    is_active:  bool
    created_at: datetime

    class Config:
        from_attributes = True

class UserUpdate(BaseModel):
    role:      Optional[str]  = None
    is_active: Optional[bool] = None

# ════════════════════════════════════════════════════
#  FILE SCHEMAS
# ════════════════════════════════════════════════════

class FileResponse(BaseModel):
    id:         int
    name:       str
    file_type:  str
    size:       int
    is_shared:  bool
    owner_id:   int
    parent_id:  Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

class ShareRequest(BaseModel):
    days: Optional[int] = Field(default=7, ge=1, le=365)

class ShareResponse(BaseModel):
    share_link: str
    expires_at: Optional[datetime] = None

class CreateFolderRequest(BaseModel):
    name:      str = Field(..., min_length=1, max_length=100)
    parent_id: Optional[int] = None

    @field_validator('name')
    @classmethod
    def name_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Folder name cannot be empty')
        return v.strip()

class RenameRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)

    @field_validator('name')
    @classmethod
    def name_not_empty(cls, v):
        if not v.strip():
            raise ValueError('File name cannot be empty')
        return v.strip()

# ════════════════════════════════════════════════════
#  ACTIVITY SCHEMAS
# ════════════════════════════════════════════════════

class ActivityResponse(BaseModel):
    id:         int
    action:     str
    detail:     str
    user_id:    Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True

# ════════════════════════════════════════════════════
#  ADMIN SCHEMAS
# ════════════════════════════════════════════════════

class AdminUserResponse(BaseModel):
    id:         int
    name:       str
    email:      str
    role:       str
    is_active:  bool
    created_at: datetime
    file_count: int = 0
    storage:    int = 0

    class Config:
        from_attributes = True

class StatsResponse(BaseModel):
    total_users:   int
    total_files:   int
    total_storage: int
    shared_files:  int
    banned_users:  int

# Forward reference update
TokenResponse.model_rebuild()

class ProfileUpdateRequest(BaseModel):
    name:     Optional[str] = Field(default=None, min_length=1, max_length=100)
    password: Optional[str] = Field(default=None, min_length=8, max_length=128)

    @field_validator('name')
    @classmethod
    def name_not_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip() if v else v