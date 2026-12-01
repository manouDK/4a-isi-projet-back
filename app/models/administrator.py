
from sqlmodel import SQLModel, Field


class Administrator(SQLModel, table=True):
    __tablename__ = "administrator"

    id_user: str = Field(
        primary_key=True,
        foreign_key="user.id_user"
    )

    password: str
    name: str
