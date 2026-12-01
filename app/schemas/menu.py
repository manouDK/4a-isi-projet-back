
from sqlmodel import SQLModel


class MenuProductResponse(SQLModel):
    id_product: str
    name: str
    quantity: int


class MenuResponse(SQLModel):
    id_menu: str
    name: str
    price: int
    availability: int
    start_date: str | None = None
    end_date: str | None = None
    products: list[MenuProductResponse]
