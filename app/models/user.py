
from sqlmodel import SQLModel, Field


class User(SQLModel, table=True):
    __tablename__ = "user"

    id_user: str = Field(primary_key=True)
    password: str
    name: str
