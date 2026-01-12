from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import models, database, auth, schemas
from fastapi.staticfiles import StaticFiles
import os
from routers import contacts, interactions, review, attachments
from database import engine

app = FastAPI(title="Kith API", version="0.1.0")

# Ensure static directory exists
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(contacts.router)
app.include_router(interactions.router)
app.include_router(review.router)
app.include_router(attachments.router)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        # await conn.run_sync(models.Base.metadata.create_all) # Using alembic properly
        pass

@app.post("/token")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(database.get_db)):
    result = await db.execute(select(models.User).filter(models.User.email == form_data.username))
    user = result.scalars().first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/users/")
async def create_user(item: schemas.UserCreate, db: AsyncSession = Depends(database.get_db)):
    # Rough signup for dev
    print(f"DEBUG: Registering user {item.email}, password length: {len(item.password)}")
    hashed_pass = auth.get_password_hash(item.password)
    new_user = models.User(email=item.email, hashed_password=hashed_pass)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

@app.get("/users/me")
async def read_users_me(current_user: models.User = Depends(auth.get_current_user)):
    return current_user

@app.get("/")
async def root():
    return {"message": "Kith API is running"}
