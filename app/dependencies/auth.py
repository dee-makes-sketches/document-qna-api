from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
from fastapi import Depends
from app.db.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.security import verify_access_token

from sqlalchemy import select

from app.models.user import User

from fastapi import HTTPException, status

oauth2_scheme = OAuth2PasswordBearer("/auth/login")  #extracts token endcoded string from header

async def get_current_user(token:Annotated[str, Depends(oauth2_scheme)], db:Annotated[AsyncSession, Depends(get_db)]):
    user_id = verify_access_token(token)
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Invalid or expired token", 
            headers={"WWW-Authenticate": "Bearer"}
        )
    try:
        user_id_int = int(user_id)

    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Invalid or expired token", 
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    result = await db.execute(
        select(User).where(User.id == user_id_int )
    ) 
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Invalid or expired token", 
            headers={"WWW-Authenticate": "Bearer"}
        )
   
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]