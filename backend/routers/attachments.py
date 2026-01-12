from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
import database, models, schemas, auth
import shutil
import os
import uuid

router = APIRouter(
    prefix="/attachments",
    tags=["attachments"]
)

UPLOAD_DIR = "static/uploads"

@router.post("/{contact_id}", response_model=schemas.Attachment)
async def upload_attachment(contact_id: int, file: UploadFile = File(...), db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Verify contact
    result = await db.execute(select(models.Contact).filter(models.Contact.id == contact_id, models.Contact.user_id == current_user.id))
    contact = result.scalars().first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")

    # Create upload dir if not exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Generate unique filename
    file_ext = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Create DB record
    # Store relative path or full? "static/uploads/..." is good for serving if we mount static at root or /static
    # If we mount as /static, the url would be /static/uploads/...
    # I'll store the relative path from backend root: "static/uploads/..."
    
    db_attachment = models.Attachment(
        contact_id=contact_id,
        filename=file.filename,
        file_path=file_path.replace("\\", "/"), # Normalize for API
        content_type=file.content_type
    )
    db.add(db_attachment)
    await db.commit()
    await db.refresh(db_attachment)
    return db_attachment

@router.delete("/{attachment_id}")
async def delete_attachment(attachment_id: int, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Verify attachment and ownership via contact
    result = await db.execute(select(models.Attachment).join(models.Contact).filter(models.Attachment.id == attachment_id, models.Contact.user_id == current_user.id))
    db_attachment = result.scalars().first()
    
    if not db_attachment:
        raise HTTPException(status_code=404, detail="Attachment not found")
    
    # Delete file from disk
    if os.path.exists(db_attachment.file_path):
        os.remove(db_attachment.file_path)
        
    await db.delete(db_attachment)
    await db.commit()
    return {"ok": True}
