from fastapi import APIRouter, Depends, HTTPException, status
from typing import Annotated
from app.db.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.auth import UserRegister, Token, UserLogin

from app.utils.exceptions import EmailAlreadyExistsError, InvalidCredentialsError

from app.services.auth import register_user, login_user




router = APIRouter(prefix="/auth", tags=["Authentication"])

db_session = Annotated[AsyncSession, Depends(get_db)]


#register a new user
@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(user_data:UserRegister, db:db_session):
    try:
        await register_user(user_data, db)
    except EmailAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already exists."
        )
    
    return {"message":"Registration successful, Please login!"}

#user login
@router.post("/login", response_model=Token)
async def login(user_data:UserLogin, db:db_session):
    try:
        result = await login_user(user_data, db)
    except InvalidCredentialsError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    return Token(access_token = result, token_type = "bearer")


