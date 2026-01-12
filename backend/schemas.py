from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class InteractionBase(BaseModel):
    type: str # meeting, call, message, note
    content: str
    date: datetime

class InteractionCreate(InteractionBase):
    pass

class Interaction(InteractionBase):
    id: int
    contact_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class ContactBase(BaseModel):
    first_name: str
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    bio: Optional[str] = None
    avatar: Optional[str] = None
    cadence: Optional[int] = 30
    
    # Extended fields
    company: Optional[str] = None
    job_title: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = None
    birthday: Optional[datetime] = None
    tags: Optional[str] = None
    preferences: Optional[dict] = {}
    uuid: Optional[str] = None

class ContactCreate(ContactBase):
    pass

class AttachmentBase(BaseModel):
    filename: str
    content_type: str

class Attachment(AttachmentBase):
    id: int
    contact_id: int
    file_path: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ContactRelationBase(BaseModel):
    target_id: int
    type: str # e.g. "manager", "spouse"
    notes: Optional[str] = None

class ContactRelationCreate(ContactRelationBase):
    pass

class ContactRelation(ContactRelationBase):
    id: int
    source_id: int
    created_at: datetime
    
    # Nested contacts for display
    source_contact: Optional["Contact"] = None
    target_contact: Optional["Contact"] = None

    class Config:
        from_attributes = True

class Contact(ContactBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime]
    cadence: Optional[int] = 30
    last_contacted_at: Optional[datetime]
    interactions: List[Interaction] = []
    attachments: List[Attachment] = []
    # Relations are fetched separately or could be included
    

    class Config:
        from_attributes = True

class ContactResponse(Contact):
    pass

# Update forward refs
ContactRelation.model_rebuild()

class UserCreate(BaseModel):
    email: EmailStr
    password: str
