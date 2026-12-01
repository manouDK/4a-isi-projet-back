
from sqlmodel import SQLModel, Field


class Closure(SQLModel, table=True):
    __tablename__ = "closure"

    id_closure: str = Field(primary_key=True)
    closure_date: str
    reason: str | None = None
