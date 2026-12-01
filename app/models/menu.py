
from sqlmodel import SQLModel, Field


class Menu(SQLModel, table=True):
    __tablename__ = "menu"

    id_menu: str = Field(primary_key=True)
    price: int
    name: str
    availability: int = 1
    start_date: str | None = None
    end_date: str | None = None
