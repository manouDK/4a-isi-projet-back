from sqlmodel import SQLModel, Field


class MenuProduct(SQLModel, table=True):
    __tablename__ = "menu_product"

    id_product: str = Field(primary_key=True, foreign_key="product.id_product")
    id_menu: str = Field(primary_key=True, foreign_key="menu.id_menu")
    quantity: int