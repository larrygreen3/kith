from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import or_
from typing import List, Optional
import database, models, schemas, auth

router = APIRouter(
    prefix="/contacts",
    tags=["contacts"]
)

@router.get("/", response_model=List[schemas.Contact])
async def read_contacts(skip: int = 0, limit: int = 100, q: Optional[str] = None, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    print("DEBUG: read_contacts HIT")
    query = select(models.Contact).filter(models.Contact.user_id == current_user.id)
    
    if q:
        search = f"%{q}%"
        query = query.filter(
            or_(
                models.Contact.first_name.ilike(search),
                models.Contact.last_name.ilike(search),
                models.Contact.email.ilike(search),
                models.Contact.company.ilike(search)
            )
        )
    
    result = await db.execute(query.offset(skip).limit(limit).options(selectinload(models.Contact.interactions), selectinload(models.Contact.attachments)))
    contacts = result.scalars().all()
    return contacts

@router.get("/relations", response_model=List[schemas.ContactRelation])
async def read_all_relations(db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Fetch all relations involving user's contacts
    query = select(models.ContactRelation)\
        .join(models.Contact, models.ContactRelation.source_id == models.Contact.id)\
        .filter(models.Contact.user_id == current_user.id)\
        .options(selectinload(models.ContactRelation.source_contact), selectinload(models.ContactRelation.target_contact))
        
    result = await db.execute(query)
    return result.scalars().all()

@router.post("/", response_model=schemas.ContactResponse)
async def create_contact(contact: schemas.ContactCreate, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    import uuid
    # Exclude uuid from input dict so it doesn't override model default or our explicit set (if None)
    contact_data = contact.dict(exclude={"uuid"}) 
    db_contact = models.Contact(
        user_id=current_user.id, 
        uuid=str(uuid.uuid4()),
        **contact_data
    )
    db.add(db_contact)
    await db.commit()
    # Re-fetch with eager load to satisfy Pydantic response model
    result = await db.execute(select(models.Contact).filter(models.Contact.id == db_contact.id).options(selectinload(models.Contact.interactions), selectinload(models.Contact.attachments)))
    db_contact = result.scalars().first()
    return db_contact

@router.get("/{contact_identifier}", response_model=schemas.ContactResponse)
async def read_contact(contact_identifier: str, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Try ID first if integer (legacy/internal)
    if contact_identifier.isdigit():
         stmt = select(models.Contact).where(models.Contact.id == int(contact_identifier), models.Contact.user_id == current_user.id).options(selectinload(models.Contact.interactions), selectinload(models.Contact.attachments))
    else:
         stmt = select(models.Contact).where(models.Contact.uuid == contact_identifier, models.Contact.user_id == current_user.id).options(selectinload(models.Contact.interactions), selectinload(models.Contact.attachments))
         
    result = await db.execute(stmt)
    contact = result.scalars().first()
    if contact is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    return contact

@router.put("/{contact_id}", response_model=schemas.Contact)
async def update_contact(contact_id: int, contact: schemas.ContactCreate, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    result = await db.execute(select(models.Contact).filter(models.Contact.id == contact_id, models.Contact.user_id == current_user.id).options(selectinload(models.Contact.interactions), selectinload(models.Contact.attachments)))
    db_contact = result.scalars().first()
    if db_contact is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    for key, value in contact.dict(exclude_unset=True).items():
        setattr(db_contact, key, value)
    
    await db.commit()
    
    # Re-fetch to ensure valid state for response model
    result = await db.execute(select(models.Contact).filter(models.Contact.id == contact_id).options(selectinload(models.Contact.interactions), selectinload(models.Contact.attachments)))
    db_contact = result.scalars().first()
    return db_contact

@router.delete("/{contact_id}")
async def delete_contact(contact_id: int, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    result = await db.execute(select(models.Contact).filter(models.Contact.id == contact_id, models.Contact.user_id == current_user.id))
    contact = result.scalars().first()
    if contact is None:
        raise HTTPException(status_code=404, detail="Contact not found")
    await db.delete(contact)
    await db.commit()
    return {"ok": True}

# --- Deep Relationships Endpoints ---

@router.post("/{contact_id}/relations", response_model=schemas.ContactRelation)
async def create_relation(contact_id: int, relation: schemas.ContactRelationCreate, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # 1. Verify source contact belongs to user
    res = await db.execute(select(models.Contact).filter(models.Contact.id == contact_id, models.Contact.user_id == current_user.id))
    if not res.scalars().first():
        raise HTTPException(status_code=404, detail="Source contact not found")
        
    # 2. Verify target contact belongs to user (optional, but good practice)
    res_target = await db.execute(select(models.Contact).filter(models.Contact.id == relation.target_id, models.Contact.user_id == current_user.id))
    if not res_target.scalars().first():
        raise HTTPException(status_code=404, detail="Target contact not found")

    new_relation = models.ContactRelation(
        source_id=contact_id,
        target_id=relation.target_id,
        type=relation.type,
        notes=relation.notes
    )
    db.add(new_relation)
    await db.commit()
    
    # Refresh with eager load
    q = select(models.ContactRelation)\
        .filter(models.ContactRelation.id == new_relation.id)\
        .options(selectinload(models.ContactRelation.source_contact), selectinload(models.ContactRelation.target_contact))
    
    result = await db.execute(q)
    return result.scalars().first()

@router.delete("/relations/{ac_relation_id}")
@router.delete("/relations/{ac_relation_id}")
async def delete_relation(ac_relation_id: int, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    print(f"DEBUG: deleting relation {ac_relation_id}")
    try:
        # Note: using ac_relation_id just to avoid name collision in path if any
        result = await db.execute(select(models.ContactRelation).options(selectinload(models.ContactRelation.source_contact)).filter(models.ContactRelation.id == ac_relation_id))
        relation = result.scalars().first()
        
        if not relation:
            print("DEBUG: Relation not found")
            raise HTTPException(status_code=404, detail="Relation not found")
        
        if relation.source_contact.user_id != current_user.id:
            print("DEBUG: Not authorized")
            raise HTTPException(status_code=403, detail="Not authorized")

        await db.delete(relation)
        await db.commit()
        print("DEBUG: Relation deleted")
        return {"ok": True}
    except Exception as e:
        print(f"DEBUG: Error deleting relation: {e}")
        raise e

@router.get("/{contact_id}/relations", response_model=List[schemas.ContactRelation])
async def read_relations(contact_id: int, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Verify contact access
    contact_check = await db.execute(select(models.Contact).filter(models.Contact.id == contact_id, models.Contact.user_id == current_user.id))
    if not contact_check.scalars().first():
         raise HTTPException(status_code=404, detail="Contact not found")

    query = select(models.ContactRelation).filter(
        or_(
            models.ContactRelation.source_id == contact_id,
            models.ContactRelation.target_id == contact_id
        )
    ).options(selectinload(models.ContactRelation.source_contact), selectinload(models.ContactRelation.target_contact))
    
    result = await db.execute(query)
    relations = result.scalars().all()
    return relations



