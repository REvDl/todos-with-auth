import datetime
from fastapi import HTTPException,Depends
import jwt
from fastapi.security import HTTPBearer
from passlib.handlers.argon2 import argon2
from config import settings

oauth2_scheme = HTTPBearer()

def hash_password(password):
    return argon2.hash(password)


def verify_password(password: str | None, password_hash: str | None) -> bool:
    hash_to_check = password_hash if password_hash is not None else settings.DUMMY_HASH
    password = password if password is not None else settings.DUMMY_PASSWORD
    is_valid = False
    try:
        argon2.verify(password, hash_to_check)
        is_valid = True
    except Exception:
        pass
    return is_valid


def create_access_token(data:dict) -> str:
    to_encode = data.copy()
    expire = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)



def token_verify(token:str, token_type:str) -> dict:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        if payload.get("type") != token_type:
            raise HTTPException(status_code=401, detail=f"Not an {token_type} token")
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="The token has expired")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception:
        raise HTTPException(status_code=401, detail="Token verification failed")



def access_token_verify(credentials = Depends(oauth2_scheme)) -> dict:
    token = credentials.credentials
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")
    return token_verify(token, "access")
