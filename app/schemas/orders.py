
from sqlmodel import SQLModel


class OrderCreate(SQLModel):
    pickup_date: str
    id_product: str | None = None
    id_menu: str | None = None


class OrderResponse(SQLModel):
    id_order: int
    order_date: str
    pickup_date: str
    unit_price: int
    status: str
    id_product: str | None
    id_menu: str | None
    name: str
