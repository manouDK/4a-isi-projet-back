
from sqlmodel import SQLModel


class ProductCreate(SQLModel):
    name: str
    price: int
    stock: int
    availability: int = 1
    
    
from sqlmodel import SQLModel


# Données nécessaires pour créer un produit
class ProductCreate(SQLModel):
    name: str
    price: int
    stock: int
    availability: int = 1


# Données possibles pour modifier un produit
class ProductUpdate(SQLModel):
    name: str | None = None
    price: int | None = None
    stock: int | None = None
    availability: int | None = None

