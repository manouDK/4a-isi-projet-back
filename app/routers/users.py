
import secrets
import string

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from app.database import get_session
from app.models.user import User
from app.models.standard_user import StandardUser
from app.schemas.users import UserCreate, UserCreatedResponse
from app.services.security import hash_password


router = APIRouter(prefix="/users", tags=["Utilisateurs"])


def generate_password(length: int = 12) -> str:
    characters = string.ascii_letters + string.digits + "!@#$%&*"
    return "".join(secrets.choice(characters) for _ in range(length))


@router.post("", response_model=UserCreatedResponse, status_code=201)
def create_user(
    data: UserCreate,
    session: Session = Depends(get_session)
):
    username = data.username.strip()
    name = data.name.strip()

    if not username or not name:
        raise HTTPException(
            status_code=422,
            detail="Le nom d'utilisateur et le nom sont obligatoires."
        )

    # Vérifier si l'utilisateur existe déjà
    existing_user = session.get(User, username)

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Ce nom d'utilisateur est déjà utilisé."
        )

    # Générer et hacher le mot de passe
    generated_password = generate_password()
    hashed_password = hash_password(generated_password)

    # Créer l'utilisateur principal
    user = User(
        id_user=username,
        password=hashed_password,
        name=name
    )

    # Créer son compte utilisateur standard
    standard_user = StandardUser(
        id_user=username,
        password=hashed_password,
        name=name,
        state=0
    )

    # Enregistrer d'abord le compte principal
    session.add(user)
    session.flush()

# Enregistrer ensuite le compte standard
    session.add(standard_user)

# Valider les deux opérations
    session.commit()
    return UserCreatedResponse(
        username=username,
        password=generated_password
    )
