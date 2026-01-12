from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List
from datetime import datetime, timedelta, timezone
import database, models, schemas, auth

router = APIRouter(
    prefix="/review",
    tags=["review"]
)

@router.get("/due", response_model=List[schemas.Contact])
async def get_due_contacts(db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Simple logic: last_contacted_at + cadence < now
    # If last_contacted_at is None, use created_at (?) or just treat as due?
    # Let's treat as due if last_contacted_at is None OR (last_contacted + cadence < now)
    
    # Fetch all contacts for user (optimization: filter in SQL, but logic might be complex for pure SQL with hybrid cadence)
    # For MVP, filtering in Python is fine for small lists, but let's try SQL.
    # Postgres interval: make_interval(days=cadence)
    
    # Using Python filtering for clarity in MVP and avoiding complex SQLAlchemy interval math for now.
    result = await db.execute(select(models.Contact).filter(models.Contact.user_id == current_user.id).options(selectinload(models.Contact.interactions)))
    contacts = result.scalars().all()
    
    due_contacts = []
    now = datetime.now(timezone.utc)
    
    for contact in contacts:
        # Check constraints
        anchor_date = contact.last_contacted_at or contact.created_at
        if not anchor_date:
            # If no dates available, maybe treat as new/due? Or skip. 
            # For now, if no anchor date, let's consider it due immediately if we want to prompt action.
            # But based on existing logic, we'll append.
            due_contacts.append(contact)
            continue
            
        # Add cadence days (default to 30 if None)
        cadence_days = contact.cadence if contact.cadence is not None else 30
        next_due = anchor_date + timedelta(days=cadence_days)
        
        # Ensure timezone awareness for comparison
        if next_due.tzinfo is None:
             next_due = next_due.replace(tzinfo=timezone.utc)
        if now.tzinfo is None:
             now = now.replace(tzinfo=timezone.utc)
             
        if next_due < now:
            due_contacts.append(contact)
            
    return due_contacts
