
from sqlmodel import SQLModel


class LoginRequest(SQLModel):
    username: str
    password: str


class UserInfo(SQLModel):
    username: str
    role: str


class LoginResponse(SQLModel):
    token: str
    user: UserInfo
