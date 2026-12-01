
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app.database import get_session
from app.models.user import User
from app.models.standard_user import StandardUser
from app.models.administrator import Administrator

from app.schemas.auth import LoginRequest, LoginResponse
from app.services.security import verify_password, create_access_token


router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/login", response_model=LoginResponse)
def login(
    credentials: LoginRequest,
    session: Session = Depends(get_session)
):
    # 1. Rechercher l'utilisateur
    user = session.get(User, credentials.username)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Identifiant ou mot de passe incorrect"
        )

    # 2. Vérifier le mot de passe
    if not verify_password(credentials.password, user.password):
        raise HTTPException(
            status_code=401,
            detail="Identifiant ou mot de passe incorrect"
        )

    # 3. Vérifier si c'est un administrateur
    admin = session.get(Administrator, credentials.username)

    if admin:
        role = "admin"

    else:
        # 4. Vérifier si c'est un utilisateur classique
        standard_user = session.get(StandardUser, credentials.username)

        if not standard_user:
            raise HTTPException(
                status_code=403,
                detail="Type de compte non reconnu"
            )

        # Convention provisoire : 1 = bloqué
        if standard_user.state == 1:
            raise HTTPException(
                status_code=403,
                detail="Votre compte est bloqué"
            )

        role = "user"

    # 5. Générer le token JWT
    token = create_access_token(
        user_id=user.id_user,
        role=role
    )

    # 6. Renvoyer la réponse
    return {
        "token": token,
        "user": {
            "username": user.id_user,
            "role": role
        }
    }
