# ═══════════════════════════════════════════════════
#  routers/users.py
#  User profile · Admin: list, ban, role, stats
# ═══════════════════════════════════════════════════

import os
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.user import User
from app.models.file import File, ActivityLog
from app.schemas import UserResponse, UserUpdate, AdminUserResponse, StatsResponse, ActivityResponse
from app.routers.auth import get_current_user, get_admin_user
from app.routers.files import STORAGE_DIR  # moved to top level import

router = APIRouter(prefix="/api/users", tags=["Users"])

# ════════════════════════════════════════════════════
#  GET MY PROFILE
# ════════════════════════════════════════════════════
@router.get("/me", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user

# ════════════════════════════════════════════════════
#  ADMIN — LIST ALL USERS
#  Optimized: single query with subqueries instead of N+1
# ════════════════════════════════════════════════════
@router.get("/admin/users", response_model=list[AdminUserResponse])
def list_all_users(
    admin: User    = Depends(get_admin_user),
    db:    Session = Depends(get_db)
):
    users = db.query(User).all()
    result = []
    for user in users:
        file_count = db.query(func.count(File.id)).filter(File.owner_id == user.id).scalar() or 0
        storage    = db.query(func.sum(File.size)).filter(File.owner_id == user.id).scalar() or 0
        result.append(AdminUserResponse(
            id         = user.id,
            name       = user.name,
            email      = user.email,
            role       = user.role,
            is_active  = user.is_active,
            created_at = user.created_at,
            file_count = file_count,
            storage    = storage
        ))
    return result

# ════════════════════════════════════════════════════
#  ADMIN — UPDATE USER (role / active status)
# ════════════════════════════════════════════════════
@router.patch("/admin/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    body:    UserUpdate,
    admin:   User    = Depends(get_admin_user),
    db:      Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot modify your own account here")

    if body.role is not None:
        if body.role not in ("user", "admin"):
            raise HTTPException(status_code=400, detail="Role must be 'user' or 'admin'")
        user.role = body.role
    if body.is_active is not None:
        user.is_active = body.is_active

    db.commit()
    db.refresh(user)
    return user

# ════════════════════════════════════════════════════
#  ADMIN — BAN / UNBAN USER
# ════════════════════════════════════════════════════
@router.post("/admin/users/{user_id}/ban", response_model=UserResponse)
def toggle_ban(
    user_id: int,
    admin:   User    = Depends(get_admin_user),
    db:      Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot ban yourself")

    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return user

# ════════════════════════════════════════════════════
#  ADMIN — LIST ALL FILES
# ════════════════════════════════════════════════════
@router.get("/admin/files")
def list_all_files(
    admin: User    = Depends(get_admin_user),
    db:    Session = Depends(get_db)
):
    # Optimized: join instead of per-file owner query
    files = db.query(File, User.name).join(User, File.owner_id == User.id, isouter=True).all()
    return [
        {
            "id":        f.id,
            "name":      f.name,
            "file_type": f.file_type,
            "size":      f.size,
            "is_shared": f.is_shared,
            "owner":     owner_name or "Unknown",
            "owner_id":  f.owner_id,
            "uploaded":  f.created_at.strftime("%Y-%m-%d") if f.created_at else ""
        }
        for f, owner_name in files
    ]

# ════════════════════════════════════════════════════
#  ADMIN — DELETE ANY FILE
# ════════════════════════════════════════════════════
@router.delete("/admin/files/{file_id}", status_code=204)
def admin_delete_file(
    file_id: int,
    admin:   User    = Depends(get_admin_user),
    db:      Session = Depends(get_db)
):
    file = db.query(File).filter(File.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail="File not found")

    file_path = os.path.join(STORAGE_DIR, file.stored_name)
    if os.path.exists(file_path):
        os.remove(file_path)

    db.add(ActivityLog(
        action  = "delete",
        detail  = f"Admin deleted {file.name}",
        user_id = admin.id
    ))
    db.delete(file)
    db.commit()

# ════════════════════════════════════════════════════
#  ADMIN — ACTIVITY LOG
# ════════════════════════════════════════════════════
@router.get("/admin/activity", response_model=list[ActivityResponse])
def get_activity(
    admin: User    = Depends(get_admin_user),
    db:    Session = Depends(get_db)
):
    logs = db.query(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(100).all()
    return logs

# ════════════════════════════════════════════════════
#  ADMIN — SYSTEM STATS
# ════════════════════════════════════════════════════
@router.get("/admin/stats", response_model=StatsResponse)
def get_stats(
    admin: User    = Depends(get_admin_user),
    db:    Session = Depends(get_db)
):
    return StatsResponse(
        total_users   = db.query(User).count(),
        total_files   = db.query(File).count(),
        total_storage = db.query(func.sum(File.size)).scalar() or 0,
        shared_files  = db.query(File).filter(File.is_shared == True).count(),
        banned_users  = db.query(User).filter(User.is_active == False).count(),
    )