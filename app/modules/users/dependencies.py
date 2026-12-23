from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import decode_token
from app.modules.users.exceptions import InvalidCredentialsException, UserBlockedException, ForbiddenException
from app.modules.users.repository import UserRepository
from app.modules.roles.enums import RoleName

bearer = HTTPBearer()

def get_current_user(creds: HTTPAuthorizationCredentials = Depends(bearer), db: Session = Depends(get_db)):
    payload = decode_token(creds.credentials, 'access')
    if not payload:
        raise InvalidCredentialsException()
    user = UserRepository(db).find(int(payload["sub"]))
    if not user:
        raise InvalidCredentialsException()
    if user.statut == "BLOQUE":
        raise UserBlockedException()
    return user

def require_role(*roles: str):
    def check(user=Depends(get_current_user)):
        if RoleName.AUTH in roles: # just auth
            return user
        elif user.role.nom not in roles:
            raise ForbiddenException()        # 403
        return user
    return check