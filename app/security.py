from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import jwt
import os
from dotenv import load_dotenv
load_dotenv()

pwd_context=CryptContext(schemes=["bcrypt"],deprecated="auto")
secret_key=os.getenv("SECRET_KEY")
ALGORITHM="HS256"

def verify_password(plain_password,hashed_password):
    return pwd_context.verify(plain_password,hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data:dict):
    to_encode=data.copy()
    expire=datetime.utcnow()+timedelta(minutes=30)
    to_encode.update({"exp":expire})
    return jwt.encode(to_encode,secret_key,algorithm=ALGORITHM)