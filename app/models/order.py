
from sqlmodel import SQLModel, Field


class CustomerOrder(SQLModel, table=True):
    __tablename__ = "customer_order"

    id_order: int | None = Field(default=None, primary_key=True)
    order_date: str
    pickup_date: str
    unit_price: int
    status: str = "RESERVED"
    id_user: str = Field(foreign_key="user.id_user")
    id_product: str | None = Field(default=None, foreign_key="product.id_product")
    id_menu: str | None = Field(default=None, foreign_key="menu.id_menu")
