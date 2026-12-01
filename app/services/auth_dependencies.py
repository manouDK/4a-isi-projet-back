
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlmodel import Session

from app.database import get_session
from app.models.user import User
from app.models.standard_user import StandardUser
from app.models.administrator import Administrator
from app.services.security import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: Session = Depends(get_session)
):
    if credentials is None:
        raise HTTPException(401, "Token manquant")

    try:
        payload = decode_access_token(credentials.credentials)
        username = payload.get("sub")
        role = payload.get("role")

        if not username or role not in ("user", "admin"):
            raise ValueError("Token invalide")

    except Exception:
        raise HTTPException(401, "Token invalide ou expiré")

    user = session.get(User, username)

    if not user:
        raise HTTPException(401, "Utilisateur introuvable")

    if role == "user":
        standard_user = session.get(StandardUser, username)

        if not standard_user:
            raise HTTPException(403, "Compte utilisateur invalide")

        if standard_user.state == 1:
            raise HTTPException(403, "Compte bloqué")

    else:
        admin = session.get(Administrator, username)

        if not admin:
            raise HTTPException(403, "Compte administrateur invalide")

    return {"username": username, "role": role}


def require_admin(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(403, "Accès réservé aux administrateurs")

    return current_user
