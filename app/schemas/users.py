
from sqlmodel import SQLModel


class UserCreate(SQLModel):
    username: str
    name: str


class UserCreatedResponse(SQLModel):
    username: str
    password: str
