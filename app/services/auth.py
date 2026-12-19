from app.schemas.auth import UserRegister, Token, UserLogin
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from app.models.user import User

from app.core.security import hash_password, verify_password, create_access_token

from app.utils.exceptions import EmailAlreadyExistsError, InvalidCredentialsError



async def register_user(user_data:UserRegister, db:AsyncSession):
    #check if email already exist
    result = await db.execute(
        select(User).where(func.lower(User.email) == user_data.email.lower())
    )
    existing_email = result.scalars().first()

    if existing_email is not None:
        raise EmailAlreadyExistsError()

    #create new user
    new_user = User(
        email = user_data.email,
        hashed_password = hash_password(user_data.password)
    )
    db.add(new_user)
    try:
        await db.commit()
    except IntegrityError as exc:
        await db.rollback()
        raise EmailAlreadyExistsError() from exc
    
    await db.refresh(new_user)


async def login_user(user_data:UserLogin, db:AsyncSession):
    #check if email exist or not
    result = await db.execute(
        select(User).where(func.lower(User.email) == user_data.email.lower())
    )
    user = result.scalars().first()

    if user is None or not verify_password(user_data.password, user.hashed_password):
        raise InvalidCredentialsError()

    access_token = create_access_token(data={"sub": str(user.id)}, expire_delta=None)
    return access_token


