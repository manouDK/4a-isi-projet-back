
from sqlmodel import SQLModel


class ClosureResponse(SQLModel):
    id_closure: str
    closure_date: str
    reason: str | None = None
