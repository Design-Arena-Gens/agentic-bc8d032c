from fastapi import APIRouter, HTTPException, status
from datetime import timedelta
from ...models.schemas import UserCreate, UserLogin, Token
from ...core.security import create_access_token, get_password_hash, verify_password
from ...core.config import settings
import uuid

router = APIRouter()

users_db = {}

@router.post("/register", response_model=Token)
async def register(user: UserCreate):
    """Register a new user"""
    if user.username in users_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    user_id = str(uuid.uuid4())
    users_db[user.username] = {
        "user_id": user_id,
        "username": user.username,
        "email": user.email,
        "hashed_password": get_password_hash(user.password)
    }
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user_id, "username": user.username},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/login", response_model=Token)
async def login(user: UserLogin):
    """Login and get access token"""
    db_user = users_db.get(user.username)
    
    if not db_user or not verify_password(user.password, db_user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_user["user_id"], "username": db_user["username"]},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/demo-token", response_model=Token)
async def get_demo_token():
    """Get a demo token for testing (no authentication required)"""
    demo_user_id = "demo-user-" + str(uuid.uuid4())
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": demo_user_id, "username": "demo"},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}
