
from sqlmodel import SQLModel, Field


class StandardUser(SQLModel, table=True):
    __tablename__ = "standard_user"

    id_user: str = Field(
        primary_key=True,
        foreign_key="user.id_user"
    )

    password: str
    name: str
    state: int = 0
