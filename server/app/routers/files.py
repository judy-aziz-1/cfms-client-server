# ═══════════════════════════════════════════════════
#  routers/files.py
#  Upload · Download · List · Delete · Share
# ═══════════════════════════════════════════════════

import os
import uuid
import mimetypes
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse as FastAPIFileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.file import File as FileModel, ActivityLog
from app.models.user import User
from app.schemas import FileResponse, ShareResponse
from app.routers.auth import get_current_user

router = APIRouter(prefix="/api/files", tags=["Files"])

STORAGE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "storage")
os.makedirs(STORAGE_DIR, exist_ok=True)

# Max file size: 50MB
MAX_FILE_SIZE = 50 * 1024 * 1024

# ── Helper: detect file type ──────────────────────────
def detect_type(filename: str) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    type_map = {
        "pdf":  "pdf",
        "png":  "image", "jpg": "image", "jpeg": "image",
        "gif":  "image", "svg": "image", "webp": "image",
        "zip":  "zip",   "rar": "zip",   "7z":   "zip",
        "doc":  "doc",   "docx": "doc",  "txt":  "doc",  "md": "doc",
        "js":   "code",  "py":  "code",  "json": "code",
        "ts":   "code",  "css": "code",  "html": "code", "sql": "code",
        "ppt":  "ppt",   "pptx": "ppt",
        "xls":  "sheet", "xlsx": "sheet",
        "mp4":  "video", "avi": "video", "mov":  "video",
        "mp3":  "audio", "wav": "audio",
    }
    return type_map.get(ext, "other")

# ════════════════════════════════════════════════════
#  LIST USER FILES
# ════════════════════════════════════════════════════
@router.get("/", response_model=list[FileResponse])
def list_files(
    current_user: User    = Depends(get_current_user),
    db:           Session = Depends(get_db)
):
    return db.query(FileModel).filter(FileModel.owner_id == current_user.id).all()

# ════════════════════════════════════════════════════
#  UPLOAD FILES
# ════════════════════════════════════════════════════
@router.post("/upload", response_model=list[FileResponse], status_code=201)
async def upload_files(
    files:        list[UploadFile] = File(...),
    current_user: User             = Depends(get_current_user),
    db:           Session          = Depends(get_db)
):
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")

    uploaded = []
    for file in files:
        content = await file.read()

        # Validate file size
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"{file.filename} exceeds the 50MB limit"
            )

        # Sanitize filename — remove any path components
        safe_name   = os.path.basename(file.filename or "upload")
        stored_name = f"{uuid.uuid4()}_{safe_name}"
        file_path   = os.path.join(STORAGE_DIR, stored_name)

        with open(file_path, "wb") as f:
            f.write(content)

        db_file = FileModel(
            name        = safe_name,
            stored_name = stored_name,
            file_type   = detect_type(safe_name),
            size        = len(content),
            owner_id    = current_user.id,
        )
        db.add(db_file)
        db.flush()

        db.add(ActivityLog(
            action  = "upload",
            detail  = f"Uploaded {safe_name}",
            user_id = current_user.id
        ))
        uploaded.append(db_file)

    db.commit()
    for f in uploaded:
        db.refresh(f)
    return uploaded

# ════════════════════════════════════════════════════
#  DOWNLOAD FILE
# ════════════════════════════════════════════════════
@router.get("/{file_id}/download")
def download_file(
    file_id:      int,
    current_user: User    = Depends(get_current_user),
    db:           Session = Depends(get_db)
):
    file = db.query(FileModel).filter(FileModel.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    if file.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")

    file_path = os.path.join(STORAGE_DIR, file.stored_name)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File missing from storage")

    db.add(ActivityLog(
        action  = "download",
        detail  = f"Downloaded {file.name}",
        user_id = current_user.id
    ))
    db.commit()

    return FastAPIFileResponse(
        path       = file_path,
        filename   = file.name,
        media_type = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
    )

# ════════════════════════════════════════════════════
#  RENAME FILE
# ════════════════════════════════════════════════════
@router.patch("/{file_id}", response_model=FileResponse)
def rename_file(
    file_id:      int,
    body:         dict,
    current_user: User    = Depends(get_current_user),
    db:           Session = Depends(get_db)
):
    file = db.query(FileModel).filter(FileModel.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    if file.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    new_name = body.get("name", "").strip()
    if not new_name:
        raise HTTPException(status_code=400, detail="Name cannot be empty")

    file.name = new_name
    db.add(ActivityLog(
        action  = "rename",
        detail  = f"Renamed file to {new_name}",
        user_id = current_user.id
    ))
    db.commit()
    db.refresh(file)
    return file

# ════════════════════════════════════════════════════
#  DELETE FILE
# ════════════════════════════════════════════════════
@router.delete("/{file_id}", status_code=204)
def delete_file(
    file_id:      int,
    current_user: User    = Depends(get_current_user),
    db:           Session = Depends(get_db)
):
    file = db.query(FileModel).filter(FileModel.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    if file.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")

    file_path = os.path.join(STORAGE_DIR, file.stored_name)
    if os.path.exists(file_path):
        os.remove(file_path)

    db.add(ActivityLog(
        action  = "delete",
        detail  = f"Deleted {file.name}",
        user_id = current_user.id
    ))
    db.delete(file)
    db.commit()

# ════════════════════════════════════════════════════
#  SHARE FILE
# ════════════════════════════════════════════════════
@router.post("/{file_id}/share", response_model=ShareResponse)
def share_file(
    file_id:      int,
    current_user: User    = Depends(get_current_user),
    db:           Session = Depends(get_db)
):
    file = db.query(FileModel).filter(FileModel.id == file_id).first()
    if not file:
        raise HTTPException(status_code=404, detail="File not found")
    if file.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not file.share_token:
        file.share_token = str(uuid.uuid4())

    file.is_shared = True

    db.add(ActivityLog(
        action  = "share",
        detail  = f"Shared {file.name}",
        user_id = current_user.id
    ))
    db.commit()

    return {"share_link": f"http://localhost:8000/api/files/shared/{file.share_token}"}

# ════════════════════════════════════════════════════
#  ACCESS SHARED FILE (no auth required)
# ════════════════════════════════════════════════════
@router.get("/shared/{token}")
def get_shared_file(token: str, db: Session = Depends(get_db)):
    file = db.query(FileModel).filter(FileModel.share_token == token).first()
    if not file or not file.is_shared:
        raise HTTPException(status_code=404, detail="Shared file not found")

    file_path = os.path.join(STORAGE_DIR, file.stored_name)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File missing from storage")

    return FastAPIFileResponse(
        path       = file_path,
        filename   = file.name,
        media_type = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
    )