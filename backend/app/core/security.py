import os
from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from passlib.context import CryptContext
pwd=CryptContext(schemes=['bcrypt'],deprecated='auto')
SECRET=os.getenv('JWT_SECRET','dev-mealbridge-secret-change-me')
ALGORITHM='HS256'
def hash_password(password): return pwd.hash(password)
def verify_password(password, hashed): return pwd.verify(password,hashed)
def make_token(user_id, role):
    return jwt.encode({'sub':str(user_id),'role':role,'exp':datetime.now(timezone.utc)+timedelta(days=7)},SECRET,algorithm=ALGORITHM)
def decode_token(token):
    try:return jwt.decode(token,SECRET,algorithms=[ALGORITHM])
    except JWTError:return None
