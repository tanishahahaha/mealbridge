from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from backend.app.database import get_db
from backend.app.models import User
from backend.app.core.security import decode_token
security=HTTPBearer(auto_error=False)
def current_user(credentials:HTTPAuthorizationCredentials=Depends(security), db:Session=Depends(get_db)):
    if not credentials: raise HTTPException(401,'Authentication required')
    data=decode_token(credentials.credentials)
    if not data: raise HTTPException(401,'Invalid or expired token')
    user=db.query(User).filter(User.id==int(data['sub'])).first()
    if not user: raise HTTPException(401,'User not found')
    return user
def require_roles(*roles):
    def guard(user:User=Depends(current_user)):
        if user.role not in roles: raise HTTPException(403,'Insufficient permissions')
        return user
    return guard
