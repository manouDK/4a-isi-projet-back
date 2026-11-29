
from sqlmodel import SQLModel, Field


class Product(SQLModel, table=True):

    __tablename__ = "product"

    id_product: str = Field(primary_key=True)
    price: int
    name: str
    stock: int = 0
    availability: int = 1
    

