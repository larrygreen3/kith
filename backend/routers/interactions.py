from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
import database, models, schemas, auth

router = APIRouter(
    prefix="/interactions",
    tags=["interactions"]
)

@router.post("/", response_model=schemas.Interaction)
async def create_interaction(interaction: schemas.InteractionCreate, contact_id: int, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Verify contact belongs to user
    result = await db.execute(select(models.Contact).filter(models.Contact.id == contact_id, models.Contact.user_id == current_user.id))
    contact = result.scalars().first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
        
    db_interaction = models.Interaction(**interaction.dict(), contact_id=contact_id)
    db.add(db_interaction)
    
    # Update last_contacted_at
    # Ensure interaction.date is timezone aware for comparison with DB values
    i_date = interaction.date
    if i_date.tzinfo is None:
        from datetime import timezone
        i_date = i_date.replace(tzinfo=timezone.utc)
        
    current_last = contact.last_contacted_at
    if current_last and current_last.tzinfo is None:
        from datetime import timezone
        current_last = current_last.replace(tzinfo=timezone.utc)

    if current_last is None or i_date > current_last:
        contact.last_contacted_at = interaction.date

    db.add(contact)
    
    await db.commit()
    await db.refresh(db_interaction)
    return db_interaction

@router.put("/{interaction_id}", response_model=schemas.Interaction)
async def update_interaction(interaction_id: int, interaction: schemas.InteractionCreate, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    # Verify interaction and ownership
    result = await db.execute(select(models.Interaction).join(models.Contact).filter(models.Interaction.id == interaction_id, models.Contact.user_id == current_user.id))
    db_interaction = result.scalars().first()
    
    if not db_interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    
    for key, value in interaction.dict(exclude_unset=True).items():
        setattr(db_interaction, key, value)
        
    await db.commit()
    await db.refresh(db_interaction)
    return db_interaction

@router.delete("/{interaction_id}")
async def delete_interaction(interaction_id: int, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(auth.get_current_user)):
    print(f"DEBUG: Attempting to delete interaction {interaction_id} for user {current_user.id}")
    try:
        result = await db.execute(select(models.Interaction).join(models.Contact).filter(models.Interaction.id == interaction_id, models.Contact.user_id == current_user.id))
        db_interaction = result.scalars().first()
        
        if not db_interaction:
            print(f"DEBUG: Interaction {interaction_id} not found or not owned by user")
            raise HTTPException(status_code=404, detail="Interaction not found")
            
        await db.delete(db_interaction)
        await db.commit()
        print(f"DEBUG: Successfully deleted interaction {interaction_id}")
        return {"ok": True}
    except Exception as e:
        print(f"DEBUG: Error deleting interaction: {e}")
        raise e
