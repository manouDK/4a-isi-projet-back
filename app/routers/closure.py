
from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.database import get_session
from app.models.closure import Closure
from app.schemas.closure import ClosureResponse


router = APIRouter(
    prefix="/closures",
    tags=["Fermetures"]
)


@router.get("", response_model=list[ClosureResponse])
def get_closures(
    session: Session = Depends(get_session)
):
    """
    Retourne tous les jours de fermeture.
    """

    statement = select(Closure).order_by(Closure.closure_date)

    closures = session.exec(statement).all()

    return closures
