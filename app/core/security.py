from pwdlib import PasswordHash
import jwt

from datetime import timedelta, datetime, UTC
from app.core.config import settings

password_hash = PasswordHash.recommended()

def hash_password(password:str) -> str:
    return password_hash.hash(password)

def verify_password(plain_password:str, hashed_password:str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


#create access token 
def create_access_token(data:dict, expire_delta:timedelta | None)->str:
    to_encode = data.copy()
    if expire_delta:
        expire = datetime.now(UTC) + expire_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)

    to_encode.update({"exp":expire})

    encoded_jwt = jwt.encode(
        to_encode,
        settings.secret_key.get_secret_value(),
        algorithm=settings.algorithm
    )
    return encoded_jwt

def verify_access_token(token:str)->str | None:
    try:
        payload = jwt.decode(
        token,
        settings.secret_key.get_secret_value(),
        algorithms=[settings.algorithm],
        options={"require":["exp", "sub"]}
    )
    except (jwt.InvalidTokenError, ValueError):
        return None
    else:
        return payload.get("sub")
